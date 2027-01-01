# Codex codec

**Goal**: Codex entries decode to the IR and encode back through `hatch/codecs/codex.py`, so arguments are written as `args`, env and headers land only on the transport that takes them, and structured `env_vars` survive, and G1's `codex` rows turn green.
**Pre-conditions**:
- [ ] `codec_registry` done; G1's `codex` rows expected-fail
- [ ] `kiro` done: its leaf is the pattern, and `hatch/codecs/common.py` is not edited here
**Success Gates**:
- ⬜ G1 passes for `codex`, fixture rows and generated rows
- ⬜ G1's `codex` rows were seen red before the codec existed and under the injected bug of step 3 (Progress notes)
- ⬜ PR2 and PR3 are answered in `__reports__/foundation_rework/03-codex_codec_findings_v0.md`
**References**: [R05 §codex](../../../../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md#codex) — locations, entry keys, transport rule, reference syntax, codec-leaf facts, open items; [R01 §Defects](../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — D1 (`args` written as `arguments`), D2, D3, D10 (env and headers on the wrong transport), D11 (`env_vars` structured), D13; [R03 §Decisions](../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — I2, T10, I7, T2, I9, T4, A5, P23b, D22, D6; [R06 §Probes, §Trust boundaries and fixtures, §Host detection, §Shared-concept observations](../../../../../../__reports__/future_direction/05-roadmap_design_v1.md); `hatch/mcp_host_config/strategies.py` — `CodexHostStrategy.is_host_available`, ported verbatim

## Step 1: Probe the host
**Goal**: The open items that decide this codec are answered, and the shapes of the PI's real file are known.
**Implementation Logic**:
PR2: answer each open item of R05 §codex that the codec depends on: the default timeouts (source 30 s and 300 s against docs 10 s and 60 s; the codec writes none either way); whether one invalid `[mcp_servers.x]` aborts the whole config; `env_http_headers` with an unset variable; whether `cwd` resolves against the layer directory; the allowed values of `omit_tools_from` and `oauth.token_endpoint_auth_method`; whether `codex mcp add` emits `scopes`, `oauth` and `oauth_resource`. Answer from the installed version, run in a temporary `HOME`, or from the host's docs or source, citing in the companion's form. For each item, the codec implements the behavior or leaves it out, and the report says which and why. For D22, what `auth = "ema_auth"` means on this host: if it is the IR's `enterprise_managed`, keep the mapping; if not, the key moves back to `extensions.codex` and the report says so.

PR3: copy `$CODEX_HOME/config.toml` (default `~/.codex/config.toml`) and a `.codex/config.toml` the PI names to a temporary directory, read-only, and record only key shapes: which keys, layouts and dialects occur, and which keys would ride in the bag. Never a value. No file under the real home is written.

A key two hosts mean the same way, kept in both bags, gets an `observation` report and a line on the reminder "Hatch IR: shared-concept candidates"; the IR types do not change here. Sibling leaves do not edit `__reports__/foundation_rework/README.md`; the level's merge lists the reports.
**Deliverables**: `__reports__/foundation_rework/03-codex_codec_findings_v0.md`
**Consistency Checks**: every open item of R05 §codex is answered in the report or named as still open with the codec's choice (expected: PASS)
**Commit**: `report(foundation-rework): answer the Codex codec's open items`

## Step 2: Add the fixture rows
**Goal**: G1 has real-shaped Codex rows, written by hand from the companion and PR3.
**Implementation Logic**:
`tests/test_data/codecs/codex.py` declares `ROWS`; fixture files live in `tests/test_data/codecs/codex/`, each citing its source in the companion's form. Each row gives the file, the address and layout, and the specs it must decode to, written by hand from R05's entry-keys table, never produced by Hatch. Rows: a config with non-MCP tables around `[mcp_servers.*]`; a stdio entry with `args`, `env` and structured `env_vars`; an HTTP entry with `bearer_token_env_var` and `env_http_headers` (they fold into headers); an HTTP entry with a static `http_headers` table (its literals decode to `Remote.headers`), because a wrong native key would encode and decode consistently and pass the generated rows; timeouts in float seconds, one not a whole number of ms (kept in the bag, I2); `approve`, `prompt` and `writes`; `auth = "ema_auth"` with `authorization_server_issuer` (decodes to `enterprise_managed` and `issuer`), and `auth = "chatgpt"` in the bag; `callback_url`; a name with `.` that must be a quoted key; an HTTP entry with `env` (decodes to `Undecodable`); `env` and `env_vars` naming one variable (the literal in `env` wins, the other stays in the bag); `startup_timeout_sec = 0.0005` beside `startup_timeout_ms = 100` (the shadowed key never gives the value) (A14).

These rows each catch a bug in `common.py` that G1's generated rows miss (A14, seen red on a stand-in codec; a bag key is `extensions.<host>.<key>`, and the encode ones are `Encoding` rows):
- decode, stdio with `env: {TOKEN: "X"}`: `env_vars: ["TOKEN", {name: "TOKEN", source: "remote"}]` makes the entry `Undecodable`; with the second name `OTHER` the entry round-trips with no loss.
- decode, stdio: `default_tools_approval_mode: "auto"` with `tools: {read: {approval_mode: "approve"}}` gives `auto_approve = ("read",)`.
- encode, nothing lost: bag `startup_timeout_ms: 5` and `startup_timeout_sec: 0.0005`.
- encode, the bag key is lost: `startup_timeout_sec: 0.0005` beside `startup_ms = 2**53 + 1`; `env_http_headers: {Authorization: "OTHER"}` beside an `Authorization` of `Bearer ${TOKEN}`; `auth: "chatgpt"` beside `enterprise_managed`; `env_vars: [{name: "TOKEN"}]` beside a literal `TOKEN`; `env_http_headers: {}`; `unknown: null`.
- decode, if `FIELDS` has `bearer_token_env_var` before `http_headers`: both, with `Authorization` in `http_headers` too, round-trip with no loss.

For each transport, one `Encoding` row has every setting the host holds, with the keys written by hand: a setting written under a key the host only still reads, or never written, passes the generated rows (A14).

The rows stay expected-fail until step 3 adds the module; run them with `--runxfail` and see each fail.
**Deliverables**: `tests/test_data/codecs/codex.py`: `ROWS`; `tests/test_data/codecs/codex/`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g1_projection.py -k codex` (expected: FAIL)
**Commit**: `test(codecs): add Codex fixture rows from the host facts`

## Step 3: Write the codec
**Goal**: Codex reads and writes through the IR, and every loss it causes is stated.
**Implementation Logic**:
`hatch/codecs/codex.py`: `build(platform)` returns the codec. `scopes`: user and project (the profile layer, system and managed config are not addresses). `locate(address)`: user `$CODEX_HOME/config.toml`, project `<dir>/.codex/config.toml` (I8: one file), with a note that the host merges every layer from the project root down, key by key (T6); table `mcp_servers`, TOML tables. `native_name`: names failing the host's runtime pattern are refused; names with `:`, `@`, `/` or `.` are written as quoted keys (I9, T4). `FIELDS: Fields` maps each transport, as the host shows it, to its ordered `FieldMap`s from R05's entry keys (A14), each field with its `Syntax` and its printer and parser from `template`: `bearer_token_env_var`, `env_http_headers` and `env_vars` carry references as R05 says; no `${}` syntax elsewhere. Transport rule: stdio when `command`; HTTP when `url`; `env` and `http_headers` only on the transport that takes them, and `protocol = sse` follows R05's open item as PR2 decides. Unknown keys decode into `extensions.codex` and encode back unchanged (D6, R03 A2). `is_available()` ported verbatim from `CodexHostStrategy.is_host_available`, per platform (T5).

Host facts the codec honours: timeouts are float seconds, decoded to whole ms when exact and to the bag otherwise (I2), defaults never written (T10); `approve` is `auto_approve`, `prompt` and `writes` ride in the bag (I7); `callback_url` is `redirect_uri` and `authorization_server_issuer` is `issuer` (T2); dependencies between concepts beyond value and transport are applied by `encode` and stated (R03 A5, P23b); a misspelled key is silently dropped by Codex, so the field map is checked against R05 key by key.

On `common.py` (A14): `env` comes before `env_vars` in `FIELDS`, and `env_vars` has a `join`, because the first field of a concept wins; the rule has `refuse_bag=refuse_null`, since TOML has no null and G1 renders no file; per-tool modes ride in the bag under the one key `tools`.

Left alone, outside the entry (D4): every table outside `mcp_servers`, `[projects.*]` trust included.

Then inject an encoder that writes `args` as `arguments` (D1), see G1's `codex` rows go red, revert it, and record it in the Progress notes.
**Deliverables**: `hatch/codecs/codex.py`: `build`, `CodexCodec`, `FIELDS`
**Consistency Checks**: `uv run pytest tests/guards/test_g1_projection.py -k codex` (expected: PASS)
**Commit**: `feat(codecs): read and write Codex entries through the IR`
