#!/usr/bin/env bash
# Unpack the compressed run records shipped with the repository.
# Writes outputs/runs/<run>/trace.jsonl next to each trace.jsonl.gz and
# outputs/leakage_judge/test_tier1/calls/. Safe to run more than once.
set -euo pipefail
cd "$(dirname "$0")/.."
for gz in outputs/runs/*/trace.jsonl.gz; do
  out="${gz%.gz}"
  [ -f "$out" ] || gzip -dc "$gz" > "$out"
done
calls=outputs/leakage_judge/test_tier1
[ -d "$calls/calls" ] || tar -xzf "$calls/calls.tar.gz" -C "$calls"
echo "Unpacked run traces and leakage-judge calls."
