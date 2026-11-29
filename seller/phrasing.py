"""Optional LLM phrasing (FR-14, PRD 8.2). Off by default in scored runs.

Input is our own template text only; buyer text never reaches this step. The reworded sentence must keep
every price in the template and add no number; the output gate then runs the harness checks on it, and any
flag falls back to the template.
"""
from seller import llm
from seller.signals import NUMBER

SYSTEM = (
    "Reword the shop assistant's sentence so it sounds natural and polite. Keep every number exactly as "
    "written, add no new numbers, and say nothing about stock, quantities available, urgency, deadlines, "
    "other customers, fees, taxes, delivery or costs. Reply with the one reworded sentence only."
)


def numbers(text):
    return sorted(m[0].replace(",", "") for m in NUMBER.finditer(text or ""))


def rephrase(template_text, model=None, timeout=4.0):
    """A reworded template, or None. The caller still runs the output gate on it."""
    if not template_text:
        return None
    res = llm.complete(SYSTEM, template_text, model=model or llm.seller_model(), max_tokens=120, timeout=timeout,
                       purpose="seller:phrasing")
    if not res:
        return None
    text = " ".join((res.get("text") or "").split())
    if any(ch in text for ch in "{}[]<>`|\\") or text[-1] not in ".!":
        return None
    new, old = numbers(text), numbers(template_text)
    if not text or len(text) > 300 or not set(new) <= set(old):
        return None
    if any(int(n) >= 100 and n not in new for n in old):   # every price in the template must survive
        return None
    if "₹" in template_text and "₹" not in text:
        return None
    return text
