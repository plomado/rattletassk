#!/usr/bin/env bash
# Local only. Run in an isolated checkout. Never creates a tag or uploads.
set -euo pipefail
export LC_ALL=C PYTHONUTF8=1
unset PYTHONOPTIMIZE
[[ $# == 3 ]] || { echo 'usage: candidate.sh SOURCE_COMMIT PREVIOUS_CLI NEW_OUTPUT_DIR' >&2; exit 2; }
source_id=$1
old=$(realpath "$2")
out=$(realpath -m "$3")
cd "$(dirname "$0")/.."
[[ $source_id =~ ^[0-9a-f]{40}$ && -x $old && ! -e $out ]]
[[ $(uname -s)-$(uname -m) == Linux-x86_64 ]]
if [[ -e .git ]]; then
  [[ $(git rev-parse HEAD) == "$source_id" && -z $(git status --porcelain) ]] ||
    { echo 'Use the specified clean commit.' >&2; exit 1; }
else
  # For a separate build host, transfer the manifest from the reviewed checkout.
  [[ $(head -n 1 SOURCE.sha256) == "# $source_id" ]]
  sha256sum --strict --quiet -c SOURCE.sha256
fi
version=$(cat VERSION)
grep -Fq "## $version ·" CHANGELOG.md
[[ $old != "$PWD/bin/rattletassk" && $old != "$PWD/bin/rattletassk-rust" ]]
previous=$("$old" --version)
[[ $previous != "rattletassk $version" ]]
tool=$(dirname "$(dirname "$(realpath "$(command -v rattle-run)")")")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$out"
exec > >(tee "$out/checks.log") 2>&1
echo "Candidate $version at $source_id, previous $previous"
rustc --version
sha256sum "$tool/bin/rattle" "$old"
bash build.sh rattle
bash build.sh rust
sha256sum bin/rattletassk bin/rattletassk-rust
RATTLETASSK="$PWD/bin/rattletassk" python3 tools/improve.py gate
python3 tests/check.py
python3 tests/regressions.py
for cli in "$PWD/bin/rattletassk" "$PWD/bin/rattletassk-rust"; do
  [[ $("$cli" --version) == "rattletassk $version" ]]
  export RATTLETASSK="$cli"
  python3 tests/literal.py "$cli"
  python3 tests/probes/help.py "$cli"
  python3 tests/probes/delivery.py "$cli"
  python3 tests/probes/wayfinding.py "$cli"
  python3 tests/probes/reflow.py "$cli"
  python3 tests/probes/parsecost.py "$cli"
  python3 tests/probes/errors.py "$cli"
  python3 tests/claim_race.py "$cli"
  # Exact metadata. A substring could match a former owner or 0.4.01.
  if [[ $(grep '^Procedure owner' manual/index.md) != "Procedure owner — CLI maintainer. Last verified with $version." ]]; then
    echo 'FAIL manual/index.md — CLI maintainer must verify this version' >&2
    exit 1
  fi
  python3 tests/probes/edition.py "$cli"
  python3 tests/probes/queue.py "$cli"
  python3 tests/probes/manual_example.py "$cli"
  python3 tools/quickstart.py "$cli"
  python3 tests/manual_rename.py "$cli"
  python3 tests/probes/first_use.py "$cli"
  python3 tests/probes/release_plan.py "$cli"
  if [[ $previous == 'rattletassk 0.2.0' ]]; then
    # The last pre-session release has no session protocol.
    python3 tests/features.py "$cli" "$cli"
  else
    python3 tests/features.py "$old" "$cli"
  fi
  for suite in improve review release session compact coaching afterlight; do
    python3 "tests/$suite.py" "$cli"
  done
  for mode in handoff conflict evidence; do python3 examples/demo.py "$mode" >/dev/null; done
  for n in 2 10 50; do python3 examples/parallel.py "$n"; done
done
rt=$PWD/bin/rattletassk
mkdir "$tmp/old" "$tmp/new" "$tmp/export"
cp project.jsonl "$tmp/old/"
(
  cd "$tmp/old"
  [[ $("$old" verify) == "$("$rt" verify)" ]]
  "$old" read > old.jsonl
  "$rt" read > new.jsonl
  cmp old.jsonl new.jsonl
  cd "$tmp/new"
  "$rt" init 'Rollback rehearsal' --compact >/dev/null
  "$rt" create 'Check the reader against the exported history' >/dev/null
  "$rt" read > "$tmp/export/project.jsonl"
  expected=$("$rt" verify)
  cd "$tmp/export"
  [[ $("$old" verify) == "$expected" ]]
)
echo 'PASS previous reader on v1 project and compact export'
dir="$tmp/rattletassk"
mkdir -p "$dir/examples" "$tmp/extracted"
cp "$rt" VERSION CHANGELOG.md docs/session.md "$dir/"
cp examples/demo.py examples/parallel.py "$dir/examples/"
cp "$tool"/{LICENSE,NOTICE,BUILD-INFO} "$dir/"
cp "$tool/notices/rattle/NOTICE" "$dir/RATTLE-NOTICE"
cp -r "$tool/notices/rattle/library" "$dir/library-notices"
printf '%s\n' "$source_id" > "$dir/SOURCE"
cat > "$dir/START.txt" <<START
Rattletassk $version for x86-64 Linux
Run these checks from the unpacked directory.

sha256sum -c SHA256SUMS
./rattletassk --version
RATTLETASSK="\$PWD/rattletassk" python3 examples/demo.py evidence

Use a new directory for your project. Run rattletassk init "My project".
Read session.md for agent use. Older releases need v1 logs. Only use
--compact if every worker understands v2. Export with rattletassk read
to a new file in a separate directory and compare both verify results.
START
(
  cd "$dir"
  find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS
)
asset="rattletassk-$version-linux-x86_64.tar.gz"
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -C "$tmp" -cf - rattletassk | gzip -n > "$tmp/$asset"
tar -xzf "$tmp/$asset" -C "$tmp/extracted"
(
  cd "$tmp/extracted/rattletassk"
  sha256sum --quiet -c SHA256SUMS
  [[ $(cat SOURCE) == "$source_id" && $(./rattletassk --version) == "rattletassk $version" ]]
  export RATTLETASSK="$PWD/rattletassk"
  python3 examples/demo.py evidence >/dev/null
  python3 examples/parallel.py 2
)
for suite in session compact afterlight; do
  python3 "tests/$suite.py" "$tmp/extracted/rattletassk/rattletassk"
done
mv "$tmp/$asset" "$out/"
cd "$out"
sha256sum "$asset" | tee "$asset.sha256"
sha256sum -c "$asset.sha256"
wc -c "$asset"
echo 'PASS verified candidate. No tag or upload was created.'
