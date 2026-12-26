"""Tests for src/package.py: manifest must match, secret-like files are refused."""

import hashlib

import pytest

from src import package


def _setup(tmp_path, monkeypatch, files):
    for rel, data in files.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    lines = "".join(f"{hashlib.sha256(d).hexdigest()}  {r}\n" for r, d in files.items())
    (tmp_path / "MANIFEST.sha256").write_text(lines, encoding="utf-8")
    (tmp_path / "presentation").mkdir(exist_ok=True)
    monkeypatch.setattr(package, "ROOT", tmp_path)


def test_builds_zip(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch, {"README.md": b"x", "src/a.py": b"y"})
    assert package.main(["--out", str(tmp_path / "out.zip")]) == 0
    assert (tmp_path / "out.zip").exists()


def test_refuses_secret_like_file(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch, {"README.md": b"x", "config/.env": b"PWD=1"})
    assert package.main(["--out", str(tmp_path / "out.zip")]) == 2


def test_refuses_stale_manifest(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch, {"README.md": b"x"})
    (tmp_path / "README.md").write_bytes(b"changed")
    with pytest.raises(SystemExit):
        package.main(["--out", str(tmp_path / "out.zip")])
