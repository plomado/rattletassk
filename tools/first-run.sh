#!/usr/bin/env bash
# Keep the verified executable and the practice project in separate directories.
set -eu
unset CDPATH
script=${BASH_SOURCE[0]}
case "$script" in
  */*) cd -P -- "${script%/*}/" || exit 1 ;;
  *) cd -P -- . || exit 1 ;;
esac
bash ./platform.sh
rt="$PWD/rattletassk"
"$rt" --version
work=$(mktemp -d) || exit 1
cd -- "${work:?}" || exit 1
"$rt" --by demo init "Photo restore"
"$rt" --by demo create "Restore photo 183 from both copies before erasing the original disk."
"$rt" story
"$rt" verify
printf 'To reopen from Bash, run\n  cd -- %q && %q story\nProject folder\n' "$PWD" "$rt"
pwd -P
