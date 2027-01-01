# Gemini CLI codec

**Goal**: Gemini CLI entries decode to the IR and encode back through `hatch/codecs/gemini.py`, so OAuth is written nested as Gemini reads it, a settings file with comments is never overwritten, and literal `$` text survives Gemini's expansion, and G1's `gemini` rows turn green.
**Pre-conditions**:
- [ ] `codec_registry` done; G1's `gemini` rows expected-fail
- [ ] `kiro` done: its leaf is the pattern, and `hatch/codecs/common.py` is not edited here
**Success Gates**:
- ⬜ G1 passes for `gemini`, fixture rows and generated rows
- ⬜ G1's `gemini` rows were seen red before the codec existed and under the injected bug of step 3 (Progress notes)
- ⬜ PR2 and PR3 are answered in `__reports__/foundation_rework/03-gemini_codec_findings_v0.md`
**References**: [R05 §gemini](../../../../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md#gemini) — locations, entry keys, transport rule, reference syntax, codec-leaf facts, open items; [R01 §Defects](../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — D2, D3, D5 (flat `oauth_*` keys), D6 (overwrite on a parse failure), D13; [R03 §Decisions](../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — I7, T8, T9, T10, I2, D6, A3, I5; [R06 §Probes, §Trust boundaries and fixtures, §Host detection, §Shared-concept observations](../../../../../../__reports__/future_direction/05-roadmap_design_v1.md); `hatch/mcp_host_config/strategies.py` — `GeminiHostStrategy.is_host_available`, ported verbatim

## Step 1: Probe the host
**Goal**: The open items that decide this codec are answered, and the shapes of the PI's real file are known.
**Implementation Logic**:
PR2: answer each open item of R05 §gemini that the codec depends on: the effect of an unknown key inside an entry; the base of a relative `cwd`; which scope wins for a same-named server; the `\$` escape; `includeTools` matching beyond exact names; whether `type: stdio` with `command` behaves like no `type`. Answer from the installed version, run in a temporary `HOME`, or from the host's docs or source, citing in the companion's form. For each item, the codec implements the behavior or leaves it out, and the report says which and why.

PR3: copy `~/.gemini/settings.json` (or under `$GEMINI_CLI_HOME`) and a `.gemini/settings.json` the PI names to a temporary directory, read-only, and record only key shapes: which keys, layouts and dialects occur, and which keys would ride in the bag. Never a value. No file under the real home is written.

A key two hosts mean the same way, kept in both bags, gets an `observation` report and a line on the reminder "Hatch IR: shared-concept candidates"; the IR types do not change here. Sibling leaves do not edit `__reports__/foundation_rework/README.md`; the level's merge lists the reports.
**Deliverables**: `__reports__/foundation_rework/03-gemini_codec_findings_v0.md`
**Consistency Checks**: every open item of R05 §gemini is answered in the report or named as still open with the codec's choice (expected: PASS)
**Commit**: `report(foundation-rework): answer the Gemini codec's open items`

## Step 2: Add the fixture rows
**Goal**: G1 has real-shaped Gemini CLI rows, written by hand from the companion and PR3.
**Implementation Logic**:
`tests/test_data/codecs/gemini.py` declares `ROWS`; fixture files live in `tests/test_data/codecs/gemini/`, each citing its source in the companion's form. Each row gives the file, the address and layout, and the specs it must decode to, written by hand from R05's entry-keys table, never produced by Hatch. Rows: a settings file with comments and non-MCP keys around `mcpServers`; a legacy `httpUrl` entry (decodes as `url` with `http`); an entry with both `httpUrl` and `url`, where neither is lost in silence (A14); `trust: true` (decodes to `AllTools`); `includeTools` and `excludeTools` together; `timeout` (decodes to `tool_ms`); a `tcp` key in the bag; a nested `oauth` block; a literal containing `$` in an expanded field.

For each transport, one `Encoding` row has every setting the host holds, with the keys written by hand: a setting written under a key the host only still reads, or never written, passes the generated rows (A14).

The rows stay expected-fail until step 3 adds the module; run them with `--runxfail` and see each fail.
**Deliverables**: `tests/test_data/codecs/gemini.py`: `ROWS`; `tests/test_data/codecs/gemini/`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g1_projection.py -k gemini` (expected: FAIL)
**Commit**: `test(codecs): add Gemini fixture rows from the host facts`

## Step 3: Write the codec
**Goal**: Gemini CLI reads and writes through the IR, and every loss it causes is stated.
**Implementation Logic**:
`hatch/codecs/gemini.py`: `build(platform)` returns the codec. `scopes`: user and project (system settings are not an address). `locate(address)`: user `$GEMINI_CLI_HOME/.gemini/settings.json`, else `~/.gemini/settings.json`; project `<dir>/.gemini/settings.json`, with a note that workspace settings load only in a trusted folder; table pointer `mcpServers`. `native_name`: unchanged. `FIELDS: Fields` maps each transport, as the host shows it, to its ordered `FieldMap`s from R05's entry keys (A14), each field with its `Syntax` and its printer and parser from `template`: Gemini expands every string, so every field has `${VAR}` and every literal `$` must be escaped or stated as a loss (I5). Its names are ASCII and its `:-` handling its own, so it writes its own `RefSyntax` patterns where the shared ones differ from R05 (A12). Transport rule: stdio when `command`; remote when `url` with `type`; `httpUrl` is read, never written. Unknown keys decode into `extensions.gemini` and encode back unchanged (D6, R03 A2). `is_available()` ported verbatim from `GeminiHostStrategy.is_host_available`, per platform (T5).

Host facts the codec honours: `trust: true` is `auto_approve = AllTools` (I7, T8); `tcp` is a bag key (T9); `timeout` is `tool_ms` and also bounds connect, which is a note (T10); defaults never written; deny wins over `includeTools`.

Left alone, outside the entry (D4): every settings key outside `mcpServers`, the global `mcp` rules included; extension-provided servers.

Then inject a printer that writes a literal `$` without the escape, see G1's `gemini` rows go red, revert it, and record it in the Progress notes.
**Deliverables**: `hatch/codecs/gemini.py`: `build`, `GeminiCodec`, `FIELDS`
**Consistency Checks**: `uv run pytest tests/guards/test_g1_projection.py -k gemini` (expected: PASS)
**Commit**: `feat(codecs): read and write Gemini entries through the IR`
