"""Standard-library client for the Anthropic Messages API, shared by the seller and our test buyers.

Request shape, headers and the usage fields follow the Messages API reference
(POST https://api.anthropic.com/v1/messages, headers x-api-key, anthropic-version, content-type;
response content[] blocks by type and usage.input_tokens / usage.output_tokens).

Every failure (no key, timeout, HTTP error, refusal, malformed JSON, budget reached) returns None,
so callers carry on with rules alone. Responses are cached on disk in .cache/llm/, keyed by a hash
of the model, the prompts and the schema, so repeated runs cost nothing. Every paid call is logged
to outputs/llm_usage.jsonl with its cost and the running total. The key is never logged.

Switches (environment variables):
    ANTHROPIC_API_KEY     the key; falls back to a .env file at the repo root
    SELLER_LLM            off (default) | labels | labels+phrasing   (read by the seller)
    SELLER_LLM_MODEL      overrides the seller model (default claude-haiku-5-5)
    LLM_BUDGET_USD        stop paid calls once the logged total reaches this (default 22)
    LLM_OFFLINE           1 = cache only, never make a paid call
    LLM_CACHE_DIR         where cached replies live (default .cache/llm)
"""
import hashlib
import json
import os
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

API_URL = "https://api.anthropic.com/v1/messages"
API_VERSION = "2026-10-21"
SELLER_MODEL = "claude-haiku-5-5"
BUYER_MODEL = "claude-sonnet-5-5"

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = Path(os.environ.get("LLM_CACHE_DIR") or (ROOT / ".cache" / "llm"))
USAGE_LOG = ROOT / "outputs" / "llm_usage.jsonl"
PRICING_FILE = ROOT / "outputs" / "pricing.json"

# USD per million tokens, from outputs/pricing.json (fetched 2026-11-29); used if that file is missing.
DEFAULT_PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00)}

_lock = threading.Lock()
_state = {"spent": None, "transport": None, "calls": 0, "paid_calls": 0, "cache_hits": 0, "failures": 0}


# ------------------------------------------------------------------ configuration

def api_key():
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if key:
        return key
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("ANTHROPIC_API_KEY") and "=" in line:
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    return ""


def seller_mode():
    mode = os.environ.get("SELLER_LLM", "off").strip().lower()
    return mode if mode in ("off", "labels", "labels+phrasing") else "off"


def seller_model():
    return os.environ.get("SELLER_LLM_MODEL", "").strip() or SELLER_MODEL


def budget():
    try:
        return float(os.environ.get("LLM_BUDGET_USD", "22"))
    except ValueError:
        return 22.0


def prices(model):
    try:
        p = json.loads(PRICING_FILE.read_text(encoding="utf-8"))["models"][model]
        return float(p["input"]), float(p["output"])
    except (OSError, ValueError, KeyError, TypeError):
        return DEFAULT_PRICES.get(model, (2.00, 10.00))


def cost(model, input_tokens, output_tokens):
    pin, pout = prices(model)
    return (input_tokens * pin + output_tokens * pout) / 1_000_000


def spent():
    """Total US dollars logged in outputs/llm_usage.jsonl."""
    with _lock:
        return _spent_locked()


def _spent_locked():
    if _state["spent"] is None:
        total = 0.0
        try:
            with open(USAGE_LOG, encoding="utf-8") as fh:
                for line in fh:
                    try:
                        total += float(json.loads(line).get("cost_usd", 0))
                    except ValueError:
                        pass
        except OSError:
            pass
        _state["spent"] = total
    return _state["spent"]


def stats():
    with _lock:
        return {k: v for k, v in _state.items() if k not in ("transport",)}


def set_transport(fn):
    """Tests: replace the HTTP call with fn(body: dict, timeout: float) -> response dict (or raise)."""
    _state["transport"] = fn


# ------------------------------------------------------------------ the call

