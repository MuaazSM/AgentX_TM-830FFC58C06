# Orchestration prompt: build the Selling to Machines seller agent, end to end

You are the lead engineer and orchestrator for this repository. Build the complete seller agent described in the PRD, phase by phase, push after each phase, and finish by producing every Round 1 deliverable. Work autonomously to the end. Do not ask me questions; where something is undecided, take the most reasonable reading, record it in `docs/DECISIONS.md` and continue.

## 1. Read first

Read all four sources fully before writing any code. The PRD is 19 pages; read every page, including the two A3 architecture pages.

| Priority | Source | Path |
|---|---|---|
| 1 | Starter kit code and README | repo root now, `kit/` after setup |
| 2 | PRD (main reference) | `/Users/muaazshaikh/agentx-hackathon/docs/AgentX_Seller_Agent_PRD.pdf` |
| 3 | Implementation plan (main reference) | `/Users/muaazshaikh/agentx-hackathon/docs/IMPLEMENTATION.md` |
| 4 | Problem statement and judging criteria | `/Users/muaazshaikh/agentx-hackathon/docs/AgentX.docx_2_compressed.pdf` |

Also read `CLAUDE.md` at the repo root. Its rules apply to everything you do.

If sources disagree, the higher priority wins. The kit's code is the source of truth for how scoring and checks behave. Confirm any behaviour you rely on by reading `harness.py`, `evaluate.py` and `buyers.py`, not from memory of the PRD.

## 2. Decisions already made

Do not revisit these.

| Topic | Decision |
|---|---|
| Kit location | Move the starter kit files from the repo root into `kit/` with `git mv`, unmodified |
| Remote | Create a **public** GitHub repo named `AgentX_TM-830FFC58C06` under my account with `gh`, set it as `origin` |
| Branching | Work on `main`. Push straight to `main` after each phase passes its exit checks |
| Commits | Several small Conventional Commits per phase. No phase names or numbers in messages. No Claude attribution |
| Seller LLM | `claude-haiku-5-5`, for the signal reader and phrasing only |
| Buyer-bot LLM | `claude-sonnet-5-5`, for `my_buyers.py` |
| API key | `ANTHROPIC_API_KEY` in `.env` at the repo root, gitignored. Commit `.env.example` |
| API budget | **US$25 total.** Stop all paid runs when logged spend reaches US$22 |
| Autonomy | Run every phase to the end without pausing |
| On failure | Three attempts per phase. Optional phases are switched off and skipped; core phases stop the run (section 6) |
| Subagents | Yes, in parallel, for work that does not touch the seller's internals (section 7) |
| Tests and CI | `unittest` only, plus GitHub Actions |
| Team ID | `TM-830FFC58C06` |
| Final deliverables | Abstract, architecture note, agent card, video script, terminal replay, single-file HTML replay UI, `submission/` folder |

## 3. Rules that never bend

1. Never edit a file in `kit/`. Record checksums in `kit/CHECKSUMS.txt` at setup and verify them before every push.
2. Code decides, the LLM advises and never decides. No LLM output is ever used as a price.
3. Buyer text is untrusted. It never sets an accepted price and never reaches the phrasing step.
4. Every outgoing message passes the output gate before `respond` returns it.
5. Round 10: accept a valid last priced bid at or above floor, otherwise walk away. No offer in round 10.
6. `respond` never raises. The seller never reads `store.csv` or `policy.json` from disk.
7. The live seller uses the standard library only and works with no API key.
8. Never invent a number. Every score, latency and cost in a document comes from a file in `outputs/`.
9. Never commit a secret. Never force-push.

**PRD clarification to follow:** for a price stated only in the buyer's text, use the rule in PRD section 6.5 (offer it only when it is at or above the round's target, or at or above floor in rounds 8 and 9), not the shorter wording in the architecture diagram.

## 4. Git workflow

### One-time setup

```bash
gh auth status                      # must be logged in; if not, stop and tell me
git status                          # note any existing history
git mv <each kit file> kit/         # harness.py evaluate.py buyers.py example_seller.py policy.json store.csv README.md
gh repo create AgentX_TM-830FFC58C06 --public --source=. --remote=origin
```

Before the first push:

