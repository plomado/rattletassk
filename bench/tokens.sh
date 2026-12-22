#!/usr/bin/env bash
# Usage from repository root: bash bench/tokens.sh bin/rattletassk NEW_OUTPUT_DIR
set -euo pipefail
rt=$(realpath "${1:-bin/rattletassk}")
out=$(realpath -m "${2:-bench/local-tokens}")
cd "$(dirname "$0")/.."
[[ $(uname -s)-$(uname -m) == Linux-x86_64 ]] || { echo 'Linux x86-64 required' >&2; exit 1; }
[[ ! -e $out && -x $rt ]] || { echo 'Need a new output path and an executable CLI' >&2; exit 1; }
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
npm install --prefix "$temp" --ignore-scripts --no-audit --no-fund --save-exact \
  backlog.md@2.0.5 backlog.md-linux-x64@2.0.5 js-tiktoken@1.0.21
b="$temp/node_modules/backlog.md-linux-x64/backlog"
[[ $("$b" --version) == 2.0.5 ]]
(cd examples/afterlight && "$rt" verify)
python3 bench/capture.py "$rt" "$b" "$temp/captured"
python3 bench/session.py "$rt" "$temp/captured"
NODE_PATH="$temp/node_modules" node bench/tokens.cjs "$temp/captured" > "$temp/tokens.json"
if "$rt" --help | grep -q 'rattletassk session'; then
  python3 bench/native.py "$rt" "$temp/captured"
  NODE_PATH="$temp/node_modules" node bench/native.cjs "$temp/captured" "$temp/tokens.json" > "$temp/native.json"
  NODE_PATH="$temp/node_modules" python3 tests/receipt_cost.py "$rt" "$temp/captured" > "$temp/receipts.json"
fi
mkdir -p "$(dirname "$out")"
mkdir "$out"
cp "$temp/tokens.json" "$out/"
if [[ -f "$temp/native.json" ]]; then cp "$temp/native.json" "$out/"; fi
if [[ -f "$temp/receipts.json" ]]; then cp "$temp/receipts.json" "$out/"; fi
python3 bench/token_chart.py "$out"