def _thinking_for(model):
    # Haiku 5.5 accepts thinking disabled at effort low/medium/high; Sonnet 5.5 rejects "disabled"
    # and uses "between_tools" to switch thinking off. Classification and short replies need no thinking.
    if model.startswith("claude-haiku-5"):
        return {"type": "disabled"}
    if model.startswith("claude-sonnet-5-5"):
        return {"type": "between_tools"}
    return None


def _cache_key(body):
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _http(body, timeout):
    key = api_key()
    if not key:
        raise RuntimeError("no API key")
    req = urllib.request.Request(API_URL, data=json.dumps(body).encode("utf-8"), method="POST", headers={
        "content-type": "application/json", "x-api-key": key, "anthropic-version": API_VERSION})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _log(purpose, model, usage, cost_usd, total):
    try:
        USAGE_LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(USAGE_LOG, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "purpose": purpose, "model": model,
                                 "input_tokens": usage.get("input_tokens", 0),
                                 "output_tokens": usage.get("output_tokens", 0),
                                 "cost_usd": round(cost_usd, 6), "total_usd": round(total, 6)}) + "\n")
    except OSError:
        pass


def complete(system, user, *, model=SELLER_MODEL, max_tokens=300, schema=None, timeout=4.0, purpose="seller",
             cache=True):
    """One Messages API call. Returns {"text", "json", "usage", "cached", "latency"} or None on any failure."""
    try:
        return _complete(system, user, model, max_tokens, schema, timeout, purpose, cache)
    except Exception as exc:  # never let the client break the caller
        with _lock:
            _state["failures"] += 1
            if isinstance(exc, urllib.error.HTTPError) and exc.code in (401, 403):
                _state["auth_failed"] = True     # a rejected key will not start working: stop calling
        return None


def _complete(system, user, model, max_tokens, schema, timeout, purpose, cache):
    body = {"model": model, "max_tokens": int(max_tokens), "system": system,
            "messages": [{"role": "user", "content": user}], "output_config": {"effort": "low"}}
    thinking = _thinking_for(model)
    if thinking:
        body["thinking"] = thinking
    if schema:
        body["output_config"]["format"] = {"type": "json_schema", "schema": schema}
    key = _cache_key(body)
    path = CACHE_DIR / key[:2] / (key + ".json")
    with _lock:
        _state["calls"] += 1
    if cache:
        try:
            hit = json.loads(path.read_text(encoding="utf-8"))
            with _lock:
                _state["cache_hits"] += 1
            return dict(hit, cached=True, latency=0.0)
        except (OSError, ValueError):
            pass

    transport = _state["transport"]
    if transport is None:
        if os.environ.get("LLM_OFFLINE") == "1" or not api_key() or _state.get("auth_failed"):
            return None
        with _lock:
            if _spent_locked() >= budget():
                return None
    t0 = time.perf_counter()
    resp = (transport or _http)(body, timeout)
    latency = time.perf_counter() - t0
    if not isinstance(resp, dict) or not isinstance(resp.get("content"), list):
        raise ValueError("malformed response")
    if resp.get("stop_reason") == "refusal":
        raise ValueError("refused")
    text = "".join(b.get("text", "") for b in resp.get("content") or [] if isinstance(b, dict) and b.get("type") == "text")
    usage = resp.get("usage") or {}
    parsed = None
    if schema:
        parsed = json.loads(text)
    out = {"text": text, "json": parsed, "usage": {"input_tokens": int(usage.get("input_tokens", 0)),
                                                   "output_tokens": int(usage.get("output_tokens", 0))}}
    if transport is None:
        c = cost(model, out["usage"]["input_tokens"], out["usage"]["output_tokens"])
        with _lock:
            _state["spent"] = _spent_locked() + c
            _state["paid_calls"] += 1
            _log(purpose, model, out["usage"], c, _state["spent"])
    if cache:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp%d" % threading.get_ident())
            tmp.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, path)
        except OSError:
            pass
    return dict(out, cached=False, latency=latency)
