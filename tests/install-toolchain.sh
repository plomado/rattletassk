#!/usr/bin/env bash
# Usage: bash tests/install-toolchain.sh UBUNTU_BASE RATTLE_TAR_GZ
# The host needs Bubblewrap with user namespaces, Bash, coreutils, Git and tar.
# Run only with a trusted extracted Ubuntu Base and the pinned compiler distribution.
set -euo pipefail
base=$(realpath "$1")
package=$(realpath "$2")
test -f "$package" && test -x "$base/bin/bash" || exit 1
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
git archive HEAD | tar xf - -C "$work"
bwrap --unshare-all --uid 1000 --gid 1000 --ro-bind "$base" / --proc /proc --dev /dev \
  --bind "$work" /tmp --ro-bind "$package" /tmp/tool.tar.gz \
  --clearenv --setenv HOME /tmp --setenv USER 'sam$' --setenv PATH /usr/bin:/bin \
  --chdir /tmp -- /bin/bash -ec '
    test "$(id -u)" = 1000
    if command -v rattle-run || command -v python3; then exit 1; fi
    for t in bash uname tar gzip cp mv mkdir mktemp rm cat dirname basename sed env chmod readlink find sort sha256sum cut; do
      command -v "$t" >/dev/null || { echo "Missing $t"; exit 1; }
    done
    test -w . && test -w "$HOME" && test -w /tmp || exit 1
    bash tools/platform.sh
    echo "fd8940895869c128ae6f43b01366ef292168f139a247633582601b729179fcca  tool.tar.gz" | sha256sum -c -
    mkdir kit
    tar -xzf tool.tar.gz -C kit
    export PATH="$PWD/kit/rattle-x86_64-linux/bin:$PATH"
    echo "f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0  $(command -v rattle)" | sha256sum -c -
    command -v rattle-run
    bash build.sh rattle
    bin/rattletassk --version
    rt="$PWD/bin/rattletassk"
    bash examples/first-project.sh > practice
    folder=$(tail -1 practice)
    result=$(cd "$folder" && "$rt" verify)
    [[ $result =~ ^OK\ 3\ [0-9a-f]{64}$ ]]
    grep -Fx "$result" practice
    test "$(cd "$folder" && "$rt" story | tail -1)" = "head ${result##* }"
    echo "PASS clean toolchain extraction, proved build and three-event practice as UID 1000"
  '
