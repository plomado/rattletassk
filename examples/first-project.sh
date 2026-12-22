#!/usr/bin/env bash
(
set -eu
unset CDPATH
rt="$PWD/bin/rattletassk"
work=$(mktemp -d) || exit 1
cd -- "${work:?}" || exit 1
"$rt" --by demo init "Afterlight preview"
"$rt" --by demo decision "The plan is a reminder. Only the box office can reserve seats."
"$rt" --by demo create "Keep the Saturday screening available when Friday sells out"
"$rt" story
"$rt" verify
pwd
)
