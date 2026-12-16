"""Guards on what a write leaves in a host's configuration file.

A write rewrites the host's whole server table, so each server must come out
in the field names the host itself reads.
"""

import json
import tomllib
from pathlib import Path

import pytest
import tomli_w

import hatch.mcp_host_config.strategies  # noqa: F401  (registers strategies)
from hatch.mcp_host_config.host_management import MCPHostConfigurationManager
from hatch.mcp_host_config.models import MCPServerConfig

try:
    from wobble.decorators import integration_test
except ImportError:

    def integration_test(scope="component"):
        def decorator(func):
            return func

        return decorator


@pytest.fixture
def isolated_home(tmp_path, monkeypatch):
    """Point every host's config path (home- or cwd-based) into tmp_path."""
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _load(path: Path) -> dict:
    if path.suffix == ".toml":
        with open(path, "rb") as f:
            return tomllib.load(f)
    return json.loads(path.read_text(encoding="utf-8"))


def _dump(path: Path, data: dict) -> None:
    if path.suffix == ".toml":
        path.write_text(tomli_w.dumps(data), encoding="utf-8")
    else:
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _configure_unrelated(manager, host_name):
    return manager.configure_server(
        MCPServerConfig(name="unrelated", command="uvx", args=["pkg"]),
        host_name,
        no_backup=True,
    )


@pytest.mark.parametrize(
    "existing_args_key",
    ["args", "arguments"],
    ids=["codex_native", "written_by_hatch_0.8.3"],
)
@integration_test(scope="component")
def test_codex_write_emits_args(existing_args_key, isolated_home):
    """Codex reads stdio arguments from `args` only.

    Codex ignores unknown server keys, so a server written with `arguments`
    starts with no arguments at all. The server being configured must come
    out as `args`, and so must an existing one a buggy release wrote as
    `arguments`.
    """
    config_path = isolated_home / ".codex" / "config.toml"
    config_path.parent.mkdir(parents=True)
    _dump(
        config_path,
        {"mcp_servers": {"existing": {"command": "uvx", existing_args_key: ["a"]}}},
    )

    result = _configure_unrelated(MCPHostConfigurationManager(), "codex")

    assert result.success, result.error_message
    servers = _load(config_path)["mcp_servers"]
    assert servers["existing"] == {"command": "uvx", "args": ["a"]}
    assert servers["unrelated"] == {"command": "uvx", "args": ["pkg"]}
