#!/bin/sh
# Merge gate: unit tests, default run with transcripts, run check, kit checksums.
# Usage: sh tools/gate.sh [--allow-deadlocks]
set -e
cd "$(dirname "$0")/.."
python3 -m unittest discover -s tests
mkdir -p outputs/scratch
python3 kit/evaluate.py --seller my_seller.py --log outputs/scratch/gate.jsonl --no-baseline | tee outputs/scratch/gate.txt | grep -E "SCORE|deal rate|margin kept|violations|deadlocks"
python3 tools/check_run.py outputs/scratch/gate.jsonl "$@"
shasum -a 256 -c kit/CHECKSUMS.txt > /dev/null && echo "kit checksums OK"
