# Manual release process

There is no CI/CD. A release is a deliberate snapshot. No action here triggers a deployment.

1. Choose a version. Use a patch for compatible fixes and a minor for new capabilities. During 0.x, flag breaking changes in a new minor with explicit migration and rollback instructions. A file schema revision is a separate decision.
2. Update the single [VERSION](VERSION) file. Both compilers consume it. Move reviewed changes from Unreleased into a dated [changelog](CHANGELOG.md) entry.
3. On x86-64 Linux build both binaries and run the commands below. Confirm that the Rattle verdict completed. Never substitute an unproved build.
4. Check the original log with both versions on copies. Record limitations, timings, checksums, and the test environment. Verify README examples and screenshots against the release candidate.
5. Assemble the versioned tarball with the executable, runtime notices, quick start, examples and SHA256SUMS. Extract it into a new directory, verify hashes, rerun tests and check `--version`. Include the entire examples directory, including `_cli.py`. From the unpacked directory run `env -u RATTLETASSK python3 examples/demo.py evidence` and `env -u RATTLETASSK python3 examples/parallel.py 2`. Keep the archive digest alongside it.
6. Commit only reviewed sources, docs and results. Confirm the exact GitHub commit. Use an immutable `vX.Y.Z` tag at that commit for a hosted release. Verify the remote tag and uploaded archive separately before calling them published. Never move an existing tag.
7. For rollback, stop writers and preserve the log and the last trusted head. Check that the previous reader accepts a copy before switching. Do not delete accepted events to make an older build happy.

```bash
set -eu
bash build.sh rattle
bash build.sh rust
bin/rattletassk --version
python3 tests/check.py
python3 tests/regressions.py
for exe in bin/rattletassk bin/rattletassk-rust; do
  python3 tests/coaching.py "$exe"
  python3 tests/afterlight.py "$exe"
  python3 tests/examples.py "$exe"
  export RATTLETASSK="$PWD/$exe"
  for mode in handoff conflict evidence; do python3 examples/demo.py "$mode"; done
  for n in 2 10 50; do python3 examples/parallel.py "$n"; done
done
python3 tests/bench.py
```

For a release that changes storage, replay, or agent guidance, [rerun the manual comparison](bench/README.md) before updating performance claims. Keep the fixture digest and identify the measured build.
