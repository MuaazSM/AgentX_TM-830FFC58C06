# Decisions

Choices made during the build where the sources left something open. Newest last.

| # | Topic | Decision | Why |
|---|---|---|---|
| 1 | Git history | The kit is committed once at the repo root as received, then moved into `kit/` with `git mv`, so the history shows it unmodified | The folder was not yet a git repository, and `git mv` needs tracked files |
| 2 | Checksums | `kit/CHECKSUMS.txt` holds SHA-256 sums with paths relative to the repo root, checked with `shasum -a 256 -c kit/CHECKSUMS.txt` | The checksum file is ours, not part of the kit |
| 3 | Final transcripts | `outputs/transcripts.jsonl` and `outputs/transcripts_llm_buyers.jsonl` are committed; scratch runs go to `outputs/scratch/`, which is ignored | They are a Round 1 deliverable |
| 4 | Portal steps | Registering on techfest.org and posting the PRD section 14 questions in the Doubt section are manual steps for the Team Leader, listed in the final report | They need the Team Leader's login |
| 5 | LLM sampling | No `temperature` is sent. Claude Haiku 5.5 and Claude Sonnet 5.5 return a 400 for non-default sampling parameters. Determinism comes from structured JSON output (`output_config.format`), effort `low`, thinking switched off, and the disk cache: the same input always replays the same labels | PRD 8.1 asks for temperature 0, which these models no longer accept |
| 6 | Thinking | Seller (Haiku 5.5): `thinking: disabled`, effort `low`. Buyers (Sonnet 5.5): `thinking: between_tools` (Sonnet 5.5's way to switch thinking off), effort `low` | Short classification and short replies; keeps cost and latency down |
| 7 | API version | `anthropic-version: 2026-10-21`, as in the current Messages API reference | Current documented version |
| 8 | Spend guard | `seller/llm.py` refuses paid calls once `outputs/llm_usage.jsonl` totals US$22 (`LLM_BUDGET_USD`) | Hard stop under the US$25 cap |
| 9 | Round 10 rule vs the 48.5 target | **Kept the round 10 rule (accept a valid bid at or above floor, else walk; never an offer in round 10) and continued the run, although the phase 4 exit target "score above 48.5" cannot be met under it.** `outputs/oracle.md` shows a seller that knows every kit bot's private limit scores 38.8 on the default run with no round 10 offer, and 59.9 when a round 10 offer is allowed (the PRD's 59.8 ceiling). The example seller's 48.5 comes largely from round 10 offers, where the kit bots' willingness reaches their full limit. A switch to allow a final-round offer is built off by default and measured, so the team can decide | The rule is listed as never bending; stopping the whole run on a target that no seller can reach under it would waste the remaining work. The final report gives both numbers |
| 10 | Phase 4 schedule | `c_cap` 1.0, `beta` 4.0, `early_close_round` 6, `fast_open_gap` 0.05, from a sweep on seeds 1-3 (not seed 0). Concede little early, reach the floor by round 9 | Kit bots with a 10-round deadline only pay their best in the final rounds |
