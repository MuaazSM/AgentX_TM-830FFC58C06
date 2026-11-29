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
