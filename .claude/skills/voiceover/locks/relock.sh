#!/usr/bin/env bash
# Re-resolve both lock files, using only releases at least 14 days old. Needs uv on PATH.
set -euo pipefail
cd "$(dirname "$0")"
cutoff="$(date -u -v-14d +%Y-%m-%dT00:00:00Z)"  # macOS date
opts=(--universal --generate-hashes --only-binary :all: --exclude-newer "$cutoff" --no-header -q)
uv pip compile en.in --python-version 3.14 "${opts[@]}" -o en.txt
uv pip compile he.in --override he.overrides --python-version 3.11 "${opts[@]}" -o he.txt
# uv can drop overrides without an error; make sure the security ones held
for pin in torch==2.13.0 transformers==5.25.1; do
  grep -q "^$pin " he.txt || { echo "relock: $pin is not in he.txt" >&2; exit 1; }
done
! grep -qE '^(gradio|pre-commit)==' he.txt || { echo "relock: exclusions were ignored" >&2; exit 1; }
echo "Locked with cutoff $cutoff"