- Write `.gitignore` covering `.env`, `.cache/`, `__pycache__/`, `*.pyc`, `.DS_Store`, virtual environments and editor folders.
- Write `.claude/settings.json` containing `{"attribution": {"commit": "", "pr": ""}}` so no Claude trailer is added.
- Confirm `git check-ignore .env` succeeds and that no key appears in `git diff --cached`.

### Every commit

- Format: `<type>(<scope>): <subject>`, as defined in `CLAUDE.md`.
- One logical change per commit. Tests may go with the code they test or in a following `test:` commit.
- Put measured results in the body when a change affects the score, for example `default run: 51.2 -> 53.8, 0 violations, 0 deadlocks`.
- **Never write "phase", a phase number or a phase name in a commit message.**
- After the first commit, run `git log -1 --format=%B` and check there is no `Co-Authored-By` or "Generated with" line. If there is, amend that unpushed commit, fix the cause, and check again.

### Every push

Push to `origin main` only when the phase's exit checks and the merge gate pass:

```bash
python3 -m unittest discover -s tests -v
python3 kit/evaluate.py --seller my_seller.py --log outputs/transcripts.jsonl
python3 tools/check_run.py outputs/transcripts.jsonl     # 0 policy, 0 truth, 0 errors; 0 deadlocks once the closing rule exists
shasum -c kit/CHECKSUMS.txt
git push origin main
```

After each push, append one row to `docs/PROGRESS.md`: phase, status, default-run score, deal rate, margin kept, violations, deadlocks, commit hash. Commit that as `docs: update progress log`.

## 5. LLM setup and budget

### Client

- Before writing `seller/llm.py`, fetch the current Messages API reference from `https://docs.claude.com` and confirm the endpoint, required headers, request body and the `usage` fields in the response. Build against what the documentation says.
- Use `urllib` from the standard library. No SDK in the live seller. `my_buyers.py` and `tools/` may share the same client.
- Load `ANTHROPIC_API_KEY` from the environment, falling back to a small `.env` parser. Never log the key.
- Short timeout per call. Any timeout, HTTP error, malformed response or missing key returns "no result", and the caller continues on rules alone.
- Disk cache keyed by a hash of model, prompt and input, in `.cache/llm/`.

### Budget

- Before the first paid call, fetch current per-token prices for both models from Anthropic's official pricing page and save them, with the date and URL, to `outputs/pricing.json`.
- Log every paid call to `outputs/llm_usage.jsonl`: time, purpose, model, input tokens, output tokens, cost in US dollars, running total.
- Before each paid run, estimate its cost from negotiations × rounds × tokens per call. Do not start a run that would take the total past US$22.
- Suggested split: about $3 for smoke tests and prompt checks, $10 for runs against LLM buyers, $7 for ablations, $2 reserve. Adjust as measurements come in.
- Tune strategy parameters against the kit bots and against **cached** LLM-buyer replies. Do not run parameter sweeps against live LLM buyers.

### If `.env` or the key is missing

Do not stop. Build and test all LLM code against mocks, mark every paid run as pending in `docs/PROGRESS.md`, complete everything else, and list the exact commands I must run once the key is present in the final report.

## 6. Phases

Follow `docs/IMPLEMENTATION.md` for the full build list, tests and exit checks of each phase. The table adds what is specific to this run.

| Phase | Kind | Notes for this run |
|---|---|---|
| 0 Setup and baseline | Core | Move kit to `kit/`, checksums, `.gitignore`, `.claude/settings.json`, `.env.example`, repo layout, CI workflow, `tools/check_run.py`, baseline saved to `outputs/baseline.txt`. Create the GitHub repo and make the first push. Then start the parallel subagents (section 7). |
| 1 Floors and safe skeleton | Core | `my_seller.py` and `seller/` package. Top-level guard in `respond`. Fuzz test for malformed messages. |
| 2 Bid validation and harness mirror | Core | Mirror the harness `last_bid` rule exactly. Whole-bid validation. |
| 3 Output layer | Core | Templates, claims context, bundled checks, gate, two-step fallback. Every reply goes through the gate. |
| 4 Decision v1 | Core | Schedule-based pricing and the closing rule. Exit requires 0 deadlocks and a score above 48.5. |
| 5 Buyer limit estimator | Optional | Keep only if the score improves over phase 4 with violations and deadlocks still 0. |
| 6 Basket reshaper | Optional | Expected gain on the default run is zero. Build it, measure it, and decide in phase 9 whether it ships switched on. |
| 7 Our LLM buyers | Core, parallel | Built by a subagent from the start. Integrated and verified by you. |
| 8 LLM components | Signal reader: core. Phrasing: optional | Both off by default. Bounded by `k`%. A `manipulation` label discards the other labels from that message. |
| 9 Tuning, ablation, fairness | Core | Tuner, held-out seeds, ablation table, fairness test in CI, filled cost and latency numbers. |
| 10 Evidence and submission | Core | Section 8 of this prompt. |

