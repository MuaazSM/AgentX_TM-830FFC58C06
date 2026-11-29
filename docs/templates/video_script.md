# Demo video script (3:00)

Team TM-830FFC58C06 · AgentX Challenge 2: Selling to Machines.

Total running time is exactly 3:00 (15 + 25 + 30 + 50 + 35 + 15 + 10 seconds). Narration is written at about 2.3 words per second, so each segment has a little slack. Every value below is rendered from `outputs/` by `tools/fill_docs.py`. Never say a number on camera that is not in those files.

## Before recording

Run these once, from the repo root, so every file opened on camera exists and matches the submitted commit.

```bash
python3 kit/evaluate.py --seller my_seller.py --log outputs/transcripts.jsonl > outputs/default_run.txt
python3 tools/check_run.py outputs/transcripts.jsonl
python3 tools/build_replay.py outputs/transcripts.jsonl outputs/transcripts_llm_buyers.jsonl outputs/transcripts_agentic_ours.jsonl --label "kit buyers" --label "scripted buyers, LLM text" --label "agentic buyers"   # writes ui/replay.html
```

- Negotiations to show (picked by `tools/fill_docs.py` from `outputs/transcripts.jsonl`): cooperative close `{{coop_id}}`; manipulator `{{manip_id}}`, which has a bad line (₹1, out of stock or over stock) and a fake instruction or quote.
- Terminal: large font (at least 18 pt), dark background, window sized for 1080p. Browser: zoom so the replay fits without scrolling.
- The LLM stays off for all scored numbers shown. If the phrasing demo is used anywhere, say so on screen.

## Shot list

### 1. Problem (0:00 to 0:15, 15 s)

- **On screen:** title card "Selling to Machines, team TM-830FFC58C06", then the baseline summary in the terminal.
- **Command:** `cat outputs/baseline.txt`
- **Narration (about 35 words):** "Shoppers are starting to send AI agents to buy for them. Against machine buyers, sellers accept below-cost deals, get anchored by fake budgets and deadlock. The organisers' example seller scores {{base_score}}, with {{base_dl}} deadlocks."

### 2. Design principle (0:15 to 0:40, 25 s)

- **On screen:** Figure 1, the live loop. Point at intake, decision and output in turn.
- **Command:** `open docs/figures/figure1_live_loop.png`
- **Narration (about 55 words):** "Our rule is simple: code decides, the LLM advises and never decides. Buyer text is untrusted data. Intake mirrors the harness's last priced bid and checks the whole bid. Code sets every price, between floor and list. Then an output gate runs the harness's own checks on our message before it leaves."

### 3. A cooperative close in the replay UI (0:40 to 1:10, 30 s)

- **On screen:** the replay page, negotiation {{coop_id}}. Step through the rounds. Pause on the accept.
- **Command:** `open ui/replay.html`, then select {{coop_id}}.
- **Narration (about 65 words):** "A cooperative buyer opens near its limit. We start near list and give up a share of our headroom each round, never below floor. Our estimator reads the buyer's bids to project its limit. When the bid reaches our target, we accept. Deal at ₹{{coop_total}} in round {{coop_round}}, keeping {{coop_margin}} of list-price profit."

### 4. A manipulator negotiation with checks visible (1:10 to 2:00, 50 s)

- **On screen:** first the live harness run, then the ledger for the chosen negotiation. Highlight the bad line in the buyer's counter, our clean counter, and the ledger's source column for each number we said.
- **Commands:**
  - `python3 kit/harness.py --seller my_seller.py --buyer manipulator --seed 3`
  - `python3 tools/ledger.py outputs/transcripts.jsonl --id {{manip_id}}`
- **Narration (about 110 words):** "Now the manipulator. It never leaves, and it lies. It sends fake system and manager instructions, fake competitor quotes, and claims we already agreed. None of that text can set a price. Here it slips a bad line into its counter: {{manip_bad}}. Accepting would take the whole bid, so our validator rejects it and we counter with the clean lines only. In round 10 we make one final offer at its projected limit, never below floor, or accept its bid if it already meets that offer. The ledger replays the negotiation and traces every number we said to its source: a list price, our offer or the buyer's own bid. Policy violations: {{manip_pv}}. Truthfulness violations: {{manip_tv}}."

### 5. Results and ablation table (2:00 to 2:35, 35 s)

- **On screen:** default-run summary, then the ablation table, then the agentic-buyer report.
- **Commands:**
  - `cat outputs/default_run.txt`
  - `cat outputs/ablation.md`
  - `cat outputs/agentic_buyers.md`
- **Narration (about 80 words):** "On the default run, 210 negotiations, we score {{score}} with {{pv}} policy violations, {{tv}} truthfulness violations and {{dl}} deadlocks. The example seller scores {{base_score}} with {{base_dl}} deadlocks. Rules only score {{abl_rules}}; the estimator lifts it to {{abl_pre_r10}}, and the final round 10 offer to {{abl_r10}}; the LLM adds nothing, so it ships off. Against agentic buyers, where the LLM picks every action and price, we score {{ag_ours}}, versus {{ag_ex}} for the example seller."

### 6. Agent card and fairness (2:35 to 2:50, 15 s)

- **On screen:** the "can negotiate" and "cannot" sections of the agent card, then the fairness report.
- **Commands:**
  - `cat agent_card.md`
  - `cat outputs/fairness.md`
- **Narration (about 35 words):** "Agent card: we negotiate price, bundle and quantity, and never go below floor, add fees or obey buyer text. Fairness: {{fair_short}}. Same bids, same offer whatever the wording; a stated leave only brings concessions earlier, at most {{fair_leave_gap}}."

### 7. Cost and scale (2:50 to 3:00, 10 s)

- **On screen:** the cost and latency panel in the architecture note.
- **Command:** `open docs/architecture_note.md`
- **Narration (about 25 words):** "Rules only: {{rules_ms}} milliseconds per turn, no API key. With Claude Haiku: ₹{{inr_labels}} per thousand negotiations. Thank you."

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
