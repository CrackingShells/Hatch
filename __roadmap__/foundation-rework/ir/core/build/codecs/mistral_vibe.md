# Mistral Vibe codec

**Goal**: Mistral Vibe entries decode to the IR and encode back through `hatch/codecs/mistral_vibe.py`, so the right file is found through `VIBE_HOME` and the project walk-up, names are rewritten as Vibe rewrites them, and auth is never written in both shapes, and G1's `mistral_vibe` rows turn green.
**Pre-conditions**:
- [ ] `codec_registry` done; G1's `mistral_vibe` rows expected-fail
- [ ] `kiro` done: its leaf is the pattern, and `hatch/codecs/common.py` is not edited here
**Success Gates**:
- ⬜ G1 passes for `mistral_vibe`, fixture rows and generated rows
- ⬜ G1's `mistral_vibe` rows were seen red before the codec existed and under the injected bug of step 3 (Progress notes)
- ⬜ PR2 and PR3 are answered in `__reports__/foundation_rework/03-mistral_vibe_codec_findings_v0.md`
**References**: [R05 §mistral-vibe](../../../../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md#mistral-vibe) — locations, entry keys, transport rule, reference syntax, codec-leaf facts, open items; [R01 §Defects](../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — D2, D3, D13, D14 (project walk-up and `VIBE_HOME`); [R03 §Decisions](../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — I9, T4, M4, T5, I2, T10, A5, P23b, I8, T6; [R06 §Probes, §Trust boundaries and fixtures, §Host detection, §Shared-concept observations](../../../../../../__reports__/future_direction/05-roadmap_design_v1.md); `hatch/mcp_host_config/strategies.py` — `MistralVibeHostStrategy.is_host_available`, ported verbatim

## Step 1: Probe the host
**Goal**: The open items that decide this codec are answered, and the shapes of the PI's real file are known.
**Implementation Logic**:
PR2: answer each open item of R05 §mistral-vibe that the codec depends on: the per-key merge of a same-name entry across layers and whether it keys on the raw or the rewritten name; whether an invalid entry refuses the whole config; whether `VIBE_MCP_SERVERS` sets servers; whether `http` and `streamable-http` differ; which file Vibe's own writer uses for the project scope; plugin-contributed servers. Answer from the installed version, run in a temporary `HOME`, or from the host's docs or source, citing in the companion's form. For each item, the codec implements the behavior or leaves it out, and the report says which and why.

PR3: copy `$VIBE_HOME/config.toml` and a `.vibe/config.toml` the PI names to a temporary directory, read-only, and record only key shapes: which keys, layouts and dialects occur, and which keys would ride in the bag. Never a value. No file under the real home is written.

A key two hosts mean the same way, kept in both bags, gets an `observation` report and a line on the reminder "Hatch IR: shared-concept candidates"; the IR types do not change here. Sibling leaves do not edit `__reports__/foundation_rework/README.md`; the level's merge lists the reports.
**Deliverables**: `__reports__/foundation_rework/03-mistral_vibe_codec_findings_v0.md`
**Consistency Checks**: every open item of R05 §mistral-vibe is answered in the report or named as still open with the codec's choice (expected: PASS)
**Commit**: `report(foundation-rework): answer the Mistral Vibe codec's open items`

## Step 2: Add the fixture rows
**Goal**: G1 has real-shaped Mistral Vibe rows, written by hand from the companion and PR3.
**Implementation Logic**:
`tests/test_data/codecs/mistral_vibe.py` declares `ROWS`; fixture files live in `tests/test_data/codecs/mistral_vibe/`, each citing its source in the companion's form. Each row gives the file, the address and layout, and the specs it must decode to, written by hand from R05's entry-keys table, never produced by Hatch. Rows: a `[[mcp_servers]]` array of tables with other config around it; a stdio entry whose `command` holds arguments to be shell-split; an `http` and a `streamable-http` entry; an `[mcp_servers.auth]` table, and a legacy flat auth entry; timeouts in float seconds; a name with characters outside `[A-Za-z0-9_-]`.

These rows each catch a bug in `common.py` that G1's generated rows miss (A14, seen red on a stand-in codec; a bag key is `extensions.<host>.<key>`, and the encode ones are `Encoding` rows):
- decode, remote: `auth: {headers: {"X-Key": "v"}}` adds no `oauth` block.

For each transport, one `Encoding` row has every setting the host holds, with the keys written by hand: a setting written under a key the host only still reads, or never written, passes the generated rows (A14).

The rows stay expected-fail until step 3 adds the module; run them with `--runxfail` and see each fail.
**Deliverables**: `tests/test_data/codecs/mistral_vibe.py`: `ROWS`; `tests/test_data/codecs/mistral_vibe/`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g1_projection.py -k mistral_vibe` (expected: FAIL)
**Commit**: `test(codecs): add Mistral Vibe fixture rows from the host facts`

## Step 3: Write the codec
**Goal**: Mistral Vibe reads and writes through the IR, and every loss it causes is stated.
**Implementation Logic**:
`hatch/codecs/mistral_vibe.py`: `build(platform)` returns the codec. `scopes`: user and project. `locate(address)`: user `$VIBE_HOME/config.toml`, project `<dir>/.vibe/config.toml` (I8: one file), with notes when a nearer file shadows it on the host's walk-up, when the folder is untrusted, and on `config.d` fragments (T6, D14); TOML array of tables, whose native value holds the entry's own `name`: `encode` writes it, equal to the name the file layer is given, and `decode` keeps it out of the bag (A12). `native_name`: rewritten to `[A-Za-z0-9_-]`, at most 256 characters: a changed name is a stated loss on `name`, and two names that rewrite to one are refused (I9, T4, M4). `FIELDS: Fields` maps each transport, as the host shows it, to its ordered `FieldMap`s from R05's entry keys (A14), each field with its `Syntax` and its printer and parser from `template`: as R05 §mistral-vibe lists them. Transport rule: stdio when `command`; remote `http` and `streamable-http` read as one protocol and written one way; SSE has no Vibe transport, so it follows R05's note as PR2 decides. Unknown keys decode into `extensions.mistral-vibe` and encode back unchanged (D6, R03 A2). `is_available()` ported verbatim from `MistralVibeHostStrategy.is_host_available`, per platform (T5).

Host facts the codec honours: `command` is shell-split by the running platform's splitter, so the codec is built per platform (T5); the `auth` table is current and flat auth is legacy, never both; timeouts are float seconds above 0, defaults not written (I2, T10); two dependencies beyond value and transport are applied by `encode` and stated (R03 A5, P23b): the OAuth one, and that one entry holds one header with a reference, in `api_key_*`. When one server has several such headers, `encode` keeps `Authorization` if it is one of them, else the first by name, and states each other as a loss on its `transport.headers.<NAME>` (A11). That tie-break is between headers of one side only: between the source and the entry Vibe already has, the source wins (M5, Q-020), which is `give_way` below.

More on `auth` and the command (A14): `auth` is static or OAuth, so headers and OAuth exclude each other. When one server has both, OAuth wins and each header is a stated loss. Remove `auth.type` before `decode_entry`, where a reserved key in the block hides an empty OAuth block. Vibe forbids unknown keys in `auth`: one makes the entry `Undecodable`, and such a bag key goes in `refused`. `encode` writes `command` as an array, which Vibe does not split; the platform's splitter serves `decode` only. The rule has `refuse_bag=refuse_null`, since TOML has no null.

`give_way(source, target)` (A15, the default is in `TableCodec`) returns the target's concepts without those that cannot stand beside the source's: its headers with a reference when the source has one under another name, its headers when the source has OAuth, its OAuth when the source has a header. Example: the profile has `X-Key: ${K}`, Vibe's entry `Authorization: ${T}`; `apply` writes `X-Key`, and the plan lists `Authorization` in `changed`. A target header with literal text stays beside the source's header, since Vibe holds both.

Left alone, outside the entry (D4): `config.d` fragments, agent profiles, approval policy, trusted folders, managed and admin config.

Then inject an encoder that writes timeouts in ms instead of seconds, see G1's `mistral_vibe` rows go red, revert it, and record it in the Progress notes.
**Deliverables**: `hatch/codecs/mistral_vibe.py`: `build`, `MistralVibeCodec` (with `give_way`), `FIELDS`
**Consistency Checks**: `uv run pytest tests/guards/test_g1_projection.py -k mistral_vibe` (expected: PASS)
**Commit**: `feat(codecs): read and write Mistral Vibe entries through the IR`
