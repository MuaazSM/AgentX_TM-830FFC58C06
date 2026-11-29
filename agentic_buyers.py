"""Agentic buyers (the LLM chooses action and price each round), for kit/evaluate.py --buyers.

    python3 kit/evaluate.py --seller my_seller.py --buyers agentic_buyers.py --n 180

The classes live in my_buyers.py (AGENTIC_BUYERS). Without an API key they fall back to repeating their
opening bid, so run them with a key; every call is logged to outputs/llm_usage.jsonl and cached.
"""
from my_buyers import AGENTIC_BUYERS as BUYERS  # noqa: F401
