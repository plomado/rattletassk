#!/usr/bin/env bash
# From the repository root, point this at a built Rattletassk and a new results path.
set -euo pipefail
rt=$(realpath "${1:-bin/rattletassk}")
out=$(realpath -m "${2:-bench/local-results}")
root=$(cd "$(dirname "$0")/.." && pwd)
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
cd "$root"
[[ $(uname -s)-$(uname -m) == Linux-x86_64 ]] || { echo 'Linux x86-64 required' >&2; exit 1; }
[[ ! -e $out && -x $rt ]] || { echo 'Need a new output path and an executable CLI' >&2; exit 1; }
time npm install --prefix "$temp" --ignore-scripts --no-audit --no-fund --save-exact backlog.md@2.0.5 backlog.md-linux-x64@2.0.5
b="$temp/node_modules/backlog.md-linux-x64/backlog"
[[ $("$b" --version) == 2.0.5 ]]
(cd examples/afterlight && "$rt" verify)
python3 bench/compare.py "$rt" "$b" --preflight --runs "${RUNS:-3}" --out "$out"
python3 bench/report.py "$out"

if [[ ${RUNS:-3} == 3 ]]; then
  python3 bench/suite.py "$out" > "$out/suite.json"
  python3 bench/suite.py "$out/suite.json" > "$out/operations.md"
  python3 bench/suite.py "$out/suite.json" --chart > "$out/operations.svg"
fi
