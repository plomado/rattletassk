#!/usr/bin/env bash
# Run from the checkout. The base and toolchain are inputs, mounted read-only.
set -eu
root=$(realpath "$1")
tool=$(realpath "$2")
echo "f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0  $tool/bin/rattle" | sha256sum -c -
bwrap --unshare-all --uid 1000 --gid 1000 --ro-bind "$root" / --dev /dev --proc /proc --tmpfs /tmp --ro-bind "$tool" /tmp/tools \
    --ro-bind "$PWD/examples/first-project.sh" /tmp/source/first-project.sh \
    --ro-bind "$PWD/tools/platform.sh" /tmp/source/tools/platform.sh \
    --ro-bind "$PWD/src" /tmp/source/src --ro-bind "$PWD/proofs" /tmp/source/proofs \
    --ro-bind "$PWD/VERSION" /tmp/source/VERSION --ro-bind "$PWD/build.sh" /tmp/source/build.sh \
    --clearenv --setenv USER 'sam$' --setenv PATH /tmp/tools/bin:/usr/bin:/bin --setenv HOME /tmp --chdir /tmp -- /bin/bash -ec '
mkdir work
cd work
cp -r /tmp/source/. .
test "$(uname -sm)" = "Linux x86_64"
test "$(id -u)" = 1000
if command -v python3; then exit 1; fi
for t in bash cp mv mkdir mktemp rm cat dirname env chmod readlink find sort sha256sum cut rattle-run; do command -v "$t" >/dev/null; done
test -w . && test -w /tmp && test -w "$HOME" || exit 1
bash build.sh rattle >/tmp/result 2>&1 || { tail -c 500 /tmp/result; exit 1; }
bin/rattletassk --version
rt=$PWD/bin/rattletassk
bash first-project.sh > /tmp/practice
cd "$(tail -1 /tmp/practice)"
result=$("$rt" verify)
[[ $result =~ ^OK\ 3\ [0-9a-f]{64}$ ]]
grep -Fx "$result" /tmp/practice
test "$("$rt" story | tail -1)" = "head ${result##* }"
'
