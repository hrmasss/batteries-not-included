#!/usr/bin/env bash
# The whole suite in parts that run side by side. Usage: tools/test-parts.sh [parts, 3]
# Prints each part's totals and every failure; exits 1 when a part fails. GODOT as in test.sh.
set -uo pipefail
cd "$(dirname "$0")/.."
GODOT="${GODOT:-godot}"; PARTS="${1:-3}"
OUT="$(mktemp -d)"
timeout 600 "$GODOT" --headless --path . --import >"$OUT/import.log" 2>&1 || true
i=0; declare -A LIST
while read -r f; do
  k=$(( i % PARTS )); LIST[$k]="${LIST[$k]:-}${LIST[$k]:+,}res://$f"; i=$(( i + 1 ))
done < <(find tests -name 'test_*.gd' -printf '%s %p\n' | sort -rn | cut -d' ' -f2)
pids=()
for k in $(seq 0 $(( PARTS - 1 ))); do
  timeout 600 "$GODOT" --headless --path . -s addons/gut/gut_cmdln.gd -gconfig= -gexit -glog=1 "-gtest=${LIST[$k]}" >"$OUT/$k.log" 2>&1 &
  pids+=($!)
done
bad=0
for k in "${!pids[@]}"; do
  wait "${pids[$k]}" || bad=1
  grep -E "SCRIPT ERROR|Parse Error|\[Failed\]|^ +at line" "$OUT/$k.log" | head -40
  grep -E "^(Scripts|Tests|Passing Tests|Failing Tests|Time) " "$OUT/$k.log" | tr -s ' ' | paste -sd' '
done
echo "logs in $OUT"
exit $bad