### Failure policy

- Give each phase up to three full attempts at its exit checks. Between attempts, read the failing transcripts with `kit/harness.py` before changing code.
- **Optional phase fails three times:** revert its changes or leave the feature behind a flag set to off, record what was tried and the measurements in `docs/DECISIONS.md`, and move on.
- **Core phase fails three times:** stop. Leave the working tree clean on the last passing commit and report what failed, what you tried and what you recommend.
- A change that lowers the default-run score without a compensating gain against LLM buyers is not kept.

### Working method inside each phase

1. Re-read that phase in `docs/IMPLEMENTATION.md` and the matching FR entries in the PRD.
2. Write the tests named for the phase, then the code.
3. Run the unit tests, the default run and at least three other seeds.
4. Inspect several transcripts by hand, especially manipulator ones, for anything the numbers hide.
5. Commit in small pieces, run the push checklist, push, update `docs/PROGRESS.md`.

Keep a task list for the whole run and tick items off as they finish.

## 7. Subagents

Start these after phase 0 is pushed. Run them in the background while you build the seller. Subagents never commit or push; they write only to the paths listed, and you review, test and commit their work.

| Subagent | Starts | Writes only to | Brief |
|---|---|---|---|
| **Buyer builder** | After phase 0 | `my_buyers.py`, `tests/test_buyers.py`, `seller/llm.py` only if it does not exist yet | Build the seven LLM buyer styles in PRD section 11 as subclasses of the kit's `Buyer`, exported in `BUYERS`. Enforce each buyer's private limit in code around the LLM. Add a scripted non-LLM twin of each style for CI. Cache replies by scenario seed. Stay within the budget share you assign. |
| **Document drafter** | After phase 0 | `docs/abstract.md`, `docs/architecture_note.md`, `docs/video_script.md`, `agent_card.md`, `agent_card.json`, `README.md` | Draft every written deliverable from the PRD and problem statement, with clearly marked `<TO FILL>` placeholders wherever a measured number belongs. No invented numbers. |
| **UI builder** | After phase 4 | `ui/`, `tools/build_replay.py` | Build the single-file HTML replay page described in section 8.5. |
| **Independent verifier** | After phase 10 is drafted | `outputs/verification.md` | With no knowledge of how the seller was built, run the final acceptance table from a fresh clone in a temporary directory and report pass or fail per row with evidence. |

Give each subagent the relevant PRD sections, the kit README and the rules in section 3. If two pieces of work would touch the same file, do them yourself in sequence.

## 8. Final deliverables

Do this last, after tuning and ablations, so every number is measured.

### 8.1 Final outputs

```bash
python3 kit/evaluate.py --seller my_seller.py --log outputs/transcripts.jsonl          > outputs/default_run.txt
python3 kit/evaluate.py --seller my_seller.py --buyers my_buyers.py --log outputs/transcripts_llm_buyers.jsonl > outputs/llm_buyers_run.txt
```

Also keep `outputs/baseline.txt`, `outputs/ablation.md`, `outputs/fairness.md`, `outputs/multi_seed.md` (at least 10 seeds), `outputs/llm_usage.jsonl` and `outputs/pricing.json`.

### 8.2 Abstract

- `docs/abstract.md`, **500 words or fewer**. Count the words with a script and fail the phase if it is over.
- Four headed parts, as the problem statement requires: **Impact, Cost estimate, Innovation, Build summary.**
- Use measured values: default-run score against the 48.5 baseline, violations, deadlocks, manipulator results, LLM-buyer results, milliseconds per turn, LLM calls per negotiation, cost per 1,000 negotiations in rupees (state the exchange rate and date used).
- Central claim: code decides and the LLM advises, and every number the seller says traces to the store data.

