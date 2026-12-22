#!/usr/bin/env bash
# From an exact clean commit. Run only with a trusted local toolchain.
set -euo pipefail
tool=$(realpath "$1")
testroot=$(mktemp -d)
trap 'rm -rf -- "$testroot"' EXIT
git archive HEAD |tar xf - -C "$testroot"
# Check the literal pre-download instructions. Execute only this trusted copy.
cat > "$testroot/unpack-checks" <<'CHECK'
(
  missing=0
  for tool in tar gzip sha256sum mktemp bash uname cp mv mkdir rm cat dirname basename sed env chmod readlink find sort cut; do
    command -v "$tool" >/dev/null || { echo "Missing $tool"; missing=1; }
  done
  tmp=${TMPDIR:-/tmp}
  if ! test -d "$tmp" || ! test -w "$tmp" || ! test -x "$tmp"; then
    echo "Choose a writable temporary directory for TMPDIR"
    missing=1
  fi
  if test "$missing" = 0; then echo "Ready to unpack"; else exit 1; fi
)
CHECK
sed -n '/^($/,/^)$/{ p; /^)$/q; }' "$testroot/README.md" | cmp "$testroot/unpack-checks" -
(
  cd "$testroot"
  mkdir path
  for cmd in tar gzip sha256sum mktemp bash uname cp mv mkdir rm cat dirname basename sed env chmod readlink find sort cut; do
    ln -s "$(command -v "$cmd")" "path/$cmd"
  done
  for cmd in tar gzip sha256sum mktemp bash uname cp mv mkdir rm cat dirname basename sed env chmod readlink find sort cut; do
    mv "path/$cmd" held
    if result=$(PATH="$PWD/path" TMPDIR="$PWD" /bin/bash unpack-checks); then exit 1; fi
    [[ $result == "Missing $cmd" ]]
    mv held "path/$cmd"
  done
  if result=$(TMPDIR="$PWD/VERSION" /bin/bash unpack-checks); then exit 1; fi
  [[ $result == 'Choose a writable temporary directory for TMPDIR' ]]
  [[ $(TMPDIR="$PWD" /bin/bash unpack-checks) == 'Ready to unpack' ]]
  echo 'PASS each missing setup tool, invalid TMPDIR and valid prerequisites'
)
# The checklist comes from this reviewed script, never execute Markdown.
cat > "$testroot/checks" <<'CHECK'
uname -sm
for tool in bash uname cp mv mkdir mktemp rm cat dirname basename sed env chmod readlink find sort sha256sum cut rattle-run; do
  command -v "$tool" || echo "Missing $tool"
done
test -r VERSION && test -d src && test -d proofs && test -w . && test -w "${TMPDIR:-/tmp}" && test -w "${XDG_CACHE_HOME:-$HOME}" || echo "Check checkout and folder permissions"
CHECK
sed -n '/^uname -sm$/,/^```$/{ /^```$/!p; }' "$testroot/README.md" | cmp "$testroot/checks" -
base=(bwrap --unshare-all --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib
      --symlink usr/lib64 /lib64 --proc /proc --dev /dev --tmpfs /tmp --tmpfs /home
      --bind "$testroot" /work --chdir /work --clearenv --setenv HOME /home --setenv PATH /usr/bin:/bin)
before=$("${base[@]}" -- /bin/bash -ec 'test "$(id -u)" != 0; bash checks')
[[ $(grep '^Missing' <<<"$before") == "Missing rattle-run" ]]
"${base[@]}" --ro-bind "$tool" /tool -- /bin/bash -ec '
  export PATH=/tool/bin:$PATH
  checks=$(bash checks)
  [[ $checks != *Missing* && $checks != *"Check checkout"* ]]
  # No incidental tools from the host may mask a missing prerequisite.
  mkdir /tmp/only
  for cmd in bash uname cp mv mkdir mktemp rm cat dirname basename sed env chmod readlink find sort sha256sum cut rattle-run; do
    ln -s "$(command -v "$cmd")" "/tmp/only/$cmd"
  done
  PATH=/tmp/only bash build.sh rattle
  bash examples/first-project.sh > first
  grep "^OK 3 " first
  # Optional Python demo. The build and three records above need no Python.
  if ! command -v python3 >/dev/null; then echo "Python 3.10+ required for evidence demo"; exit 1; fi
  python3 --version
  python3 examples/demo.py evidence > demo
  grep "^5 sky complete .*1002" demo'
