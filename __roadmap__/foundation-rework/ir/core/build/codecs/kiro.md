# Kiro codec

**Goal**: Kiro entries decode to the IR and encode back through `hatch/codecs/kiro.py`, so a server disabled on Kiro stays disabled on every host and Kiro's denied tools reach every host that can deny tools (the verified F1 bug), and G1's `kiro` rows turn green.
**Pre-conditions**:
- [ ] `codec_registry` done; G1's `kiro` rows expected-fail
**Success Gates**:
- ⬜ G1 passes for `kiro`, fixture rows and generated rows
- ⬜ G1's `kiro` rows were seen red before the codec existed and under the injected bug of step 3 (Progress notes)
- ⬜ PR2 and PR3 are answered in `__reports__/foundation_rework/03-kiro_codec_findings_v0.md`
**References**: [R05 §kiro](../../../../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md#kiro) — locations, entry keys, transport rule, reference syntax, codec-leaf facts, open items; [R01 §Defects](../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — F1 (synonyms dropped: Kiro `disabled: true` arrives enabled on Codex and OpenCode, `disabledTools` lost), D2, D3, D13; [R03 §Decisions](../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — D6, D9, D22, I2, T10, A3, F1; [R06 §Probes, §Trust boundaries and fixtures, §Host detection, §Shared-concept observations](../../../../../../__reports__/future_direction/05-roadmap_design_v1.md); `hatch/mcp_host_config/strategies.py` — `KiroHostStrategy.is_host_available`, ported verbatim

## Step 1: Probe the host
**Goal**: The open items that decide this codec are answered, and the shapes of the PI's real file are known.
**Implementation Logic**:
PR2: answer each open item of R05 §kiro that the codec depends on: unknown-key handling and name constraints; whether `${VAR}` expands outside `env` and `headers` (in `command`, `args`, `url`), with defaults, escapes and undefined variables; the `type` values and SSE; whether comments parse; whether `env` is honoured on a remote entry; whether `timeout` is read by the IDE or only the CLI. Answer from the installed version, run in a temporary `HOME`, or from the host's docs or source, citing in the companion's form. For each item, the codec implements the behavior or leaves it out, and the report says which and why. For D22, what ``oauth.mode = "enterprise"`` means on this host: if it is the IR's `enterprise_managed`, keep the mapping; if not, the key moves back to `extensions.kiro` and the report says so.

PR3: copy `~/.kiro/settings/mcp.json` and any `.kiro/settings/mcp.json` the PI names to a temporary directory, read-only, and record only key shapes: which keys, layouts and dialects occur, and which keys would ride in the bag. Never a value. No file under the real home is written.

A key two hosts mean the same way, kept in both bags, gets an `observation` report and a line on the reminder "Hatch IR: shared-concept candidates"; the IR types do not change here. This exemplar also records, in its Progress notes, any helper it added to `hatch/codecs/common.py`, so the other eleven leaves can rely on it. Sibling leaves do not edit `__reports__/foundation_rework/README.md`; the level's merge lists the reports.
**Deliverables**: `__reports__/foundation_rework/03-kiro_codec_findings_v0.md`
**Consistency Checks**: every open item of R05 §kiro is answered in the report or named as still open with the codec's choice (expected: PASS)
**Commit**: `report(foundation-rework): answer the Kiro codec's open items`

## Step 2: Add the fixture rows
**Goal**: G1 has real-shaped Kiro rows, written by hand from the companion and PR3.
**Implementation Logic**:
`tests/test_data/codecs/kiro.py` declares `ROWS`; fixture files live in `tests/test_data/codecs/kiro/`, each citing its source in the companion's form. Each row gives the file, the address and layout, and the specs it must decode to, written by hand from R05's entry-keys table, never produced by Hatch. Rows: a stdio entry with `disabled: true`, `disabledTools` and `autoApprove: ["*"]` (decodes to `enabled = False`, a deny list and `AllTools`); a remote entry with `headers` holding `${VAR}`, `timeout`, `timeoutMs` and `requestTimeout` (`timeout` wins for `startup_ms`); an `oauth` block with `mode: enterprise` and scopes under the top-level `oauthScopes`, `oauth.oauthScopes` and `oauth.scopes` (the top-level one wins on read); an `oauth.mode: auto` that rides in the bag; an unknown key that rides in the bag; the project file beside the user file; `timeout` as `30000.0` (reads as 30000) and as `1500.5` (kept in the bag, I2); `oauthScopes: []`, which adds no `oauth` block, and `oauth: {scopes: []}`, which is an empty one (`OAuth()`); `oauthScopes: []` beside `oauth.scopes: ["a"]`, where the codec decides whether the empty list is written, since today the rewrite states the loss of `oauth.scopes` (A14).

These rows each catch a bug in `common.py` that G1's generated rows miss (A14, seen red on a stand-in codec; a bag key is `extensions.<host>.<key>`, and the encode ones are `Encoding` rows):
- decode, remote: `timeout: 1` with `timeoutMs: 2.0` keeps the float `2.0` in the bag; the literal key `"oauth.unknown"` makes the entry `Undecodable`.
- decode, stdio: `oauth: {}` goes to the bag, and adds no `oauth` block.
- encode, http: bag `oauth: false` and `"oauth.unknown": true` loses `oauth` only; bag `oauth: {unknown: 1}` is lost, on stdio too; bag `disabled: true` is lost.

The rows of every codec build literal values with one `lit(text)` helper, which this leaf moves from `tests/guards/test_g7_profile_roundtrip.py` to `tests/strategies.py`; no leaf writes its own (A14).

For each transport, one `Encoding` row has every setting the host holds, with the keys written by hand: a setting written under a key the host only still reads, or never written, passes the generated rows (A14).

G1 fails when a key of `FIELDS` is in no fixture entry and no `Encoding` row of the default layout, legacy keys that are only read included (A16). A codec that rewrites an entry before reading it by `FIELDS`, as OpenCode's does, names the native key behind each made-up key in `REWRITTEN`, beside `ROWS`. For a host with two layouts, the rows of the other one are checked by hand. As the exemplar, `kiro` also has an `Encoding` row with an argument the host cannot hold, and `native=None`: G1's generated rows catch an `args` list written with one item missing on about half the seeds only.

The rows stay expected-fail until step 3 adds the module; run them with `--runxfail` and see each fail.
**Deliverables**: `tests/test_data/codecs/kiro.py`: `ROWS`; `tests/test_data/codecs/kiro/`; `tests/strategies.py`: `lit`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g1_projection.py -k kiro` (expected: FAIL)
**Commit**: `test(codecs): add Kiro fixture rows from the host facts`

## Step 3: Write the codec
**Goal**: Kiro reads and writes through the IR, and every loss it causes is stated.
**Implementation Logic**:
`hatch/codecs/kiro.py`: `build(platform)` returns the codec. `scopes`: user and project (the agent level is a non-goal, I1). `locate(address)`: user `~/.kiro/settings/mcp.json`, project `<dir>/.kiro/settings/mcp.json`, table pointer `mcpServers`, one layout; a note when PR2 finds a walk-up. `native_name`: names with `:` are refused, since Kiro's permissions read `server:tool` (unless PR2 settles otherwise). `FIELDS: Fields` maps each transport, as the host shows it, to its ordered `FieldMap`s from R05's entry keys (A14), each text field with its `Spelling` from `hatch/codecs/common.py`: `${VAR}` in `env` and `headers` only, no defaults unless PR2 finds them; elsewhere no references, so an `EnvRef` there drops the value as a stated loss (T7). Transport rule: local if `command`, remote if `url`; `type` is never written, and a remote decodes to `protocol = auto` unless PR2 finds a label. Unknown keys decode into `extensions.kiro` and encode back unchanged (D6, R03 A2). `is_available()` ported verbatim from `KiroHostStrategy.is_host_available`, per platform (T5). `carriage` comes from `carriage_of` over the same field maps and transport rule, and `is_entry` is `every_key`: `mcpServers` holds only servers (A9).

Host facts the codec honours: `disabled` is `enabled` inverted; `autoApprove: ["*"]` is `AllTools`, names otherwise; `disabledTools` is `deny`; `timeout` and `timeoutMs` are `startup_ms` (`timeout` wins on read; only `timeout` is written), `requestTimeout` is `tool_ms`, all whole ms (I2), defaults never written (T10); write the top-level `oauthScopes` only; `oauth.mode: enterprise` is `enterprise_managed` (D22, per PR2), other modes stay in the bag, and the IR field wins over a conflicting bag value, stated.

This leaf alone extends `hatch/codecs/common.py`, before the eleven others start, with what each of them would copy or could not add (A14):
- `names` gains `every`, the IR value that `["*"]` stands for (`"*"` for `auto_approve`, `None` for `allow`). Without it `["*"]` reads as a tool called `*`. A tool really named `*` is then a stated loss.
- `whole`, `milliseconds` and `seconds` gain `least` and `most`: outside them `read` gives `None` and `carry` a stated loss. Each leaf passes R05's bounds and has an `Encoding` row just outside one, because G1's strategy draws valid numbers only. `milliseconds` is for the timeouts R05 types as a number, `whole` for its integers.
- `TableCodec` holds `fields`, `rule` and `carriage`, and implements `decode`, `encode`, `is_entry` (`every_key`) and an unchanged `native_name`; `config_home(variable, default)` serves the hosts whose directory an environment variable moves.

It also gives every codec the one hook M5 needs (A15, Q-020): `Codec.give_way(source, target) -> Concepts`, the target's concepts without those that the host cannot hold beside the source's. `TableCodec` returns the target unchanged; only `mistral_vibe` writes its own. In `hatch/ir/planner.py`, `plan_place` takes it as a function, the identity by default, and `relation` applies it in merge mode to the entry `align_headers` returns, before `transfer`. `before` stays the whole entry, so what gave way is in `changed`. Like `align_headers` it only changes what goes into the move, so the frozen Plan model and O4 do not change. It must keep the laws of the model's `Target`: nothing gives way to a source the target already holds, and a second merge changes nothing.

The rule has `oauth_table="oauth"`: Kiro's `oauth` table can be there with nothing set (A14).

List `WORKSPACE_FOLDER` and `USER_HOME` before any `${VAR}` spelling in a `RefSyntax` order, or they read as variables.

Left alone, outside the entry (D4): `identityProvider` in the user file; agent files and their `includeMcpJson`; the IDE setting for approved environment variables; stored credentials.

Then inject a field map that copies `disabled` into `enabled` without inverting it, see G1's `kiro` rows go red, revert it, and record it in the Progress notes.
**Deliverables**: `hatch/codecs/kiro.py`: `build`, `KiroCodec`, `FIELDS`; `hatch/codecs/common.py`: `TableCodec`, `config_home`, `every` of `names`, `least` and `most` of the number fields; `hatch/ir/codec.py`, `hatch/ir/planner.py`: `give_way`
**Consistency Checks**: `uv run pytest tests/guards/test_g1_projection.py -k kiro` (expected: PASS)
**Commit**: `feat(codecs): read and write Kiro entries through the IR`
