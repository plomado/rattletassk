"""Find the executable before an example changes to its temporary project."""
import os
from pathlib import Path


def executable():
    root = Path(__file__).resolve().parents[1]
    if "RATTLETASSK" in os.environ:
        candidates = [Path(os.environ["RATTLETASSK"]).resolve()]
    else:
        candidates = [root / "bin/rattletassk", root / "rattletassk"]
    for path in candidates:
        if path.is_file() and os.access(path, os.X_OK):
            return path
    tried = ", ".join(str(path) for path in candidates)
    raise SystemExit(f"No executable found at {tried}. Build with bash build.sh rattle "
                     "from the source tree or set RATTLETASSK to the executable path.")
