"""Build the submission archive from the files listed in MANIFEST.sha256 plus the slides.

    python -m src.manifest --check && python -m src.package     # writes dist/DT149_nop_bai_<date>.zip

Refuses to build if MANIFEST.sha256 does not match the files (run `python -m src.manifest` first)
or if a file that looks like a secret (.env*, *.pem, *.key) would be packed.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
EXTRA = ["MANIFEST.sha256", "presentation"]
SKIP_PARTS = {"__pycache__", ".pytest_cache", "node_modules", "dist"}
SECRET_NAMES = (".env",)
SECRET_SUFFIXES = {".pem", ".key", ".pfx"}


def manifest_files() -> list[Path]:
    out = []
    for line in (ROOT / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines():
        digest, rel = line.split(maxsplit=1)
        p = ROOT / rel.strip().lstrip("*")
        if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"[DT149] {rel} không khớp MANIFEST.sha256; chạy lại python -m src.manifest.")
        out.append(p)
    return out


def extra_files() -> list[Path]:
    out = []
    for item in EXTRA:
        p = ROOT / item
        cands = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file())
        out += [c for c in cands if not SKIP_PARTS & set(c.parts) and c.suffix != ".pyc" and not c.name.startswith("~$")]
    return out


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    files = sorted(set(manifest_files()) | set(extra_files()))
    bad = [f for f in files if f.name.startswith(SECRET_NAMES) or f.suffix in SECRET_SUFFIXES]
    if bad:
        print("[DT149] Từ chối đóng gói, có file giống secret: " + ", ".join(str(b.relative_to(ROOT)) for b in bad))
        return 2
    out = a.out or DIST / f"DT149_nop_bai_{datetime.now(timezone.utc):%Y%m%d}.zip"
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, "DT149/" + f.relative_to(ROOT).as_posix())
    print(f"[DT149] {len(files)} file → {out} ({out.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
