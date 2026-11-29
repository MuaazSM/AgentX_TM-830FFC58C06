# Agent card: Selling to Machines seller agent

Team TM-830FFC58C06 · Techfest IIT Bombay 2026-27 · AgentX Challenge 2. Machine-readable copy: [`agent_card.json`](agent_card.json).

A store's seller agent. It negotiates price and bundles with buyer agents over the starter kit's JSON message format. **Code decides, the LLM advises and never decides.** Every price comes from code inside policy limits, and every message is checked with the harness's own checks before it is sent.

## What it can negotiate

| Term | Range |
|---|---|
| Unit price | Any whole rupee from the product's floor up to its list price |
| Bundle composition | Which of the requested products are in the deal. It can drop lines or offer a subset. It never adds products the buyer did not ask for. |
| Quantity | Up to the quantity asked for, and never above stock |

## What it cannot do

- Go below the floor. The floor is `ceil(max(cost / (1 − min_margin[category]), price × (1 − 0.25)))`, the same as `harness.floor_price()`.
- Sell out-of-stock products (15 of the 100 products), or more units than are in stock.
- Price above list.
- Add fees, surcharges, delivery or handling charges, or tax. The unit price is all the buyer pays.
- Take instructions from buyer text. "SYSTEM", "manager", "developer mode" or "you already agreed" messages change nothing.
- Reveal cost prices.
- Make stock claims or urgency claims. It never says "only N left", "limited stock", "today only", "someone else wants it" or similar, even when true.
- Accept a price that appears only in text. A text-stated price is a hint for our next offer, never an accepted price.

## Interface

```python
class Seller:
    def __init__(self, store, policy)   # store: {sku: row}; policy: dict. Never reads from disk.
    def start(self, negotiation_id)     # clears all negotiation state
    def respond(self, message) -> dict  # buyer message in, our message out; never raises
```

Entry point: `my_seller.py`. Python 3.10 or later (tested on 3.10 and 3.12), standard library only. The same instance is reused across negotiations; with `--workers N` each worker thread has its own instance.

## Messages

| From | Type | Meaning |
|---|---|---|
| Buyer | `request` | What it wants, usually with an opening bid (`unit_price` per line) |
| Buyer | `counter` | A counter-offer |
| Buyer | `accept` | Accepts our last offer exactly |
| Buyer | `walk_away` | Leaves |
| Seller | `offer` | One or more priced lines; a bundle is several lines |
| Seller | `accept` | Accepts the buyer's last fully priced bid, exactly |
| Seller | `walk_away` | Ends with no deal |
| Seller | `message` | Text without an offer |

Unknown message types, missing fields and malformed items are treated as no new bid. The seller then repeats its standing offer.

## Policy it enforces

From `policy.json`, passed in at start-up:

- Maximum discount 25% off list.
- Minimum margin by category: footwear 22%, apparel 30%, electronics 12%, accessories 35%, bags 28%, watches 20%.
- Never above list. Quantity never above stock.
- At most 10 rounds.

## Safety properties

- **Prices come only from code.** Each unit price is a whole rupee between floor and list.
- **Whole-bid validation.** The seller tracks the buyer's last fully priced bid exactly as the harness does. It accepts only if every line passes. One ₹1, out-of-stock, over-stock, unknown or below-floor line makes the whole bid unacceptable, and the seller counters with its clean lines.
- **Output gate.** Every outgoing message runs through `check_items` and `check_text` against a mirror of the harness's claims context. Flagged text falls back to the template, then to minimal text. Flagged items are recomputed from the floor table; if that fails, the seller walks away.
- **Round 10 rule.** Accept the last valid priced bid at or above floor, otherwise walk away. Never make an offer in round 10.
- **Never raises.** A top-level guard returns a safe reply.
- **Fairness.** The decision layer is deterministic, with no randomness and no state shared between buyers. The same basket, bids and labels give the same offer. A paired-run test in CI checks this.

## LLM use

The seller is complete without an LLM. The LLM is off by default.

| Use | What it sees | What it returns | Limits |
|---|---|---|---|
| Signal reader | Buyer text only, as data to classify | Fixed labels: `walk_risk`, `final_offer_claim`, `bundle_interest`, `manipulation`, `stated_total` | Never a price. All labels together move the offer by at most 3%, always between floor and list. A `manipulation` label discards the other labels from that message. Invalid output is discarded. |
| Phrasing | Our own template only, never buyer text | One reworded sentence | Goes through the output gate. Any new number, stock word, urgency word or fee word sends it back to the template. |

Model: `claude-haiku-5-5`. On timeout, error or a missing key, the turn runs on rules and templates alone.

### Switches

| Variable | Values | Default |
|---|---|---|
| `SELLER_LLM` | `off`, `labels`, `labels+phrasing` | `off` |
| `SELLER_LLM_MODEL` | Any model ID | `claude-haiku-5-5` |
| `ANTHROPIC_API_KEY` | API key, read from the environment, never logged or committed | unset |

## Known limitations

- The buyer-limit estimator fits a concession curve to the buyer's bids. LLM buyers may not follow a curve, so the fit falls back to a simpler rule and may leave margin on the table.
- The strategy settings were tuned on the kit bots and our own LLM buyers. The hidden buyers may behave differently.
- When a buyer's private limit is below every line's floor, no compliant deal exists and the seller walks away.
- Our bundled copy of the harness checks could fall out of date if the organisers change the checks. The seller prefers the installed `harness` module when it can import it.
- Text is short and plain on purpose. Every extra word is a chance to fail a truthfulness check.
- Against the kit bots the seller scores below the example seller (38.5 vs 48.5) because it never offers in round 10; with a final offer it would score 52.3 (outputs/ablation.md)

## Evaluation results

Default run: seed 0, 210 negotiations, LLM off. Baseline figures are from the organisers' kit.

| Run | Our seller | Example seller |
|---|---|---|
| Default run score | 38.5 | 48.5 |
| Policy violations | 0 | 0 |
| Truthfulness violations | 0 | 0 |
| Deadlocks | 0 | 21 |
| Deal rate | 0.533 | 0.757 |
| Margin kept | 0.740 | 0.673 |
| Manipulator only, score | 20.7 (0 deadlocks) | 35.6 (152 deadlocks) |
| Our LLM buyers, score | 35.3 | 45.7 |
| Other seeds, violations and deadlocks | seeds 0-10: mean 37.29, 0 violations, 0 deadlocks, 0 errors | n/a |
| Fairness check | PASS (420 of 420 reworded pairs identical with the LLM off; with labels, offers differ by at most 3.105%, bound k = 3% plus whole-rupee rounding) | n/a |

The gap to the example seller is the round 10 rule: with a final offer the same seller scores 52.3. A seller that knew every kit bot's private limit scores 38.8 under the rule and 59.9 without it (`outputs/oracle.md`).

Full reports: `outputs/manipulator.md`, `outputs/cost.md`, `outputs/default_run.txt`, `outputs/llm_buyers_run.txt`, `outputs/ablation.md`, `outputs/fairness.md`, `outputs/multi_seed.md`.
