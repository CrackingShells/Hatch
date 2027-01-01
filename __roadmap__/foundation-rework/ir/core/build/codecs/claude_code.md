# Claude Code codec

**Goal**: Claude Code entries decode to the IR and encode back through `hatch/codecs/claude_code.py`, so SSE servers stay SSE, untouched fields such as `timeout`, `headersHelper` and `oauth` survive every write, and the local and project scopes are addressable, and G1's `claude_code` rows turn green.
**Pre-conditions**:
- [ ] `codec_registry` done; G1's `claude_code` rows expected-fail
- [ ] `kiro` done: its leaf is the pattern, and `hatch/codecs/common.py` is not edited here
**Success Gates**:
- ⬜ G1 passes for `claude_code`, fixture rows and generated rows
- ⬜ G1's `claude_code` rows were seen red before the codec existed and under the injected bug of step 3 (Progress notes)
- ⬜ PR2 and PR3 are answered in `__reports__/foundation_rework/03-claude_code_codec_findings_v0.md`
**References**: [R05 §claude-code](../../../../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md#claude-code) — locations, entry keys, transport rule, reference syntax, codec-leaf facts, open items; [R01 §Defects](../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — D2, D3, D4 (any URL server written as `type: http`), D13 (one scope; CC also has local); [R03 §Decisions](../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — D1, D9, T1, I6, T11, I8, T6, A3, RD2; R03's recorded limit on CC `args`; [R06 §Probes, §Trust boundaries and fixtures, §Host detection, §Shared-concept observations](../../../../../../__reports__/future_direction/05-roadmap_design_v1.md); `hatch/mcp_host_config/strategies.py` — `ClaudeCodeStrategy.is_host_available`, ported verbatim

## Step 1: Probe the host
**Goal**: The open items that decide this codec are answered, and the shapes of the PI's real file are known.
**Implementation Logic**:
PR2: answer each open item of R05 §claude-code that the codec depends on: whether comments parse in `~/.claude.json` and `.mcp.json`; the `timeout` minimum (1000 in the docs, above 0 in the schema); the name length limit; what an entry with both `command` and `url` does; the meaning of remote `tools`, `toolPermissions` and `request_timeout_ms` (they stay in the bag unless PR2 shows one is a shared concept: R03's candidate "CC remote `tools`"). Answer from the installed version, run in a temporary `HOME`, or from the host's docs or source, citing in the companion's form. For each item, the codec implements the behavior or leaves it out, and the report says which and why.

PR3: copy `~/.claude.json` (its top-level `mcpServers` and the `projects` entries holding `mcpServers`) and a `.mcp.json` the PI names to a temporary directory, read-only, and record only key shapes: which keys, layouts and dialects occur, and which keys would ride in the bag. Never a value. No file under the real home is written.

A key two hosts mean the same way, kept in both bags, gets an `observation` report and a line on the reminder "Hatch IR: shared-concept candidates"; the IR types do not change here. Sibling leaves do not edit `__reports__/foundation_rework/README.md`; the level's merge lists the reports.
**Deliverables**: `__reports__/foundation_rework/03-claude_code_codec_findings_v0.md`
**Consistency Checks**: every open item of R05 §claude-code is answered in the report or named as still open with the codec's choice (expected: PASS)
**Commit**: `report(foundation-rework): answer the Claude Code codec's open items`

## Step 2: Add the fixture rows
**Goal**: G1 has real-shaped Claude Code rows, written by hand from the companion and PR3.
**Implementation Logic**:
`tests/test_data/codecs/claude_code.py` declares `ROWS`; fixture files live in `tests/test_data/codecs/claude_code/`, each citing its source in the companion's form. Each row gives the file, the address and layout, and the specs it must decode to, written by hand from R05's entry-keys table, never produced by Hatch. Rows: a stdio entry with `env` holding `${VAR}` and `${VAR:-default}`; `args` with a default and a literal `$` (R03's limit: no A3 instance for CC `args`, so G1 checks it here); `${CLAUDE_PROJECT_DIR:-.}` reading back as `DirRef(project)` (RD2); a remote entry of each `type` (`http`, `sse`, `ws`) with headers and an `oauth` block whose `scopes` is one space-separated string; a `cwd` key (decoded, and on encode a stated loss); `discoveryCache` on a remote entry; a local-scope entry under `projects["<git root>"]`.

For each transport, one `Encoding` row has every setting the host holds, with the keys written by hand: a setting written under a key the host only still reads, or never written, passes the generated rows (A14).

The rows stay expected-fail until step 3 adds the module; run them with `--runxfail` and see each fail.
**Deliverables**: `tests/test_data/codecs/claude_code.py`: `ROWS`; `tests/test_data/codecs/claude_code/`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g1_projection.py -k claude_code` (expected: FAIL)
**Commit**: `test(codecs): add Claude Code fixture rows from the host facts`

## Step 3: Write the codec
**Goal**: Claude Code reads and writes through the IR, and every loss it causes is stated.
**Implementation Logic**:
`hatch/codecs/claude_code.py`: `build(platform)` returns the codec. `scopes`: user, local and project (managed, plugin and connector servers are outside the closed set, I1). `locate(address)`: user `~/.claude.json` `mcpServers`; local `~/.claude.json` `projects[key].mcpServers`, with the key from R05's local key rule (git root of the directory, else the normalised directory), so `-C repo/sub` addresses the repo; project `<dir>/.mcp.json` `mcpServers`, with a note on the host's walk-up merge (T6). The project file is the same place as Copilot's project scope (T11), so the engine sees the collision (I6). `native_name`: unchanged unless PR2 finds a length limit, which then refuses longer names. `FIELDS: Fields` maps each transport, as the host shows it, to its ordered `FieldMap`s from R05's entry keys (A14), each field with its `Syntax` and its printer and parser from `template`: `${VAR}` and `${VAR:-default}` in `command`, `args`, `env`, `url` and `headers`; `${CLAUDE_PROJECT_DIR}` as the project directory variable. Transport rule: stdio when `command`; remote by `type`, which is always written (a `url` without `type` is skipped by the host); `protocol = auto` is written as `http` and stated (D9, T1). Unknown keys decode into `extensions.claude-code` and encode back unchanged (D6, R03 A2). `is_available()` ported verbatim from `ClaudeCodeStrategy.is_host_available`, per platform (T5).

Host facts the codec honours: `oauth.scopes` is one space-separated string; `cwd` is a stated loss; `ws` has no `oauth`, so OAuth on a `ws` server is a stated loss; `discoveryCache` is remote only.

Left alone, outside the entry (D4): everything in `~/.claude.json` other than `mcpServers` and `projects[p].mcpServers`; managed and plugin servers; claude.ai connectors.

Then inject an encoder that writes a remote entry without `type`, see G1's `claude_code` rows go red, revert it, and record it in the Progress notes.
**Deliverables**: `hatch/codecs/claude_code.py`: `build`, `ClaudeCodeCodec`, `FIELDS`
**Consistency Checks**: `uv run pytest tests/guards/test_g1_projection.py -k claude_code` (expected: PASS)
**Commit**: `feat(codecs): read and write Claude Code entries through the IR`
