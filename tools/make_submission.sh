#!/bin/sh
# Assemble the Round 1 folder: PDFs, repo link, video placeholder, development outputs and the checklist.
#   sh tools/make_submission.sh
set -e
cd "$(dirname "$0")/.."
S=submission
mkdir -p "$S/Dev_Outputs"
python3 tools/fill_docs.py --check
sh tools/make_pdfs.sh "$S"
for f in default_run.txt transcripts.jsonl llm_buyers_run.txt agentic_buyers.md ablation.md fairness.md multi_seed.md; do
  cp "outputs/$f" "$S/Dev_Outputs/$f"
done
[ -f "$S/Repo_Link.txt" ] || printf 'https://github.com/MuaazSM/AgentX_TM-830FFC58C06\n' > "$S/Repo_Link.txt"
[ -f "$S/Demo_Video_PLACEHOLDER.txt" ] || cat > "$S/Demo_Video_PLACEHOLDER.txt" <<'TXT'
Replace this file with the 3-minute demo video (record it from docs/video_script.md).
Upload the video to this Google Drive folder and set sharing to "Anyone with the link can view".
TXT
echo "assembled $S/"
