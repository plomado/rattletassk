"""Exercise the two on-disk layouts with the compiled CLI and a clean environment."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[1]
binary = Path(sys.argv[1] if len(sys.argv) > 1 else root / "bin/rattletassk").resolve(strict=True)
env = os.environ.copy()
env.pop("RATTLETASSK", None)
env.pop("PYTHONOPTIMIZE", None)
cases = [
    ("demo.py", "handoff", "Claim accepted"),
    ("demo.py", "evidence", "All 1002 IDs matched"),
    ("demo.py", "conflict", "Owner decision needed"),
    ("parallel.py", "2", "OK 10 "),
]

with TemporaryDirectory() as directory:
    cwd = Path(directory)
    project = cwd / "folder with spaces"
    scripts = project / "examples"
    shutil.copytree(root / "examples", scripts)
    def histories():
        return {p: p.read_bytes() for p in cwd.rglob("project.jsonl")}

    saved = histories()
    if {p.parent.name for p in saved} != {"afterlight", "handoff", "conflict", "evidence", "parallel"}:
        raise RuntimeError("Missing or unexpected saved example project")
    for path in saved:
        subprocess.run([binary, "verify"], cwd=path.parent, check=True, timeout=10)
    built = project / "bin/rattletassk"
    built.parent.mkdir()
    shutil.copy2(binary, built)
    packaged = project / "rattletassk"
    for layout in ("source", "archive", "override", "invalid override", "missing"):
        if layout == "archive":
            built.rename(packaged)
        elif layout == "override":
            packaged.chmod(0o600)  # The default must not run.
            env["RATTLETASSK"] = str(binary)
        elif layout == "invalid override":
            packaged.chmod(0o700)
            env["RATTLETASSK"] = str(cwd / "absent")
        elif layout == "missing":
            packaged.unlink()
            del env["RATTLETASSK"]
        for script, arg, marker in cases:
            result = subprocess.run([sys.executable, scripts / script, arg], cwd=cwd,
                                    capture_output=True, text=True, env=env, timeout=30)
            if layout in ("invalid override", "missing"):
                if result.returncode == 0 or "RATTLETASSK" not in result.stderr or "Traceback" in result.stderr:
                    raise RuntimeError((layout, script, arg, result.stderr))
            elif result.returncode or marker not in result.stdout:
                raise RuntimeError((layout, script, arg, result.stderr, result.stdout))
        if histories() != saved:
            raise RuntimeError("An example changed, removed or created project history")
        print(f"PASS {layout} ({len(cases)} examples)")
