#!/usr/bin/env bash
# Run in the source project with writers stopped. Never replace a working log.
set -euo pipefail
unset CDPATH
umask 077
rt=${1:-${rt:-}}
[[ $# -le 1 && $rt == /* && -x $rt && ${TMPDIR:-} == /* && -d $TMPDIR && $TMPDIR != *[[:cntrl:]]* ]] || {
    echo 'Set TMPDIR to an existing absolute destination folder and supply the absolute CLI path.' >&2
    exit 2
}
for program in mktemp cmp wc sync mv tail mkdir; do
    command -v "$program" >/dev/null || { echo "Missing $program" >&2; exit 2; }
done
expected=$("$rt" verify)
[[ $expected =~ ^OK\ ([1-9][0-9]*)\ ([0-9a-f]{64})$ ]] || exit 1
count=${BASH_REMATCH[1]}
head=${BASH_REMATCH[2]}
dest=$(mktemp -d -- "$TMPDIR/rattletassk.XXXXXXXXXX")
printf 'Unverified export in %q. Keep it separate until confirmed.\n' "$dest" >&2
trap 'echo "Export failed. Preserve the source and inspect the unconfirmed copy before retrying." >&2' ERR
part=$dest/events.partial
"$rt" --at "$head" read >"$part"
lines=$(wc -l < "$part")
test "$lines" -eq "$count"
last=$(tail -n 1 -- "$part")
suffix=',"id":"'"$head"'"}'
test "${last: -${#suffix}}" = "$suffix"
"$rt" --at "$head" read | cmp - "$part"
sync -- "$part"
"$rt" --at "$head" verify >/dev/null
mkdir -- "$dest/.checking"
# If the source moves while the private copy is being checked, retain
# its bytes without leaving a discoverable stale project in staging.
quarantine() {
    if [[ -f $dest/.checking/project.jsonl && ! -L $dest/.checking/project.jsonl ]]; then
        mv -nT -- "$dest/.checking/project.jsonl" "$part" || return 1
    fi
}
trap quarantine EXIT
trap "exit 130" INT
trap "exit 143" TERM
mv -nT -- "$part" "$dest/.checking/project.jsonl"
test ! -e "$part"
test ! -L "$dest/.checking/project.jsonl"
test -f "$dest/.checking/project.jsonl"
actual=$(cd -P -- "$dest/.checking" && "$rt" --at "$head" verify)
test "$expected" = "$actual"
sync -- "$dest/.checking"
"$rt" --at "$head" verify >/dev/null
mv -nT -- "$dest/.checking" "$dest/copy"
test ! -e "$dest/.checking"
trap - EXIT
sync -- "$dest" "$dest/.."
printf 'Verified copy in %s — %s\n' "$dest/copy" "$actual"
