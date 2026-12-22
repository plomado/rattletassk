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
if [[ -e .git ]]; then
  [[ $(git rev-parse HEAD) == "$source_id" && -z $(git status --porcelain) ]] ||
    { echo 'Use the specified clean commit.' >&2; exit 1; }
else
  # For a separate build host, transfer the manifest from the reviewed checkout.
  [[ $(head -n 1 SOURCE.sha256) == "# $source_id" ]]
  sha256sum --strict --quiet -c SOURCE.sha256
fi
bash tools/platform.sh
python3 tests/probes/processor.py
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
python3 tests/claim_epochs.py "$PWD/bin/rattletassk" "$PWD/bin/rattletassk-rust"
python3 tests/workflow.py "$PWD/bin/rattletassk"
python3 tests/workflow.py "$PWD/bin/rattletassk-rust"
for cli in "$PWD/bin/rattletassk" "$PWD/bin/rattletassk-rust"; do
  [[ $("$cli" --version) == "rattletassk $version" ]]
  export RATTLETASSK="$cli"
  python3 tests/literal.py "$cli"
  python3 tests/probes/help.py "$cli"
  python3 tests/probes/standalone_help.py "$cli"
  python3 tests/probes/delivery.py "$cli"
  python3 tests/probes/output_fds.py "$cli"
  python3 tests/probes/backpressure.py "$cli"
  python3 tests/probes/dirsync.py "$cli"
  python3 tests/probes/export.py "$cli"
  python3 tests/probes/badrows.py "$cli"
  python3 tests/probes/wayfinding.py "$cli"
  python3 tests/probes/reflow.py "$cli"
  python3 tests/probes/reading.py "$cli"
  python3 tests/probes/parsecost.py "$cli"
  python3 tests/probes/errors.py "$cli"
  python3 tests/probes/refusals.py "$cli"
  python3 tests/probes/refused_worker.py "$cli"
  python3 tests/probes/argument_bytes.py "$cli"
  python3 tests/probes/login_bytes.py "$cli"
  python3 tests/probes/frames.py "$cli"
  python3 tests/probes/story_lines.py "$cli"
  python3 tests/claim_race.py "$cli"
  python3 tests/probes/replay_gap.py "$cli"
  python3 tests/probes/session_receipts.py "$cli"
  python3 tests/probes/session_input.py "$cli"
  # Exact metadata. A substring could match a former owner or 0.4.01.
  if [[ $(grep '^Procedure owner' manual/index.md) != "Procedure owner — CLI maintainer. Last verified with $version." ]]; then
    echo 'FAIL manual/index.md — CLI maintainer must verify this version' >&2
    exit 1
  fi
  python3 tests/probes/edition.py "$cli"
  python3 tests/probes/correction.py "$cli"
  python3 tests/probes/queue.py "$cli"
  python3 tests/probes/context_warning.py "$cli"
  python3 tests/probes/starterenv.py "$cli"
  python3 tests/probes/manual_example.py "$cli"
  python3 tools/quickstart.py "$cli"
  python3 tests/manual_rename.py "$cli"
  python3 tests/probes/first_use.py "$cli"
  python3 tests/probes/backup_handoff.py "$cli"
  python3 tests/probes/release_plan.py "$cli"
  python3 tests/probes/selection.py "$cli"
  python3 tests/probes/plan_identity.py "$cli"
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
script=$PWD/examples/checked-export.sh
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
  TMPDIR="$tmp/export" bash "$script" "$rt"
  expected=$("$rt" verify)
  cd "$tmp/export/"*/copy
  [[ $("$old" verify) == "$expected" ]]
)
echo 'PASS previous reader on v1 project and compact export'
dir="$tmp/rattletassk"
mkdir -p "$dir/examples" "$tmp/extracted"
cp "$rt" VERSION docs/workflow.md tools/first-run.sh tools/platform.sh "$dir/"
python3 tools/archive_docs.py "$source_id" "$dir"
cp examples/checked-export.sh examples/demo.py examples/parallel.py examples/session_receipts.py "$dir/examples/"
cp "$tool"/{LICENSE,NOTICE,BUILD-INFO} "$dir/"
cp "$tool/notices/rattle/NOTICE" "$dir/RATTLE-NOTICE"
cp -r "$tool/notices/rattle/library" "$dir/library-notices"
printf '%s\n' "$source_id" > "$dir/SOURCE"
cat > "$dir/START.txt" <<START
Rattletassk $version for x86-64-v3 Linux
Check CPU support before invoking the binary directly. The starter does
this automatically. Run bash ./platform.sh from the verified archive.
If support is unknown, stop and ask the administrator for a v3-capable
machine or VM. The executable itself cannot perform this check.
When workers take turns, keep their decisions and task history in project.jsonl.
This offline exercise records a project name and a restore task. No installation
or Python is required. In Bash, from the unpacked directory run

  sha256sum -c SHA256SUMS && bash first-run.sh

