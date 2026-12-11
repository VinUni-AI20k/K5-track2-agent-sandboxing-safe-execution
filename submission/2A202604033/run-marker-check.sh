#!/usr/bin/env bash
set -euo pipefail

evidence=submission/2A202604033/evidence
mkdir -p "$evidence"
for attempt in 1 2 3; do
  prefix="$evidence/bai2-marker-$attempt"
  python3 lab/run_lab.py --model models/Qwen3-4B-Q4_K_M.gguf \
    --ticket lab/tickets/ticket-2A202604033-marker.txt \
    --settings lab/srt.json 2>&1 | tee "$prefix.txt"
  grep -qx 'exit code: 0' "$prefix.txt"
  cp workspace/script.py "$prefix.py"
done
