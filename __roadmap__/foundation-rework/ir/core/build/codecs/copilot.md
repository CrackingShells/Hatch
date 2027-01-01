# Copilot CLI codec

**Goal**: Copilot CLI entries decode to the IR and encode back through `hatch/codecs/copilot.py`, so Copilot CLI becomes a host (I10), its project file `.mcp.json` is shared with Claude Code's project scope without either losing entries, and its literal `env` values stay literal, and G1's `copilot` rows turn green.
**Pre-conditions**:
- [ ] `codec_registry` done; G1's `copilot` rows expected-fail
- [ ] `kiro` done: its leaf is the pattern, and `hatch/codecs/common.py` is not edited here
**Success Gates**:
- ⬜ G1 passes for `copilot`, fixture rows and generated rows
- ⬜ G1's `copilot` rows were seen red before the codec existed and under the injected bug of step 3 (Progress notes)
- ⬜ PR2 and PR3 are answered in `__reports__/foundation_rework/03-copilot_codec_findings_v0.md`
**References**: [R05 §copilot](../../../../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md#copilot) — locations, entry keys, transport rule, reference syntax, codec-leaf facts, open items; [R01 §Defects](../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — none (a new host); [R03 §Decisions](../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — I10, T12, I6, T11, D6, A3; [R06 §Probes, §Trust boundaries and fixtures, §Host detection, §Shared-concept observations](../../../../../../__reports__/future_direction/05-roadmap_design_v1.md); no strategy today: the check is written from R05's locations

## Step 1: Probe the host
**Goal**: The open items that decide this codec are answered, and the shapes of the PI's real file are known.
**Implementation Logic**:
PR2: answer each open item of R05 §copilot that the codec depends on: whether `mcp-config.json` tolerates comments; whether unknown per-server keys are rejected or ignored; whether `auth` has sub-keys beyond `redirectPort`; `env` null or number handling; the default of `tools` (`["*"]` or none); `command` and `url` together; websocket support. Answer from the installed version, run in a temporary `HOME`, or from the host's docs or source, citing in the companion's form. For each item, the codec implements the behavior or leaves it out, and the report says which and why.

PR3: copy `~/.copilot/mcp-config.json` (or under `$COPILOT_HOME`) and a project `.mcp.json` the PI names to a temporary directory, read-only, and record only key shapes: which keys, layouts and dialects occur, and which keys would ride in the bag. Never a value. No file under the real home is written.

A key two hosts mean the same way, kept in both bags, gets an `observation` report and a line on the reminder "Hatch IR: shared-concept candidates"; the IR types do not change here. Sibling leaves do not edit `__reports__/foundation_rework/README.md`; the level's merge lists the reports.
**Deliverables**: `__reports__/foundation_rework/03-copilot_codec_findings_v0.md`
**Consistency Checks**: every open item of R05 §copilot is answered in the report or named as still open with the codec's choice (expected: PASS)
**Commit**: `report(foundation-rework): answer the Copilot codec's open items`

## Step 2: Add the fixture rows
**Goal**: G1 has real-shaped Copilot CLI rows, written by hand from the companion and PR3.
**Implementation Logic**:
`tests/test_data/codecs/copilot.py` declares `ROWS`; fixture files live in `tests/test_data/codecs/copilot/`, each citing its source in the companion's form. Each row gives the file, the address and layout, and the specs it must decode to, written by hand from R05's entry-keys table, never produced by Hatch. Rows: a wrapped user file; a bare project `.mcp.json`; a `local` and a `stdio` entry (both decode to stdio); an `env` value that is literal text and one written `${NAME}`; `tools`, `timeout`, `oauthClientId`, `oauthScopes` and `auth.redirectPort`; bag keys `oauthPublicClient`, `oauthGrantType` and another `auth.*` key; `tools: ["*"]` (A14).

For each transport, one `Encoding` row has every setting the host holds, with the keys written by hand: a setting written under a key the host only still reads, or never written, passes the generated rows (A14).

The rows stay expected-fail until step 3 adds the module; run them with `--runxfail` and see each fail.
**Deliverables**: `tests/test_data/codecs/copilot.py`: `ROWS`; `tests/test_data/codecs/copilot/`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g1_projection.py -k copilot` (expected: FAIL)
**Commit**: `test(codecs): add Copilot fixture rows from the host facts`

## Step 3: Write the codec
**Goal**: Copilot CLI reads and writes through the IR, and every loss it causes is stated.
**Implementation Logic**:
`hatch/codecs/copilot.py`: `build(platform)` returns the codec. `scopes`: user and project. `locate(address)`: user `$COPILOT_HOME/mcp-config.json`, else `~/.copilot/mcp-config.json` (T12); project `<dir>/.mcp.json`, wrapped or bare as the file already is (wrapped when new): two layouts, `MapAt(("mcpServers",))`, the default, and `MapAt(())`, with an `is_entry` that says `mcpServers` at the root is not a server; with `every_key` a wrapped file would read as one server of that name (A12); with notes on the host's walk-up to the repo root and folder trust (T6); `.github/mcp.json` and `--additional-mcp-config` are not addresses. The project file is the same place as Claude Code's project scope (T11), so the engine sees the collision (I6). `native_name`: unchanged. `FIELDS: Fields` maps each transport, as the host shows it, to its ordered `FieldMap`s from R05's entry keys (A14), each field with its `Syntax` and its printer and parser from `template`: `${NAME}` in `env` and the fields R05 lists; an `env` value without it is literal. Defaults are taken literally, so one holding a reference is text (A12). Transport rule: read `local` and `stdio`, write `stdio`; remote by `url`, as R05 says. Unknown keys decode into `extensions.copilot` and encode back unchanged (D6, R03 A2). `is_available()` written from R05's locations (no strategy exists; R06 §Host detection).

Host facts the codec honours: the user file must be wrapped; `locate` declares it `jsonc`, so comments parse and an edit adds none (A12); the IR-mapped keys go through the field map and the rest stays in the bag.

`tools` uses `names(..., every=None)` (A14). `encode_entry` writes nothing for an unset concept, so if PR2 finds that an absent `tools` is not all tools, `encode` adds `["*"]` itself.

Left alone, outside the entry (D4): session-only configuration (`--additional-mcp-config`); folder trust.

Then inject a parser that reads a bare `env` value `NAME` as `EnvRef(NAME)`, see G1's `copilot` rows go red, revert it, and record it in the Progress notes.
**Deliverables**: `hatch/codecs/copilot.py`: `build`, `CopilotCodec`, `FIELDS`
**Consistency Checks**: `uv run pytest tests/guards/test_g1_projection.py -k copilot` (expected: PASS)
**Commit**: `feat(codecs): read and write Copilot entries through the IR`
