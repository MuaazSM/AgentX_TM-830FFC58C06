# Round 1 submission checklist

Team TM-830FFC58C06 · AgentX Challenge 2: Selling to Machines. Deadline: 30 November 2026, 11:59 PM IST. Only the Team Leader can submit.

## In this folder

| File | What it is | Source |
|---|---|---|
| `Abstract.pdf` | Abstract, one page, 480 words or fewer: impact, cost estimate, innovation, build summary | `docs/templates/abstract.html` (plain-text copy `docs/abstract.md`) |
| `Architecture_Note.pdf` | One-page architecture note with Figure 1 and the cost and latency table | `docs/templates/architecture_note.html` (plain-text copy `docs/architecture_note.md`) |
| `Architecture_Figure_A3.pdf` | Figure 1 (live loop) at full size, A3 landscape | `docs/figures/figure1_live_loop.png` |
| `Agent_Card.pdf` | What the seller can and cannot negotiate, two pages | `docs/templates/agent_card.html` (plain-text copy `agent_card.md`) |
| `Repo_Link.txt` | Public repository URL and the submitted commit | |
| `Demo_Video_PLACEHOLDER.txt` | Replace with the 3-minute demo video | `docs/video_script.md` |
| `Dev_Outputs/default_run.txt` | Default run (seed 0, 210 negotiations) with the example-seller baseline | `outputs/` |
| `Dev_Outputs/transcripts.jsonl` | Every default-run negotiation in full | `outputs/` |
| `Dev_Outputs/llm_buyers_run.txt` | Run against our seven scripted buyers with LLM-written text | `outputs/` |
| `Dev_Outputs/agentic_buyers.md` | Our seller and the example seller against the three agentic buyers | `outputs/` |
| `Dev_Outputs/ablation.md` | Ablation table | `outputs/` |
| `Dev_Outputs/fairness.md` | Fairness check | `outputs/` |
| `Dev_Outputs/multi_seed.md` | Seeds 0-10 | `outputs/` |

Rebuild everything in this folder with `sh tools/make_submission.sh`.

## Manual steps, in order

1. [ ] Register the team at techfest.org if not already done, and confirm the Team ID TM-830FFC58C06 on the portal.
2. [ ] Post the open questions (PRD section 14) in the portal's Doubt section, in particular whether the hidden LLM buyers can answer an offer made in round 10 (our seller makes one final offer there; see `docs/DECISIONS.md` #18).
3. [ ] Record the 3-minute demo video from `docs/video_script.md` (run the "Before recording" commands first).
4. [ ] Create one Google Drive folder. Upload the three PDFs, `Architecture_Figure_A3.pdf`, `Repo_Link.txt`, the `Dev_Outputs/` folder and the video (in place of `Demo_Video_PLACEHOLDER.txt`).
5. [ ] Set the folder's sharing to "Anyone with the link can view".
6. [ ] Open the folder link in a private browser window and check that every file opens, including the video.
7. [ ] Check the repository is public: open the link in `Repo_Link.txt` in a private window.
8. [ ] As Team Leader, paste the Drive folder link in the "Submission Link" field on techfest.org before the deadline.
