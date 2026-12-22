#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p bin
case ${1:-rattle} in
  rattle)
    rattle-run --proved --build-only --threads 2 --release --name rattletassk -o bin/rattletassk.new .
    mv bin/rattletassk.new bin/rattletassk ;;
  rust)
    # Emit the common executable subset for a direct compiler comparison.
    tmp=$(mktemp -d)
    trap 'rm -rf "$tmp"' EXIT
    for path in src/*.rt; do
      sed -E '/^#!\[dialect\(/d; /^#\[total\]/d; /^    ensures /d' "$path" > "$tmp/$(basename "$path" .rt).rs"
    done
    rustc --edition 2024 -C opt-level=3 -C panic=abort --crate-name rattletassk "$tmp/main.rs" -o bin/rattletassk-rust ;;
  *) echo "usage: bash build.sh [rattle|rust]" >&2; exit 2 ;;
esac
