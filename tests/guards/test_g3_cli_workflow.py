"""G3: the user's workflow through the CLI, over real files.

Consumer: anyone who copies MCP servers from one host to another, and scripts
that call `hatch`. Copying is Hatch's oldest feature, so its rows must keep
their meaning across the CLI switch: only their argv may change.

Files under `tests/test_data/guards/g3/<row>/` are written by hand from R05
(`__reports__/future_direction/03-ir_spec_v0_host_facts.md`), never by running
Hatch, and compared after parsing: spacing is not guarded here.
"""

import json
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parents[1] / "test_data" / "guards" / "g3"

# User-scope files, relative to HOME (R05 "Locations and scopes" of each host).
CLAUDE_CODE = ".claude.json"
CURSOR = ".cursor/mcp.json"


def _sync(source, target):
    return ["mcp", "sync", "--from-host", source, "--to-host", target, "--auto-approve"]


# (data directory, source file, target file, argv)
COPY_ROWS = [
    # R05 claude-code and cursor "Entry keys": `command`, `args` and `env` are
    # spelled alike. Claude Code's local-scope servers are not copied.
    # Cursor stdio is expected without `type`, as in R05's three examples; its
    # table marks `type` required, which R05 calls inconsistent. The sources omit
    # it because today's code copies the source's `type` through. If the cursor
    # codec leaf's probe finds it required, the stdio rows change there, by decision.
    pytest.param(
        "stdio_env", CLAUDE_CODE, CURSOR, _sync("claude-code", "cursor"), id="stdio_env"
    ),
    # R05 cursor "Codec-leaf facts": a remote entry is `url` and `headers`, no
    # `type`. R05 claude-code "Transport rule": without `type` it is skipped.
    pytest.param(
        "remote_headers",
        CURSOR,
        CLAUDE_CODE,
        _sync("cursor", "claude-code"),
        id="remote_headers",
    ),
    # The target's own server uses `auth` (R05 cursor "Entry keys"), a key today's
    # Hatch does not model: the entry must come back as it was.
    pytest.param(
        "keeps_unrelated",
        CLAUDE_CODE,
        CURSOR,
        _sync("claude-code", "cursor"),
        id="keeps_unrelated",
    ),
]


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


@pytest.fixture
def old_cli_state(home, monkeypatch):
    """What the old CLI needs in HOME to start offline; goes when it goes.

    Every old command builds the environment manager first. In an empty HOME
    that downloads the package registry and creates a conda environment.
    Not covered, and gone with the old CLI too: a lookup in /opt/conda/bin and
    a ping of the local Docker socket at import.
    """
    envs = home / ".hatch" / "envs"
    registry = home / ".hatch" / "cache" / "registry"
    envs.mkdir(parents=True)
    registry.mkdir(parents=True)
    (envs / "environments.json").write_text('{"default": {"name": "default"}}')
    (envs / "current_env").write_text("default")
    (registry / "hatch_packages_registry.json").write_text("{}")
    monkeypatch.setenv("PATH", "")
    monkeypatch.delenv("MAMBA_EXE", raising=False)
    monkeypatch.delenv("CONDA_EXE", raising=False)


def run_cli(monkeypatch, main, *argv):
    """Run the CLI entry point `main` on `hatch *argv`; return its exit code."""
    monkeypatch.setattr("sys.argv", ["hatch", *argv])
    try:
        code = main()
    except SystemExit as stop:
        code = stop.code
    return code or 0


@pytest.mark.parametrize("data, source, target, argv", COPY_ROWS)
def test_host_copy(data, source, target, argv, home, old_cli_state, monkeypatch):
    """Copying a host's servers to another writes them there and keeps the rest."""
    from hatch.cli import main

    for path, content in ((source, "source.json"), (target, "target.json")):
        (home / path).parent.mkdir(exist_ok=True)
        (home / path).write_bytes((DATA / data / content).read_bytes())

    code = run_cli(monkeypatch, main, *argv)

    assert code == 0, f"hatch {' '.join(argv)} exited with {code}"
    written = json.loads((home / target).read_text(encoding="utf-8"))
    expected = json.loads((DATA / data / "expected.json").read_text(encoding="utf-8"))
    assert written == expected, f"{target} after hatch {' '.join(argv)}"
