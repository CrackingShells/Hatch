# Claude Desktop codec

**Goal**: Claude Desktop entries decode to the IR and encode back through `hatch/codecs/claude_desktop.py`, so remote servers are refused as inexpressible instead of written as keys Claude Desktop ignores, and the app's own keys in the file are never touched, and G1's `claude_desktop` rows turn green.
**Pre-conditions**:
- [ ] `codec_registry` done; G1's `claude_desktop` rows expected-fail
- [ ] `kiro` done: its leaf is the pattern, and `hatch/codecs/common.py` is not edited here
**Success Gates**:
- ⬜ G1 passes for `claude_desktop`, fixture rows and generated rows
- ⬜ G1's `claude_desktop` rows were seen red before the codec existed and under the injected bug of step 3 (Progress notes)
- ⬜ PR2 and PR3 are answered in `__reports__/foundation_rework/03-claude_desktop_codec_findings_v0.md`
**References**: [R05 §claude-desktop](../../../../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md#claude-desktop) — locations, entry keys, transport rule, reference syntax, codec-leaf facts, open items; [R01 §Defects](../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — D2, D3, D4, D12 (remote keys written that the app ignores); [R03 §Decisions](../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — D6, D15, T7, N10, D4; [R06 §Probes, §Trust boundaries and fixtures, §Host detection, §Shared-concept observations](../../../../../../__reports__/future_direction/05-roadmap_design_v1.md); `hatch/mcp_host_config/strategies.py` — `ClaudeDesktopStrategy.is_host_available`, ported verbatim

## Step 1: Probe the host
**Goal**: The open items that decide this codec are answered, and the shapes of the PI's real file are known.
**Implementation Logic**:
PR2: answer each open item of R05 §claude-desktop that the codec depends on: whether comments parse in the file; whether any key besides `command`, `args`, `env` and `extensionId` is honoured; the first-party statement on remote entries. Answer from the installed version, run in a temporary `HOME`, or from the host's docs or source, citing in the companion's form. For each item, the codec implements the behavior or leaves it out, and the report says which and why.

PR3: copy `claude_desktop_config.json` from the platform's application-support directory to a temporary directory, read-only, and record only key shapes: which keys, layouts and dialects occur, and which keys would ride in the bag. Never a value. No file under the real home is written.

A key two hosts mean the same way, kept in both bags, gets an `observation` report and a line on the reminder "Hatch IR: shared-concept candidates"; the IR types do not change here. Sibling leaves do not edit `__reports__/foundation_rework/README.md`; the level's merge lists the reports.
**Deliverables**: `__reports__/foundation_rework/03-claude_desktop_codec_findings_v0.md`
**Consistency Checks**: every open item of R05 §claude-desktop is answered in the report or named as still open with the codec's choice (expected: PASS)
**Commit**: `report(foundation-rework): answer the Claude Desktop codec's open items`

## Step 2: Add the fixture rows
**Goal**: G1 has real-shaped Claude Desktop rows, written by hand from the companion and PR3.
**Implementation Logic**:
`tests/test_data/codecs/claude_desktop.py` declares `ROWS`; fixture files live in `tests/test_data/codecs/claude_desktop/`, each citing its source in the companion's form. Each row gives the file, the address and layout, and the specs it must decode to, written by hand from R05's entry-keys table, never produced by Hatch. Rows: a stdio entry with `env`; an entry with `extensionId` (kept, in the bag); a file with `preferences` and `coworkUserFilesPath` around `mcpServers`; a profile entry with `${VAR}` in `env`, which encodes with the value dropped and the loss stated (N10); a remote spec, which encodes to `Inexpressible`.

For each transport, one `Encoding` row has every setting the host holds, with the keys written by hand: a setting written under a key the host only still reads, or never written, passes the generated rows (A14).

The rows stay expected-fail until step 3 adds the module; run them with `--runxfail` and see each fail.
**Deliverables**: `tests/test_data/codecs/claude_desktop.py`: `ROWS`; `tests/test_data/codecs/claude_desktop/`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g1_projection.py -k claude_desktop` (expected: FAIL)
**Commit**: `test(codecs): add Claude Desktop fixture rows from the host facts`

## Step 3: Write the codec
**Goal**: Claude Desktop reads and writes through the IR, and every loss it causes is stated.
**Implementation Logic**:
`hatch/codecs/claude_desktop.py`: `build(platform)` returns the codec. `scopes`: user only. `locate(address)`: macOS `~/Library/Application Support/Claude/claude_desktop_config.json`, Windows `%APPDATA%\Claude\claude_desktop_config.json`, per platform (T5); table pointer `mcpServers`; a note that the app must be restarted. `native_name`: unchanged. `FIELDS: Fields` maps each transport, as the host shows it, to its ordered `FieldMap`s from R05's entry keys (A14), each field with its `Syntax` and its printer and parser from `template`: none: Claude Desktop has no reference syntax, so a value holding a reference is dropped as a stated loss (T7, N10). Transport rule: stdio only; a remote spec is `Inexpressible`. Unknown keys decode into `extensions.claude-desktop` and encode back unchanged (D6, R03 A2). `is_available()` ported verbatim from `ClaudeDesktopStrategy.is_host_available`, per platform (T5).

Host facts the codec honours: write only `command`, `args`, `env`, and keep `extensionId`.

Left alone, outside the entry (D4): `preferences`, `coworkUserFilesPath`, and the enterprise policy keys (`isDesktopExtensionEnabled`, `allowedMcpServers`, `deniedMcpServers`, the Desktop `managedMcpServers`).

Then inject an encoder that writes a remote spec as `url` and `headers` instead of returning `Inexpressible`, see G1's `claude_desktop` rows go red, revert it, and record it in the Progress notes.
**Deliverables**: `hatch/codecs/claude_desktop.py`: `build`, `ClaudeDesktopCodec`, `FIELDS`
**Consistency Checks**: `uv run pytest tests/guards/test_g1_projection.py -k claude_desktop` (expected: PASS)
**Commit**: `feat(codecs): read and write Claude Desktop entries through the IR`
