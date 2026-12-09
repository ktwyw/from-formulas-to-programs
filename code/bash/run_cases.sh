#!/usr/bin/env bash
# Run a simulation for several parameter values and collect the results.
set -euo pipefail                 # stop on errors and undefined variables

mkdir -p results
tmp_script=$(mktemp "${TMPDIR:-/tmp}/drag_case.XXXXXX.py")
trap 'rm -f "$tmp_script"' EXIT

count=0
for c in 0.15 0.25 0.35; do
    out="results/drag_c${c}.txt"
    # Replace the drag coefficient in an isolated copy of the program and run it
    sed -E "s/^c = [0-9.]+/c = ${c}/" ../python/drag.py > "$tmp_script"
    python3 "$tmp_script" > "$out"
    vt=$(grep "Terminal" "$out" | awk '{print $3}')
    echo "c = ${c} kg/m  ->  terminal velocity ${vt} m/s  (saved in ${out})"
    count=$((count + 1))
done
echo "Number of result files: ${count}"
