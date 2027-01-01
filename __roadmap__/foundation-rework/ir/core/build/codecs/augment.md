# Augment codec

**Goal**: Augment entries decode to the IR and encode back through `hatch/codecs/augment.py`, so arguments survive the joined shell string, invalid `type` values are never written, and the local scope is addressable, and G1's `augment` rows turn green.
**Pre-conditions**:
- [ ] `codec_registry` done; G1's `augment` rows expected-fail
- [ ] `kiro` done: its leaf is the pattern, and `hatch/codecs/common.py` is not edited here
**Success Gates**:
- ⬜ G1 passes for `augment`, fixture rows and generated rows
- ⬜ G1's `augment` rows were seen red before the codec existed and under the injected bug of step 3 (Progress notes)
- ⬜ PR2 and PR3 are answered in `__reports__/foundation_rework/03-augment_codec_findings_v0.md`
**References**: [R05 §augment](../../../../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md#augment) — locations, entry keys, transport rule, reference syntax, codec-leaf facts, open items; [R01 §Defects](../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — D2, D3, D13, D14 (Augment's edge paths); [R03 §Decisions](../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — D9, T1, D6, A3, I1; [R06 §Probes, §Trust boundaries and fixtures, §Host detection, §Shared-concept observations](../../../../../../__reports__/future_direction/05-roadmap_design_v1.md); `hatch/mcp_host_config/strategies.py` — `AugmentHostStrategy.is_host_available`, ported verbatim

## Step 1: Probe the host
**Goal**: The open items that decide this codec are answered, and the shapes of the PI's real file are known.
**Implementation Logic**:
PR2: answer each open item of R05 §augment that the codec depends on: `~` expansion (the docs against the bundle); whether `useShellInterpolation` survives; the native Windows user path. Answer from the installed version, run in a temporary `HOME`, or from the host's docs or source, citing in the companion's form. For each item, the codec implements the behavior or leaves it out, and the report says which and why.

PR3: copy `~/.augment/settings.json` and a `.augment/settings.json` or `settings.local.json` the PI names to a temporary directory, read-only, and record only key shapes: which keys, layouts and dialects occur, and which keys would ride in the bag. Never a value. No file under the real home is written.

A key two hosts mean the same way, kept in both bags, gets an `observation` report and a line on the reminder "Hatch IR: shared-concept candidates"; the IR types do not change here. Sibling leaves do not edit `__reports__/foundation_rework/README.md`; the level's merge lists the reports.
**Deliverables**: `__reports__/foundation_rework/03-augment_codec_findings_v0.md`
**Consistency Checks**: every open item of R05 §augment is answered in the report or named as still open with the codec's choice (expected: PASS)
**Commit**: `report(foundation-rework): answer the Augment codec's open items`

## Step 2: Add the fixture rows
**Goal**: G1 has real-shaped Augment rows, written by hand from the companion and PR3.
**Implementation Logic**:
`tests/test_data/codecs/augment.py` declares `ROWS`; fixture files live in `tests/test_data/codecs/augment/`, each citing its source in the companion's form. Each row gives the file, the address and layout, and the specs it must decode to, written by hand from R05's entry-keys table, never produced by Hatch. Rows: a settings file with comments and non-MCP keys; a stdio entry whose arguments need shell quoting (spaces, quotes, `$`); an entry with an inner `name` different from its key (the key wins); a remote `http` and an `sse` entry; a literal holding `${` that needs Augment's escape; the local file.

For each transport, one `Encoding` row has every setting the host holds, with the keys written by hand: a setting written under a key the host only still reads, or never written, passes the generated rows (A14).

The rows stay expected-fail until step 3 adds the module; run them with `--runxfail` and see each fail.
**Deliverables**: `tests/test_data/codecs/augment.py`: `ROWS`; `tests/test_data/codecs/augment/`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g1_projection.py -k augment` (expected: FAIL)
**Commit**: `test(codecs): add Augment fixture rows from the host facts`

## Step 3: Write the codec
**Goal**: Augment reads and writes through the IR, and every loss it causes is stated.
**Implementation Logic**:
`hatch/codecs/augment.py`: `build(platform)` returns the codec. `scopes`: user, project and local. `locate(address)`: user `~/.augment/settings.json` (or the cache directory R05 names), project `<dir>/.augment/settings.json`, local `<dir>/.augment/settings.local.json`; table pointer `mcpServers`. `native_name`: the key; an inner `name` rides in the bag. `FIELDS: Fields` maps each transport, as the host shows it, to its ordered `FieldMap`s from R05's entry keys (A14), each field with its `Syntax` and its printer and parser from `template`: as R05 §augment lists them, with the `\${` escape (`BACKSLASH_ESCAPE`). Augment also unescapes defaults, so the field's `default_ok` refuses a default holding `\${`; `syntax_of` refuses every literal ending in `\`, since a reference after it would read as text: writing one is a stated loss, reading one makes the entry `Undecodable`. This also refuses a value such as `C:\` that no reference follows: the model judges each part alone. It is an accepted limit, not a case to work around (Q-018, A13). Transport rule: stdio when `command`; remote by `type`; `protocol = auto` is written as `http` and stated; `ws` is `Inexpressible`. Unknown keys decode into `extensions.augment` and encode back unchanged (D6, R03 A2). `is_available()` ported verbatim from `AugmentHostStrategy.is_host_available`, per platform (T5).

Host facts the codec honours: arguments are quoted for the shell on write and read back as shell words; write format-preserving edits.

Left alone, outside the entry (D4): every settings key outside `mcpServers`; the managed file; the IDE extensions' storage; the `.gitignore` line the host itself adds for the local file.

Then inject an encoder that joins arguments without shell quoting, see G1's `augment` rows go red, revert it, and record it in the Progress notes.
**Deliverables**: `hatch/codecs/augment.py`: `build`, `AugmentCodec`, `FIELDS`
**Consistency Checks**: `uv run pytest tests/guards/test_g1_projection.py -k augment` (expected: PASS)
**Commit**: `feat(codecs): read and write Augment entries through the IR`
