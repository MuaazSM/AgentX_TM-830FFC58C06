"""Tunable settings (FR-2): built-in defaults, overridden by params.json next to the repo root.

Loading never raises. Unknown keys and values of the wrong type are ignored.
"""
import json
from pathlib import Path

PARAMS_FILE = Path(__file__).resolve().parent.parent / "params.json"

DEFAULTS = {
    "c_cap": 1.0,              # largest planned concession before the final rounds
    "beta": 4.0,               # schedule shape; higher concedes later
    "gamma": 8.0,              # how fast the target moves from schedule to projected limit
    "delta": 0.01,             # safety margin under the projected limit
    "R_final": 9,              # round by which the concession schedule reaches the floor
    "early_close_round": 6,    # best price on the table by this round for a fast-conceding buyer
    "bundle_bonus": 0.05,      # extra concession fraction for multi-line or multi-unit baskets
    "k": 3.0,                  # largest shift, in % of the offered total, that LLM labels may cause
    "fast_open_gap": 0.05,     # opening bid share within this of the floor share marks a fast buyer
    "fast_step": 0.25,         # one bid step of this share of headroom marks a fast buyer
    "fallback_mult": 2.0,      # estimator fallback: last bid plus this many times the last increase
    "max_rmse": 0.03,          # estimator: worse fits than this fall back
    "fit_tie": 0.001,          # estimator: fits within this of the best count as ties
    "use_estimator": True,
    "use_text_hint": True,
    "use_leave_signal": True,  # a buyer that says it is about to leave gets the fast concession clock     # PRD 6.5 text-stated price hint (rules parser; LLM pointer when labels are on)
    "use_reshaper": False,
    "reshape_round": 9,        # earliest round the reshaper may offer a smaller basket
    "final_round_offer": True,   # round 10: a final offer at the projected limit (off: accept a valid bid or walk)
    "final_delta": 0.0,        # the final offer sits this share under the projected limit
    "final_walk_gap": 0.0,     # walk in round 10 only when the projected limit is this share below the floor
}


EMBEDDED = None   # set by tools/bundle.py: the single-file seller carries its params.json


def load(path=PARAMS_FILE):
    params = dict(DEFAULTS)
    try:
        if EMBEDDED is not None and path == PARAMS_FILE:
            data = EMBEDDED
        else:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        values = data.get("params", data) if isinstance(data, dict) else {}
        for key, default in DEFAULTS.items():
            v = values.get(key) if isinstance(values, dict) else None
            if isinstance(default, bool):
                if isinstance(v, bool):
                    params[key] = v
            elif isinstance(v, (int, float)) and not isinstance(v, bool):
                params[key] = type(default)(v) if isinstance(default, int) else float(v)
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    return params
