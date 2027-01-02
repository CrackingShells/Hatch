"""G4: write safety, over a real-shaped host file in every format.

Consumer: everyone whose host files Hatch edits. A write changes only the
entries it targets and keeps every other byte: comments, unknown keys, entries
Hatch cannot decode. It backs the file up first, never writes over a file it
could not parse, and touches nothing when nothing changes or a write fails.

Files under `tests/test_data/guards/g4/<format>/` are shaped after R05
(`__reports__/future_direction/03-ir_spec_v0_host_facts.md`): Claude Code's
`~/.claude.json`, VS Code's `mcp.json`, Codex's and Mistral Vibe's
`config.toml`, OpenCode's `opencode.json`. VS Code's has a BOM and CRLF line
endings. The expected ones are written by hand, never by running Hatch, and
compared byte for byte.
"""

import hashlib
import os
import stat
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple

import pytest

from hatch.ir.types import (
    ArrayAt,
    Batch,
    Entry,
    Failed,
    Layout,
    Location,
    MapAt,
    Refused,
    Unchanged,
    Written,
)

DATA = Path(__file__).resolve().parents[1] / "test_data" / "guards" / "g4"


class Format(NamedTuple):
    """One file format, and the layout its host file uses."""

    data: str
    format: str
    layouts: tuple[Layout, ...]
    unparseable: bytes = b""

    def file(self, name: str) -> bytes:
        if name == "unparseable":
            return self.unparseable
        suffix = "toml" if self.format == "toml" else "json"
        return (DATA / self.data / f"{name}.{suffix}").read_bytes()


FORMATS = [
    Format("json", "json", (MapAt(pointer=("mcpServers",), dialect="cc"),), b'{"a": '),
    Format("jsonc", "jsonc", (MapAt(pointer=("servers",), dialect="vs"),), b"{ /* }"),
    Format(
        "toml_tables",
        "toml",
        (MapAt(pointer=("mcp_servers",), dialect="cx"),),
        b"[mcp_servers.a]\ncommand = npx\n",
    ),
    Format(
        "toml_arrays",
        "toml",
        (ArrayAt(pointer=("mcp_servers",), key_field="name", dialect="mv"),),
        b"[[mcp_servers]\n",
    ),
]

FLAT = MapAt(pointer=("mcp",), dialect="flat")
NATIVE = MapAt(pointer=("mcp", "servers"), dialect="native")
OPENCODE = Format("opencode", "jsonc", (FLAT, NATIVE))


def is_typed(name: str, native: Any, layout: Layout) -> bool:
    """OpenCode's membership rule (R05 opencode, "Layouts and dialects")."""
    return isinstance(native, dict) and native.get("type") in ("local", "remote")


class Row(NamedTuple):
    """One change: the file before, the entries put and removed, the file after.

    `before` and `after` name data files; `None` is no file. A `put` maps a name
    to its native value, in `layout`. `delete` removes the file itself. `meanwhile`
    happens to the file between its reading and its writing.
    """

    outcome: type
    before: str | None
    after: str | None
    put: dict[str, Any] = {}
    remove: tuple[str, ...] = ()
    backup: bool = True
    layout: Layout | None = None
    delete: bool = False
    meanwhile: Callable[[Path], None] = lambda path: None


def link(path: Path) -> None:
    """As a dotfiles repository does. Replacing the link would cut it off."""
    path.symlink_to(path.rename(path.with_name("dotfile")))


CONTEXT7 = {"command": "context7", "args": ["--stdio"], "env": {"LOG": "info"}}
FETCH = {"command": "uvx", "env": {"LOG": "info"}}
TYPED = {"type": "local", "command": ["context7"], "enabled": True}

