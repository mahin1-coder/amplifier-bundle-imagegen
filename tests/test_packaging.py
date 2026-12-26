"""The bundle root can be an explicit dependency without installing the tool module."""
import shutil
import sys
from pathlib import Path
from zipfile import ZipFile

from setuptools import build_meta


def test_bundle_root_builds_metadata_only_wheel(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    source = tmp_path / "source"
    source.mkdir()
    shutil.copyfile(root / "pyproject.toml", source / "pyproject.toml")
    # Reproduce flat-layout discovery without building in the checkout.
    for directory in ("behaviors", "context", "contracts", "modules", "skills", "validation"):
        (source / directory).mkdir()

    monkeypatch.chdir(source)
    monkeypatch.setattr(sys, "argv", ["setup.py"])
    output = tmp_path / "wheels"
    wheel = build_meta.build_wheel(str(output))

    with ZipFile(output / wheel) as archive:
        entries = archive.namelist()
        assert any(name.endswith(".dist-info/METADATA") for name in entries)
        assert all(name.partition("/")[0].endswith(".dist-info") for name in entries)
