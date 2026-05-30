"""Pytest fixtures for lectura-bionica tests.

Adds scripts/ to sys.path so `import bionic` works, and exposes a tmp_md
fixture that writes an arbitrary markdown body to a temp file.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import bionic  # noqa: E402, F401 — re-exported for tests that import it


@pytest.fixture
def tmp_md(tmp_path: Path):
    """Return a factory that writes markdown content to a tmp .md file.

    Usage:
        def test_x(tmp_md):
            path = tmp_md("# title\n\nbody")
            ...
    """

    def _factory(content: str, name: str = "doc.md") -> Path:
        path = tmp_path / name
        path.write_text(content, encoding="utf-8")
        return path

    return _factory