ROWS = {
    "put_changes_only_its_entry": Row(
        Written, "before", "put", put={"context7": CONTEXT7}
    ),
    "new_entry_goes_last": Row(Written, "before", "add", put={"fetch": FETCH}),
    "removal_closes_its_gap": Row(Written, "before", "remove", remove=("linear",)),
    "no_change_touches_nothing": Row(Unchanged, "before", "before"),
    "no_backup_when_told": Row(
        Written, "before", "put", put={"context7": CONTEXT7}, backup=False
    ),
    "unparseable_file_is_not_written": Row(
        Failed, "unparseable", "unparseable", put={"fetch": FETCH}
    ),
    "nothing_to_hold_makes_no_file": Row(Unchanged, None, None),
    "missing_file_is_created": Row(Written, None, "created", put={"fetch": FETCH}),
}

TOML_ARRAYS_ROWS = {
    "empty_inline_array_takes_an_entry": Row(
        Written, "inline_empty", "inline_empty_add", put={"fetch": FETCH}
    ),
    "removal_from_an_inline_array_closes_its_gap": Row(
        Written, "inline", "inline_remove", remove=("linear",)
    ),
}

TOML_TABLES_ROWS = {
    "new_entry_does_not_capture_the_keys_after_it": Row(
        Written, "dotted", "dotted_add", put={"fetch": FETCH}
    ),
    "linked_file_stays_a_link": Row(
        Written, "before", "put", put={"context7": CONTEXT7}, meanwhile=link
    ),
    "read_only_file_is_not_written": Row(
        Failed,
        "before",
        "before",
        put={"context7": CONTEXT7},
        meanwhile=lambda path: path.chmod(0o440),
    ),
    "failed_write_leaves_no_batch": Row(
        Failed,
        "before",
        "before",
        put={"context7": CONTEXT7},
        meanwhile=lambda path: path.parent.chmod(0o500),
    ),
    "edit_made_since_the_reading_is_kept": Row(
        Failed,
        "before",
        "remove",
        put={"context7": CONTEXT7},
        meanwhile=lambda path: path.write_bytes(FORMATS[2].file("remove")),
    ),
    "deleted_file_is_backed_up": Row(Written, "before", None, delete=True),
    "deleted_file_behind_a_link_leaves_the_link": Row(
        Written, "before", None, delete=True, meanwhile=link
    ),
    "file_edited_since_the_reading_is_not_deleted": Row(
        Failed,
        "before",
        "remove",
        delete=True,
        meanwhile=lambda path: path.write_bytes(FORMATS[2].file("remove")),
    ),
}

OPENCODE_ROWS = {
    "put_keeps_keys_that_are_no_entries": Row(
        Written, "before", "put", put={"context7": TYPED}, layout=FLAT
    ),
    "put_over_a_key_that_is_no_entry_is_refused": Row(
        Refused, "before", "before", put={"timeout": TYPED}, layout=FLAT
    ),
    "same_name_in_the_other_table_is_written": Row(
        Written, "before", "other_table", put={"timeout": TYPED}, layout=NATIVE
    ),
    "put_that_would_not_read_as_an_entry_is_refused": Row(
        Refused, "before", "before", put={"fetch": FETCH}, layout=FLAT
    ),
    "entry_named_like_the_other_table_is_no_table": Row(
        Written, "flat", "flat_remove", remove=("servers",)
    ),
}


def cases():
    tables = [(fmt, ROWS) for fmt in FORMATS]
    tables += [(FORMATS[2], TOML_TABLES_ROWS), (FORMATS[3], TOML_ARRAYS_ROWS)]
    tables += [(OPENCODE, OPENCODE_ROWS)]
    for fmt, rows in tables:
        for name, row in rows.items():
            yield pytest.param(fmt, row, id=f"{fmt.data}-{name}")


def merged(view, row: Row, fmt: Format) -> tuple[Entry[Layout, Any], ...]:
    """The entries the file should hold, merged as the engine merges them."""
    from hatch.ir.write_merge import FileEntries, MergeContext, Put, Remove, merge

    layout = row.layout or fmt.layouts[0]
    # In an array of tables the entry holds its own name
    named = isinstance(layout, ArrayAt)
    batch = [
        Put(name=name, value={"name": name, **native} if named else native)
        for name, native in row.put.items()
    ]
    batch += [Remove(name=name) for name in row.remove]
    source = FileEntries(entries=view.entries, rest=None) if view.exists else "missing"
    result = merge(MergeContext(default_layout=layout, empty_rest=None), source, batch)
    return view.entries if result == "unchanged" else result.entries


