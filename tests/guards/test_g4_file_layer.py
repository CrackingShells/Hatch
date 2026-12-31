"""G4: write safety, over a real-shaped host file in every format.

Consumer: everyone whose host files Hatch edits. A write changes only the
entries it targets and keeps every other byte: comments, unknown keys, entries
Hatch cannot decode. It backs the file up first, never writes over a file it
could not parse, and touches nothing when nothing changes.

Files under `tests/test_data/guards/g4/<format>/` are shaped after R05
(`__reports__/future_direction/03-ir_spec_v0_host_facts.md`): Claude Code's
`~/.claude.json`, VS Code's `mcp.json`, Codex's and Mistral Vibe's
`config.toml`, OpenCode's `opencode.json`. The expected ones are written by
hand, never by running Hatch, and compared byte for byte.
"""

import hashlib
import os
from pathlib import Path
from typing import Any, NamedTuple

import pytest

from hatch.ir.types import (
    ArrayAt,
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
    """One write: the file before, the entries put and removed, the file after.

    `before` and `after` name data files; `None` is no file. A `put` maps a name
    to its native value, in `layout`.
    """

    outcome: type
    before: str | None
    after: str | None
    put: dict[str, Any] = {}
    remove: tuple[str, ...] = ()
    backup: bool = True
    layout: Layout | None = None


CONTEXT7 = {"command": "context7", "args": ["--stdio"], "env": {"LOG": "info"}}
FETCH = {"command": "uvx", "env": {"LOG": "info"}}
TYPED = {"type": "local", "command": ["context7"]}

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
    "missing_file_is_created": Row(Written, None, "created", put={"fetch": FETCH}),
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
}


def cases():
    for fmt in FORMATS:
        for name, row in ROWS.items():
            yield pytest.param(fmt, row, id=f"{fmt.data}-{name}")
    for name, row in OPENCODE_ROWS.items():
        yield pytest.param(OPENCODE, row, id=f"opencode-{name}")


def merged(view, row: Row, fmt: Format) -> list[tuple[str, Layout, Any]]:
    """The entries `write_merge` would ask for: replaced in place, new ones last."""
    layout = row.layout or fmt.layouts[0]
    # In an array of tables the entry holds its own name
    named = isinstance(layout, ArrayAt)
    put = {
        (name, layout): {"name": name, **native} if named else native
        for name, native in row.put.items()
    }
    kept = [
        (e.name, e.layout, put.pop((e.name, e.layout), e.native))
        for e in view.entries
        if e.name not in row.remove
    ]
    return kept + [(name, layout, native) for (name, layout), native in put.items()]


@pytest.fixture
def backups_at_replace(tmp_path, monkeypatch):
    """What the backup directory held each time a file was put over `config`."""
    seen = []
    replace = os.replace

    def watched(source, target, **kwargs):
        if Path(target).name == "config":
            seen.append(
                [
                    p.read_bytes()
                    for p in (tmp_path / "backups").rglob("*")
                    if p.is_file()
                ]
            )
        return replace(source, target, **kwargs)

    monkeypatch.setattr(os, "replace", watched)
    return seen


@pytest.mark.xfail(strict=True, reason="G4 before hatch.files")
@pytest.mark.parametrize("fmt, row", list(cases()))
def test_g4_write_safety(fmt, row, tmp_path, backups_at_replace):
    """A write changes its entries, keeps the other bytes, and backs up first."""
    from hatch.files.batch import BatchWriter, read_batch
    from hatch.files.formats import every_key, read_file, render

    root = tmp_path / "backups"
    path = tmp_path / "config"
    before = fmt.file(row.before) if row.before else None
    if before is not None:
        path.write_bytes(before)
    location = Location(
        path=path,
        format=fmt.format,
        layouts=fmt.layouts,
        default_layout=fmt.layouts[-1],
    )
    batch = BatchWriter(("hatch", "apply"), root=root)

    view = read_file(location, is_typed if fmt is OPENCODE else every_key)
    outcome = view
    if not isinstance(view, Failed):
        outcome = render(view, merged(view, row, fmt))
    if isinstance(outcome, bytes):
        outcome = batch.write(path, outcome, backup=row.backup)
    record = batch.close()

    assert type(outcome) is row.outcome, outcome
    assert path.read_bytes().decode() == fmt.file(row.after).decode()
    if row.outcome is not Written:
        assert record is None and not root.exists(), "a no-op left a batch behind"
        assert backups_at_replace == []
        return
    assert outcome.created is (before is None)
    assert outcome.sha256 == hashlib.sha256(path.read_bytes()).hexdigest()
    assert read_batch(record.id, root=root).files == (outcome,)
    if before is not None and row.backup:
        assert outcome.backup.read_bytes() == before
        assert before in backups_at_replace[0], "replaced before it was backed up"
    else:
        assert outcome.backup is None


@pytest.mark.xfail(strict=True, reason="G4 before hatch.files")
def test_g4_linked_file(tmp_path):
    """A host file linked from a dotfiles repository stays a link.

    `os.replace` on the link would leave a regular file in its place, and the
    repository would silently stop following the host's configuration.
    """
    from hatch.files.batch import BatchWriter

    target = tmp_path / "dotfiles.toml"
    target.write_bytes(b"old\n")
    link = tmp_path / "config"
    link.symlink_to(target)

    outcome = BatchWriter(("hatch",), root=tmp_path / "backups").write(link, b"new\n")

    assert isinstance(outcome, Written), outcome
    assert outcome.path == link
    assert link.is_symlink() and target.read_bytes() == b"new\n"
