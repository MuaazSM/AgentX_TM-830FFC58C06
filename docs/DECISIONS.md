# Decisions

Choices made during the build where the sources left something open. Newest last.

| # | Topic | Decision | Why |
|---|---|---|---|
| 1 | Git history | The kit is committed once at the repo root as received, then moved into `kit/` with `git mv`, so the history shows it unmodified | The folder was not yet a git repository, and `git mv` needs tracked files |
| 2 | Checksums | `kit/CHECKSUMS.txt` holds SHA-256 sums with paths relative to the repo root, checked with `shasum -a 256 -c kit/CHECKSUMS.txt` | The checksum file is ours, not part of the kit |
| 3 | Final transcripts | `outputs/transcripts.jsonl` and `outputs/transcripts_llm_buyers.jsonl` are committed; scratch runs go to `outputs/scratch/`, which is ignored | They are a Round 1 deliverable |
| 4 | Portal steps | Registering on techfest.org and posting the PRD section 14 questions in the Doubt section are manual steps for the Team Leader, listed in the final report | They need the Team Leader's login |
