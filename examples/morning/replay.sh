#!/usr/bin/env bash
# Always reconstruct in a new directory. The continuation is not an independent project.
set -euo pipefail
cd "$(dirname "$0")"
dest=$(mktemp -d)
echo "Reconstructing in $dest"
cp ../afterlight/index.html "$dest/baseline.html"
cp plan-test.cjs print.cjs ../afterlight/verify.cjs "$dest/"
patch --batch -o "$dest/index.html" "$dest/baseline.html" < website.patch
cat ../afterlight/project.jsonl continuation.jsonl > "$dest/project.jsonl"
cd "$dest"
echo '0fd6692f7c164a254e54ae133075f7514838747c125402eefea28db7c75197db  index.html' | sha256sum -c -
test "$("${RATTLETASSK:-rattletassk}" verify)" = 'OK 1011 d6a18f7c298db1c6c5c75eb28b8c70fbb3357019ee1bdc1931f1d82fa82b1e19'
node plan-test.cjs
if [[ ${1:-} == --browser ]]; then
  node verify.cjs
  node print.cjs
fi
