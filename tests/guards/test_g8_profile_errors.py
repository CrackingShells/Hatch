"""G8: a malformed profile fails to load, with the file, the key and the reason.

Consumer: whoever edits a profile by hand. A mistake Hatch overlooks is a server
applied otherwise than written. One row per error class of R04's error model
(`__reports__/future_direction/04-profile_format_v0.md`); keys and reasons are
written by hand. No reason quotes a value, which may be a secret.
"""

from typing import NamedTuple

import pytest

SECRET = "sk-123"


class Row(NamedTuple):
    """A file, the key its error names, and words its reason holds."""

    text: str
    key: str | None
    reason: str


def entry(lines: str) -> str:
    """A file with a good server, then one of these lines."""
    return f'schema = 1\n[servers.good]\ncommand = "npx"\n[servers."a.b"]\n{lines}\n'


STDIO, REMOTE = 'command = "npx"\n', 'url = "https://x"\n'
AB = 'servers."a.b"'

ERROR_ROWS = {
    "toml_syntax": Row(f"schema = 1\nx = {SECRET}", None, "TOML"),
    "not_utf8": Row("schema = 1 # \udcff", None, "UTF-8"),
    "no_schema": Row('[servers.a]\ncommand = "npx"', "schema", "required"),
    "newer_schema": Row("schema = 2", "schema", "2"),
    "schema_that_never_was": Row("schema = 0", "schema", "0"),
    "schema_is_no_boolean": Row("schema = true", "schema", "integer"),
    "unknown_top_key": Row("schema = 1\n[skills]", "skills", "unknown"),
    "servers_is_no_table": Row("schema = 1\nservers = []", "servers", "table"),
    "server_is_no_table": Row("schema = 1\nservers.a = 1", "servers.a", "table"),
    "unknown_key": Row(entry(STDIO + "comand = 1"), f"{AB}.comand", "unknown"),
    "ir_name_is_no_key": Row(entry(STDIO + 'kind = "stdio"'), f"{AB}.kind", "unknown"),
    "unknown_key_in_a_block": Row(
        entry(STDIO + "tools.denied = []"), f"{AB}.tools.denied", "unknown"
    ),
    "command_and_url": Row(entry(STDIO + REMOTE), AB, "both"),
    "no_command_nor_url": Row(entry("enabled = false"), AB, "neither"),
    "url_without_protocol": Row(entry(REMOTE), f"{AB}.protocol", "required"),
    "unknown_protocol": Row(
        entry(REMOTE + 'protocol = "stdio"'), f"{AB}.protocol", "'sse'"
    ),
    "remote_field_under_command": Row(
        entry(STDIO + "headers = {}"), f"{AB}.headers", "`url`"
    ),
    "stdio_field_under_url": Row(
        entry(REMOTE + 'protocol = "http"\nargs = []'), f"{AB}.args", "`command`"
    ),
    "wrong_type": Row(entry(STDIO + "enabled = 1"), f"{AB}.enabled", "boolean"),
    "wrong_type_in_a_list": Row(
        entry(STDIO + 'tools.auto_approve = ["a", 1]'),
        f"{AB}.tools.auto_approve[1]",
        "string",
    ),
    "tools_are_no_array": Row(
        entry(STDIO + "tools.auto_approve = 3"),
        f"{AB}.tools.auto_approve",
        "should be '*' or an array",
    ),
    "block_is_no_table": Row(
        entry(STDIO + "oauth = 1"), f"{AB}.oauth", "should be a table"
    ),
    "value_is_no_string": Row(entry(STDIO + "env.X = 1"), f"{AB}.env.X", "string"),
    "values_are_no_list": Row(entry(STDIO + 'args = "a"'), f"{AB}.args", "array"),
    "values_are_no_table": Row(entry(STDIO + 'env = "a"'), f"{AB}.env", "table"),
    "lone_dollar": Row(
        entry(STDIO + f'args = ["a", "\\u0061$HOME {SECRET}"]'),
        f"{AB}.args[1]",
        "character 2 ",
    ),
    "stray_dollar_in_a_reference": Row(
        entry(STDIO + 'env.X = "${X:-${Y}}"'), f"{AB}.env.X", "nest"
    ),
    "empty_name": Row(entry(STDIO + 'cwd = "${}"'), f"{AB}.cwd", "empty name"),
    "unclosed_reference": Row(
        entry(STDIO + 'oauth.client_secret = "${X"'),
        f"{AB}.oauth.client_secret",
        "closes",
    ),
    "unknown_directory": Row(
        entry(STDIO + 'env_file = "${dir:x}"'), f"{AB}.env_file", "directory"
    ),
    "unknown_host_in_a_reference": Row(
        entry(STDIO + 'cwd = "${emacs:x}"'), f"{AB}.cwd", "unknown host"
    ),
    "unknown_host_of_a_bag": Row(
        entry(STDIO + "extensions.emacs.a = 1"), f"{AB}.extensions.emacs", "host"
    ),
    "bag_is_no_table": Row(
        entry(STDIO + "extensions.codex = 1"), f"{AB}.extensions.codex", "table"
    ),
    "date_in_a_bag": Row(
        entry(STDIO + 'extensions.codex."x y" = [{d = 2026-01-01}]'),
        f'{AB}.extensions.codex."x y"[0].d',
        "date",
    ),
    "time_in_a_bag": Row(
        entry(STDIO + "extensions.codex.t = 07:32:00"),
        f"{AB}.extensions.codex.t",
        "time",
    ),
    "nan_in_a_bag": Row(
        entry(STDIO + "extensions.codex.n = nan"), f"{AB}.extensions.codex.n", "nan"
    ),
}


@pytest.mark.parametrize("row", ERROR_ROWS.values(), ids=ERROR_ROWS)
def test_g8_load_errors(row: Row, tmp_path) -> None:
    """The load gives an error and no profile, and leaves the file as it was."""
    from hatch.profiles.store import ProfileLoadError, load

    path = tmp_path / "dev.toml"
    data = row.text.encode(errors="surrogateescape")
    path.write_bytes(data)
    error = load(path)

    assert isinstance(error, ProfileLoadError), error
    assert (error.path, error.key) == (path, row.key)
    assert row.reason in error.reason
    assert SECRET not in repr(error)
    assert [*tmp_path.iterdir()] == [path] and path.read_bytes() == data
