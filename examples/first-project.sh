#!/usr/bin/env bash
(
set -eu
unset CDPATH
rt="$PWD/bin/rattletassk"
work=$(mktemp -d) || exit 1
cd -- "${work:?}" || exit 1
"$rt" init "Afterlight preview"
"$rt" decision "The plan is a reminder. Only the box office can reserve seats."
"$rt" create "Keep the Saturday screening available when Friday sells out"
"$rt" story
"$rt" verify
pwd
)
