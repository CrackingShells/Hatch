# VS Code codec

**Goal**: VS Code entries decode to the IR and encode back through `hatch/codecs/vscode.py`, so a file with comments is never overwritten, the top-level `inputs` and `sandbox` blocks survive, and SSE servers keep their transport, and G1's `vscode` rows turn green.
**Pre-conditions**:
- [ ] `codec_registry` done; G1's `vscode` rows expected-fail
- [ ] `kiro` done: its leaf is the pattern, and `hatch/codecs/common.py` is not edited here
**Success Gates**:
- ⬜ G1 passes for `vscode`, fixture rows and generated rows
- ⬜ G1's `vscode` rows were seen red before the codec existed and under the injected bug of step 3 (Progress notes)
- ⬜ PR2 and PR3 are answered in `__reports__/foundation_rework/03-vscode_codec_findings_v0.md`
**References**: [R05 §vscode](../../../../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md#vscode) — locations, entry keys, transport rule, reference syntax, codec-leaf facts, open items; [R01 §Defects](../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — D2, D3, D6 (overwrite on a parse failure), D7 (editor-managed format), D8 (`inputs` per server); [R03 §Decisions](../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — D6, D22, I10, T5, A3; [R06 §Probes, §Trust boundaries and fixtures, §Host detection, §Shared-concept observations](../../../../../../__reports__/future_direction/05-roadmap_design_v1.md); `hatch/mcp_host_config/strategies.py` — `VSCodeHostStrategy.is_host_available`, ported verbatim

## Step 1: Probe the host
**Goal**: The open items that decide this codec are answered, and the shapes of the PI's real file are known.
**Implementation Logic**:
PR2: answer each open item of R05 §vscode that the codec depends on: the product data folder name per edition (Code, Insiders, VSCodium); the full variable list and `envFile` against `env`; the meaning of `env: null`; whether env keys are resolved; the USER_REMOTE path; how `unix://` and `pipe://` URLs are handled; whether `.vscode/mcp.json` forwarding survives the February 2027 removal. Answer from the installed version, run in a temporary `HOME`, or from the host's docs or source, citing in the companion's form. For each item, the codec implements the behavior or leaves it out, and the report says which and why. For D22, what `oauth.enterpriseManaged` means on this host: if it is the IR's `enterprise_managed`, keep the mapping; if not, the key moves back to `extensions.vscode` and the report says so.

PR3: copy the user `mcp.json` of the default profile and a `.vscode/mcp.json` the PI names to a temporary directory, read-only, and record only key shapes: which keys, layouts and dialects occur, and which keys would ride in the bag. Never a value. No file under the real home is written.

A key two hosts mean the same way, kept in both bags, gets an `observation` report and a line on the reminder "Hatch IR: shared-concept candidates"; the IR types do not change here. Sibling leaves do not edit `__reports__/foundation_rework/README.md`; the level's merge lists the reports.
**Deliverables**: `__reports__/foundation_rework/03-vscode_codec_findings_v0.md`
**Consistency Checks**: every open item of R05 §vscode is answered in the report or named as still open with the codec's choice (expected: PASS)
**Commit**: `report(foundation-rework): answer the VS Code codec's open items`

## Step 2: Add the fixture rows
**Goal**: G1 has real-shaped VS Code rows, written by hand from the companion and PR3.
**Implementation Logic**:
`tests/test_data/codecs/vscode.py` declares `ROWS`; fixture files live in `tests/test_data/codecs/vscode/`, each citing its source in the companion's form. Each row gives the file, the address and layout, and the specs it must decode to, written by hand from R05's entry-keys table, never produced by Hatch. Rows: a JSONC user file with comments, a top-level `inputs` block and a `sandbox` block; a stdio entry with `env` values that are a number and `null`; `${input:x}` and `${env:X}` references; a remote `http` entry with `oauth.enterpriseManaged: true`, and an SSE entry written as `type` plus `transport: sse`; a workspace `.vscode/mcp.json`.

For each transport, one `Encoding` row has every setting the host holds, with the keys written by hand: a setting written under a key the host only still reads, or never written, passes the generated rows (A14).

The rows stay expected-fail until step 3 adds the module; run them with `--runxfail` and see each fail.
**Deliverables**: `tests/test_data/codecs/vscode.py`: `ROWS`; `tests/test_data/codecs/vscode/`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g1_projection.py -k vscode` (expected: FAIL)
**Commit**: `test(codecs): add VS Code fixture rows from the host facts`

## Step 3: Write the codec
**Goal**: VS Code reads and writes through the IR, and every loss it causes is stated.
**Implementation Logic**:
`hatch/codecs/vscode.py`: `build(platform)` returns the codec. `scopes`: user and project. `locate(address)`: user `<userDataDir>/User/mcp.json` per platform (the default profile; other profiles are a note), project `<dir>/.vscode/mcp.json`; table pointer `servers` (I10: VS Code keeps this format until it removes it; Copilot is the `mcpServers` host); the legacy `settings.json` `mcp` key and multi-root workspace files are notes, not addresses. `native_name`: unchanged. `FIELDS: Fields` maps each transport, as the host shows it, to its ordered `FieldMap`s from R05's entry keys (A14), each field with its `Syntax` and its printer and parser from `template`: `${env:VAR}`, `${input:id}` (a `HostRef`), and the workspace folder variable as `DirRef(project)`, in the fields R05 lists. Transport rule: stdio when `command`; remote by `type`; SSE is written as `type` with `transport: sse`, since the loader rewrites `type: sse` to `http`. Unknown keys decode into `extensions.vscode` and encode back unchanged (D6, R03 A2). `is_available()` ported verbatim from `VSCodeHostStrategy.is_host_available`, per platform (T5).

Host facts the codec honours: `env` values may be numbers or null, which decode as R05 says; the top-level `inputs` and `sandbox` blocks are never modelled per server.

Left alone, outside the entry (D4): the top-level `inputs` and `sandbox` blocks; VS Code settings; MCP gallery state.

Then inject an encoder that writes SSE as `type: sse` without `transport`, see G1's `vscode` rows go red, revert it, and record it in the Progress notes.
**Deliverables**: `hatch/codecs/vscode.py`: `build`, `VSCodeCodec`, `FIELDS`
**Consistency Checks**: `uv run pytest tests/guards/test_g1_projection.py -k vscode` (expected: PASS)
**Commit**: `feat(codecs): read and write VS Code entries through the IR`
