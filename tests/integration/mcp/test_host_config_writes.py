"""Guards on what a write leaves in a host's configuration file.

A write rewrites the host's whole server table, so every entry the operation
does not target must come back exactly as it was read, whether or not Hatch
could decode it or models all its fields, and each server Hatch does write
must come out in the field names the host itself reads.

Hosts are generated from the fixture registry: adding a host to
canonical_configs.json adds it here.
"""

import json
import re
import tomllib
from pathlib import Path

import pytest
import tomli_w

import hatch.mcp_host_config.strategies  # noqa: F401  (registers strategies)
from hatch.mcp_host_config.host_management import MCPHostConfigurationManager
from hatch.mcp_host_config.models import MCPHostType, MCPServerConfig
from tests.test_data.mcp_adapters.host_registry import HostRegistry

try:
    from wobble.decorators import integration_test
except ImportError:

    def integration_test(scope="component"):
        def decorator(func):
            return func

        return decorator


FIXTURES_PATH = (
    Path(__file__).resolve().parents[2]
    / "test_data"
    / "mcp_adapters"
    / "canonical_configs.json"
)
ALL_HOSTS = HostRegistry(FIXTURES_PATH).all_hosts()

# An entry a user wrote by hand: valid for neither transport, so Hatch cannot
# decode it into an MCPServerConfig.
UNDECODABLE = {"type": "stdio", "comment": "hand-written, command still to add"}

# A key no host field set models: Hatch decodes the entry carrying it, but its
# adapters would filter the key out if they re-serialized that entry.
UNMODELLED = {"unmodelled_setting": {"kept": True}}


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


def _raw_entry(strategy, name: str):
    """Return the raw entry called `name` in the host's file, or None."""
    table = _load(strategy.get_config_path()).get(strategy.get_config_key())
    if isinstance(table, list):  # Mistral Vibe: [[mcp_servers]] with a name key
        matches = [
            {k: v for k, v in entry.items() if k != "name"}
            for entry in table
            if entry.get("name") == name
        ]
        assert len(matches) <= 1, f"{len(matches)} entries named {name!r}"
        return matches[0] if matches else None
    return table.get(name)


def _seed(host, manager):
    """Write a server through Hatch, then hand-edit the file as a user would.

    Leaves three entries: `decoded` as Hatch wrote it, `annotated` (a copy of
    it plus an unmodelled key) and `handwritten` (undecodable). Returns the
    strategy and the raw entries the user wrote by hand.
    """
    strategy = manager.host_registry.get_strategy(MCPHostType(host.host_name))
    seeded = manager.configure_server(
        host.load_config().model_copy(update={"name": "decoded"}),
        host.host_name,
        no_backup=True,
    )
    assert seeded.success, seeded.error_message

    path = strategy.get_config_path()
    data = _load(path)
    table = data[strategy.get_config_key()]
    hand_written = {
        "annotated": {**_raw_entry(strategy, "decoded"), **UNMODELLED},
        "handwritten": dict(UNDECODABLE),
    }
    for name, entry in hand_written.items():
        if isinstance(table, list):
            table.append({"name": name, **entry})
        else:
            table[name] = entry
    _dump(path, data)
    return strategy, hand_written


def _configure_unrelated(manager, host_name):
    return manager.configure_server(
        MCPServerConfig(name="unrelated", command="uvx", args=["pkg"]),
        host_name,
        no_backup=True,
    )


def _remove_decoded(manager, host_name):
    return manager.remove_server("decoded", host_name, no_backup=True)


@pytest.mark.parametrize(
    "operation, target, target_present",
    [(_configure_unrelated, "unrelated", True), (_remove_decoded, "decoded", False)],
    ids=["configure", "remove"],
)
@pytest.mark.parametrize("host", ALL_HOSTS, ids=lambda h: h.host_name)
@integration_test(scope="component")
def test_write_keeps_untargeted_entries_as_read(
    host, operation, target, target_present, isolated_home
):
    """Entries the operation does not target come back exactly as read."""
    manager = MCPHostConfigurationManager()
    strategy, hand_written = _seed(host, manager)

    result = operation(manager, host.host_name)

    assert result.success, result.error_message
    assert (_raw_entry(strategy, target) is not None) == target_present
    after = {name: _raw_entry(strategy, name) for name in hand_written}
    assert (
        after == hand_written
    ), f"{host.host_name}: a write dropped or altered an entry it did not target"


@pytest.mark.parametrize("host", ALL_HOSTS, ids=lambda h: h.host_name)
@integration_test(scope="component")
def test_configure_replaces_undecodable_entry_of_same_name(host, isolated_home):
    """Configuring a server under an undecodable entry's name replaces it."""
    manager = MCPHostConfigurationManager()
    strategy, _ = _seed(host, manager)

    result = manager.configure_server(
        host.load_config().model_copy(update={"name": "handwritten"}),
        host.host_name,
        no_backup=True,
    )

    assert result.success, result.error_message
    assert _raw_entry(strategy, "handwritten") == _raw_entry(strategy, "decoded"), (
        f"{host.host_name}: the targeted server was not written over the "
        f"undecodable entry of the same name"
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


# Hosts whose config file the host itself parses as JSON with comments.
JSONC_HOSTS = [h for h in ALL_HOSTS if h.host_name in {"vscode", "gemini", "opencode"}]

# Comments of both styles, comment markers inside strings, trailing commas.
JSONC_COMMENTS = ["// user preferences", "/* kept since 2025 */", "// last"]
JSONC_SETTINGS = {
    "theme": "dark",
    "docs": "https://example.com/a//b /* not a comment */",
    "list": [1, 2],
}
JSONC_TEMPLATE = """{
  // user preferences
  "theme": "dark", /* kept since 2025 */
  "docs": "https://example.com/a//b /* not a comment */",
  "list": [1, 2,],%s
  // last
}
"""


def _read_back_jsonc(path: Path) -> dict:
    """Parse the written file whether or not the write kept the comments.

    Strips only this test's own comments and trailing commas, which it knows
    to sit outside strings, so it relies on no parser under test.
    """
    text = path.read_text(encoding="utf-8")
    for comment in JSONC_COMMENTS:
        text = text.replace(comment, "")
    return json.loads(re.sub(r",\s*([}\]])", r"\1", text))


@pytest.mark.parametrize(
    "has_server_table", [True, False], ids=["with_table", "without_table"]
)
@pytest.mark.parametrize("host", JSONC_HOSTS, ids=lambda h: h.host_name)
@integration_test(scope="component")
def test_write_keeps_commented_file_intact(host, has_server_table, isolated_home):
    """A file with comments and trailing commas keeps its settings and comments.

    These hosts accept such files, so failing to parse one is no reason to
    rebuild it from the server table alone, nor to drop the user's comments.
    """
    manager = MCPHostConfigurationManager()
    strategy = manager.host_registry.get_strategy(MCPHostType(host.host_name))
    path = strategy.get_config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    table = f'\n  "{strategy.get_config_key()}": {{}},' if has_server_table else ""
    path.write_text(JSONC_TEMPLATE % table, encoding="utf-8")

    result = _configure_unrelated(manager, host.host_name)

    assert result.success, result.error_message
    written = _read_back_jsonc(path)
    assert {
        k: written.get(k) for k in JSONC_SETTINGS
    } == JSONC_SETTINGS, (
        f"{host.host_name}: a write dropped settings from a commented file"
    )
    assert "unrelated" in written[strategy.get_config_key()]
    text = path.read_text(encoding="utf-8")
    assert [
        c for c in JSONC_COMMENTS if c not in text
    ] == [], f"{host.host_name}: a write dropped the file's comments"
