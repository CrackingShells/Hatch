"""Fixtures the guards share."""

import pytest


@pytest.fixture
def home(tmp_path, monkeypatch):
    """A temporary HOME with its XDG directories; the cwd is a project outside it."""
    home = tmp_path / "home"
    project = tmp_path / "project"
    home.mkdir()
    project.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))  # Path.home() on Windows
    for name in ("CONFIG", "DATA", "STATE", "CACHE"):
        monkeypatch.setenv(f"XDG_{name}_HOME", str(home / "xdg" / name.lower()))
    monkeypatch.chdir(project)
    return home
