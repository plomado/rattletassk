#!/usr/bin/env bash
# Run with an extracted Ubuntu Base root, a rehearsal tarball and an older binary.
set -eu
expected=$(cat "$(dirname "$0")/../VERSION")
base=$(realpath "$1")
pkg=$(realpath "$2")
prior=$(realpath "$3")
for path in /usr/bin:/bin /tmp/prior:/usr/bin:/bin; do
  bwrap --unshare-all --uid 1000 --gid 1000 --ro-bind "$base" / --dev /dev --proc /proc --tmpfs /tmp \
    --ro-bind "$pkg" /tmp/archive.tar.gz --ro-bind "$prior" /tmp/prior/rattletassk \
    --clearenv --setenv USER 'sam$' --setenv PATH "$path" --setenv HOME /tmp --chdir /tmp -- /bin/bash -ec '
    test "$(id -u)" = 1000
    if command -v python3; then exit 1; fi
    if command -v rattletassk; then
      test "$(rattletassk --version)" = "rattletassk 0.2.0"
    fi
    tar xzf archive.tar.gz
    cd rattletassk
    sha256sum --quiet -c SHA256SUMS
    test "$(cat VERSION)" = "$1"
    rt=$PWD/rattletassk
    bash first-run.sh > /tmp/run
    test "$(head -1 /tmp/run)" = "rattletassk $1"
    cd "$(tail -1 /tmp/run)"
    result=$("$rt" verify)
    [[ $result =~ ^OK\ 2\ [0-9a-f]{64}$ ]]
    grep -Fx "$result" /tmp/run
    test "$("$rt" story | tail -1)" = "head ${result##* }"
  ' bash "$expected"
done