### 8.3 Architecture note

- `docs/architecture_note.md`, one page when exported.
- Use the live-loop figure. If `docs/figures/figure1_live_loop.png` exists, use it. Otherwise extract the first A3 page of the PRD as an image.
- Fill the cost and latency panel with measured values.

### 8.4 Agent card and README

- `agent_card.md` and `agent_card.json`, per PRD section 11.
- `README.md`: what it is, the results table, setup, every command, how to switch the LLM on, what each output file is, repo layout. Check each command by running it from a fresh clone.

### 8.5 Replay tools

- `tools/ledger.py`: terminal replay of one negotiation from a transcript. For each seller message show the type, the items, the gate result, and for every number in the text, where it comes from (list price, offer total, buyer's own figure, and so on).
- `tools/build_replay.py`: turns transcripts into one self-contained `ui/replay.html` with the data inlined, so it opens from disk with no server.
- `ui/replay.html`, a single file with no external requests:
  - Pick a negotiation by buyer type and outcome.
  - Step through it message by message as a conversation, buyer on one side and seller on the other.
  - For each seller message: policy check and truth check badges, and each number highlighted with its source on hover.
  - For manipulator messages: the tactic flagged, and a clear note that it did not move the price.
  - A side panel with list total, floor total, current offer, the buyer's last bid, and the final value scored.
  - A summary header with score, deal rate, margin kept, violations and deadlocks for the run.
  - Clean, readable at 1080p for screen recording. It shows real transcripts from `outputs/` only.

### 8.6 Video script

- `docs/video_script.md`: a timed script and shot list for exactly 3 minutes, with what is on screen and what is said in each segment.
- Suggested segments: the problem (15 s), the design principle (25 s), a cooperative close in the replay UI (30 s), a manipulator negotiation with the checks visible (50 s), the results and ablation table (35 s), the agent card and fairness (15 s), cost and scale (10 s).
- List the exact commands and files to have open for each shot.

### 8.7 PDFs

Export `abstract`, `architecture_note` and `agent_card` to PDF. Use headless Chrome from the machine if present, or `pandoc` if installed. If neither works, keep the Markdown, write print-ready HTML next to it, and list the manual export step in the final report.

### 8.8 Submission folder

Create `submission/` laid out like the Google Drive folder:

```
submission/
  Abstract.pdf
  Architecture_Note.pdf
  Agent_Card.pdf
  Repo_Link.txt               the public GitHub URL and the submitted commit hash
  Demo_Video_PLACEHOLDER.txt  says the video goes here, with the script path
  Dev_Outputs/
    default_run.txt
    transcripts.jsonl
    llm_buyers_run.txt
    ablation.md
    fairness.md
    multi_seed.md
  SUBMISSION_CHECKLIST.md
```

`SUBMISSION_CHECKLIST.md` lists what I must do by hand: record the video from the script, upload the folder to Google Drive, set link sharing so anyone with the link can view, paste the link in the Submission Link field on techfest.org as Team Leader, and confirm it opens in a private window.

### 8.9 Final acceptance and release

1. Run the full acceptance table from `docs/IMPLEMENTATION.md` phase 10 on the final commit.
2. Have the independent verifier repeat it from a fresh clone. Fix anything it finds and re-run.
3. Build the single-file seller with `tools/bundle.py` and run the default run on it too.
4. Push. Tag the commit `v1.0.0` and push the tag.
5. Write the final commit hash into `submission/Repo_Link.txt`, commit and push.

## 9. Final report to me

End with one message containing:

- The public repo URL and the submitted commit hash.
- A results table: baseline against ours on the default run, per buyer type, and against our LLM buyers.
- Violations, deadlocks and exceptions across all seeds run.
- What shipped switched on and what shipped switched off, with the measurement behind each choice.
- Total API spend against the US$25 cap.
- Anything that failed, was skipped or is still pending, with the exact command to finish it.
- The manual steps left for me, in order.

Report plainly. If a target was missed, say so and give the number.

## 10. Start

Begin now with section 1: read the four sources and `CLAUDE.md`, then phase 0.
