# File layer

**Goal**: Hatch reads entries from JSON, JSONC and TOML host files and writes them back with a backup first, an atomic replace, the rest of the file kept byte for byte, and a batch record restore can trust.
**Pre-conditions**:
- [x] `canonical_ir` done
**Success Gates**:
- ✅ G4 passes over JSON, JSONC, TOML tables and TOML arrays of tables
- ✅ G4 was seen red on an unparseable file and under an injected backup-on-no-op (Progress notes)
- ✅ Each batch writes a record holding `Written(path, backup, sha256, created)` per file, and the old suite still passes after `jsonc.py` moves
**References**: [R01 §Constraints](../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — Inv 5, Inv 6, formats (item 9: JSONC must be parsed, not refused); [R03 §Error model](../../../../__reports__/future_direction/03-ir_spec_v0.md) — `Failed`; [R04 §Decisions](../../../../__reports__/future_direction/04-profile_format_v0.md) — N7; [R06 §Guards, §The restore check, §Module and data layout](../../../../__reports__/future_direction/05-roadmap_design_v1.md) — G4, the per-file hash, `~/.hatch/backups/<batch-id>/`

## Step 1: Write G4 before the code
**Goal**: Write safety has a guard over real-shaped files in every format, failing until the file layer exists.
**Implementation Logic**:
`tests/guards/test_g4_file_layer.py`, marked `xfail(strict=True, reason="G4 before hatch.files")`, parameterized over the four formats. Each has a real-shaped host file from `tests/test_data/guards/g4/` that holds:
- comments (JSONC), unknown top-level keys and an entry Hatch cannot decode;
- other config around the server table (a Codex `config.toml` with non-MCP tables; a Mistral Vibe file with `[[mcp_servers]]`).

Rows, their expected bytes written by hand:
- putting one entry changes only that entry's span, and the rest of the file is byte-identical;
- removing one closes its gap;
- a backup of the previous bytes exists before the replace;
- an unparseable file returns `Failed` and is not written;
- a write whose bytes equal the file's touches nothing and takes no backup;
- `--no-backup` over an existing file writes with no backup and records `backup=None`, `created=False`;
- a write to a missing file records `backup=None`, `created=True`;
- a file whose server table also holds keys that are not servers (the shape of OpenCode's flat `mcp`, with `servers` and `timeout` beside flat entries), with a membership test written in the row that makes only the servers entries:
  - a put leaves the other keys byte-identical;
  - a put named like one of them in the same table is `Refused` and writes nothing;
  - a put of that name in the other layout's table (`mcp.servers.timeout` beside `mcp.timeout`) is written.
**Deliverables**: `tests/guards/test_g4_file_layer.py`: `FORMATS`, `test_g4_write_safety`; `tests/test_data/guards/g4/`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g4_file_layer.py` (expected: FAIL)
**Commit**: `test(files): guard write safety over every host format`

## Step 2: Read and splice JSON and JSONC
**Goal**: JSON and JSONC entries are read with their spans and written back by splicing, so comments and untouched entries keep their bytes.
**Implementation Logic**:
Move `hatch/mcp_host_config/jsonc.py` to `hatch/files/jsonc.py` (`git mv`) and change the old strategies' import to the new place; the old suite must stay green. Extend the 0.8.4 scanner to give each entry's span inside the server table, so comments beside untouched entries survive (R01 item 9). `hatch/files/formats.py`: `read_file(location, is_entry=every_key) -> FileView | Failed`, the `Location` holding the path, format and layouts (entries as `(name, layout, native value)` tuples, the form `write_merge` and `render` take, never changed in place because the view keeps the parsed document, spans staying inside `render` (A12); `non_entries`, per layout the names its table holds that are not entries; `data`, the file's bytes; `exists`), and `render(view, entries) -> bytes | Refused`. `entries` is plain data: every entry the file should hold, in order, as `(name, layout, native value)` tuples. An entry of the view that is missing from it is removed, one with the same layout and value (`equal_as_json` of `hatch/ir/types.py`, never `==`) keeps its bytes, and only changed or new ones are rendered, in the file's indentation, and spliced in; the rest comes from the view. The engine passes the entries `write_merge` returns, so neither sibling imports the other. A missing file is not a `Failed`, which is a file that does not parse or a write that failed (R03): `read_file` returns a `FileView` with `exists=False` and no entries, which the engine gives `write_merge` as missing, and `render` makes the new file from it.

Which keys of a server table are entries is the host's fact (T3), so `is_entry(name, native, layout) -> bool` is a plain callable here and a codec's `is_entry` later (`codec_registry` adds it to `Codec`); `every_key`, the default, says yes to all. A key that is not an entry belongs to the rest: it keeps its bytes. The engine reads `non_entries` to skip a new entry of such a name while planning; as the last defence, `render` refuses the file when a new entry has the name of a non-entry key in the same table, instead of overwriting it or writing the key twice. A key that is an entry of one layout is not read as another layout's table (a flat server named `servers`, R05 §opencode).
**Deliverables**: `hatch/files/__init__.py`; `hatch/files/jsonc.py` (moved); `hatch/files/formats.py`: `FileView`, `every_key`, `read_file`, `render`; `hatch/mcp_host_config/strategies.py` (import line only)
**Consistency Checks**: `uv run pytest -q` passes (old suite after the move; this step's splice confirms) (expected: PASS)
**Commit**: `feat(files): read and splice JSON and JSONC entries`

## Step 3: Read and splice TOML
**Goal**: TOML tables (`[mcp_servers.x]`, Codex) and arrays of tables (`[[mcp_servers]]`, Mistral Vibe) are read and spliced the same way.
**Implementation Logic**:
In `hatch/files/formats.py`, `read_file` and `render` dispatch on `Location.format` and on the layout, `MapAt` for tables and `ArrayAt` for arrays of tables; no TOML class repeats them. A TOML span scanner: `tomllib` parses for values; a scanner finds each entry's header and the extent of its sub-tables (`[mcp_servers.x.env]`) so a changed entry is replaced in place and the rest of the file, comments included, keeps its bytes. New entries are rendered with `tomli-w` and appended after the last entry of the table. A comment above a header stays outside the entry. Dotted keys inside an inline table are read, and a change to such a table is `Refused` (A12). No new dependency (R01: runtime dependencies end at `pydantic` and `tomli-w`).
**Deliverables**: `hatch/files/formats.py`: TOML in `read_file` and `render`; `hatch/files/toml.py`: the scanner
**Consistency Checks**: `uv run pytest -q` passes (this step's splice confirms; G4 stays marked until step 4 adds backups) (expected: PASS)
**Commit**: `feat(files): read and splice TOML tables and arrays`

## Step 4: Write atomically with backups and batch records
**Goal**: Every write of one command shares a batch whose record lets restore put each file back and detect later edits.
**Implementation Logic**:
`hatch/files/batch.py`: `BatchWriter(argv, root=~/.hatch/backups)` opens a batch with an id and start time; `write(path, data, before, backup=True) -> Written | Unchanged | Failed`, `before` being the bytes the edit was made from (`None` for a missing file): equal bytes give `Unchanged` (no file touched, no backup), and a file that no longer holds `before` gives `Failed`, so an edit made meanwhile is not lost (A12); otherwise copy the current file into `<root>/<batch-id>/` (when it exists and backups are on), write a temporary file beside the target and `os.replace` it, keep the target's mode, create new files with mode 0600 (N7; host files too, since they can hold secrets), and record `Written(path, backup, sha256, created)` with the hash of the bytes written, before each replace, so a killed command leaves a record of all it touched (A12). `created: bool`, a required field this step adds to `Written` in `hatch/ir/types.py`, is true when no file was at the path before the write; its validator refuses a created file with a backup. So `backup=None` alone no longer means two things: with `created` the state before was no file, without it the user passed `--no-backup` (A9). `batch.json` holds argv, start time and files; `close()` returns the `Batch`, or `None` when nothing was written. `read_batch(id)` and `list_batches()` for restore and `backups list`. Remove G4's marker.
**Deliverables**: `hatch/files/batch.py`: `BatchWriter`, `read_batch`, `list_batches`, `BACKUP_ROOT`; `hatch/ir/types.py`: `Written.created` (the sibling `move` does not edit this file)
**Consistency Checks**: `uv run pytest tests/guards/test_g4_file_layer.py` and `uv run pytest -q` (expected: PASS)
**Commit**: `feat(files): write atomically with backups in batches`
