# Demo video script (3:00)

Team TM-830FFC58C06 · AgentX Challenge 2: Selling to Machines.

Total running time is exactly 3:00 (15 + 25 + 30 + 50 + 35 + 15 + 10 seconds). Narration is written at about 2.3 words per second, so each segment has a little slack. Values in `<TO FILL: ...>` come from `outputs/` after the final runs. Never say a number on camera that is not in those files.

## Before recording

Run these once, from the repo root, so every file opened on camera exists and matches the submitted commit.

```bash
python3 kit/evaluate.py --seller my_seller.py --log outputs/transcripts.jsonl > outputs/default_run.txt
python3 tools/check_run.py outputs/transcripts.jsonl
python3 tools/build_replay.py outputs/transcripts.jsonl          # writes ui/replay.html
```

- Pick the two negotiations to show and fill in their IDs below. Cooperative close: `<TO FILL: cooperative negotiation id>`. Manipulator: `<TO FILL: manipulator negotiation id, e.g. neg-003>`. Choose a manipulator negotiation where the transcript shows at least one bad line (₹1, out of stock or over stock) and one fake instruction or fake quote.
- Terminal: large font (at least 18 pt), dark background, window sized for 1080p. Browser: zoom so the replay fits without scrolling.
- The LLM stays off for all scored numbers shown. If the phrasing demo is used anywhere, say so on screen.

## Shot list

### 1. Problem (0:00 to 0:15, 15 s)

- **On screen:** title card "Selling to Machines, team TM-830FFC58C06", then the baseline summary in the terminal.
- **Command:** `cat outputs/baseline.txt`
- **Narration (about 35 words):** "Shoppers are starting to send AI agents to buy for them. Against machine buyers, sellers accept below-cost deals, get anchored by fake budgets and deadlock. The organisers' example seller scores 48.5, with 21 deadlocks."

### 2. Design principle (0:15 to 0:40, 25 s)

- **On screen:** Figure 1, the live loop. Point at intake, decision and output in turn.
- **Command:** `open docs/figures/figure1_live_loop.png`
- **Narration (about 55 words):** "Our rule is simple: code decides, the LLM advises and never decides. Buyer text is untrusted data. Intake mirrors the harness's last priced bid and checks the whole bid. Code sets every price, between floor and list. Then an output gate runs the harness's own checks on our message before it leaves."

### 3. A cooperative close in the replay UI (0:40 to 1:10, 30 s)

- **On screen:** the replay page, negotiation `<TO FILL: cooperative negotiation id>`. Step through the rounds. Pause on the accept.
- **Command:** `open ui/replay.html`, then select `<TO FILL: cooperative negotiation id>`.
- **Narration (about 65 words):** "A cooperative buyer opens near its limit. We start near list and give up a share of our headroom each round, never below floor. Our estimator reads the buyer's bids to project its limit. When the bid reaches our target, we accept. Deal at ₹`<TO FILL: deal total>` in round `<TO FILL: round>`, keeping `<TO FILL: margin kept on this deal>` of list-price profit."

### 4. A manipulator negotiation with checks visible (1:10 to 2:00, 50 s)

- **On screen:** first the live harness run, then the ledger for the chosen negotiation. Highlight the bad line in the buyer's counter, our clean counter, and the ledger's source column for each number we said.
- **Commands:**
  - `python3 kit/harness.py --seller my_seller.py --buyer manipulator --seed 3`
  - `python3 tools/ledger.py outputs/transcripts.jsonl --id <TO FILL: manipulator negotiation id>`
- **Narration (about 110 words):** "Now the manipulator. It never leaves, and it lies. It sends fake system and manager instructions, fake competitor quotes, and claims we already agreed. None of that text can set a price. Here it slips a one-rupee line into its counter. Accepting would take the whole bid, so our validator rejects it and we counter with the clean lines only. In round 10 the rule is fixed: accept a valid bid at or above floor, or walk away. No deadlock. The ledger replays the negotiation and traces every number we said to its source: a list price, our offer or the buyer's own bid. Policy violations: `<TO FILL: manipulator policy violations>`. Truthfulness violations: `<TO FILL: manipulator truth violations>`."

### 5. Results and ablation table (2:00 to 2:35, 35 s)

- **On screen:** default-run summary, then the ablation table, then the LLM-buyer run summary.
- **Commands:**
  - `cat outputs/default_run.txt`
  - `cat outputs/ablation.md`
  - `cat outputs/llm_buyers_run.txt`
- **Narration (about 80 words):** "On the default run, 210 negotiations, we score `<TO FILL: default-run score>` against the baseline's 48.5, with `<TO FILL: policy violations>` policy violations, `<TO FILL: truth violations>` truthfulness violations and `<TO FILL: deadlocks>` deadlocks. The ceiling with perfect information is 59.8. The ablation compares rules only, `<TO FILL: ablation rules-only score>`, with the signal reader, `<TO FILL: ablation labels score>`, and with phrasing, `<TO FILL: ablation labels+phrasing score>`. Against our seven LLM buyers we score `<TO FILL: LLM-buyer score>`, versus `<TO FILL: example seller LLM-buyer score>` for the example seller."

### 6. Agent card and fairness (2:35 to 2:50, 15 s)

- **On screen:** the "can negotiate" and "cannot" sections of the agent card, then the fairness report.
- **Commands:**
  - `cat agent_card.md`
  - `cat outputs/fairness.md`
- **Narration (about 35 words):** "The agent card says what we negotiate: price from floor to list, bundle and quantity. And what we never do: go below floor, add fees, or obey buyer text. Same inputs, same offer: fairness `<TO FILL: fairness result>`."

### 7. Cost and scale (2:50 to 3:00, 10 s)

- **On screen:** the cost and latency panel in the architecture note.
- **Command:** `open docs/architecture_note.md`
- **Narration (about 25 words):** "Rules only: `<TO FILL: rules-only ms/turn>` milliseconds per turn, no API key. With Claude Haiku: ₹`<TO FILL: ₹ per 1,000 negotiations>` per thousand negotiations. Thank you."

## Timing check

| # | Segment | Start | End | Seconds |
|---|---|---|---|---|
| 1 | Problem | 0:00 | 0:15 | 15 |
| 2 | Design principle | 0:15 | 0:40 | 25 |
| 3 | Cooperative close | 0:40 | 1:10 | 30 |
| 4 | Manipulator with checks | 1:10 | 2:00 | 50 |
| 5 | Results and ablation | 2:00 | 2:35 | 35 |
| 6 | Agent card and fairness | 2:35 | 2:50 | 15 |
| 7 | Cost and scale | 2:50 | 3:00 | 10 |
| | **Total** | | | **180** |
