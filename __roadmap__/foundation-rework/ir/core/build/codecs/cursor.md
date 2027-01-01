# Cursor codec

**Goal**: Cursor entries decode to the IR and encode back through `hatch/codecs/cursor.py`, so remote entries keep Cursor's untyped shape and `envFile` never lands on a remote entry, and G1's `cursor` rows turn green.
**Pre-conditions**:
- [ ] `codec_registry` done; G1's `cursor` rows expected-fail
- [ ] `kiro` done: its leaf is the pattern, and `hatch/codecs/common.py` is not edited here
**Success Gates**:
- ⬜ G1 passes for `cursor`, fixture rows and generated rows
- ⬜ G1's `cursor` rows were seen red before the codec existed and under the injected bug of step 3 (Progress notes)
- ⬜ PR2 and PR3 are answered in `__reports__/foundation_rework/03-cursor_codec_findings_v0.md`
**References**: [R05 §cursor](../../../../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md#cursor) — locations, entry keys, transport rule, reference syntax, codec-leaf facts, open items; [R01 §Defects](../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — D2, D3, D13; [R03 §Decisions](../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — D9, T1, D6, A3; [R06 §Probes, §Trust boundaries and fixtures, §Host detection, §Shared-concept observations](../../../../../../__reports__/future_direction/05-roadmap_design_v1.md); `hatch/mcp_host_config/strategies.py` — `CursorHostStrategy.is_host_available`, ported verbatim

## Step 1: Probe the host
**Goal**: The open items that decide this codec are answered, and the shapes of the PI's real file are known.
**Implementation Logic**:
PR2: answer each open item of R05 §cursor that the codec depends on: whether a stdio entry needs `type` (R05 calls its table inconsistent); the `type` values a remote entry accepts; `envFile` against `env`; undefined-variable behaviour; unknown-key handling; whether comments parse; the parent-directory lookup. Answer from the installed version, run in a temporary `HOME`, or from the host's docs or source, citing in the companion's form. For each item, the codec implements the behavior or leaves it out, and the report says which and why. If stdio needs `type`, this leaf writes it and adds it to both the source and the expected files of G3's stdio rows (the old CLI, which they still run, copies the source's `type`), whose comment leaves that to this probe.

PR3: copy `~/.cursor/mcp.json` and a `.cursor/mcp.json` the PI names to a temporary directory, read-only, and record only key shapes: which keys, layouts and dialects occur, and which keys would ride in the bag. Never a value. No file under the real home is written.

A key two hosts mean the same way, kept in both bags, gets an `observation` report and a line on the reminder "Hatch IR: shared-concept candidates"; the IR types do not change here. Sibling leaves do not edit `__reports__/foundation_rework/README.md`; the level's merge lists the reports.
**Deliverables**: `__reports__/foundation_rework/03-cursor_codec_findings_v0.md`; if stdio needs `type`, the stdio rows' files in `tests/test_data/guards/g3/` and their comment in `tests/guards/test_g3_cli_workflow.py`
**Consistency Checks**: every open item of R05 §cursor is answered in the report or named as still open with the codec's choice (expected: PASS)
**Commit**: `report(foundation-rework): answer the Cursor codec's open items`

## Step 2: Add the fixture rows
**Goal**: G1 has real-shaped Cursor rows, written by hand from the companion and PR3.
**Implementation Logic**:
`tests/test_data/codecs/cursor.py` declares `ROWS`; fixture files live in `tests/test_data/codecs/cursor/`, each citing its source in the companion's form. Each row gives the file, the address and layout, and the specs it must decode to, written by hand from R05's entry-keys table, never produced by Hatch. Rows: a stdio entry with `env` and `envFile`; a remote entry as `url` and `headers` with no `type` (decodes to `protocol = auto`); an `auth` block with interpolated values; an unknown key in the bag; the project file.

For each transport, one `Encoding` row has every setting the host holds, with the keys written by hand: a setting written under a key the host only still reads, or never written, passes the generated rows (A14).

The rows stay expected-fail until step 3 adds the module; run them with `--runxfail` and see each fail.
**Deliverables**: `tests/test_data/codecs/cursor.py`: `ROWS`; `tests/test_data/codecs/cursor/`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g1_projection.py -k cursor` (expected: FAIL)
**Commit**: `test(codecs): add Cursor fixture rows from the host facts`

## Step 3: Write the codec
**Goal**: Cursor reads and writes through the IR, and every loss it causes is stated.
**Implementation Logic**:
`hatch/codecs/cursor.py`: `build(platform)` returns the codec. `scopes`: user and project. `locate(address)`: user `~/.cursor/mcp.json`, project `<dir>/.cursor/mcp.json`, table pointer `mcpServers`. `native_name`: unchanged. `FIELDS: Fields` maps each transport, as the host shows it, to its ordered `FieldMap`s from R05's entry keys (A14), each field with its `Syntax` and its printer and parser from `template`: `${env:VAR}` and the other variables R05 lists, in `command`, `args`, `env`, `url`, `headers` and `auth`. Transport rule: stdio when `command`; remote when `url`, written with no `type` and decoded to `auto`; `http` and `sse` are never written as `type`, so a labelled protocol is a stated loss. Unknown keys decode into `extensions.cursor` and encode back unchanged (D6, R03 A2). `is_available()` ported verbatim from `CursorHostStrategy.is_host_available`, per platform (T5).

Host facts the codec honours: `envFile` is stdio only.

Left alone, outside the entry (D4): servers registered programmatically and team or cloud servers.

Then inject an encoder that writes `type: http` on a remote entry, see G1's `cursor` rows go red, revert it, and record it in the Progress notes.
**Deliverables**: `hatch/codecs/cursor.py`: `build`, `CursorCodec`, `FIELDS`
**Consistency Checks**: `uv run pytest tests/guards/test_g1_projection.py -k cursor` (expected: PASS)
**Commit**: `feat(codecs): read and write Cursor entries through the IR`
