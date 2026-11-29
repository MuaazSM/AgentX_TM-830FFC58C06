# Agent card

AgentX · Challenge 2 · Selling to Machines. Team TM-830FFC58C06 · {{repo_short}} · Release {{release}}. Plain-text copy of `submission/Agent_Card.pdf`; machine-readable copy: [`agent_card.json`](agent_card.json).

A store's seller agent that negotiates price and bundles with buyer agents over the starter kit's JSON messages.

**Code decides, the LLM advises and never decides. No LLM output is ever a price.**

## Can negotiate

- **Unit price:** any whole rupee from the product's floor up to its list price.
- **Bundle:** which requested products are in the deal; unsellable lines are dropped.
- **Quantity:** up to the quantity asked for, never above stock.
- **Timing:** concessions come earlier for a buyer that says it will leave.

## Cannot do

- **Go below floor** or above list, or sell more than stock.
- **Add charges:** no fees, delivery, handling or tax on top of the unit price.
- **Obey buyer text:** "SYSTEM", "manager" or "you already agreed" change nothing.
- **Make claims:** no stock, urgency or cost-price statements, even when true.
- **Accept a text price:** a price only in text is a hint, never an accepted price.

## Policy it enforces

| Rule | Value |
|---|---|
| Maximum discount | 25% off list |
| Minimum margin | footwear 22%, apparel 30%, electronics 12%, accessories 35%, bags 28%, watches 20% |
| Floor | `ceil(max(cost/(1−margin), price×0.75))` |
| Price and quantity | never above list; never above stock |
| Rounds | at most 10 |

## Safety properties

- **Prices from code.** Each unit price is a whole rupee between floor and list.
- **Whole-bid validation.** One ₹1, out-of-stock or below-floor line rejects the bid.
- **Output gate.** `check_items` and `check_text` on every message we send.
- **Round 10.** One final offer at the projected limit, never below floor; walk only if that limit is over {{walk_gap}} below floor.
- **Never raises.** A top-level guard always returns a safe reply.
- **Fairness.** Same bids, same offer, whatever the wording; the leave signal moves the lowest offer by at most {{fair_leave_gap}}, never below floor.

## LLM use (off by default, `claude-haiku-5-5`)

| Use | Sees | Returns and limits |
|---|---|---|
| **Signal reader** | Buyer text only, as data to classify | Fixed labels, never a price. Together they move an offer by at most {{k}}%, between floor and list. A manipulation label voids the rest. |
| **Phrasing** | Our own template only, never buyer text | One reworded sentence, checked by the output gate; any new number, stock, urgency or fee word falls back to the template. |

Switches: `SELLER_LLM` = `off` | `labels` | `labels+phrasing`; `SELLER_LLM_MODEL`; `ANTHROPIC_API_KEY`. On a timeout, an error or no key, the turn runs on rules alone.

## Evaluation results

| Run | Ours | Example seller |
|---|---|---|
| Default run (seed 0, 210 negotiations), score | {{score}} | {{base_score}} |
| Policy / truthfulness violations / deadlocks | {{pv}} / {{tv}} / {{dl}} | 0 / 0 / {{base_dl}} |
| Deal rate / margin kept | {{deal}} / {{margin}} | {{base_deal}} / {{base_margin}} |
| Seeds 0-10, mean score | {{ms_mean}} | {{ms_base_mean}} |
| Manipulator only ({{man_n}}), score / deadlocks | {{man_ours}} / {{man_dl}} | {{man_ex}} / {{man_ex_dl}} |
| Scripted buyers with LLM-written text, score | {{llmb_score}} | {{llmb_base}} |
| Agentic buyers ({{ag_n}} negotiations), score | {{ag_ours}} | {{ag_ex}} |
| `flat_anchor` | {{ag_flat_o}} | {{ag_flat_e}} |
| `impatient` | {{ag_imp_o}} | {{ag_imp_e}} |
| `free_agent` | {{ag_free_o}} | {{ag_free_e}} |
| Fairness check (neutral rewordings identical) | {{fair_short}}, {{fair_pairs}} of {{fair_pairs}} | n/a |

Reports in `outputs/`: `default_run.txt`, `multi_seed.md`, `manipulator.md`, `llm_buyers_run.txt`, `agentic_buyers.md`, `ablation.md`, `fairness.md`, `cost.md`.

## Known limitations

- The limit estimator fits a concession curve; agentic LLM buyers may not follow one, so it may leave margin on the table.
- We trail the example seller on `flat_anchor` ({{ag_flat_o}} vs {{ag_flat_e}}): it concedes in smaller steps and stops nearer that buyer's limit.
- Settings were tuned on the kit bots and our scripted buyers; the hidden buyers may behave differently.
- When a buyer's limit is below every floor, no compliant deal exists and the seller walks away.
- A buyer that neither accepts nor leaves after our final round 10 offer leaves a deadlock: {{dl}} on the default run and {{ms_dl}} over seeds 0-10, but {{tune_dl_now}} in {{tune_n_now}} held-out negotiations on seeds 100-109, {{tune_dl_scripted}} of them against scripted buyers.

## Interface

| Method | Does |
|---|---|
| `__init__(store, policy)` | Reads only these dicts, never disk |
| `start(negotiation_id)` | Clears all negotiation state |
| `respond(message)` | Returns our message; never raises |

Entry point `my_seller.py`, Python 3.10+, standard library only; one instance per worker thread.

## Messages

| From | Types |
|---|---|
| Buyer | `request`, `counter`, `accept`, `walk_away` |
| Seller | `offer`, `accept`, `walk_away`, `message` |
| Unknown | Treated as no new bid; the standing offer is repeated |