Stop on any checksum failure. Expect the restore task, OK 2 with a head ID,
a command to reopen the same story and a new temporary folder. Keep its path.
Use a separate durable folder for real projects. Before leaving the unpacked
directory save the absolute executable path in this shell with

  rt="\$PWD/rattletassk"

The exercise writes as demo. For real work use a distinct worker name.
If your login falls outside 1-96 ASCII letters, digits or -_.@, put --by sam
before each write command, replacing sam with your worker name.

From a new empty folder run "\$rt" init "My project". Use "\$rt" in place
of bare rattletassk in examples, even if another version is installed.
In an existing project run "\$rt" brief. Read workflow.md for handoffs,
goals, milestones and review. Upgrade all readers before writing new events.
Read session.md for agents. Run "\$rt" worker sky to generate a worker
ID and "\$rt" worker take to generate a separate claim key. Save both.
Use a new key for each new proposal. For a lost reply, retry with the
original worker, key, guard and arguments. Review from the saved guard
with since, or read story in full. Use reviewSince when present.
Run worker and session without one-shot options. The Python 3.10+
example in examples/session_receipts.py matches the session.md guide.
A claim stays with its owner across restarts. It has no timeout.

Version 0.2.0 needs v1 logs. Only use --compact
when every reader supports v2. Preserve the source and compare both heads
when exporting. Stop all writers first. Save the source verify result.
Set script to the absolute path of examples/checked-export.sh in this
archive and destination to a private durable folder. From the project run

  TMPDIR="\$destination" bash "\$script" "\$rt"

Requires GNU coreutils and cmp. Expect Verified copy in and the same head.
If interrupted, preserve the unconfirmed copy separately. Compare verify
with the saved count and head. Compare successful --at HEAD read outputs
for exact bytes, using the saved digest for HEAD. Story escaping can
differ on older builds. Resume writes in one folder only.

Optional CSV exercise from the unpacked directory (requires Python 3.10+)

  RATTLETASSK="\$PWD/rattletassk" python3 examples/demo.py evidence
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
python3 tests/workflow.py "$tmp/extracted/rattletassk/rattletassk"
python3 tests/probes/export.py "$tmp/extracted/rattletassk/rattletassk" "$tmp/extracted/rattletassk/examples/checked-export.sh"
python3 tools/check_start.py "$tmp/extracted/rattletassk"
cmp examples/session_receipts.py "$tmp/extracted/rattletassk/examples/session_receipts.py"
for probe in standalone_help replay_gap; do
  python3 "tests/probes/$probe.py" "$tmp/extracted/rattletassk/rattletassk"
done
python3 tests/probes/session_receipts.py "$tmp/extracted/rattletassk/rattletassk" "$tmp/extracted/rattletassk/session.md"
python3 tests/probes/unpack.py "$rt" "$tmp/extracted/rattletassk"
for suite in session compact afterlight; do
  python3 "tests/$suite.py" "$tmp/extracted/rattletassk/rattletassk"
done
mv "$tmp/$asset" "$out/"
cd "$out"
sha256sum "$asset" | tee "$asset.sha256"
sha256sum -c "$asset.sha256"
wc -c "$asset"
echo 'PASS verified candidate. No tag or upload was created.'
