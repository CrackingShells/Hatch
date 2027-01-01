# LM Studio codec

**Goal**: LM Studio entries decode to the IR and encode back through `hatch/codecs/lmstudio.py`, so the file is found through the home pointer, values holding references are dropped with a stated loss instead of written as text, and no key LM Studio strips is written, and G1's `lmstudio` rows turn green.
**Pre-conditions**:
- [ ] `codec_registry` done; G1's `lmstudio` rows expected-fail
- [ ] `kiro` done: its leaf is the pattern, and `hatch/codecs/common.py` is not edited here
**Success Gates**:
- ⬜ G1 passes for `lmstudio`, fixture rows and generated rows
- ⬜ G1's `lmstudio` rows were seen red before the codec existed and under the injected bug of step 3 (Progress notes)
- ⬜ PR2 and PR3 are answered in `__reports__/foundation_rework/03-lmstudio_codec_findings_v0.md`
**References**: [R05 §lmstudio](../../../../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md#lmstudio) — locations, entry keys, transport rule, reference syntax, codec-leaf facts, open items; [R01 §Defects](../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — D2, D3, D14 (LM Studio's edge paths); [R03 §Decisions](../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — T7, N10, D9, T1, T6; [R06 §Probes, §Trust boundaries and fixtures, §Host detection, §Shared-concept observations](../../../../../../__reports__/future_direction/05-roadmap_design_v1.md); `hatch/mcp_host_config/strategies.py` — `LMStudioHostStrategy.is_host_available`, ported verbatim

## Step 1: Probe the host
**Goal**: The open items that decide this codec are answered, and the shapes of the PI's real file are known.
**Implementation Logic**:
PR2: answer each open item of R05 §lmstudio that the codec depends on: the unit and meaning of `timeout` (startup or tool; seconds or ms), which decides whether it maps to the IR or rides in the bag; whether one bad entry fails the whole file; the `env` merge. Answer from the installed version, run in a temporary `HOME`, or from the host's docs or source, citing in the companion's form. For each item, the codec implements the behavior or leaves it out, and the report says which and why.

PR3: copy `mcp.json` under the root the pointer names to a temporary directory, read-only, and record only key shapes: which keys, layouts and dialects occur, and which keys would ride in the bag. Never a value. No file under the real home is written.

A key two hosts mean the same way, kept in both bags, gets an `observation` report and a line on the reminder "Hatch IR: shared-concept candidates"; the IR types do not change here. Sibling leaves do not edit `__reports__/foundation_rework/README.md`; the level's merge lists the reports.
**Deliverables**: `__reports__/foundation_rework/03-lmstudio_codec_findings_v0.md`
**Consistency Checks**: every open item of R05 §lmstudio is answered in the report or named as still open with the codec's choice (expected: PASS)
**Commit**: `report(foundation-rework): answer the LM Studio codec's open items`

## Step 2: Add the fixture rows
**Goal**: G1 has real-shaped LM Studio rows, written by hand from the companion and PR3.
**Implementation Logic**:
`tests/test_data/codecs/lmstudio.py` declares `ROWS`; fixture files live in `tests/test_data/codecs/lmstudio/`, each citing its source in the companion's form. Each row gives the file, the address and layout, and the specs it must decode to, written by hand from R05's entry-keys table, never produced by Hatch. Rows: a strict JSON file; a stdio entry with `cwd` and `env`; a remote entry with `headers` and `auth` and no `type` (decodes to `protocol = auto`); `timeout` as PR2 decides; no unknown key; a profile entry with `${VAR}` in `env`, which encodes with the value dropped and the loss stated.

For each transport, one `Encoding` row has every setting the host holds, with the keys written by hand: a setting written under a key the host only still reads, or never written, passes the generated rows (A14).

The rows stay expected-fail until step 3 adds the module; run them with `--runxfail` and see each fail.
**Deliverables**: `tests/test_data/codecs/lmstudio.py`: `ROWS`; `tests/test_data/codecs/lmstudio/`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g1_projection.py -k lmstudio` (expected: FAIL)
**Commit**: `test(codecs): add LM Studio fixture rows from the host facts`

## Step 3: Write the codec
**Goal**: LM Studio reads and writes through the IR, and every loss it causes is stated.
**Implementation Logic**:
`hatch/codecs/lmstudio.py`: `build(platform)` returns the codec. `scopes`: user only. `locate(address)`: `<root>/mcp.json`, with `<root>` from `~/.lmstudio-home-pointer`, else `~/.cache/lm-studio` when it exists, else `~/.lmstudio` (T6 allows reading the pointer); table pointer `mcpServers`; strict JSON. `native_name`: unchanged. `FIELDS: Fields` maps each transport, as the host shows it, to its ordered `FieldMap`s from R05's entry keys (A14), each field with its `Syntax` and its printer and parser from `template`: none: an `EnvRef` or `HostRef` in a value drops it as a stated loss (T7, N10). Transport rule: stdio when `command`, remote when `url`, with no `type`; `http` and `sse` encode as `auto` and the label is a stated loss. Unknown keys decode into `extensions.lmstudio` (D6); since the app strips them on its next rewrite, `encode` does not write them and states each as a loss, so G1's generated rows see the loss and the fixture rows hold no unknown key (the app's own files never do). `is_available()` ported verbatim from `LMStudioHostStrategy.is_host_available`, per platform (T5).

Host facts the codec honours: no unknown keys are written, since the app strips them; `cwd` is carried on stdio.

Left alone, outside the entry (D4): the app's other files and settings.

Then inject a printer that writes an `EnvRef` as the literal text `${X}` instead of dropping it, see G1's `lmstudio` rows go red, revert it, and record it in the Progress notes.
**Deliverables**: `hatch/codecs/lmstudio.py`: `build`, `LMStudioCodec`, `FIELDS`
**Consistency Checks**: `uv run pytest tests/guards/test_g1_projection.py -k lmstudio` (expected: PASS)
**Commit**: `feat(codecs): read and write LM Studio entries through the IR`
