"""Write MANIFEST.sha256 for the deliverable (source, config, tests, docs, evidence, run artifacts).

    python -m src.manifest          # write MANIFEST.sha256 at the project root
    python -m src.manifest --check  # verify every listed file still matches
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "MANIFEST.sha256"
INCLUDE = ["README.md", "requirements.txt", "requirements-dev.txt", ".streamlit", "config", "sql", "src", "tests",
           "docs", "data/raw", "experiments"]
SKIP_PARTS = {"__pycache__", ".pytest_cache"}


def files() -> list[Path]:
    out = []
    for item in INCLUDE:
        p = ROOT / item
        cands = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file()) if p.exists() else []
        out += [c for c in cands if not SKIP_PARTS & set(c.parts) and c.suffix != ".pyc" and not c.name.startswith("~$")]
    return out


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if args.check:
        bad = 0
        for line in OUT.read_text(encoding="utf-8").splitlines():
            digest, rel = line.split("  ", 1)
            p = ROOT / rel
            if not p.exists() or sha(p) != digest:
                print("KHÁC:", rel)
                bad += 1
        print(f"[DT149] {'OK' if not bad else str(bad) + ' file khác manifest'}")
        return 1 if bad else 0
    lines = [f"{sha(p)}  {p.relative_to(ROOT).as_posix()}" for p in files()]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[DT149] {len(lines)} file → {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