@pytest.fixture
def backups_at_replace(tmp_path, monkeypatch):
    """What the backup directory held each time a host file was replaced or deleted."""
    root = tmp_path / "backups"
    seen = []
    replace, unlink = os.replace, os.unlink

    def look(target):
        if root not in Path(target).parents:
            files = [path for path in root.rglob("*") if path.is_file()]
            seen.append({path.name: path.read_bytes() for path in files})

    def watched_replace(source, target, **kwargs):
        look(target)
        return replace(source, target, **kwargs)

    def watched_unlink(target, *, dir_fd=None):
        # With a `dir_fd`, it is the writer that takes its own directory away
        if dir_fd is None:
            look(target)
        return unlink(target, dir_fd=dir_fd)

    monkeypatch.setattr(os, "replace", watched_replace)
    monkeypatch.setattr(os, "unlink", watched_unlink)
    return seen


@pytest.mark.parametrize("fmt, row", list(cases()))
def test_g4_write_safety(fmt, row, tmp_path, backups_at_replace):
    """A write changes its entries, keeps the other bytes, and backs up first."""
    from hatch.files.batch import BatchWriter, read_batch
    from hatch.files.formats import every_key, read_file, render

    root = tmp_path / "backups"
    path = tmp_path / "host" / "config"
    path.parent.mkdir()
    before = fmt.file(row.before) if row.before else None
    if before is not None:
        path.write_bytes(before)
        path.chmod(0o640)
    location = Location(
        path=path,
        format=fmt.format,
        layouts=fmt.layouts,
        default_layout=fmt.layouts[-1],
    )
    batch = BatchWriter(("hatch", "apply"), root=root)

    view = read_file(location, is_typed if fmt is OPENCODE else every_key)
    assert isinstance(view, Failed) is (row.before == "unparseable"), view
    row.meanwhile(path)
    linked = path.is_symlink()
    mode = stat.S_IMODE(path.stat().st_mode) if before is not None else 0o600
    outcome = view
    if row.delete:
        outcome = batch.remove(path, view.data, backup=row.backup)
    elif not isinstance(view, Failed):
        outcome = render(view, merged(view, row, fmt))
    if isinstance(outcome, bytes):
        outcome = batch.write(path, outcome, view.data, backup=row.backup)
    record = batch.close()

    assert type(outcome) is row.outcome, outcome
    assert path.exists() is (row.after is not None)
    if row.after:
        assert path.read_bytes().decode() == fmt.file(row.after).decode()
        assert stat.S_IMODE(path.stat().st_mode) == mode
    assert path.is_symlink() == linked
    if row.outcome is not Written:
        assert record is None and not list(root.glob("*")), "a batch was left behind"
        assert backups_at_replace == []
        return
    assert outcome.path == path
    assert outcome.created is (before is None)
    left = path.read_bytes() if row.after else None
    assert outcome.sha256 == (left and hashlib.sha256(left).hexdigest())
    (held,) = backups_at_replace
    recorded = Batch.model_validate_json(held.pop("batch.json", b"{}"))
    assert recorded.files == (outcome,), "replaced before it was recorded"
    if before is not None and row.backup:
        assert held == {outcome.backup.name: before}, "replaced before its backup"
    else:
        assert outcome.backup is None and not held

    # `restore` undoes the whole command, so the first backup is the one to keep
    again = batch.write(path, b"later", left, backup=row.backup)
    gone = batch.remove(path, b"later", backup=row.backup)
    for later in (again, gone):
        assert (later.backup, later.created) == (outcome.backup, outcome.created)
    assert read_batch(record.id, root=root).files == (gone,)
    assert outcome.backup is None or outcome.backup.read_bytes() == before
