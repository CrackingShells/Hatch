# OpenCode codec

**Goal**: OpenCode entries decode to the IR and encode back through `hatch/codecs/opencode.py`, so the native layout and the `mcp` object's siblings survive, `.jsonc` files are read and kept, and the native and flat layouts are written as each file already has them, and G1's `opencode` rows turn green.
**Pre-conditions**:
- [ ] `codec_registry` done; G1's `opencode` rows expected-fail
- [ ] `kiro` done: its leaf is the pattern, and `hatch/codecs/common.py` is not edited here
**Success Gates**:
- ⬜ G1 passes for `opencode`, fixture rows and generated rows
- ⬜ G1's `opencode` rows were seen red before the codec existed and under the injected bug of step 3 (Progress notes)
- ⬜ PR2 and PR3 are answered in `__reports__/foundation_rework/03-opencode_codec_findings_v0.md`
**References**: [R05 §opencode](../../../../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md#opencode) — locations, entry keys, transport rule, reference syntax, codec-leaf facts, open items; [R01 §Defects](../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — D2, D3, D6 (overwrite on a parse failure), D9 (flat layout replacing `mcp`), D14 (`.jsonc`); [R03 §Decisions](../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — D11, T3, D6, I2, T10, A3; [R06 §Probes, §Trust boundaries and fixtures, §Host detection, §Shared-concept observations](../../../../../../__reports__/future_direction/05-roadmap_design_v1.md); `hatch/mcp_host_config/strategies.py` — `OpenCodeHostStrategy.is_host_available`, ported verbatim

## Step 1: Probe the host
**Goal**: The open items that decide this codec are answered, and the shapes of the PI's real file are known.
**Implementation Logic**:
PR2: answer each open item of R05 §opencode that the codec depends on: whether one invalid entry drops only that server or the whole document in V2; the V2 environment-variable overrides; how `oauth: false` should be read (an open IR item: it stays in the bag); the remote protocol under V1 and V2. Answer from the installed version, run in a temporary `HOME`, or from the host's docs or source, citing in the companion's form. For each item, the codec implements the behavior or leaves it out, and the report says which and why.

PR3: copy the global `opencode.json` or `opencode.jsonc` and a project file the PI names to a temporary directory, read-only, and record only key shapes: which keys, layouts and dialects occur, and which keys would ride in the bag. Never a value. No file under the real home is written.

A key two hosts mean the same way, kept in both bags, gets an `observation` report and a line on the reminder "Hatch IR: shared-concept candidates"; the IR types do not change here. Sibling leaves do not edit `__reports__/foundation_rework/README.md`; the level's merge lists the reports.
**Deliverables**: `__reports__/foundation_rework/03-opencode_codec_findings_v0.md`
**Consistency Checks**: every open item of R05 §opencode is answered in the report or named as still open with the codec's choice (expected: PASS)
**Commit**: `report(foundation-rework): answer the OpenCode codec's open items`

## Step 2: Add the fixture rows
**Goal**: G1 has real-shaped OpenCode rows, written by hand from the companion and PR3.
**Implementation Logic**:
`tests/test_data/codecs/opencode.py` declares `ROWS`, and `REWRITTEN = {"command[0]": "command", "command[1:]": "command"}`, since no file shows these two keys of `FIELDS` (A16); fixture files live in `tests/test_data/codecs/opencode/`, each citing its source in the companion's form. Each row gives the file, the address and layout, and the specs it must decode to, written by hand from R05's entry-keys table, never produced by Hatch. Rows: a JSONC file with comments; a native entry under `mcp.servers` with `disabled`, the `timeout` object and snake_case oauth; a flat entry under `mcp` with `enabled`, an integer `timeout` and camelCase oauth; a `command` array; `{file:path}` and `{env:VAR}` references; `timeout.catalog` in the bag; `mcp.timeout` beside `mcp.servers`; `oauth: false` in the bag; a flat file whose `mcp` holds `servers` (the native map) and a global `timeout` beside flat entries, where neither is an entry; flat servers named `servers` and `timeout`, entries because their `type` is `local` or `remote`; a flat `{enabled: false}` with no `type`, an entry that is `Undecodable` (the host drops it, R05 §opencode).

These rows each catch a bug in `common.py` that G1's generated rows miss (A14, seen red on a stand-in codec; a bag key is `extensions.<host>.<key>`, and the encode ones are `Encoding` rows):
- encode, remote: a `url` that is the home directory (`DirRef`) is written `{env:HOME}` (`{env:USERPROFILE}` on Windows, the `HOME_VAR` of `common.py`), with its loss stated.
- encode: bag `command: ["x"]` is lost.

For each transport, one `Encoding` row has every setting the host holds, with the keys written by hand: a setting written under a key the host only still reads, or never written, passes the generated rows (A14).

The rows stay expected-fail until step 3 adds the module; run them with `--runxfail` and see each fail.
**Deliverables**: `tests/test_data/codecs/opencode.py`: `ROWS`; `tests/test_data/codecs/opencode/`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g1_projection.py -k opencode` (expected: FAIL)
**Commit**: `test(codecs): add OpenCode fixture rows from the host facts`

## Step 3: Write the codec
**Goal**: OpenCode reads and writes through the IR, and every loss it causes is stated.
**Implementation Logic**:
`hatch/codecs/opencode.py`: `build(platform)` returns the codec. `scopes`: user and project. `locate(address)`: the first existing of `opencode.json`, `opencode.jsonc`, `.opencode/opencode.json`, `.opencode/opencode.jsonc` under `<dir>` (project) or under `$XDG_CONFIG_HOME/opencode`, default `~/.config/opencode` on every platform (user), else `opencode.json` there, as the host's own writer does (T6); a note on V1 and V2 (D11); layouts native `mcp.servers` and flat `mcp`. `native_name`: unchanged. `FIELDS: Fields` maps each transport, as the host shows it, to its ordered `FieldMap`s from R05's entry keys (A14), each text field with its `Spelling` from `hatch/codecs/common.py`: `{env:VAR}` and `{file:path}` (a `HostRef`). Transport rule: `type: local` with a `command` array; `type: remote` with `url`; the remote protocol as PR2 decides. Unknown keys decode into `extensions.opencode` and encode back unchanged (D6, R03 A2). `is_available()` ported verbatim from `OpenCodeHostStrategy.is_host_available`, per platform (T5). `is_entry` (T3, A9): every key, except `servers` and `timeout` in the flat layout when their value is not a table whose `type` is `local` or `remote`. Any other untyped or wrongly typed value is an entry that decodes to `Undecodable`, so it is shown, and a same-name write replaces it (D16). `carriage` comes from `carriage_of` and knows no layout (R03 A5): that one flat integer cannot hold two different timeouts is a loss `encode` states, as P23b has it for other hosts.

Host facts the codec honours: the `command` array joins `command` and `args`, split back on read; `disabled` is written in native entries and `enabled` in flat ones; a native entry takes the `timeout` object and snake_case oauth, a flat entry the integer `timeout` and camelCase oauth (T3); `oauth.scopes` is one space-separated string; `timeout.catalog` rides in the bag, defaults never written (T10); a new entry takes the file's layout and an empty file gets native, through `write_merge` (D11, T3); only the entry is edited, never the whole `mcp` object.

On `common.py` (A14): `FIELDS` is the native layout's table, which `carriage` uses, and the flat table is `FLAT_FIELDS`. The codec rewrites `command` to the keys `command[0]` and `command[1:]` before `decode_entry` and back after `encode_entry`, never to `args`, which a file may hold as an unknown key; `command` is in `reserved`. In the flat layout one integer sets both timeouts, so unless `startup_ms` equals `tool_ms` both are refused: writing one would also set the other. There `encode` also states every loss the native `carriage` does not know.

Left alone, outside the entry (D4): every key outside the entries, `mcp.timeout` included; managed and remote well-known config.

Then inject an encoder that writes `args` beside a native `command` instead of joining them into the array, see G1's `opencode` rows go red, revert it, and record it in the Progress notes.
**Deliverables**: `hatch/codecs/opencode.py`: `build`, `OpenCodeCodec`, `FIELDS`, `FLAT_FIELDS`
**Consistency Checks**: `uv run pytest tests/guards/test_g1_projection.py -k opencode` (expected: PASS)
**Commit**: `feat(codecs): read and write OpenCode entries through the IR`
