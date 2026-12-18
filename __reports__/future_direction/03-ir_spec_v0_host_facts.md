# IR spec v0, host facts

Companion to `03-ir_spec_v0.md`. Evidence for every codec. Consolidated 2026-12-17 from the host-fact sheets and the bundle passes.

## How to read

Every fact carries its citation in square brackets, in the form the fact sheet gave it.

| Form | Meaning |
|---|---|
| `[repo@SHA path:line]` | host source code at a pinned commit, for example `[codex@88157066 codex-rs/config/src/mcp_types.rs]`. Line numbers are the sheet's. |
| `[docs URL, 2026-12-17]` | vendor documentation, read on that date. All documents were read on 2026-12-17 unless a date is given. |
| `[CC bundle 2.1.316 <id>]`, `[CD bundle 19.28495.1 <id>]`, `[auggie bundle 0.26.0-pre.9 <id>]`, `[LM bundle 0.4.27 <id>]` | the shipped, installed code of the host. `<id>` is the minified identifier the sheet quoted. |
| `[sheet <id>]` | a fact taken from a fact sheet without a finer citation. `<id>` is the first eight characters of the agent id in the sheet's file name (list below). |
| `[observed]` | the shape of a local file on the machine the researcher used (key names only). |
| `[PLAN: <ref>]` | the plan's later passes: decisions D1-D16, inferences I1-I10, type changes T1-T12, the raw-doc pass (Kiro, Cursor), the bundle passes, the OpenCode probe. |

The sheets tagged each fact `source`, `docs`, `inferred`, `bundle` or `observed`. The tag is kept where it matters. `inferred` means the sheet reasoned from the evidence and did not read or run it. "Not settled" means the sources do not decide it. Each such item is under the host's "Open items"; the final section consolidates them.

**The plan's later passes supersede earlier sheets.** Where they do, the text says "Supersedes" and names the sheet statement that is replaced. The main cases are:

- Claude Code local-scope key, `.mcp.json` lookup, unknown keys, `cwd`, `timeout` on stdio, `headersHelper` expansion (bundle pass over the docs sheet).
- Claude Desktop remote entries (bundle pass over third-party reports).
- LM Studio entry keys, path and interpolation (bundle pass over the docs sheet).
- Augment precedence, `disabled`, transport inference order (bundle pass over the docs sheet).
- Kiro and Cursor spellings, timeouts and OAuth precedence (raw-doc pass over the WebFetch-paraphrase sheet).
- OpenCode V1 reading of `mcp.servers` (probe over the sheet's inference).

Abbreviations used in tables: CC claude-code, CD claude-desktop, VS vscode (legacy `servers` format), CP copilot, CU cursor, KI kiro, GE gemini, CX codex, MV mistral-vibe, OC opencode, AU augment, LM lmstudio.

Source sheets (all under `/Users/hacker/.claude/plans/`, prefix `background-from-the-session-precious-hartmanis-agent-`): `a02e3dec4d35448e0` VS Code, Copilot, Cursor; `a04f04c4c0ff3dce1` Kiro and Cursor raw-doc pointer (a stub of 8 lines: its detail is carried by the plan's raw-doc pass); `a18d03f628fe347b6` Claude Code and Claude Desktop docs; `a74dde9b97e467451` Claude Code and Claude Desktop bundle; `a500e464904c079d0` Gemini and OpenCode; `a793109ba0b27b409` Kiro, Augment, LM Studio docs; `a36e84991a2d206e3` LM Studio and Augment bundles; `ab1d0f0d2d1d32a68` Codex and Mistral Vibe. The plan file is `background-from-the-session-precious-hartmanis.md`.

## Evidence table

| Host | Evidence | Confidence |
|---|---|---|
| claude-code | Installed bundle 2.1.316 (zod schemas in embedded JS, banner `// Version: 2.1.316`) [CC bundle 2.1.316]; docs https://code.claude.com/docs/en/mcp and https://code.claude.com/docs/en/managed-mcp.md, 2026-12-17. No published JSON schema for `.mcp.json` (SchemaStore lists none). | high |
| claude-desktop | Installed bundle 19.28495.1, `app.asar`, main code `.vite/build/index.chunk-Bx8RTp39.js` [CD bundle 19.28495.1]; docs https://modelcontextprotocol.io/docs/develop/connect-local-servers, 2026-12-17. Third-party reports (GH anthropics/claude-code#37286) are superseded by the bundle. | high |
| vscode | `microsoft/vscode@b0f8bd8` (full SHA b0f8bd86f70cc8f5d3be4ccd232147f61a5a20b9, main, 2026-12-17T04:29Z); `microsoft/vscode-docs@2bb4ed2`; https://code.visualstudio.com/docs/agents/reference/mcp-configuration, 2026-12-17. Paths below are under `src/vs/`. | high |
| copilot | GitHub docs (https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-mcp-servers, https://docs.github.com/en/copilot/how-tos/copilot-sdk/features/mcp), `github/copilot-cli` `changelog.md` @ main, VS Code reader source `microsoft/vscode@b0f8bd8`. The CLI is closed source (the repo holds only changelog, README, install.sh). | medium |
| cursor | https://docs.grok.com/build/agents-window/mcp, raw markdown, 2026-12-17 (same text as `cursor.com/docs/mcp.md`; `cursor.com/docs/mcp` answers HTTP 308 to it). Closed source. Not installed. | medium |
| kiro | Raw docs kiro.dev: `/docs/mcp/configuration.md`, `/docs/custom-agents/configuration-reference.md`, `/docs/mcp/security.md`, `/docs/reference/cli-commands.md`, issues repo, 2026-12-17 [PLAN: raw-doc pass]. The earlier WebFetch-paraphrase sheet is lower grade and superseded where they differ. Not installed. | medium |
| gemini | `google-gemini/gemini-cli@34a994f` (full SHA 34a994f4e4b4017ff3682df2a6da949073b3cbea, main, 2026-12-16T22:12Z). | high |
| codex | `openai/codex@88157066` (full SHA 88157066aad9ea246dda3a4c3e2efa13bf3cbc64, main, 2026-12-17T05:19Z; installed 0.166.0); docs https://learn.chatgpt.com/docs/extend/mcp?surface=cli (redirected from developers.openai.com/codex/mcp), 2026-12-17. Code is the authority over docs. | high |
| mistral-vibe | `mistralai/mistral-vibe@c4b1c91` (full SHA c4b1c91aad74874eee7e2d8f19b75ad73b7d9f60, HEAD 2026-12-15; installed 2.7.1). | high |
| opencode | `sst/opencode@739577a` (full SHA 739577abd2b52aea4dd94e582ad45d04b749e92f, main, 2026-12-17T05:45Z, V2); tag `v1.19.6` (last V1, 2026-11-17); spot check `v2.5.1` (2026-12-09) for `packages/schema/src/mcp.ts`. Installed here: 1.18.23, a V1 runtime. V2 2.5.1 probe on scratch XDG dirs, 2026-12-17 [PLAN: D11]. Whether `sst/opencode` is the final canonical repo name is not settled. | high |
| augment | Installed auggie 0.26.0-pre.9, `@augmentcode/auggie/augment.mjs` [auggie bundle 0.26.0-pre.9]; docs https://docs.augmentcode.com/cli/integrations and https://docs.augmentcode.com/cli/reference, 2026-12-17 (WebFetch paraphrase). Scope: auggie and its three settings files only. Intent by Augment and the IDE extensions are out of scope [PLAN]. | high (bundle) |
| lmstudio | Installed LM Studio 0.4.27+1 (`Info.plist`), `main/index.js` decoded in memory, `lib/mcpbridgeworker.js` [LM bundle 0.4.27]; docs https://lmstudio.ai/docs/app/mcp and https://lmstudio.ai/blog/lmstudio-v0.3.17, 2026-12-17. | high |

## Concept table

How it was built: one row per concept, from every host's entry keys. D10 decides the last column: two or more hosts with the same meaning make an IR field; one host makes a bag key. A blank cell (`.`) means the host has no such key in the entry. `out` means the concept exists on the host but outside the entry (not modelled, D4). `?` means the sources do not settle it.

### Table 1. Concepts held by more than one host (IR fields)

| Concept | CC | CD | VS | CP | CU | KI | GE | CX | MV | OC | AU | LM | Hosts | D10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Stdio `command` | `command` | `command` | `command` | `command` | `command` | `command` | `command` | `command` | `command` (string or list) | `command[0]` | `command` | `command` | 12 | IR field `Stdio.command` |
| Stdio `args` | `args` | `args` | `args` | `args` | `args` | `args` | `args` | `args` | `args` (appended to split command) | `command[1:]` | `args` | `args` | 12 | IR field `Stdio.args` |
| Stdio `env` | `env` | `env` | `env` | `env` | `env` | `env` | `env` | `env` (+ `env_vars`, folded) | `env` | `environment` | `env` | `env` | 12 | IR field `Stdio.env` |
| Stdio `cwd` | . (stripped) | . | `cwd` | `cwd` | . | . | `cwd` | `cwd` | `cwd` | `cwd` | `cwd` | `cwd` | 8 | IR field `Stdio.cwd` |
| Stdio `env_file` | . | . | `envFile` | . | `envFile` | . | . | . | . | . | . | . | 2 | IR field `Stdio.env_file` |
| Remote `url` | `url` | . | `url` | `url` | `url` | `url` | `url` (legacy `httpUrl`) | `url` | `url` | `url` | `url` | `url` | 11 | IR field `Remote.url` |
| Remote `headers` | `headers` | . | `headers` | `headers` | `headers` | `headers` | `headers` | `http_headers` (+ `env_http_headers`, `bearer_token_env_var`, folded) | `auth.headers` (+ `api_key_*`, folded; legacy flat `headers`) | `headers` | `headers` | `headers` | 11 | IR field `Remote.headers` |
| Remote `headers_helper` | `headersHelper` | . | . | . | . | . | . | `http_headers_helper` | . | . | . | . | 2 | IR field `Remote.headers_helper` |
| Transport kind and protocol selector | `type`: `stdio` `http` `sse` `ws` (alias `streamable-http`); absent = stdio; `url` without `type` is skipped | stdio only | `type`: `stdio` `http` `sse`; plus `transport`: `http` `sse` | `type`: `stdio` `local` `http` `sse` | by key; `type` for remote undocumented | by key; no `type` documented | by key; remote `type`: `sse` `http`; legacy `httpUrl` | by key; streamable HTTP only | `transport`: `stdio` `http` `streamable-http` (required) | `type`: `local` `remote` (no protocol label) | `type`: `stdio` `http` `sse` | by key (`command` own key); no `type` | 11 (CD none) | IR `Transport` discriminator and `Remote.protocol` |
| `enabled` | out | . | . | out | . | `disabled` | out | `enabled` | `disabled` | `disabled` (V2) / `enabled` (V1) | `disabled` | . | 5 | IR field `ServerSpec.enabled` (polarity inverts per host) |
| Tool allow list | . (remote `tools`: meaning not settled) | . | . | `tools` (`["*"]` = all, `[]` = none, or names) | . | . | `includeTools` | `enabled_tools` | . | out (`permissions[]`) | . | . | 3 | IR field `ToolPolicy.allow` |
| Tool deny list | . | . | . | . | . | `disabledTools` | `excludeTools` | `disabled_tools` | `disabled_tools` | out | . | . | 4 | IR field `ToolPolicy.deny` |
| Auto-approve | . | . | . | . | out (`permissions.json`) | `autoApprove` (`"*"` or names) | `trust` (bool) | `default_tools_approval_mode = "approve"`, `tools.<t>.approval_mode = "approve"` | . | out | . | . | 3 | IR field `ToolPolicy.auto_approve` |
| Startup timeout | out (`MCP_TIMEOUT` env var) | . | . | . | . | `timeout` / `timeoutMs` (ms) | `timeout` also bounds connect (see tool timeout) | `startup_timeout_sec` (float s) / `startup_timeout_ms` | `startup_timeout_sec` (float s) | `timeout.startup` (V2); int `timeout` (V1 flat; V2 reads it as all phases) | . | `timeout`? | 4 (+1 ?) | IR field `Timeouts.startup_ms` |
| Tool timeout | `timeout` (ms) | . | . | `timeout` (ms) | . | `requestTimeout` (ms) | `timeout` (ms) | `tool_timeout_sec` (float s) | `tool_timeout_sec` (float s) | `timeout.execution` (V2); int `timeout` (V1) | . | `timeout`? | 7 (+1 ?) | IR field `Timeouts.tool_ms` |
| OAuth `client_id` | `oauth.clientId` | . | `oauth.clientId` | `oauthClientId` (legacy nested `oauth.clientId`) | `auth.CLIENT_ID` | `oauth.clientId` | `oauth.clientId` | `oauth.client_id` | `auth.client_id` (type `oauth`) | `oauth.client_id` (V1 `clientId`) | . (add-json accepts `clientId`; normalisation drops it) | `auth.client_id` or `auth.CLIENT_ID` | 10 | IR field `OAuth.client_id` |
| OAuth `client_secret` | . (not a file key) | . | . (secret store) | . | `auth.CLIENT_SECRET` | `oauth.clientSecret` (CLI V2 only) | `oauth.clientSecret` | `oauth.client_secret` | . | `oauth.client_secret` (V1 `clientSecret`) | . | `auth.client_secret` or `auth.CLIENT_SECRET` | 6 | IR field `OAuth.client_secret` |
| OAuth `scopes` | `oauth.scopes` (one space-separated string) | . | . | `oauthScopes` (array) | `auth.scopes` (array) | `oauthScopes` (top level of entry), `oauth.oauthScopes`, `oauth.scopes` | `oauth.scopes` (array) | `scopes` (array, entry level) | `auth.scopes` (array) | `oauth.scope` (space-separated string; V1 `scope`) | . | . | 8 | IR field `OAuth.scopes` |
| OAuth `callback_port` | `oauth.callbackPort` | . | . | `auth.redirectPort` | . | . | . | `oauth.callback_port` | `auth.redirect_port` (1024..65535, default 47823) | `oauth.callback_port` (V1 `callbackPort`) | . | . | 5 | IR field `OAuth.callback_port` |
| OAuth `redirect_uri` | . | . | . | . | . | `oauth.redirectUri` | `oauth.redirectUri` | `oauth.callback_url` | . | `oauth.redirect_uri` (V1 `redirectUri`) | . | . | 4 | IR field `OAuth.redirect_uri` |
| OAuth `issuer` | . | . | . | . | . | `oauth.issuer` | `oauth.issuer` | `oauth.authorization_server_issuer` (needs `auth = "ema_auth"`) | . | . | . | . | 3 | IR field `OAuth.issuer` |
| OAuth `enterprise_managed` | . | . | `oauth.enterpriseManaged` (bool, preview) | . | . | `oauth.mode = enterprise` | . | `auth = "ema_auth"` | . | . | . | . | 3 | IR field `OAuth.enterprise_managed: bool` (D22; meanings to confirm in each codec leaf) |
| OAuth `auth_server_metadata_url` | `oauth.authServerMetadataUrl` | . | . | . | . | . | . | . | . | `oauth.auth_server_metadata_url` (V2 only) | . | . | 2 | IR field `OAuth.auth_server_metadata_url` |
| OAuth `client_metadata_url` | . | . | . | . | . | `oauth.clientMetadataUrl` | . | . | `auth.client_metadata_url` | . | . | . | 2 | IR field `OAuth.client_metadata_url` |
| Environment reference (Part `EnvRef`) | `${VAR}`, `${VAR:-default}` | none | `${env:VAR}` | `${VAR}`, `${VAR:-default}` (CLI also bare `$VAR`) | `${env:VAR}` | `${VAR}` (env and headers) | `$VAR`, `${VAR}`, `${VAR:-default}`; Windows `%VAR%` at connect | none | none | `{env:VAR}` | `${VAR}`, `${VAR:-default}`, escape `\${` | none | 8 | Part `EnvRef` (defaults on CC, CP, GE, AU) |
| Project directory reference (Part `DirRef(project)`) | . | . | `${workspaceFolder}` | . | `${workspaceFolder}` | . | . | . | . | . | `${workspaceFolder}` | . | 3 | Part `DirRef(project)` |
| Home directory reference (Part `DirRef(home)`) | . | . | `${userHome}` | . | `${userHome}` | . | . | . | . | . | `~` (docs and plan say yes; bundle found no MCP-specific code: not settled) | . | 2 (+1 ?) | Part `DirRef(home)` |
| Host-specific reference (Part `HostRef`) | . | . | `${input:id}`, `${command:id}`, `${config:key}` | . | . | . | . | . | . | `{file:path}` | `$augment-<name>` in env values (secret store) | . | 3 | Part `HostRef(host, expr)` |
| Secret by env reference | . | . | . | . | . | . | . | `bearer_token_env_var`, `env_http_headers`, `env_vars` | `api_key_env`, `api_key_header`, `api_key_format` | . | . | . | 2 | not a concept of its own: folds into `headers`/`env` holding `EnvRef` [PLAN: D10 rule] |

### Table 2. Host-only keys (bag keys)

One host holds each of these concepts, so D10 makes each a bag key, `extensions.<host>.<key>`. Nested keys are written as a dotted path.

| Host | Native key | Meaning (from the sheet) | Bag key |
|---|---|---|---|
| CC | `alwaysLoad` | bool; load the server's tools upfront | `extensions.claude-code.alwaysLoad` |
| CC | `discoveryCache` | bool; `false` keeps the server out of the discovery cache; remote (sse, http) only | `extensions.claude-code.discoveryCache` |
| CC | `bareElicitationCapability` | bool; undocumented, in the bundle schema | `extensions.claude-code.bareElicitationCapability` |
| CC | `role` | undocumented, in the bundle schema | `extensions.claude-code.role` |
| CC | `oauth.xaa` | bool; undocumented; not on `ws` | `extensions.claude-code.oauth.xaa` |
| CC | `tools` (remote) | undocumented; meaning not read | `extensions.claude-code.tools` |
| CC | `toolPermissions` (remote) | undocumented; meaning not read | `extensions.claude-code.toolPermissions` |
| CC | `request_timeout_ms` (remote) | undocumented; bundle folds it into `timeout`, capped at 300000 | `extensions.claude-code.request_timeout_ms` [PLAN files it in the bag] |
| CD | `extensionId` | string; in the entry schema | `extensions.claude-desktop.extensionId` |
| VS | `sandboxEnabled` | bool; stdio; macOS and Linux | `extensions.vscode.sandboxEnabled` |
| VS | `sandbox` | per-server network and filesystem grants (written by the editor) | `extensions.vscode.sandbox` |
| VS | `dev` | dev mode: `watch`, `debug` (debug stdio only) | `extensions.vscode.dev` |
| VS | `version`, `gallery` | runtime-type keys written by gallery installs; not in the schema | `extensions.vscode.version`, `extensions.vscode.gallery` |
| CP | `oauthPublicClient` | bool; client has no secret | `extensions.copilot.oauthPublicClient` |
| CP | `oauthGrantType` | string, for example `client_credentials` | `extensions.copilot.oauthGrantType` |
| CP | `auth.*` other than `redirectPort` | not settled | `extensions.copilot.auth.<key>` |
| KI | `oauth.mode` other than `enterprise` | `browser` (default), `auto`; CLI V3 also `client-credentials` (3.10.1+); `enterprise` is `OAuth.enterprise_managed` (D22) | `extensions.kiro.oauth.mode` |
| GE | `description` | string | `extensions.gemini.description` |
| GE | `extension` | metadata object for extension-owned servers, set by the CLI | `extensions.gemini.extension` |
| GE | `tcp` | declared, read by nothing (inert) [PLAN: T9] | `extensions.gemini.tcp` |
| GE | `authProviderType` | `dynamic_discovery` (default), `google_credentials`, `service_account_impersonation` | `extensions.gemini.authProviderType` |
| GE | `targetAudience`, `targetServiceAccount` | IAP audience; account to impersonate | `extensions.gemini.targetAudience`, `extensions.gemini.targetServiceAccount` |
| GE | `oauth.enabled`, `oauth.authorizationUrl`, `oauth.tokenUrl`, `oauth.audiences`, `oauth.tokenParamName`, `oauth.registrationUrl`, `oauth.authorizationResponseIssParameterSupported`, `oauth.allowPrivateNetwork` | OAuth sub-keys only Gemini holds | `extensions.gemini.oauth.<key>` |
| CX | `required` | bool; `codex exec` fails if the server cannot initialise | `extensions.codex.required` |
| CX | `startup_readiness` | `connection` (default), `catalog` | `extensions.codex.startup_readiness` |
| CX | `supports_parallel_tool_calls` | bool | `extensions.codex.supports_parallel_tool_calls` |
| CX | `tool_input_schema_max_bytes` | integer >= 1 | `extensions.codex.tool_input_schema_max_bytes` |
| CX | `omit_tools_from` | array of surfaces (`code_mode`, `deferred`, `direct` seen) | `extensions.codex.omit_tools_from` |
| CX | `environment_id` | where the server launches; default `local` | `extensions.codex.environment_id` |
| CX | `auth` other than `ema_auth` | flow selector `oauth` (default), `chatgpt`; `ema_auth` is `OAuth.enterprise_managed` (D22) | `extensions.codex.auth` |
| CX | `oauth_resource` | RFC 8707 `resource` parameter | `extensions.codex.oauth_resource` |
| CX | `oauth.token_endpoint_auth_method` | enum, variants not read | `extensions.codex.oauth.token_endpoint_auth_method` |
| CX | `tools.<t>.output_token_limit` | integer >= 1, tokens | `extensions.codex.tools.<t>.output_token_limit` |
| CX | approval modes `prompt`, `writes` (default or per tool); `auto` is the default | the other three values of the approval enum [PLAN: I7, T8] | `extensions.codex.default_tools_approval_mode`, `extensions.codex.tools.<t>.approval_mode` |
| CX | `http_headers_helper_env_vars` | host env vars handed to the helper | `extensions.codex.http_headers_helper_env_vars` |
| CX | `env_vars[].source = "remote"` | forward from the remote executor [PLAN: D6] | `extensions.codex.env_vars` (the `remote` items) |
| MV | `prompt` | usage hint appended to tool descriptions | `extensions.mistral-vibe.prompt` |
| MV | `sampling_enabled` | bool; opt in to `sampling/createMessage` | `extensions.mistral-vibe.sampling_enabled` |
| OC | `codemode` | bool, default true | `extensions.opencode.codemode` |
| OC | `protocol` | MCP revision negotiation (`legacy`, `2026-07-28`, `auto`); NOT the transport and not `Remote.protocol` | `extensions.opencode.protocol` |
| OC | `pool` | bool; default false (local), true (remote) | `extensions.opencode.pool` |
| OC | `identity` | id of an entry in top-level `identities`; flag-gated in the v2.5.1 schema | `extensions.opencode.identity` |
| OC | `timeout.catalog` | ms; tools, prompts, resources listing [PLAN: T10] | `extensions.opencode.timeout.catalog` |
| OC | `oauth: false` | disables OAuth auto-detect | `extensions.opencode.oauth` (representation not settled, see OC open items) |
| AU | `title` | optional display string in the entry schema | `extensions.augment.title` |
| AU | `useShellInterpolation` | bool, legacy, discouraged (docs only; see AU open items) | `extensions.augment.useShellInterpolation` |
| LM | `timeout` | number >= 1; unit and meaning not settled | `extensions.lmstudio.timeout` (provisional) |

CU has no host-only key. KI `identityProvider` (user file only) and `includeMcpJson` (agent files) are outside the entry and are not keys of an entry.

### Check against the IR field list

**IR fields the table does NOT support with two hosts: none (empty).** Every field of the IR has at least two hosts in Table 1. The tightest margins are:

| IR field or part | Hosts holding it |
|---|---|
| `Stdio.env_file` | VS, CU (exactly two; Copilot does not support it) |
| `Remote.headers_helper` | CC, CX |
| `OAuth.auth_server_metadata_url` | CC, OC |
| `OAuth.client_metadata_url` | KI, MV |
| `OAuth.enterprise_managed` | VS, KI, CX (three, by D22; equal meaning not confirmed) |
| `DirRef(home)` | VS, CU (AU `~` not settled) |
| `Timeouts.startup_ms` | KI, CX, MV, OC (LM `timeout` not settled) |

Value-level notes, which do not break D10 (the field is shared, one value is not):
- `Remote.protocol = ws` exists on CC alone. It stays by decision [PLAN: D1, T9]. The Gemini `tcp` key that looked like a second `ws` host is inert.
- `Remote.protocol = auto` is the decoded meaning on GE (bare `url`), CU, LM, KI (no label) and, as a fallback, VS and OC V1 [PLAN: T1, D9]. Not on CP: the Copilot CLI reads a remote entry with no `type` as `http` [sheet a02e3dec; github/copilot-cli changelog.md 1.0.29], so the CP codec decodes it as `http`.
- `Part HostRef` carries host-specific expressions (VS, OC, AU). Each expression belongs to one host by construction.

**Concepts two or more hosts share that the IR does NOT have: none settled (empty).** Four candidates remain, listed below. The sources do not state that their meanings are equal, so none is counted, and each stays a bag key until a codec leaf settles it. A fifth candidate, enterprise-managed auth, was promoted to an IR field by the PI (D22).

| Candidate | Hosts and spellings | Why it is not counted |
|---|---|---|
| OAuth off switch | GE `oauth.enabled` (bool); OC `oauth: false` ("disables OAuth auto-detect") | The GE sheet lists `enabled` as a bool sub-key and does not say what it controls. |
| OAuth grant or mode | CP `oauthGrantType` (for example `client_credentials`); KI `oauth.mode` (`browser`, `enterprise`, `auto`, `client-credentials`) | The value sets overlap only in `client_credentials`. The sheets do not say the keys mean the same. |
| Per-tool or remote `tools` | CC remote `tools` (bundle schema, undocumented); CP `tools` (allow list) | Same spelling. CC's meaning was not read. If CC `tools` is an allow list, `ToolPolicy.allow` gains a third host and no field changes. |
| Display text | GE `description`; AU `title` | The AU sheet gives no meaning for `title`. |

**Promoted by D22: enterprise-managed auth.** The holders are VS `oauth.enterpriseManaged` (bool, preview, uses the setting `mcp.enterpriseManagedAuth.idp`), KI `oauth.mode = enterprise`, and CX `auth = "ema_auth"` (enterprise IdP token exchange).
- The codecs map each to `OAuth.enterprise_managed: bool` (default false).
  - VS `true` ⇔ true.
  - KI `mode = enterprise` ⇔ true; any other `mode` value stays in the bag.
  - CX `auth = "ema_auth"` ⇔ true; any other `auth` value stays in the bag.
- On encode the IR field wins over a conflicting bag value, and the plan states the override.
- No source says the three mean one flow. Each codec leaf starts by checking it against its host, and a host whose meaning turns out different moves back to the bag.
- CX's `oauth.authorization_server_issuer` applies only under `ema_auth`, which weakens CX as a holder of `OAuth.issuer`.

One more point the IR cannot hold and the facts rule out as a shared concept: the server `name` as an inner key (MV `name`, AU `name`, CX legacy `name`) is the entry's own key and is the IR `name`, not a field of the spec. AU: the map key wins over an inner `name` [auggie bundle 0.26.0-pre.9 `Kui`].

---

## claude-code

### Locations and scopes

| Scope | File | Table pointer | Format | Citation |
|---|---|---|---|---|
| user | `~/.claude.json` | `mcpServers` | JSON | [docs https://code.claude.com/docs/en/mcp, 2026-12-17]; [observed: top-level `mcpServers`, 5 entries] |
| local (default of `claude mcp add`) | `~/.claude.json` | `projects["<key>"].mcpServers` | JSON | [docs https://code.claude.com/docs/en/mcp, Local scope]; [observed: `projects` has 468 keys, `mcpServers` on 49] |
| project | `.mcp.json` | `mcpServers` | JSON | [docs https://code.claude.com/docs/en/mcp, Project scope] |
| managed, exclusive | macOS `/Library/Application Support/ClaudeCode/managed-mcp.json`; Linux and WSL `/etc/claude-code/managed-mcp.json`; Windows `C:\Program Files\ClaudeCode\managed-mcp.json` | `mcpServers` | JSON | [docs https://code.claude.com/docs/en/managed-mcp.md] |
| managed, additive | managed-settings sources | `managedMcpServers` (object; http and sse only; `https://` only; no `command`, `args`, `env`, `headersHelper`, no `${VAR}`) | JSON | [docs managed-mcp.md]; needs v2.1.259+ |
| plugin | `.mcp.json` at the plugin root, or inline `mcpServers` in `plugin.json` | `mcpServers` | JSON | [docs mcp, Plugin-provided servers] |

Managed, plugin, claude.ai connectors and the Claude Desktop import are outside the closed scope set user, project, local [PLAN: I1].

- **Local key rule.** `key = normalize(gitRoot(originalCwd))`, else `normalize(NFC(resolve(originalCwd)))`. Windows backslashes become `/`. No realpath and no case folding were seen [CC bundle 2.1.316 `projects[key]`]. `locate` for local resolves the git root, so `-C repo/sub` addresses the repo's entry [PLAN: bundle pass].
  - **Supersedes** the docs sheet, which called the key an opaque string, "plausibly the start directory", "not always a git root", and equal to the realpath on every observed key [sheet a18d03f6, observed: 462 of 468 keys absolute POSIX, none with a trailing slash, 32 of 165 existing directories without a `.git` at that path]. The observation is consistent with the bundle rule (a directory with no git root keeps the normalised directory). The "treat as opaque, create from the non-normalised start directory" advice is dropped.
  - Six observed keys were not POSIX-absolute (shapes `x:x:/x/...` and `x:x:\x\...`), likely remote or Windows sessions [observed; inferred]. Not settled.
- **Project `.mcp.json` lookup.** The bundle walks up from `originalCwd` (or `--project-config-root`) to the filesystem root (root directory excluded), reads every `.mcp.json` found, and merges root-most first, so nearer files override same-named servers [CC bundle 2.1.316]. This is a layered-merge note on `Location.notes` [PLAN: T6]. **Supersedes** the docs sheet ("project's root directory", cwd, git root or walk-up not determinable).
- **Combination.** Precedence local > project > user > plugin > claude.ai connectors. The whole entry from the highest source wins; definitions are not merged across scopes. `managedMcpServers` ranks above all. `managed-mcp.json` takes exclusive control [docs mcp; docs managed-mcp.md].
- **Collisions.** User and local share `~/.claude.json` legitimately [PLAN: I6]. CC project and Copilot project both resolve to `<dir>/.mcp.json`, table `mcpServers` [PLAN: T11].
- **Writer discipline.** `~/.claude.json` holds about 100 non-MCP top-level keys (`oauthAccount`, `userID`, caches). A writer must touch only `mcpServers` and `projects[p].mcpServers`. Claude Code rewrites the file itself while running [observed, a18d03f6].
- **Comments.** Whether JSON comments parse is not settled [PLAN: still unverified].

### Layouts and dialects

One layout, one dialect: `mcpServers`, with `type` discriminating [docs mcp]. Notes:
- `type: "sse"` is deprecated; v2.1.265+ tries HTTP first, then falls back to SSE [docs mcp].
- `type: "streamable-http"` is accepted as an alias of `http`, normalised to `http` [CC bundle 2.1.316 `AIt`; docs mcp].
- `claude mcp add` writes `type` explicitly. In the observed user scope, 2 of 5 stdio entries carried `type: stdio` and 3 had none; a stdio entry without `type` is accepted [observed].
- `managedMcpServers` has a narrower shape (above). Not modelled.

### Entry keys

Authority: the bundle's zod schemas. They are `z.object` with neither `.strict()` nor `.passthrough()`, so unknown keys are stripped [CC bundle 2.1.316 `u`].

| Key | Type and values | Default | Unit | Transport | IR field or bag key | Citation |
|---|---|---|---|---|---|---|
| `type` | `stdio` `http` `sse` `ws`; alias `streamable-http`; `sdk` is SDK-host only and skipped from files | absent = stdio | . | all | `Transport`, `Remote.protocol` | [CC bundle 2.1.316 `cct`, `r7t`, `AIt`, `pIn`]; [docs mcp] |
| `command` | string, min 1 | . | . | stdio | `Stdio.command` | [CC bundle `cct`] |
| `args` | string[] | `[]` | . | stdio | `Stdio.args` | [CC bundle `cct`] |
| `env` | record string to string | none | . | stdio | `Stdio.env` | [CC bundle `cct`]; `claude mcp get` redacts values [docs mcp] |
| `url` | string, max 65536 | . | . | http, sse, ws | `Remote.url` | [CC bundle `r7t`, `AIt`, `pIn`] |
| `headers` | record string to string | none | . | http, sse, ws | `Remote.headers` | [CC bundle] |
| `headersHelper` | string; shell command whose stdout is a JSON object of headers | none | . | http, sse, ws | `Remote.headers_helper` | [CC bundle]; [docs mcp, headersHelper]. Runs on each connect; project and local servers run it only after folder trust [docs mcp] |
| `timeout` | integer > 0 in the schema | none (tool-call cap about 28 h when `MCP_TOOL_TIMEOUT` is unset) | ms | stdio, http, sse, ws | `Timeouts.tool_ms` | [CC bundle `cct`, `AIt`, `pIn`]; [docs mcp, "Time limits on MCP tool calls"] |
| `alwaysLoad` | bool | unset | . | stdio, http, sse, ws | `extensions.claude-code.alwaysLoad` | [CC bundle]; [docs mcp, tool search] |
| `discoveryCache` | bool | unset | . | http, sse only (not stdio, not ws) | `extensions.claude-code.discoveryCache` | [CC bundle `AIt`, `r7t`] |
| `bareElicitationCapability` | bool | . | . | all four | `extensions.claude-code.bareElicitationCapability` | [CC bundle]; undocumented |
| `role` | not read | . | . | all four | `extensions.claude-code.role` | [CC bundle]; undocumented |
| `request_timeout_ms` | integer; folded into `timeout`, capped at 300000 | . | ms | http, sse | `extensions.claude-code.request_timeout_ms` | [CC bundle `AIt`]; undocumented; [PLAN: bag] |
| `tools` | not read | . | . | http, sse | `extensions.claude-code.tools` | [CC bundle `AIt`]; undocumented; [PLAN: bag] |
| `toolPermissions` | not read | . | . | http, sse | `extensions.claude-code.toolPermissions` | [CC bundle `AIt`]; undocumented; [PLAN: bag] |
| `oauth.clientId` | string | DCR or CIMD automatic | . | http, sse | `OAuth.client_id` | [CC bundle `sl`]; [docs mcp] |
| `oauth.callbackPort` | integer > 0 | chosen automatically | port | http, sse | `OAuth.callback_port` | [CC bundle `sl`] |
| `oauth.scopes` | ONE space-separated string, min length 1 (not an array) | server decides | . | http, sse | `OAuth.scopes` | [CC bundle `sl`]; [docs mcp, "Restrict OAuth scopes"] |
| `oauth.authServerMetadataUrl` | `https://` URL, max 4096 | default discovery chain | . | http, sse | `OAuth.auth_server_metadata_url` | [CC bundle `sl`] |
| `oauth.xaa` | bool | . | . | http, sse | `extensions.claude-code.oauth.xaa` | [CC bundle `sl`]; undocumented |

Notes on the table:
- `ws` has no `oauth` and no `discoveryCache` [CC bundle `pIn`]. `ws` is reachable only through `.mcp.json` or `add-json`; the CLI `--transport` does not accept it; `ws` auth is header-only [docs mcp].
- `cwd` is on no schema, so it is stripped. A `cwd` is a stated loss on CC [PLAN: bundle pass]. **Supersedes** the docs sheet ("not determinable").
- `timeout`, `alwaysLoad` are accepted on stdio; `discoveryCache` is not [CC bundle]. **Supersedes** the docs sheet ("not determinable whether it applies to stdio").
- The docs say `timeout` must be at least 1000. The schema says integer > 0. Not settled [PLAN: still unverified].
- The `timeout` also raises the 60 s response window for http, sse and connectors when it is above 60000 [docs mcp]. `MCP_TIMEOUT` (startup, ms) is an environment variable, outside the entry [docs mcp].
- The client secret is not a file key. It is given with `--client-secret` (prompted, masked); where it is stored is not documented [docs mcp].
- Keys searched for and not found in the docs: `cwd`, `description`, `disabled`, `enabled`, `autoApprove`, `envFile`, `transport`, `httpUrl` [sheet a18d03f6].

Outside the entry, not modelled (D4) [docs mcp, 2026-12-17]: `disabledMcpServers` and `enabledMcpServers` (per project in `~/.claude.json`); `enabledMcpjsonServers`, `disabledMcpjsonServers`, `enableAllProjectMcpServers`; `allowedMcpServers`, `deniedMcpServers`, `allowManagedMcpServersOnly`, `managedMcpServers`; `projects[p].hasTrustDialogAccepted` (gates `headersHelper`); `projects[p].mcpContextUris` (undocumented, do not touch); env vars `MCP_TIMEOUT`, `MCP_TOOL_TIMEOUT`, `CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT`, `CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS`, `MCP_DISCOVERY_CACHE`, `ENABLE_TOOL_SEARCH`, `CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH`.

### Transport rule

`type` decides. An absent `type` means stdio. An entry with `url` and no `type` is skipped with `url_missing_type` ("has a "url" but no "type"; add "type": "http" (or "sse" / "ws")") [CC bundle 2.1.316; docs mcp]. There is no default transport and no inference from `url`. `http` is recommended; `sse` is deprecated; `ws` is supported through the file only [docs mcp]. `tcp` is not mentioned.

### Reference syntax

- Syntax: `${VAR}` and `${VAR:-default}`. Bundle regex `\$\{([A-Za-z_][A-Za-z0-9_]*(?::-[^}]*)?)\}` [CC bundle 2.1.316 `i5`].
- Applied to: stdio `command`, `args[]`, `env` values; remote `url` and `headers` values. NOT applied to `headersHelper`, `oauth.*`, `timeout`, or env keys [CC bundle `i5`; PLAN: bundle pass]. **Supersedes** the docs sheet, which listed `headersHelper` among expanded fields for remote and plugin configs. An `EnvRef` in `headersHelper` or `oauth.*` is therefore unprintable [PLAN: T7].
- Undefined with no default: the config loads, the text `${VAR}` stays literal, a warning is reported. Set but empty counts as set, so `${VAR:-default}` yields empty [CC bundle `i5`; docs mcp].
- No escape syntax [CC bundle `i5`; docs mcp: not documented]. A literal `${X}` cannot be written [PLAN: T7].
- Credential-like variables (`ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `AWS_BEARER_TOKEN_BEDROCK`, `HTTPS_PROXY`, `NPM_TOKEN`, ...) read as EMPTY in remote `url` and `headers`, and `:-default` is ignored. `ANTHROPIC_BASE_URL` still expands [docs mcp; CC bundle "blanked in remote sinks"].
- No directory variable exists for file entries, so `DirRef(project)` is dropped, stated [PLAN: D14]. Plugin-only tokens: `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PLUGIN_DATA}`, `${CLAUDE_PROJECT_DIR}`. The last lives in the server's env, so entries need `${CLAUDE_PROJECT_DIR:-.}` [docs mcp].
- `managedMcpServers` entries allow no `${VAR}` at all (the entry is dropped). `managed-mcp.json` servers using `${VAR}` outside `env` are subject to `allowedMcpServers` [docs managed-mcp.md].

### Validation

- Unknown keys are stripped silently [CC bundle 2.1.316; PLAN: bundle pass]. **Supersedes** the docs sheet ("not determinable, no schema published").
- An invalid entry is validated alone and skipped with a warning. This maps to per-entry `Undecodable`. Only a top level that is not `{mcpServers: record}` fails the whole file [CC bundle; PLAN].
- A `url` entry with no `type` is skipped (`url_missing_type`) [CC bundle]. The changelog (2.1.351) says a failed load is explained, for example "a missing `type` or invalid JSON in `.mcp.json`" [docs, a18d03f6].
- Names in files are not checked, except that prototype-pollution names and reserved names are refused. The rule `^[A-Za-z0-9_-]+$` (`mr`) applies to managed settings only [CC bundle 2.1.316 `mr`]. `claude mcp ...` accepts only letters, digits, hyphen, underscore [docs mcp]. Tool names replace any character outside `A-Za-z0-9_-` with `_` [docs mcp]. Name length limit: not settled.
- Reserved or special names: `anthropic-skills`; `plugin:<plugin>:<server>`; built-ins `ide`, `claude-in-chrome`, `claude-code-remote`, `computer-use`; connectors `claude.ai <Name>` [docs mcp].
- Project `.mcp.json` servers need user approval in interactive sessions (not in `claude -p`) [docs mcp].

### Codec-leaf facts

- Always write `type` for a remote entry; a `url` with no `type` is skipped with an error [PLAN: codec-leaf; CC bundle]. `auto` is written as `http` and stated [PLAN: T1].
- `scopes` is one space-separated string [PLAN: codec-leaf; CC bundle `sl`].
- Local key: git root of the project dir, else the normalised dir (above) [PLAN].
- `cwd` is a stated loss [PLAN].
- `ws` has no `oauth`, so an OAuth block with `protocol = ws` is a stated loss [CC bundle `pIn`].
- `discoveryCache` is remote only; on a stdio entry it would be stripped [CC bundle].
- Write only `mcpServers` and `projects[p].mcpServers` in `~/.claude.json` [observed, a18d03f6].

### Open items

- Whether JSON comments parse [PLAN].
- The `timeout` minimum: 1000 in the docs, > 0 in the schema [PLAN].
- Where the OAuth client secret is stored [docs mcp: not documented].
- Name length limit [docs mcp].
- The meaning of remote `tools` and `toolPermissions`, and whether `request_timeout_ms` is better read as a second spelling of `tool_ms` (the plan files it in the bag) [CC bundle].
- Behaviour when an entry has both `command` and `url` (not recorded in the sheets).
- The docs sheet read the changelog only back to 2.1.339 [sheet a18d03f6]; older config changes were not searched.

---

## claude-desktop

### Locations and scopes

| Item | Value | Citation |
|---|---|---|
| File | macOS `~/Library/Application Support/Claude/claude_desktop_config.json`; Windows `%APPDATA%\Claude\claude_desktop_config.json`; Linux `~/.config/Claude/claude_desktop_config.json` | [docs https://modelcontextprotocol.io/docs/develop/connect-local-servers, 2026-12-17]; [observed on macOS] |
| Scope | user only; no project scope | [docs] |
| Table pointer | `mcpServers` | [docs]; [observed] |
| Format | JSON; the docs show no comments. Whether comments parse is not settled. | [docs] |
| Other top-level keys | `preferences` (object, about 50 app-state keys), `coworkUserFilesPath` (string). A writer must preserve them. The app's own rewrite likely drops unknown top-level keys (inferred from strip). | [observed, a18d03f6]; [CD bundle 19.28495.1 `pc`] |
| Restart | a full quit and restart is needed after editing | [docs] |

- A Windows path written as `~/AppData/Roaming/Claude` equals `%APPDATA%\Claude` only when `APPDATA` is not redirected [sheet a18d03f6].
- The Code tab of the desktop app also loads CD's file, alongside `~/.claude.json` and `.mcp.json`; the standalone CLI does not read it [docs https://code.claude.com/docs/en/desktop.md].
- Desktop Extensions (`.mcpb`, formerly `.dxt`) are stored in `Claude Extensions/`, `extensions-installations.json`, `Claude Extensions Settings/`, not in `mcpServers` [observed; inferred].
- A `claude_desktop_config.json.bak-<date>` file sits next to the config; its origin is not verified [observed].

### Layouts and dialects

One dialect: stdio entries `{command, args?, env?, extensionId?}`. No deprecated shape. Remote servers are added in the app (Settings, Connectors), not in this file [docs; CD bundle 19.28495.1 `er`].

### Entry keys

Authority: schema `er`, a zod object with default strip. The top-level `JHe` also strips [CD bundle 19.28495.1].

| Key | Type and values | Default | Unit | Transport | IR field or bag key | Citation |
|---|---|---|---|---|---|---|
| `command` | string | . | . | stdio | `Stdio.command` | [CD bundle `er`]; [docs, MCP quickstart] |
| `args` | string[] | . | . | stdio | `Stdio.args` | [CD bundle `er`] |
| `env` | record string to string | . | . | stdio | `Stdio.env` | [CD bundle `er`] |
| `extensionId` | string | . | . | stdio | `extensions.claude-desktop.extensionId` | [CD bundle `er`] |

- `cwd` is not read from config; the spawn cwd is `/` [CD bundle]. `cwd` is a stated loss.
- No `url`, `type` or `transport` is accepted [CD bundle `er`].
- Observed local entries: key sets `{args, command}` and `{args, command, env}`; none had `type` [observed].

### Transport rule

Stdio only. A remote entry is rejected per entry; a toast says "need a command, not a URL" [CD bundle `er`]. A remote server is therefore Inexpressible on CD [PLAN: bundle pass].

**Supersedes** the docs sheet and its third-party reports (GH anthropics/claude-code#37286, closed "invalid"; a blog), which said that `url`, `type` or `transport` entries could make CD drop the whole `mcpServers` block. The bundle pass found that bad entries are skipped and kept on write, so that claim does not hold for this build [PLAN: bundle pass].

### Reference syntax

None. Only `${PATH}` inside `env.PATH` is substituted [CD bundle 19.28495.1; PLAN]. `command` is resolved against an augmented PATH with `shell: false` [CD bundle].

So every `EnvRef` is unprintable on CD: in `env` it is dropped and stated; in `command` or `args` it makes the server Inexpressible [PLAN: T7, D15].

### Validation

- Unknown keys are stripped [CD bundle `er`].
- Unparseable JSON, or a non-object, leaves the load "degraded" and the app refuses to write ("parked") [CD bundle].
- Invalid `mcpServers` entries are filtered out one by one (`mUe`); the rest load, and skipped ones are kept for later writes [CD bundle].
- The app writes through a mutex (`pc`). `mcpServers` is merged against the on-disk copy, so unchanged entries keep their raw disk form, including unknown keys. The top-level object is written from the parsed config, so unknown top-level keys are likely dropped on rewrite (inferred from strip) [CD bundle].
- Names: no validation at read. Characters outside `[A-Za-z0-9_-]` become `_` in tool prefixes [CD bundle]. The CC docs say CD applies no character restriction [docs https://code.claude.com/docs/en/mcp].

### Codec-leaf facts

- Stdio only; remote is Inexpressible [PLAN: codec-leaf].
- Write only `command`, `args`, `env` (and preserve `extensionId`).
- Outside the entry: enterprise policy keys `isDesktopExtensionEnabled`, `isDesktopExtensionDirectoryEnabled`, `allowedMcpServers`, `deniedMcpServers`, `desktopMcpServersListScope`, and a Desktop `managedMcpServers` array. Device policy, not this file [docs, a18d03f6].

### Open items

- Whether comments parse in the file.
- Whether any key besides `command`, `args`, `env`, `extensionId` is honoured (the bundle schema strips the rest).
- The first-party statement on remote entries (the Help Center article tried returned 404) [sheet a18d03f6]; the bundle pass settles the behaviour of this build only.

---

## vscode

Scope of this section: the legacy editor-managed `servers` format ("Local harness"). The Copilot format (`mcpServers`) is the `copilot` host. Paths below are under `src/vs/` of `microsoft/vscode@b0f8bd8`; "VSDOC" is https://code.visualstudio.com/docs/agents/reference/mcp-configuration (source `docs/agents/reference/mcp-configuration.md` @ `vscode-docs@2bb4ed2`).

### Locations and scopes

| Scope | File | Table pointer | Citation |
|---|---|---|---|
| user, default profile | `<userDataDir>/User/mcp.json` | `servers` | [vscode@b0f8bd8 platform/userDataProfile/common/userDataProfile.ts L203 (`mcpResource: joinPath(location,'mcp.json')`), L353 (default profile location = `userRoamingDataHome`); platform/environment/common/environmentService.ts L62 (`appSettingsHome = <userDataPath>/User`)] |
| user, non-default profile | `<userDataDir>/User/profiles/<profileId>/mcp.json`; a profile with `useDefaultFlags.mcp` true uses the default profile's file | `servers` | [vscode@b0f8bd8 platform/userDataProfile/common/userDataProfile.ts L273 (`profilesHome`), L203] |
| workspace folder | `<folder>/.vscode/mcp.json` | `servers` | [VSDOC, "Local harness: Workspace"]; [vscode@b0f8bd8 workbench/contrib/mcp/browser/mcpCommands.ts, regex `\.vscode[/\\]mcp\.json$`] |
| multi-root `.code-workspace` | `settings.mcp` object in the workspace file (`{servers, inputs}`) | `settings.mcp.servers` | [vscode@b0f8bd8 platform/mcp/common/mcpResourceScannerService.ts `withProfileMcpServers`, WORKSPACE branch] |
| remote user (SSH, WSL, container) | a "USER_REMOTE" target on the remote machine; exact path not determined | `servers` | [vscode@b0f8bd8 workbench/contrib/mcp/browser/mcpMigration.ts L65-73] |
| `settings.json` `mcp` key | `mcp: { servers, inputs }`; LEGACY, auto-migrated into the user `mcp.json` and removed from settings on startup | `mcp.servers` | [vscode@b0f8bd8 workbench/contrib/mcp/browser/mcpMigration.ts L50-60, L100-101, L138] |

- `<userDataDir>` is `<appData>/<product data folder>`. `<appData>`: Windows `%APPDATA%`; macOS `~/Library/Application Support`; Linux `$XDG_CONFIG_HOME` else `~/.config`. Overrides: `VSCODE_PORTABLE`, `VSCODE_APPDATA`, `--user-data-dir` [vscode@b0f8bd8 platform/environment/node/userDataPath.ts L52, L58, L85-99]. The product folder name (`Code`, `Code - Insiders`, `VSCodium`) was not in the files read. `Code` for stable is `inferred`.
- Format: JSONC. The schema has `allowComments: true` and `allowTrailingCommas: true` [vscode@b0f8bd8 workbench/contrib/mcp/common/mcpConfiguration.ts `mcpServerSchema`]. The reader uses `parse(..., {allowTrailingComma: true, allowEmptyContent: true})` [vscode@b0f8bd8 platform/mcp/common/mcpResourceScannerService.ts L319]. A parse error makes VS Code throw (`Failed to parse scanned MCP servers`); it does not fall back to `{}`.
- VS Code's own writes re-serialize the whole file with `JSON.stringify(data, null, '\t')` and DELETE the file when `servers`, `inputs` and `sandbox` are all empty [vscode@b0f8bd8 platform/mcp/common/mcpResourceScannerService.ts `writeScannedMcpServers` L356-364]. Comments are lost whenever the editor rewrites the file. The host is not a reference for comment handling.
- Project-root rule: the file sits in each workspace folder root. No upward search is implemented in the files read.
- Combination: each file is a separate collection; name collisions follow `chat.mcp.collisionBehavior` = `disable` or `suffix` [vscode@b0f8bd8 workbench/contrib/mcp/common/mcpConfiguration.ts L88, `McpCollisionBehavior`].
- Removal: the Local harness is deprecated, announced in VS Code 1.146 release notes dated 2026-11-11, "will be removed in three months (February 2027)"; the next three months are "functionally frozen" [vscode-docs@2bb4ed2 release-notes/v1_146.md L9, L75]. The harness is what is removed. The Copilot harness "doesn't read those files directly" but `.vscode/mcp.json` and profile configurations "can be forwarded", with `${input:}` and `${command:}` rejected and `dev`, `sandbox*`, `envFile` not transferred [VSDOC, "Editor forwarding to Copilot", L51, L176-185]. Whether forwarding survives February 2027 is not stated. `vscode` keeps the legacy format until the removal [PLAN: T12].
- The Copilot CLI no longer reads `.vscode/mcp.json` since CLI 1.0.22 (2026-04-09) [github/copilot-cli changelog.md L5213].

### Layouts and dialects

| Dialect | Top level | Files | Status |
|---|---|---|---|
| editor-managed (this host) | `servers`, plus `inputs`, `sandbox` | `.vscode/mcp.json`, profile `mcp.json`, `settings.mcp` | deprecated with the Local harness |
| Copilot portable | `mcpServers` | see the copilot host | current |

Tell them apart by top-level key and file name [sheet a02e3dec]. Marketplace installs still go to `.vscode/mcp.json` [vscode@b0f8bd8 workbench/contrib/chat/browser/chat.shared.contribution.ts, setting text for `chat.mcp.workspaceRootConfig.enabled`].

### Entry keys

Authority: `mcpStdioServerSchema` and `mcpRemoteServerSchema`, both `additionalProperties: false`; the entry schema is `oneOf[stdio, remote]` [vscode@b0f8bd8 workbench/contrib/mcp/common/mcpConfiguration.ts]. Runtime types: [vscode@b0f8bd8 platform/mcp/common/mcpPlatformTypes.ts].

| Key | Type and values | Default | Unit | Transport | IR field or bag key | Citation |
|---|---|---|---|---|---|---|
| `type` | stdio: `"stdio"`; remote: `"http"` or `"sse"` | inferred (see transport rule) | . | all | `Transport`, `Remote.protocol` | [mcpConfiguration.ts schema]; the docs table says required, the code infers it |
| `command` | string | required | . | stdio | `Stdio.command` | [schema] |
| `args` | string[] | none | . | stdio | `Stdio.args` | [schema] |
| `cwd` | string; example `${workspaceFolder}` | workspace folder in a workspace | . | stdio | `Stdio.cwd` | [schema] |
| `env` | object; values string, number or null | `{}` | . | stdio | `Stdio.env` | [schema; platform/mcp/common/mcpPlatformTypes.ts `env?: Record<string,string\|number\|null>`]. The meaning of `null` was not read; `inferred`: unset or blank |
| `envFile` | string path; example `${workspaceFolder}/.env` | none | . | stdio | `Stdio.env_file` | [schema]. Precedence of `envFile` against `env` is not determined |
| `sandboxEnabled` | bool | false | . | stdio | `extensions.vscode.sandboxEnabled` | [schema]; macOS and Linux only |
| `sandbox` | object `{network:{allowedDomains[],deniedDomains[]}, filesystem:{denyRead[],allowWrite[],denyWrite[]}}`, each `additionalProperties:false` | none | . | stdio | `extensions.vscode.sandbox` | [schema `mcpSandboxSchema(true)`]; "Dialog approvals are saved here" (the editor writes it) |
| `dev` | `{watch: string or string[], debug: {type:"node"} or {type:"debugpy", debugpyPath?}}` | none | . | stdio (`debug` stdio only) | `extensions.vscode.dev` | [schema `mcpDevModeProps(true)`] |
| `url` | string; schema pattern `^https?://.+` | required | . | remote | `Remote.url` | [schema]. The docs also allow `unix:///path.sock[#/subpath]` and `pipe:///name`; the schema pattern rejects them; runtime authority (code) was not read |
| `transport` | `"http"` or `"sse"` | none | . | remote | `Remote.protocol` | [schema]; "the HTTP transport to preserve when sharing this configuration with other MCP clients"; not in the docs |
| `headers` | object of string | none | . | remote | `Remote.headers` | [schema]; "not sent to a different origin, including across redirects" |
| `oauth.clientId` | string, min length 1 | none | . | remote | `OAuth.client_id` | [schema]; the client secret is NOT in the file (OS secret store, "Set Client Secret" code lens) |
| `oauth.enterpriseManaged` | bool, default false, "(Preview)"; uses setting `mcp.enterpriseManagedAuth.idp` | false | . | remote | `OAuth.enterprise_managed` (D22) | [schema] |
| `dev` (remote) | `{watch}` only | none | . | remote | `extensions.vscode.dev` | [schema `mcpDevModeProps(false)`] |
| `version`, `gallery` | string; bool or string | . | . | all | `extensions.vscode.version`, `extensions.vscode.gallery` | in the runtime type, not in either schema; written by gallery installs; also read from an old shape `{ config: {...}, version, gallery }` which `sanitizeServer` flattens [vscode@b0f8bd8 platform/mcp/common/mcpResourceScannerService.ts L420-437]. The schema flags them but the entry works |

Top-level keys of the file: `servers`, `inputs`, `sandbox`; nothing else is allowed by the schema (`additionalProperties: false` at root) [schema].

Outside the entry, not modelled (D4):
- Top-level `inputs`: items `{type: promptString | pickString | command, id, ...}`. `promptString` {description (required), default, password}; `pickString` {description (required), options (required), default}; `command` {command (required), args} [VSDOC; schema is `inputsSchema.definitions.inputs` from `services/configurationResolver/common/configurationResolverSchema.ts`, not read].
- Top-level `sandbox` (deny rules shared by all servers; `allowedDomains` and `allowWrite` are ignored at root) [VSDOC].
- Settings `chat.mcp.access`, `chat.mcp.discovery.enabled` (object over `claude-desktop`, `copilot`, `windsurf`, `cursor-global`, `cursor-workspace`; default only `copilot` true), `chat.mcp.workspaceRootConfig.enabled`, `chat.mcp.apps.enabled`, `chat.mcp.autostart`, `chat.mcp.serverSampling`, `chat.mcp.collisionBehavior`, `chat.agent.sandbox.mcpServers`, `mcp.enterpriseManagedAuth.idp` [mcpConfiguration.ts; VSDOC].
- Tool approval and enabled state live in editor state, not the file [docs, migration page L121].

### Transport rule

Loader rule: if `type` is not exactly `stdio` or `http`, it is REPLACED by `command ? stdio : http`. A missing `type` is fine; `"type":"sse"` is normalised to `http` and the label is lost. Only `transport: "sse"` pins SSE [vscode@b0f8bd8 platform/mcp/common/mcpResourceScannerService.ts `sanitizeServer` L441-446; platform/mcp/common/mcpPlatformTypes.ts; workbench/contrib/mcp/common/mcpTypes.ts L788 `transport?: 'sse'|'streamable-http'`].
- Client behaviour: "tries Streamable HTTP first and falls back to SSE" [VSDOC]. Unix sockets and Windows named pipes are supported [VSDOC]. WebSocket is not supported: `type: "ws"` is refused by the normaliser [vscode@b0f8bd8 `pluginParsers.ts` `normalizeMcpServerConfiguration`].
- Both `command` and `url` present: stdio wins in `sanitizeServer` (`command` truthy); the schema rejects it (`inferred`).

### Reference syntax

- Syntax `${name}` or `${name:arg}` [vscode@b0f8bd8 workbench/services/configurationResolver/common/variableResolver.ts L169-330].
- `${env:NAME}`: the VS Code process env (Windows lookup lowercases the name). UNDEFINED gives the empty string. A missing name is an error [variableResolver.ts L169-177].
- `${config:setting}`: error if undefined or structured. `${input:id}`: resolved through the file's `inputs` (prompted; secrets kept in the editor's input storage). `${command:id}`: runs a VS Code command. `${workspaceFolder}` and `${workspaceRoot}`: error with no folder, or multi-root without scope. Also `${cwd}`, `${userHome}`, `${pathSeparator}` and `${/}`, `${pathListSeparator}` and `${:}`, `${file*}`, `${execPath}`, `${extensionInstallFolder}`. The full list is on https://code.visualstudio.com/docs/reference/variables-reference, which was not read.
- Applied to all string values in the entry [VSDOC]. Whether JSON KEYS (env names) are resolved: `collectMcpInputIds` scans keys as well as values (`inferred` yes for `${input:}` detection); not verified for resolution.
- No escape syntax was found. Bare `$VAR` is literal. A literal `${X}` therefore cannot be written: it is dropped from the field and stated, and the server is Inexpressible if the field is required [PLAN: T7, D15].
- The Copilot format does not understand `${env:NAME}` or `${input:}`; migration rewrites `${env:NAME}` to `${NAME}` [vscode@b0f8bd8 `mcpServerCustomizationMigration.ts` header comment L876-884].
- `${input:id}` decodes to a `HostRef`; its definition sits in top-level `inputs`, outside the entry, and does not travel [PLAN: D4 limit]. `${workspaceFolder}` and `${userHome}` are `DirRef` [PLAN: T2].

### Validation

- The schema marks unknown keys as errors in the editor (squiggles); `required: ['url']` for remote [mcpConfiguration.ts].
- The loader does no schema validation; only `sanitizeServer` normalises `type` [vscode@b0f8bd8 platform/mcp/common/mcpResourceScannerService.ts L81-140, L420-446]. So unknown keys are not rejected at load and are carried through (`inferred`; runtime effect of an unknown key not verified).
- Server names: no constraint in the schema. Names form collection ids `<prefix>.<name>` [mcpConfiguration.ts].

### Codec-leaf facts

- `type: sse` is rewritten to `http` by the loader, so write `type` and `transport: sse` [PLAN: codec-leaf].
- `env` values may be numbers or null [PLAN: codec-leaf; mcpPlatformTypes.ts].
- Preserve the top-level `inputs` and `sandbox` blocks when rewriting the file [mcpResourceScannerService.ts].
- Do not rely on comment survival if VS Code itself rewrites the file; Hatch's own writer should keep comments [sheet a02e3dec].

### Open items

- The product data folder name per edition [sheet a02e3dec, open question 1].
- Whether `.vscode/mcp.json` forwarding survives the February 2027 removal [VSDOC is silent].
- The exact removal day (the notes say only "February 2027"); the body of the GitHub changelog of 2026-11-16 was not read.
- The full variable list; `envFile` against `env` precedence; the meaning of `env: null`; whether env KEYS are resolved.
- The exact path of the USER_REMOTE target; the default value of `chat.mcp.workspaceRootConfig.enabled`.
- Runtime handling of `unix://` and `pipe://` URLs against the schema pattern.

---

## copilot

Covers the Copilot CLI (`copilot`), the Copilot SDK, and the VS Code Copilot harness. One current dialect, `mcpServers`. The CLI is closed source, so completeness cannot be proven for undocumented keys.

### Locations and scopes

| Scope | File | Table pointer | Citation |
|---|---|---|---|
| user | `~/.copilot/mcp-config.json`, or `$COPILOT_HOME/mcp-config.json` | `mcpServers` | [vscode@b0f8bd8 platform/mcp/common/mcpCopilotGlobalConfiguration.ts L12-14 (`joinPath(copilotHome ?? joinPath(homedir,'.copilot'), 'mcp-config.json')`)]; [VSDOC] |
| project | `.mcp.json` in any directory from cwd up to the repo root; closer to cwd wins | `mcpServers` (wrapped) or bare | [GH-CLI https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-mcp-servers]; [github/copilot-cli changelog.md L1749, L5419, L4503, L5213] |
| project, shared | `.github/mcp.json`, committed | same | [GH-CLI]; [github/copilot-cli changelog.md] |
| session only | `--additional-mcp-config <json\|@file>`; later overrides earlier | . | [github/copilot-cli changelog.md L6498-6502] |

- In one directory `.mcp.json` beats `.github/mcp.json` ("ignored when the same directory has a .mcp.json", not merged). Project overrides user. Project servers load only after folder trust [GH-CLI; github/copilot-cli changelog.md].
- `COPILOT_HOME` replaces the default location; "VS Code doesn't check both" [VSDOC]. `--config-dir` is deprecated in favour of it [github/copilot-cli changelog.md L4954].
- The VS Code Copilot harness reads the same user file on the machine where the harness runs, and workspace `.mcp.json` at the workspace root [VSDOC, "Configuration file location"]. VS Code does not document `.github/mcp.json`. VS Code also lists `GitHub Copilot CLI` as a discovery source (`chat.mcp.discovery.enabled`, `copilot`, default true) [sheet a02e3dec].
- Format: VS Code reads the user file with strict `JSON.parse` [vscode@b0f8bd8 platform/mcp/common/mcpCopilotGlobalConfiguration.ts `parseCopilotGlobalMcpConfiguration`]. The CLI "loads workspace MCP servers from `.mcp.json` and `.github/mcp.json` even when those files contain comments or trailing commas" [github/copilot-cli changelog.md 1.0.116, 2026-11-25, L736]. VS Code reads workspace `.mcp.json` with a JSONC parser. Whether the CLI tolerates comments in `mcp-config.json` is not settled (a changelog line, L1561, hints at tolerance). A codec should write strict JSON to the user file and tolerate JSONC on read [sheet a02e3dec].
- Project files accept a bare form without the `mcpServers` wrapper [github/copilot-cli changelog.md 0.0.401, 2026-02-03, L5982; GH-CLI "Bare format (project files only)"; vscode@b0f8bd8 platform/mcp/common/mcpWorkspaceConfiguration.ts `parseWorkspaceRootMcpConfiguration` L83-100]. A server literally named `mcpServers` in a bare file clashes; VS Code refuses to add it [vscode@b0f8bd8 mcpResourceScannerService.ts L101].
- Windows form of `~/.copilot` is `%USERPROFILE%\.copilot` (`inferred`).
- Hatch's `copilot` project scope is `<project_dir>/.mcp.json` only [PLAN: T12, I8]. `.github/mcp.json` and the up-walk are read-side facts: they go into `Location.notes`, never become a target.
- Collision: CP project and CC project both resolve to `<dir>/.mcp.json` `mcpServers` [PLAN: T11, I6].
- Untrusted project folders: servers load only after folder trust [GH-CLI]. Both the trust gate and the up-walk to the repo root are candidates for `Location.notes` [PLAN: T6 lists Copilot's up-walk].

### Layouts and dialects

One layout: `mcpServers.<name>`, wrapped, or bare in project files. It is a Claude-style format with Copilot extras (`tools`, `oauthClientId`, ...). Differences to the legacy `servers` dialect: top-level key, `${NAME}` instead of `${env:NAME}`, no `inputs`, `envFile`, `dev`, `sandbox*` [VSDOC table].

`type` history: CLI 0.0.370 (2025-12-18) "STDIO type as synonymous for Local"; 1.0.29 (2026-04-16) remote `type` may be omitted, default http; 1.0.49 (2026-05-18) the CLI displays `stdio` instead of `local` (display only) [github/copilot-cli changelog.md]. A VS Code comment says `stdio` is "the canonical stdio type. The Copilot CLI also reads the legacy `local` alias, but other readers may not" [vscode@b0f8bd8 platform/mcp/common/mcpCopilotConfiguration.ts L10]. VS Code writes `stdio` (`toCopilotMcpServerConfiguration`) but its generation schema lists `type: enum ['local']` [vscode@b0f8bd8 mcpConfigurationGeneration.ts L36]: inconsistent inside VS Code.

### Entry keys

Union of three sources: the SDK tables (types, defaults), VS Code reader and writer code, and the CLI changelog [sheet a02e3dec]. Completeness for undocumented keys cannot be proven.

| Key | Type and values | Default | Unit | Transport | IR field or bag key | Citation |
|---|---|---|---|---|---|---|
| `type` | `stdio`, `local` (alias), `http`, `sse` (legacy); `streamable-http` is read by VS Code's normaliser only | local: `local`; remote: `http` when omitted | . | all | `Transport`, `Remote.protocol` | [GH-SDK https://docs.github.com/en/copilot/how-tos/copilot-sdk/features/mcp, "defaults to local"]; [github/copilot-cli changelog.md 1.0.29]; [vscode@b0f8bd8 `pluginParsers.ts` `normalizeMcpServerConfiguration`] |
| `command` | string | required | . | stdio | `Stdio.command` | [GH-SDK] |
| `args` | string[] | the SDK says required; VS Code writes `[]` | . | stdio | `Stdio.args` | [GH-SDK]; [vscode@b0f8bd8 `toCopilotMcpServerConfiguration`] |
| `env` | object of string; values LITERAL, use `${NAME}` to reference a host variable; `PATH` and a few platform variables inherited | none | . | stdio | `Stdio.env` | [GH-CLI]; [github/copilot-cli changelog.md 0.0.340 (2025-10-13) L6540; 1.0.108 L1777] |
| `cwd` | string | none | . | stdio | `Stdio.cwd` | [GH-SDK]. VSDOC: "Supported in the user-config form only"; the CLI adds `COPILOT_SESSION_CWD` for expansion [github/copilot-cli changelog.md 1.0.107 L1818] |
| `url` | string | required | . | http, sse | `Remote.url` | [GH-SDK] |
| `headers` | object of string | none | . | http, sse | `Remote.headers` | [GH-SDK] |
| `tools` | string[]: `["*"]` all, `[]` none, or names | the CLI doc says `["*"]`; the SDK doc states none (conflict, not settled) | . | all | `ToolPolicy.allow`: `["*"]` ↔ `None` (all), `[]` ↔ `()` (none), names ↔ names. Encoding `None` (omit the key, or write `["*"]` as VS Code does) is not settled, because the default is in conflict | [GH-CLI]; [GH-SDK]; [VSDOC]. Allow list only ("no separate allow or disallow configuration"; does not bypass approvals). VS Code writes `["*"]` [vscode@b0f8bd8 `toCopilotMcpServerConfiguration`] |
| `timeout` | number | 180000 ("the 180,000 ms default that applies when no `timeout` is set") | ms | all | `Timeouts.tool_ms` | [GH-SDK]; [github/copilot-cli changelog.md L1089] |
| `oauthClientId` | non-empty string; flat, NOT nested `oauth` | none | . | http, sse | `OAuth.client_id` | [GH-SDK]; [VSDOC]. Legacy nested `oauth.clientId` and `oauth.callbackPort` are migrated by the CLI to `oauthClientId` and `auth.redirectPort` [github/copilot-cli changelog.md 1.0.52 L4750] |
| `oauthScopes` | non-empty string[] of RFC 6749 tokens | none | . | http, sse | `OAuth.scopes` | [GH-SDK]. "Requires `oauthClientId`" in the SDK doc, relaxed in CLI 1.0.124 (2026-12-09) [github/copilot-cli changelog.md L151] |
| `auth.redirectPort` | integer (CLI 1.0.49, 2026-05-18: "pin the OAuth callback to a fixed port") | none | port | http, sse | `OAuth.callback_port` | [github/copilot-cli changelog.md L4799] |
| `oauthPublicClient` | bool | none | . | http, sse | `extensions.copilot.oauthPublicClient` | [GH-SDK] |
| `oauthGrantType` | string, for example `client_credentials` | none | . | http, sse | `extensions.copilot.oauthGrantType` | [GH-SDK] |

Other sub-keys of `auth` are not settled [github/copilot-cli changelog.md L4799].

Unknown-key facts that matter [sheet a02e3dec]:
- VS Code's own writer rejects keys outside {`type`, `command`, `args`, `env`, `cwd`} (local) and {`type`, `url`, `headers`, `transport`, `oauth`} (remote) when it writes the user file, and "tolerates CLI-owned entries" when reading [vscode@b0f8bd8 `getCopilotGlobalMcpConfigurationError`, mcpCopilotGlobalConfiguration.ts L17-18, L21-25]. Its reader copies only type, transport, command, url, args, env, envFile, cwd, headers, oauth or oauthClientId, dev, and ignores `tools` and `timeout` [vscode@b0f8bd8 `normalizeMcpServerConfiguration`]. A VS Code round trip would drop CLI-owned keys: a codec must preserve unknown keys.
- The VS Code workspace `.mcp.json` writer allows only {type, command, args, env} (local) and {type, url, headers, transport} (remote) on NEW installs and rejects any `${`; existing files are read more liberally [vscode@b0f8bd8 `getWorkspaceRootMcpConfigurationError`].
- VS Code's discovery reader honours both `oauth.clientId` and `oauthClientId` [vscode@b0f8bd8 `nativeMcpDiscoveryAdapters.ts` `getOAuthClientId`].

Outside the entry, not modelled (D4): the `disabled` state (`copilot mcp disable` persists it; location not given; "not stored in mcp-config.json" [VSDOC migration page]); SDK `disabledMcpServers` session option; org policy allow-list and registry URL; folder trust; `COPILOT_MCP_TOOL_CACHE`; VS Code settings `chat.mcp.*`; `permissions` under Copilot managed settings [sheet a02e3dec].

### Transport rule

- VS Code reader: `type` `local` or `stdio`, or no `type` and `command`, gives stdio; `type` `http`, `streamable-http` or `sse`, or no `type` and `url`, gives remote; an `sse` label or `transport: sse` gives SSE; `ws` is dropped. A stdio entry without `command`, or a remote entry without `url`, is dropped silently [vscode@b0f8bd8 `pluginParsers.ts` L563-594].
- CLI: `type` explicit; an omitted `type` on remote defaults to http [github/copilot-cli changelog.md 1.0.29]; omitted on local the SDK says "defaults to local" [GH-SDK]. Both `command` and `url`: not settled.
- Supported: stdio, http (streamable), sse (legacy, "deprecated in the MCP specification but still supported" [GH-CLI search result]). WebSocket: VS Code drops it; the CLI is not documented.

### Reference syntax

- Syntax: `$VAR`, `${VAR}`, `${VAR:-default}`. Names `[A-Za-z_][A-Za-z0-9_]*`. A default ends at its matching `}` (nested `${}` and `$()` are tracked; an unquoted `\}` escapes). The default is substituted literally and never re-expanded. A string over 1000 UTF-16 units is returned unexpanded. Windows lookup is case-insensitive. UNDEFINED with no default: the reference is left verbatim; a variable set to the empty string resolves to empty. There is no `$$` escape [vscode@b0f8bd8 platform/mcp/common/envVarResolution.ts, a port of "the Copilot runtime's `env_var_resolution` primitive"].
- Where: stdio `command`, each `args` item, `env` values (never names); remote URL (only if `URL.canParse` accepts the unexpanded URL, so no reference in the scheme, port, whole URL, or a `:-` default of the host) and `headers` values (never names) [vscode@b0f8bd8 `mcpEnvironmentVariableExpansion.ts`; VSDOC]. Which other fields the CLI expands is not documented.
- VS Code applies only `${VAR}` and `${VAR:-default}` and treats bare `$VAR` as literal; the Copilot runtime also resolves bare `$VAR`. A codec that writes `$VAR` would behave differently in the two readers [sheet a02e3dec].
- `${env:NAME}` and `${input:}` are not understood by the Copilot format [vscode@b0f8bd8 mcpEnvironment grammar comment].
- CLI history: before 0.0.340 `env` values were env-var NAMES; since then they are literal [github/copilot-cli changelog.md L6540].
- No directory variable is documented. The CLI adds `COPILOT_SESSION_CWD` for expansion (CLI 1.0.107, changelog L1818); that is an environment variable, so it would be an `EnvRef` (inferred).

### Validation

- CLI: "A mistyped server in your own mcp-config.json is now reported at startup and in mcp list" [github/copilot-cli changelog.md L1616]. An invalid entry in a trusted workspace `.mcp.json` is a warning and the server is skipped [L2137, L2777]. An unparsable file names the file in the error [L1561]. Unknown keys: not settled.
- VS Code: ignores unknown keys when reading; refuses to write them to the user file (above).
- Names: `disabledMcpServers` and `/mcp disable` match names exactly [GH-SDK]. No character constraint was found. VS Code reserves only the bare-file clash with `mcpServers`.

### Codec-leaf facts

- Read `local` and `stdio`; write `stdio` [PLAN: codec-leaf; vscode@b0f8bd8 mcpCopilotConfiguration.ts L10].
- `.mcp.json` may be wrapped or bare [PLAN: codec-leaf]. The user file must be wrapped.
- Write strict JSON to the user file; tolerate JSONC on read.
- `env` values are literal: use `${NAME}` for references.
- Handle the IR-mapped keys (`tools`, `timeout`, `oauthClientId`, `oauthScopes`, `auth.redirectPort`) through the mapping. Preserve unknown keys and the bag keys (`oauthPublicClient`, `oauthGrantType`, other `auth.*`) on rewrite: VS Code's reader ignores them, and a naive round trip through it would drop them.

### Open items

- Whether the CLI tolerates comments in `mcp-config.json`; whether it rejects or ignores unknown per-server keys.
- Whether `auth` has sub-keys beyond `redirectPort`.
- `env` null or number handling: VS Code writes `env` unmodified, the SDK says strings.
- The default of `tools`: `["*"]` (CLI doc) or none (SDK doc).
- What happens with `command` and `url` together.
- Websocket support in the CLI.
- The body of the GitHub changelog of 2026-11-16 (not read).

---

## cursor

Authority: https://docs.grok.com/build/agents-window/mcp [docs, 2026-12-17]. `https://cursor.com/docs/mcp` answers HTTP 308 to it (verified with `curl -I`, 2026-12-17); `cursor.com/docs/mcp.md` still serves the same markdown. The docs call the product "Grok Build" but keep Cursor paths (`.cursor/mcp.json`, `~/.cursor/mcp.json`, `cursor-agent`, `vscode.cursor.mcp`). A separate "Terminal UI" (`grok`) uses `[mcp_servers]` in `config.toml` and `~/.grok/` and also reads `.cursor/mcp.json`: a different host, not Cursor [sheet a02e3dec]. Closed source; no code check is possible.

### Locations and scopes

| Scope | File | Table pointer | Citation |
|---|---|---|---|
| global (user) | `~/.cursor/mcp.json` | `mcpServers` | [docs https://docs.grok.com/build/agents-window/mcp, "Configuration locations"] |
| project | `<project>/.cursor/mcp.json` | `mcpServers` | [same] |
| programmatic | `vscode.cursor.mcp.registerServer()` (not a file) | . | [same] |
| team or cloud | dashboard "Plugins & MCPs"; hosted Cloud Agents do not read `~/.cursor/mcp.json`; self-hosted workers read command and loopback-URL servers from the worker's own `~/.cursor/mcp.json` | . | [same]; customize-cursor page |

- Format: JSON. Comment tolerance is not documented (not settled).
- Per OS: the docs give only `~`-relative paths. The Windows form `%USERPROFILE%\.cursor\mcp.json` is `inferred`. The editor and the legacy `cursor-agent` CLI both read `~/.cursor/mcp.json`.
- Combination: "Both files are merged. If the same server name appears in both, the project-level config takes priority" [docs https://docs.grok.com/build/agents-window/help/customization/mcp].
- Project-root rule: `${workspaceFolder}` is "the folder that contains `.cursor/mcp.json`". An upward directory search is not documented. `${workspaceFolder}` in the global file is not documented.
- VS Code reads both Cursor files as a discovery source but honours only command, args, env, url, headers, oauth, ignoring `type`, `envFile`, `auth` [vscode@b0f8bd8 `nativeMcpDiscoveryAdapters.ts` `CursorDesktopMpcDiscoveryAdapter`].

### Layouts and dialects

One dialect: Claude-style `mcpServers`. No deprecated variant is documented. Transport is by key [docs].

### Entry keys

| Key | Type and values | Default | Unit | Transport | IR field or bag key | Citation |
|---|---|---|---|---|---|---|
| `type` | the stdio table lists `"stdio"` and marks it required, but the three JSON examples omit it; allowed values for remote are NOT documented | not stated | . | stdio | `Transport` | [docs]. Internal inconsistency. [PLAN: raw-doc pass] remote entries are written as `url` only and decode to `auto`; `type` is never written for Cursor remote |
| `command` | string | required | . | stdio | `Stdio.command` | [docs] |
| `args` | string[] | none | . | stdio | `Stdio.args` | [docs] |
| `env` | object of string; supports `${env:NAME}` | none | . | stdio | `Stdio.env` | [docs] |
| `envFile` | string path, for example `.env`, `${workspaceFolder}/.env` | none | . | stdio ONLY ("Remote servers (HTTP/SSE) do not support `envFile`") | `Stdio.env_file` | [docs]; the interpolation field list omits `envFile` though an example uses `${workspaceFolder}` in it |
| `url` | string | required | . | remote | `Remote.url` | [docs] |
| `headers` | object of string | none | . | remote | `Remote.headers` | [docs] |
| `auth.CLIENT_ID` | string, required inside `auth` | none | . | entries with `url` | `OAuth.client_id` | [docs] |
| `auth.CLIENT_SECRET` | string, optional (confidential clients) | none | . | entries with `url` | `OAuth.client_secret` | [docs] |
| `auth.scopes` | string[], optional; omitted means discover `scopes_supported` from `/.well-known/oauth-authorization-server` | none | . | entries with `url` | `OAuth.scopes` | [docs] |

Nothing else is documented per entry. No `cwd`, `disabled`, `timeout`, `tools` is documented; whether they are accepted is not settled. The enable toggle lives in the UI; tool approval in `permissions.json` [docs https://docs.grok.com/build/agents-window/reference/permissions, not read]. A forum report (forum.cursor.com, version 2.5.17) says a present `CLIENT_SECRET` makes the client ignore the `client_credentials` grant [secondary, not needed for the codec].

Outside the entry, not modelled (D4): team servers and marketplace installs, allowlist and network controls, enable and disable toggles, OAuth tokens, `permissions.json`, run modes [docs].

### Transport rule

Documented transports: stdio, SSE, Streamable HTTP. In practice `command` gives stdio; `url` gives remote (the client picks SSE or HTTP; a help page even shows an `/sse` URL without `type`). No WebSocket. The rule when both `command` and `url` are present is not documented [docs].

### Reference syntax

- Applies to `command`, `args`, `env`, `url`, `headers` and `auth` values [docs, "Config interpolation"; PLAN: raw-doc pass].
- Syntax: `${env:NAME}`, `${userHome}`, `${workspaceFolder}`, `${workspaceFolderBasename}`, `${pathSeparator}`, `${/}`.
- No `${VAR}` without `env:` is documented; no default syntax; no escape; undefined-variable behaviour is not documented.

### Validation

Not documented: unknown keys, required keys beyond `command` and `url`, server-name rules [docs]. Inferred: avoid `:` in names, because permissions use `server:tool` [PLAN: raw-doc pass].

### Codec-leaf facts

- Write a remote entry as `url` (+ `headers`, `auth`) with no `type`; decode a remote entry to `auto` [PLAN: raw-doc pass].
- `envFile` is stdio only; never write it on a remote entry.
- Do not emit `http` or `sse` as `type` for Cursor [sheet a02e3dec correction row].
- `auth` values support interpolation [docs].

### Open items

Cursor, all from the docs being silent [PLAN: still unverified; a02e3dec open question 6]: allowed `type` values for remote; `envFile` precedence against `env`; undefined-variable behaviour; unknown-key handling; comment tolerance; parent-directory search; `${workspaceFolder}` in the global file; behaviour with `command` and `url` together.

---

## kiro

Sources: raw docs `kiro.dev/docs/mcp/configuration.md` (K1, "Page updated: December 15, 2026"), `/docs/custom-agents/configuration-reference.md` (K2), `/docs/mcp/security.md`, `/docs/reference/cli-commands.md`, issues repo, all read 2026-12-17 [PLAN: raw-doc pass]. The earlier sheet [sheet a793109b] used WebFetch, which returns a paraphrase, so its `docs` items are lower grade. Where the raw-doc pass and that sheet differ, the raw-doc pass is used and the text says so. `kiro.dev/docs/cli/mcp/configuration/` and `/docs/cli/custom-agents/...` redirect to the same pages [sheet a793109b]. No JSON schema was found.

### Locations and scopes

| Scope | File | Table pointer | Citation |
|---|---|---|---|
| user | `~/.kiro/settings/mcp.json` | `mcpServers` | [K1, https://kiro.dev/docs/mcp/configuration/] |
| workspace (project) | `.kiro/settings/mcp.json` | `mcpServers` | [K1] |
| agent | `mcpServers` field inside an agent JSON file at `.kiro/agents/` (workspace) or `~/.kiro/agents/` (global) | `mcpServers` | [K2]; a third level, non-goal [PLAN: I1] |

- The IDE and the CLI use the same paths. `mcpServers` is the only root key of `mcp.json`, plus the user-only `identityProvider` [K1].
- Merge: workspace and user merge, workspace wins on the same name; the agent config overrides workspace, which overrides global [K1]. Hot reload on save [K1].
- Agent `includeMcpJson` (bool): when true the agent also gets servers from the user and workspace `mcp.json`; default not stated [K2].
- Project-root rule: "current workspace"; the agent page says `<cwd>/.kiro/settings/mcp.json`. Whether it walks up is not settled [K1, K2].
- Per OS: no differences are documented (home-relative). Comments in the JSON: not stated [K1].

### Layouts and dialects

One layout: `mcpServers.<name>`. No dialects documented [K1].

### Entry keys

| Key | Type and values | Default | Unit | Transport | IR field or bag key | Citation |
|---|---|---|---|---|---|---|
| `command` | string | required for local | . | stdio | `Stdio.command` | [K1] |
| `args` | array | none | . | stdio | `Stdio.args` | [K1] |
| `env` | object; `${VAR}` expanded | none | . | stdio (K1 also lists `env` on the remote table: "env var object for the server process") | `Stdio.env` | [K1, K2] |
| `url` | string; HTTPS, HTTP only for localhost | required for remote | . | remote | `Remote.url` | [K1] |
| `headers` | object; `${VAR}` expanded | none | . | remote | `Remote.headers` | [K1] |
| `disabled` | bool | false | . | both | `ServerSpec.enabled` (inverted) | [K1]; spelling confirmed [PLAN: raw-doc pass] |
| `autoApprove` | array of tool names; `"*"` approves all | none | . | both | `ToolPolicy.auto_approve` | [K1]; confirmed [PLAN: raw-doc pass] |
| `disabledTools` | array; hidden from the agent | none | . | both | `ToolPolicy.deny` | [K1]; confirmed [PLAN: raw-doc pass] |
| `timeout` | number; connection or handshake timeout | 60000 | ms | both | `Timeouts.startup_ms` | [K2] default 60000; [PLAN: raw-doc pass]. The WebFetch sheet said "CLI only"; the raw-doc pass did not restate it |
| `timeoutMs` | number; alias of `timeout` (CLI V2, and V3 from 3.4.0) | . | ms | both | `Timeouts.startup_ms` | [K1]; if both are set, `timeout` wins [PLAN: raw-doc pass; a04f04c4] |
| `requestTimeout` | number; per tool call | unset | ms | both | `Timeouts.tool_ms` | [PLAN: raw-doc pass]. IDE 1.7.43+; CLI 3.10.3 and earlier do not read it. **Supersedes** the WebFetch sheet's "CONFLICT between pages" (K1 "IDE only" against K2). The WebFetch sheet also gave semantics: `0` means no limits; unset means a 24 h total with an idle cap of 5 min remote and 30 min local [sheet a793109b, paraphrase] |
| `oauth.clientId` | string | . | . | remote | `OAuth.client_id` | [K1] |
| `oauth.clientSecret` | string | . | . | remote | `OAuth.client_secret` | [K1]; read by CLI V2 only (IDE and CLI V3 ignore it) [PLAN: raw-doc pass] |
| `oauth.issuer` | string | . | . | remote | `OAuth.issuer` | [K1]; CLI 3.9.0+ |
| `oauth.redirectUri` | string | . | . | remote | `OAuth.redirect_uri` | [K1] |
| `oauth.clientMetadataUrl` | string | . | . | remote | `OAuth.client_metadata_url` | [K1] |
| `oauth.oauthScopes`, `oauth.scopes` | array; `scopes` is a fallback alias | . | . | remote | `OAuth.scopes` | [K1] |
| `oauthScopes` (top level of the entry, sibling of `oauth`) | array | `openid`, `email`, `profile`, `offline_access` | . | remote | `OAuth.scopes` | [K1] |
| `oauth.mode` | `browser` (default), `enterprise`, `auto`; CLI V3 also `client-credentials` (3.10.1+) | `browser` | . | remote | `enterprise` ⇔ `OAuth.enterprise_managed = true` (D22); other values `extensions.kiro.oauth.mode` | [K1] |
| `identityProvider` | object: `issuer` (required), `clientId` (required), `name`, `authorizationEndpoint`, `tokenEndpoint` | . | . | user file only | not an entry key (outside the entry) | [K1]; ignored in the workspace file; IDE 1.4.236+, CLI V3 3.5.0+; the keys come from a paraphrase and the table was not fully quoted |

- Scope precedence when several are set: top-level `oauthScopes`, then `oauth.oauthScopes`, then `oauth.scopes`; except CLI V2, where `oauth.oauthScopes` wins [K1]. Clients disagree on precedence, so the codec writes the top-level one only [PLAN: raw-doc pass].
- `oauth` is ignored by Web and Mobile Kiro [K1].
- `cwd` and `envFile` are not documented; `type` is not in the entry tables (it appears only in examples) [sheet a04f04c4].

Outside the entry, not modelled (D4): `identityProvider`; agent `tools` patterns `@server`, `@server/tool`, `@mcp`; `includeMcpJson`; the IDE setting "Mcp Approved Env Vars"; credentials stored through `/mcp auth` or a dialog [sheet a793109b; K2].

### Transport rule

Local if `command`, remote if `url` [K1; inferred by the sheet]. `type` is undocumented in plain `mcp.json` and is never written [PLAN: raw-doc pass]. A remote needs HTTPS (HTTP for localhost) [K1]. SSE is not mentioned, so "no SSE" is not determinable [sheet a793109b].

### Reference syntax

- `${VAR}` is documented for `env` and `headers` values [K1, K2; PLAN: raw-doc pass].
- The IDE expands only variables approved in the setting "Mcp Approved Env Vars"; the CLI's behaviour is not described [K1].
- Not documented for `command`, `args`, `url` [sheet a793109b]. Defaults, escapes and undefined-variable behaviour: not settled [PLAN: still unverified].

### Validation

Unknown keys and name constraints: not settled [sheet a793109b; PLAN: still unverified].

### Codec-leaf facts

- Write `disabled`, `autoApprove` (`"*"` for all tools, else names), `disabledTools` [PLAN: raw-doc pass].
- `timeout` is the handshake (startup); `requestTimeout` is per tool call [PLAN].
- Write top-level `oauthScopes` only [PLAN].
- Never write `type` [PLAN].
- Avoid `:` in names (permissions use `server:tool`; inferred) [PLAN].

### Open items

- Unknown-key handling; name constraints.
- Interpolation outside `env` and `headers`; defaults, escapes, undefined behaviour; whether `command`, `args`, `url` expand.
- The set of `type` values, and whether SSE is supported.
- Whether comments parse; whether the lookup walks up from cwd.
- Whether `env` is honoured on a remote entry (K1 lists it on the remote table).
- Whether `timeout` is CLI only (the paraphrase says so).
- The exact shape of `identityProvider` (outside the entry; not needed for the codec).

---

## gemini

Pinned ref `google-gemini/gemini-cli@34a994f`. Citations below write `gemini@34a994f` plus the path; the sheet abbreviated them `G:path:line`.

### Locations and scopes

| Scope | File | Table pointer | Citation |
|---|---|---|---|
| user | `~/.gemini/settings.json` (home = `$GEMINI_CLI_HOME` if set, else the OS home) | `mcpServers`; `mcp` (global rules) | [gemini@34a994f packages/core/src/utils/paths.ts:22-28; packages/core/src/config/storage.ts:54-79] |
| workspace (project) | `<workspaceDir>/.gemini/settings.json`; `workspaceDir` = `process.cwd()` at launch | `mcpServers` | [gemini@34a994f packages/core/src/config/storage.ts:204, 344-346; packages/cli/src/config/settings.ts:1895-1912; packages/cli/src/commands/mcp/add.ts:45-60] |
| system | macOS `/Library/Application Support/GeminiCli/settings.json`; Linux `/etc/gemini-cli/settings.json`; Windows `C:\ProgramData\gemini-cli\settings.json`; override env `GEMINI_CLI_SYSTEM_SETTINGS_PATH` | `mcpServers` | [gemini@34a994f packages/cli/src/config/settings.ts:124-135]. Non-goal [PLAN: I1] |
| system defaults | sibling `system-defaults.json`; override env `GEMINI_CLI_SYSTEM_DEFAULTS_PATH`; lower than user | . | [gemini@34a994f packages/cli/src/config/settings.ts:137-145] |
| extension | `gemini-extension.json` inside an extension may carry `mcpServers` (the entry has `extension` metadata); not a settings file | . | [gemini@34a994f packages/core/src/config/config.ts:516]; file shape not read |
| admin (remote) | Code Assist admin allowlist overrides `url`, `type`, `trust` and strips `command`, `args`, `env`, `cwd`, `tcp` | . | [gemini@34a994f packages/core/src/code_assist/admin/mcpUtils.ts:11-60] |

- Table key: top-level `mcpServers.<name>` in each settings file [gemini@34a994f settingsSchema.ts:165-176].
- Project-root rule: workspace = cwd at launch (`mcp add` calls `loadSettings(process.cwd())`). No walk-up to a parent or git root was found (`inferred` from the code path). Workspace settings load ONLY if the folder is trusted. If the workspace dir equals the home dir it is treated as the user file [gemini@34a994f storage.ts:204,344-346; settings.ts:1895-1912; add.ts:45-60]. Untrusted-folder note [PLAN: T6].
- Combination: `mcpServers` merge strategy is `SHALLOW_MERGE` by server name (the later scope replaces the whole entry). The precedence order between scopes was not verified. `mcp.allowed` consolidates as the intersection of all lists, `mcp.excluded` as the union [gemini@34a994f settings.ts:590-625].
- Format: JSON with comments, read as `JSON.parse(stripJsonComments(content))` [gemini@34a994f settings.ts:1778]. `strip-json-comments` does not remove trailing commas unless asked and the option is not passed (library default, `inferred`), so a trailing comma is a parse error and the file is treated as empty. Gemini's own writes use a format-preserving editor (`updateSettingsFilePreservingFormat`, settings.ts:56), so comments survive its edits.
- `gemini mcp add` writes `mcpServers.<name>` to `--scope user` or to the workspace file, and refuses workspace scope when workspace == home or the folder is untrusted. It writes `url` + `type: "sse"|"http"` for remote and bare `command/args/env` (no `type`) for stdio [gemini@34a994f add.ts:45-150].

### Layouts and dialects

| Shape | How to recognise | Read | Written today |
|---|---|---|---|
| `httpUrl` (Streamable HTTP) | key `httpUrl` | yes, highest priority; warns when `httpUrl` and `url` are both present | no ("httpUrl is deprecated in favor of url + type") [gemini@34a994f config.ts:507; mcp-client.ts:2464-2472] |
| `url` + `type: "sse"\|"http"` | key `type` | yes | yes (`gemini mcp add`) |
| `url` only | neither `type` nor `httpUrl` | yes: Streamable HTTP first, SSE fallback | not written by the CLI |

The docs still describe `url` as the "SSE endpoint URL" [gemini@34a994f docs/tools/mcp-server.md "Required (one of the following)", docs]; that text is stale against the code. A flat `oauth_*` shape does not exist in Gemini [sheet a500e464].

### Entry keys

Authority: `MCPServerConfig` [gemini@34a994f packages/core/src/config/config.ts:489-526]; JSON schema `$defs.MCPServerConfig` in `schemas/settings.schema.json` with `additionalProperties: false`.

| Key | Type and values | Default | Unit | Transport | IR field or bag key | Citation |
|---|---|---|---|---|---|---|
| `command` | string | . | . | stdio | `Stdio.command` | [config.ts] |
| `args` | string[] | `[]` | . | stdio | `Stdio.args` | [gemini@34a994f mcp-client.ts:2620] |
| `env` | object string to string; values expanded; keys on a "dangerous" list are dropped with a warning | . | . | stdio | `Stdio.env` | [gemini@34a994f mcp-client.ts:2606-2616] |
| `cwd` | string | process cwd | . | stdio | `Stdio.cwd` | [config.ts]; relative resolution not verified |
| `url` | string | . | . | remote | `Remote.url` | [config.ts]; with `type` picks the transport, without it auto-detects |
| `httpUrl` | string; DEPRECATED; wins over `url` | . | . | remote | `Remote.url` + `Remote.protocol = http` (legacy spelling) | [config.ts:507] |
| `headers` | object string to string; values expanded | . | . | remote | `Remote.headers` | [gemini@34a994f mcp-client.ts:1143-1165] |
| `type` | class: `"sse"\|"http"`; JSON schema: `"stdio"\|"sse"\|"http"` | omitted = auto-detect | . | remote | `Remote.protocol` | [config.ts; schema]. `"stdio"` is schema-valid; at runtime stdio is chosen by `command` only |
| `tcp` | string; "TCP address for websocket transport" | . | . | none (inert) | `extensions.gemini.tcp` | declared in the class, the schema and the agentLoader zod; NO transport consumes it in `mcp-client.ts`; admin code deletes it [PLAN: T9]; "inert" is `inferred` from absence |
| `timeout` | number | 600000 (`MCP_DEFAULT_TIMEOUT_MSEC`, 10 min) | ms | all | `Timeouts.tool_ms` | [gemini@34a994f mcp-client.ts:353, 525, 1400, 2082, 2351]. Per-request timeout; also passed to connect [PLAN: T10] |
| `trust` | bool | false | . | all | `ToolPolicy.auto_approve = AllTools` when true | [config.ts]; docs [PLAN: T8] |
| `description` | string | . | . | all | `extensions.gemini.description` | [schema]; not in the docs property list |
| `includeTools` | string[] | all | . | all | `ToolPolicy.allow` | [config.ts]. Matching syntax beyond exact names only skimmed (mcp-client.ts:2693-2705) |
| `excludeTools` | string[] | none | . | all | `ToolPolicy.deny` | [mcp-client.ts:2693-2705]; wins over include |
| `extension` | object (string, bool, number values); set by the CLI | . | . | all | `extensions.gemini.extension` | [config.ts] |
| `authProviderType` | `dynamic_discovery` \| `google_credentials` \| `service_account_impersonation` | dynamic discovery | . | remote | `extensions.gemini.authProviderType` | [gemini@34a994f config.ts:528-532] |
| `targetAudience` | string `CLIENT_ID.apps.googleusercontent.com` | . | . | remote | `extensions.gemini.targetAudience` | [config.ts; docs]; IAP audience with `service_account_impersonation` |
| `targetServiceAccount` | string `name@project.iam.gserviceaccount.com` | . | . | remote | `extensions.gemini.targetServiceAccount` | [config.ts; docs] |
| `oauth.enabled` | bool | . | . | remote | `extensions.gemini.oauth.enabled` | [gemini@34a994f packages/core/src/mcp/oauth-provider.ts:48-62] |
| `oauth.clientId`, `oauth.clientSecret` | string | . | . | remote | `OAuth.client_id`, `OAuth.client_secret` | [oauth-provider.ts:48-62] |
| `oauth.issuer` | string | . | . | remote | `OAuth.issuer` | [oauth-provider.ts] |
| `oauth.scopes` | string[] | . | . | remote | `OAuth.scopes` | [oauth-provider.ts] |
| `oauth.redirectUri` | string | . | . | remote | `OAuth.redirect_uri` | [oauth-provider.ts] |
| `oauth.authorizationUrl`, `oauth.tokenUrl` | string | . | . | remote | `extensions.gemini.oauth.authorizationUrl`, `...tokenUrl` | [oauth-provider.ts] |
| `oauth.audiences` | string[] | . | . | remote | `extensions.gemini.oauth.audiences` | [oauth-provider.ts] |
| `oauth.tokenParamName` | string; query parameter name for the token in SSE URLs | . | . | remote | `extensions.gemini.oauth.tokenParamName` | [oauth-provider.ts] |
| `oauth.registrationUrl` | string | . | . | remote | `extensions.gemini.oauth.registrationUrl` | [oauth-provider.ts] |
| `oauth.authorizationResponseIssParameterSupported`, `oauth.allowPrivateNetwork` | bool | . | . | remote | `extensions.gemini.oauth.<key>` | [oauth-provider.ts] |

The JSON schema lists only the last two `oauth` sub-keys explicitly and sets `additionalProperties: true` on `oauth` [sheet a500e464]. There is no `callback_port` key in Gemini.

Outside the entry, not modelled (D4) [sheet a500e464; gemini@34a994f]: `mcp.allowed` (string[]), `mcp.excluded` (string[]), `mcp.serverCommand`; `~/.gemini/mcp-server-enablement.json` (per-server `{enabled:false}`, written by `gemini mcp disable`); the admin allowlist; `security.environmentVariableRedaction`; folder trust; policy files; OAuth tokens (`mcp-oauth-tokens.json`); extension-contributed and agent-definition `mcpServers` (agentLoader.ts:62, 587). Allow and exclude matching normalises names with `toLowerCase().trim()` [gemini@34a994f mcpServerEnablement.ts:57-59].

### Transport rule

Order [gemini@34a994f mcp-client.ts:2421-2500 `createUrlTransport`, 2505-2655 `createTransport`]:
1. `httpUrl` gives Streamable HTTP.
2. `url` with `type: "http"` gives Streamable HTTP; `url` with `type: "sse"` gives SSE.
3. `url` without `type` tries Streamable HTTP, then falls back to SSE on failure or 404. The fallback is conditioned on `url && !type && !httpUrl` [mcp-client.ts:1948-1962, 2095-2125].
4. Otherwise `command` gives stdio (a trusted folder is required or it throws).

If both a URL and `command` exist, the URL branch wins. WebSocket: none (`tcp` is inert). Neither: error "missing httpUrl, url, and command". A bare `url` is therefore `auto`, not SSE [PLAN: T1].

### Reference syntax

Two independent stages [sheet a500e464]:
1. At settings load, EVERY string in the settings file (recursively: `command`, `args`, `url`, `cwd`, headers, env) is expanded with regex `\$(?:(\w+)|{([^}]+?)(?::-([^}]*))?})`: `$VAR`, `${VAR}`, `${VAR:-default}`. The source is `process.env` only. An undefined variable with no default leaves the placeholder UNCHANGED. A set-but-empty variable with a default uses the default. There is no escape in this stage [gemini@34a994f packages/cli/src/utils/envVarResolver.ts:24-90; settings.ts:1033-1061].
2. At connect, for `env` and `headers` values only: `dotenv-expand` over a sanitised copy of the environment (names matching `*TOKEN*`, `*SECRET*`, `*PASSWORD*`, `*KEY*`, `*AUTH*`, `*CREDENTIAL*` and certificate patterns are redacted from the copy), plus `%VAR%` on Windows only. Undefined resolves to the empty string [gemini@34a994f mcp-client.ts:1159, 2613; utils/envExpansion.ts]. The `\$` escape of dotenv-expand is not verified.

Consequence: Gemini resolves on read, so Hatch must keep the raw text and never write resolved values back. Gemini keeps raw JSON for that purpose (`rawJson`, settings.ts:1786). A literal `$X` or `${X}` cannot be escaped in stage 1, so it is an unprintable literal [PLAN: T7]. No directory variable exists, so `DirRef` is dropped, stated [PLAN: D14].

### Validation

- Settings are validated with a Zod schema built from the JSON schema [gemini@34a994f settings-validation.ts]. `MCPServerConfig` is `additionalProperties: false`, so strict. A failure is pushed as severity "warning", and `coerceValidSettings` returns the settings [settings.ts:1045-1054]. What exactly is dropped for an unknown key inside an entry was not traced.
- Required: one of `command`, `url`, `httpUrl`; `type` is optional [mcp-client.ts].
- Name constraints: none in config. The docs warn not to use underscores (the FQN `mcp_{server}_{tool}` is split on the first underscore) and tool names are sanitised to `[A-Za-z0-9_.:-]` [gemini@34a994f docs/tools/mcp-server.md 672-705, docs].
- The settings file must be a JSON object, else "not a valid JSON object" and the file is treated as `{}` [sheet a500e464].

### Codec-leaf facts

- `httpUrl` is a legacy spelling: read it as `url` + http; write `url` + `type` [PLAN: codec-leaf; gemini@34a994f config.ts:507].
- Gemini expands every string, so raw text must round-trip [PLAN: codec-leaf].
- `trust: true` is `auto_approve = AllTools` [PLAN: T8]; `tcp` is a bag key [PLAN: T9]; `timeout` is `tool_ms` and also bounds connect (note) [PLAN: T10]; no default is materialised (host default 600000 ms) [PLAN: T10].
- `includeTools` and `excludeTools` are both honoured; deny wins [mcp-client.ts:2693-2705].
- Write format-preserving edits; keep comments; do not add trailing commas.

### Open items

- The exact effect of an unknown key inside an entry (`coerceValidSettings` was not traced) [PLAN: still unverified, "GE coercion"].
- Relative `cwd` resolution base.
- The precedence order of scopes for a same-named server (shallow merge is certain, the winning scope was not verified).
- The `\$` escape of dotenv-expand.
- `includeTools` matching beyond exact names.
- Whether a `type: "stdio"` entry with `command` behaves like no `type` (the runtime ignores it for stdio selection; inferred).

---

## codex

Pinned ref `openai/codex@88157066`. Paths are under `codex-rs/` unless written otherwise. Docs: https://learn.chatgpt.com/docs/extend/mcp?surface=cli (redirected from developers.openai.com/codex/mcp), 2026-12-17. The code is the authority.

### Locations and scopes

Config home: `$CODEX_HOME`, else `~/.codex`. An empty `CODEX_HOME` counts as unset; a set value must exist and be a directory, else error; it is canonicalised [codex@88157066 codex-rs/utils/home-dir/src/lib.rs `find_codex_home`].

Layers, low to high precedence [codex@88157066 codex-rs/config/src/loader/mod.rs doc comment l.186-206; codex-rs/config/src/loader/README.md]:

| Layer | File | Notes |
|---|---|---|
| package default | shipped with the package | optional |
| admin (macOS MDM) | managed preferences | macOS only; non-goal |
| system | `/etc/codex/config.toml` (Unix); `%ProgramData%\OpenAI\Codex\config.toml` (Windows, default `C:\ProgramData`) | [codex@88157066 loader/mod.rs `SYSTEM_CONFIG_TOML_FILE_UNIX` l.155]; non-goal |
| cloud | enterprise-managed cloud config bundle | non-goal |
| **user** | `${CODEX_HOME}/config.toml` | scope `user` |
| profile | `${CODEX_HOME}/<name>.config.toml`, only when selected (`--profile`, `-p <name>`, type `ProfileV2Name`) | a whole config layer, so it may hold `[mcp_servers.*]`; errors if the base file also has legacy `profile = "<name>"` or `[profiles.<name>]` [loader/mod.rs ~l.386-405]; non-goal [PLAN: I1] |
| **project** | `<dir>/.codex/config.toml` for EVERY dir from the project root down to cwd (deeper wins) | scope `project` |
| runtime | `-c key=value` overrides | not persisted |
| legacy managed | `/etc/codex/managed_config.toml`, MDM `managed_config.toml` | above project and session; being phased out |

- Table pointer: top-level `[mcp_servers.<name>]`, a map from name to entry. Format TOML [codex@88157066 codex-rs/config/src/config_toml.rs, `mcp_servers: HashMap<String, McpServerConfig>`].
- Project root: walk up from cwd; the root is the first ancestor holding a marker. Default markers `[".git"]`, overridable by `project_root_markers` (array in the merged non-project config; an empty array disables detection) [codex@88157066 codex-rs/config/src/project_root_markers.rs; `discover_project_layers` l.~2010-2150].
- Project layers: each directory between root and cwd that has a `.codex/` DIRECTORY gets a layer; a `.codex` equal to `CODEX_HOME` is skipped. Trust is decided per directory (`trust_context.decision_for_dir`). An untrusted layer is loaded but has `disabled_reason` set, so it contributes nothing. Trust data sits in the user config `[projects."<path>"] trust_level = "trusted"` (inferred from `projects_trust: HashMap<String, TrustLevel>`; the exact TOML spelling was not read). A parse error in a TRUSTED project file aborts the load; in an untrusted one it is silently an empty layer [codex@88157066 `discover_project_layers`].
- Project layers cannot set these keys (stripped with a warning): `openai_base_url`, `chatgpt_base_url`, `apps_mcp_product_sku`, `responses_api_metadata`, `model_provider`, `model_providers`, `notify`, `profile`, `profiles`, `experimental_realtime_*_base_url`, `otel` [`PROJECT_LOCAL_CONFIG_DENYLIST`]. `mcp_servers` is not in the list, so a trusted project may define servers.
- Legacy `[profiles.<name>]` (`ConfigProfile`) has NO `mcp_servers` field, so only profile-v2 files can carry servers [codex@88157066 codex-rs/config/src/profile_toml.rs].
- Combination: a generic recursive TOML table merge; arrays and scalars are replaced [codex@88157066 `merge.rs merge_toml_values_at_path`; no `mcp_servers` special case seen]. Inferred consequences: a same-named server in the user and project layers merges KEY BY KEY, not wholesale; `command` from one layer plus `url` from another would give a command and url conflict error. Layered-merge and untrusted-folder notes [PLAN: T6].
- Writer behaviour (`codex mcp add` and `remove`): rewrites the whole `[mcp_servers]` set in the user `config.toml` from typed structs [codex@88157066 core/src/config/edit.rs `ReplaceMcpServers`; edit/document_helpers.rs `serialize_mcp_server_table`]. It emits only the keys it knows (command, args, env, env_vars, cwd; url, bearer_token_env_var, http_headers, env_http_headers, http_headers_helper, http_headers_helper_env_vars; auth for chatgpt and ema_auth only; `enabled = false`; environment_id for non-local; required; `startup_readiness = catalog`; supports_parallel_tool_calls; tool_input_schema_max_bytes; omit_tools_from; startup_timeout_sec as float seconds; tool_timeout_sec; default_tools_approval_mode; enabled_tools; disabled_tools; tools). The helper was read to l.~140 only; emission of `scopes`, `oauth`, `oauth_resource` is not verified. Unknown keys are not round-tripped by the host's own writer (inferred). `startup_timeout_ms` is read but written back as `_sec`.

### Layouts and dialects

One live dialect: `[mcp_servers.<name>]`, keyed by name. No array-of-tables form and no JSON form was found. Legacy or deprecated keys still accepted [codex@88157066 codex-rs/config/src/mcp_types.rs]:
- `name`: legacy display name, accepted and discarded (`_name`).
- `startup_timeout_ms`: used only if `startup_timeout_sec` is absent.
- `bearer_token`: accepted by the parser only to raise an error ("bearer_token is not supported"); `load_global_mcp_servers` pre-checks it ("uses unsupported `bearer_token`; set `bearer_token_env_var`").
- `env_vars` takes two shapes per element: a plain string, or `{name, source}` (untagged enum `McpServerEnvVar`).

### Entry keys

Authority: `RawMcpServerConfig` [codex@88157066 codex-rs/config/src/mcp_types.rs]. Transport: S stdio only, H streamable HTTP only, B both. "Reject" is an error in `TryFrom<RawMcpServerConfig>`.

| Key | Type and values | Default | Unit | Tr. | IR field or bag key | Notes |
|---|---|---|---|---|---|---|
| `command` | string | . | . | S | `Stdio.command` | presence selects stdio; any H-only key set gives error "`<field>` is not supported for stdio" |
| `args` | string[] | `[]` | . | S | `Stdio.args` | HTTP entry with `args` is rejected |
| `env` | table string to string | none | . | S | `Stdio.env` | literal; HTTP entry with `env` is rejected (test `deserialize_rejects_env_for_http_transport`) |
| `env_vars` | array of string or `{name, source}`; `source` = `local` or `remote` (omitted = local) | `[]` | . | S | folds into `Stdio.env` as `NAME = ${NAME}`; `source = "remote"` rides in `extensions.codex.env_vars` | names of host env vars forwarded to the child (an allow-list, not a mapping); other `source` gives error "unsupported env_vars source `x`; expected `local` or `remote`"; objects with other keys fail (`deny_unknown_fields` is a real serde attribute on this enum); HTTP entry rejected |
| `cwd` | path string (`LegacyAppPathString`; foreign-OS absolute paths accepted for remote stdio) | none | . | S | `Stdio.cwd` | HTTP rejects. Whether `cwd` resolves against the layer directory (`resolve_layer_paths`) was not verified |
| `url` | string | . | . | H | `Remote.url` | presence without `command` selects streamable HTTP; with `command`, error |
| `http_headers` | table string to string | none | . | H | `Remote.headers` | stdio rejects |
| `env_http_headers` | table header-name to ENV VAR NAME | none | . | H | folds into `Remote.headers` as `Name = ${ENV}` | value read from the named variable at connect; behaviour when unset is not read (`codex-mcp/src/binding.rs` ~l.387-408) |
| `bearer_token_env_var` | string (env var NAME) | none | . | H | folds into `Remote.headers` as `Authorization = Bearer ${NAME}` | runtime error if unset ("is not set"), empty ("is empty") or not Unicode [codex@88157066 codex-mcp/src/rmcp_client.rs ~l.1215-1240]; stdio rejects |
| `bearer_token` | string | . | . | . | none | ALWAYS rejected, hidden from the schema |
| `http_headers_helper` | string (shell command line) | none | . | H, local env only | `Remote.headers_helper` | prints a JSON object of headers; empty or blank gives error; with `environment_id` other than `local` gives error "only supported for local MCP servers"; stdio rejects. If the entry sets `http_headers_helper_env_vars` (even `[]`) the value must be an unquoted ABSOLUTE executable path (executed directly, not through a shell) |
| `http_headers_helper_env_vars` | string[] | none | . | H | `extensions.codex.http_headers_helper_env_vars` | a non-empty list needs URL + absolute helper in the same user or admin entry; `[]` clears an inherited grant |
| `environment_id` | string | `"local"` (`DEFAULT_MCP_SERVER_ENVIRONMENT_ID`) | . | B | `extensions.codex.environment_id` | where the server launches |
| `auth` | `"oauth"` \| `"chatgpt"` \| `"ema_auth"` | `oauth` | . | H | `ema_auth` ⇔ `OAuth.enterprise_managed = true` (D22); other values `extensions.codex.auth` | an auth FLOW selector, not OAuth config; `chatgpt` = current ChatGPT session for a trusted first-party origin; `ema_auth` = enterprise IdP token exchange; stdio rejects |
| `startup_timeout_sec` | float (`Duration::try_from_secs_f64`; negative or NaN is an error) | unset | seconds | B | `Timeouts.startup_ms` | init plus initial tool listing |
| `startup_timeout_ms` | u64 | unset | ms | B | `Timeouts.startup_ms` | used only if `_sec` is absent |
| `tool_timeout_sec` | float | unset | seconds | B | `Timeouts.tool_ms` | per tool call |
| `enabled` | bool | `true` | . | B | `ServerSpec.enabled` | `false` = not started |
| `required` | bool | `false` | . | B | `extensions.codex.required` | `codex exec` fails if the server cannot initialise (unless `startup_readiness = "catalog"` with a valid cache) |
| `startup_readiness` | `"connection"` \| `"catalog"` | `connection` | . | B | `extensions.codex.startup_readiness` | catalog may use a cached tool catalog while the live connection starts |
| `supports_parallel_tool_calls` | bool | `false` | . | B | `extensions.codex.supports_parallel_tool_calls` | |
| `tool_input_schema_max_bytes` | integer >= 1 (`NonZeroUsize`) | 5000 (doc comment) | bytes (UTF-8) | B | `extensions.codex.tool_input_schema_max_bytes` | compaction threshold per tool input schema |
| `omit_tools_from` | array of `ToolExposureSurface` (`code_mode`, `deferred`, `direct` seen in tests; serialised by Display) | unset | . | B | `extensions.codex.omit_tools_from` | `[]` clears lower-priority config |
| `default_tools_approval_mode` | `auto` \| `prompt` \| `writes` \| `approve` | unset (acts as `auto`) | . | B | `approve` gives `ToolPolicy.auto_approve = AllTools`; other values in `extensions.codex.default_tools_approval_mode` | semantics below |
| `tools.<t>.approval_mode` | same enum | unset | . | B | `approve` adds `<t>` to `ToolPolicy.auto_approve`; other values in `extensions.codex.tools.<t>.approval_mode` | per-tool override |
| `tools.<t>.output_token_limit` | integer >= 1 (`NonZeroUsize`; 0 or negative is an error) | unset | tokens | B | `extensions.codex.tools.<t>.output_token_limit` | output budget before a 20% serialisation allowance |
| `enabled_tools` | string[] | unset | . | B | `ToolPolicy.allow` | server-local names |
| `disabled_tools` | string[] | unset | . | B | `ToolPolicy.deny` | applied after `enabled_tools` |
| `scopes` | string[] | unset | . | H | `OAuth.scopes` | OAuth scopes at login or EMA exchange; `scopes` alone is not in the stdio reject list (unused on stdio) |
| `oauth_resource` | string | unset | . | H | `extensions.codex.oauth_resource` | RFC 8707 `resource`; stdio rejects |
| `oauth` | table | unset | . | H | (sub-keys below) | stdio rejects ("oauth is not supported for stdio") |
| `oauth.client_id` | string | . | . | H | `OAuth.client_id` | non-empty required if `client_secret` is set |
| `oauth.client_secret` | string (redacted in Debug) | . | . | H | `OAuth.client_secret` | non-empty; requires `client_id`; stored in plain config text |
| `oauth.token_endpoint_auth_method` | enum `McpEmaTokenEndpointAuthMethod` (variants not read) | `client_secret_basic` when a secret is set | . | H | `extensions.codex.oauth.token_endpoint_auth_method` | requires `auth = "ema_auth"` AND `oauth.client_secret` |
| `oauth.callback_url` | string | . | . | H | `OAuth.redirect_uri` | registered callback URL |
| `oauth.callback_port` | u16 | . | port | H | `OAuth.callback_port` | takes precedence over the global `mcp_oauth_callback_port` |
| `oauth.authorization_server_issuer` | string | . | . | H | `OAuth.issuer` | requires `auth = "ema_auth"` |
| `name` | string | . | . | . | none (legacy, ignored) | |

Not an entry key although it looks like one: `oauth.ema_registration` (`#[serde(skip)]`, host-resolved, never accepted). Plugin overlay `[plugins."<plugin>".mcp_servers.<server>]` (`PluginMcpServerConfig`, `types.rs` ~l.1314) holds only `enabled`, `default_tools_approval_mode`, `enabled_tools`, `disabled_tools`, `tools`, plus a retired `ema_auth` that is rejected; it has no transport keys [codex@88157066 codex-rs/config/src/types.rs].

Approval modes [codex@88157066 core/src/mcp_tool_call.rs `requires_mcp_tool_approval_for_mode` ~l.3109-3125]:
- `auto` (default): approval needed unless the tool's MCP annotation says `readOnlyHint=true`; if not read-only, needed when `destructiveHint` is true or absent, or `openWorldHint` is true or absent.
- `prompt`: always ask. `writes`: ask unless `readOnlyHint=true`. `approve`: never ask.
- `approve` is `auto_approve`; `prompt` and `writes` ride in the bag; `auto` is the default [PLAN: I7, T8].

The docs list command, args, env, env_vars, cwd, url, auth, bearer_token_env_var, http_headers, env_http_headers, http_headers_helper, environment_id, startup_timeout_sec, tool_timeout_sec, enabled, required, startup_readiness, enabled_tools, disabled_tools, default_tools_approval_mode, `tools.<tool>.approval_mode`, `output_token_limit`. They omit supports_parallel_tool_calls, tool_input_schema_max_bytes, omit_tools_from, scopes, `oauth*`, startup_timeout_ms, `http_headers_helper_env_vars`. The code is the authority [docs; codex@88157066].

Outside the entry, not modelled (D4) [codex@88157066 config_toml.rs; mcp_requirements.rs]: `mcp_enterprise_managed_auth`, `mcp_oauth_credentials_store`, `mcp_oauth_callback_port`, `mcp_oauth_callback_url`, `mcp_optional_startup_grace_ms`; `projects."<path>".trust_level`; `project_root_markers`; admin `requirements.toml` (`/etc/codex/requirements.toml`) can disable servers; plugin overlays and plugin `.mcp.json` servers; the reserved built-in `codex_apps` server; OAuth tokens in the keyring or a file.

### Transport rule

From `TryFrom<RawMcpServerConfig>` [codex@88157066 mcp_types.rs]:
1. `command` present gives stdio. Then ANY of `url`, `bearer_token_env_var`, `bearer_token`, `http_headers_helper`, `http_headers`, `env_http_headers`, `oauth`, `oauth_resource`, `auth` is an error.
2. Else `url` present gives streamable HTTP. Then any of `args`, `env`, `env_vars`, `cwd`, `bearer_token` is an error. `command` with `url` is an error (test `deserialize_rejects_command_and_url`).
3. Neither gives error "invalid transport".

No `type` or `transport` key exists. Only `Stdio` and `StreamableHttp` exist in `McpServerTransportConfig`. SSE as a standalone transport is not supported (SSE framing appears only inside the streamable-HTTP client, `rmcp-client/src/http_client_adapter.rs`). WebSocket is not supported. `environment_id` changes where it runs, not the transport.

### Reference syntax

- None. No `${VAR}`, `$VAR`, `{env:VAR}` or default syntax exists in `config/`, `codex-mcp/`, `rmcp-client/`, `cli/src` (git grep: no hits; the docs have no such text). Values in `env`, `args`, `url`, `http_headers` are literal [codex@88157066, negative evidence; `source` + `inferred`].
- Relative `cwd` and path resolution is the only "expansion" (base = layer directory). `~` expansion was not verified.
- Secret-by-env keys fold into headers and env holding `EnvRef`s, and the codec pattern-matches them back on encode [PLAN: D10 rule]:
  - `bearer_token_env_var = "NAME"` is `Authorization: Bearer <$NAME>`. The value is the variable NAME, never the token.
  - `env_http_headers = { "Header-Name" = "ENV_NAME" }` is a header whose value is `$ENV_NAME` [docs: "Map of header names to environment variable names"; codex@88157066 binding.rs ~l.387-408].
  - `env_vars = ["NAME", {name = "NAME", source = "local"}]` forwards the host variable into the stdio child: `env NAME = ${NAME}` [PLAN: D6].
- An `EnvRef` in `args` has no spelling: it is unprintable, and since `args` is required the server is Inexpressible [PLAN: T7, D15]. An `EnvRef` in `env` is the exception: it becomes an `env_vars` entry when it is the whole value `${NAME}` for the same NAME. Any other `EnvRef` in `env` (another name, or mixed with text) is unprintable: dropped and stated [PLAN: D6, T7]. An `EnvRef` default cannot be written: keep the reference, drop the default, state it [PLAN: D13].

### Validation

- Unknown keys in an entry are IGNORED at load. `RawMcpServerConfig` has `#[schemars(deny_unknown_fields)]`, which is a schema-generation attribute only; the serde derive has no `deny_unknown_fields` (only `McpServerEnvVar` and `McpServerTransportConfig` have the real one, and the latter is not on the deserialise path). Test `mcp_servers_toml_ignores_unknown_server_fields` (`mcp_types_tests.rs`): `trust_level = "trusted"` inside an entry parses. Same for nested `oauth` and `tools.<t>`. The JSON Schema rejects, the loader ignores. The opt-in `--strict-config` flag (`cli/src/main.rs`) makes `validate_config_toml_strictly` refuse unknown fields in each config file; `-c` overrides with unknown fields are always rejected [codex@88157066 mcp_types_tests.rs; codex-rs/cli/src/main.rs].
- Entry-level errors (transport conflicts, bad `env_vars.source`, empty or zero values, `oauth.*` dependency rules, `http_headers_helper` rules) come from `McpServerConfig`'s custom `Deserialize`. INFERRED: because `ConfigToml.mcp_servers` is a plain `HashMap<String, McpServerConfig>` with no lenient wrapper, one invalid entry makes the typed parse of that config fail, the whole config and not just the server. Not run [sheet ab1d0f0d]. `resolve_layer_paths` swallows a typed-parse failure at layer-load time, so the failure surfaces later.
- Names: `codex mcp add` `validate_server_name` allows non-empty ASCII alphanumerics and `- _ : @ / .` [codex@88157066 cli/src/mcp_cmd.rs l.1173]. At runtime `validate_mcp_server_name` uses `^[a-zA-Z0-9_:@/.-]+$`; a failing name makes that server's startup error, not the config load [codex@88157066 codex-mcp/src/rmcp_client.rs l.1242, called at l.395]. No length limit was found. TOML key quoting is needed for `:@/.` (`[mcp_servers."a/b"]`, inferred). The docs state no rule.
- Duplicates: impossible within one file (a TOML parse error); across layers they merge key by key.

### Codec-leaf facts

- `bearer_token_env_var`, `env_http_headers`, `env_vars` fold into headers and env [PLAN: codec-leaf].
- Timeouts are float seconds [PLAN: codec-leaf]. A host value that is not a whole number of ms stays in the bag [PLAN: I2].
- HTTP entry with `env` is a host rejection: `Undecodable` [PLAN: codec-leaf].
- Default timeouts are never materialised. Source: 30 s start and 300 s tool; docs: 10 s and 60 s [PLAN: T10]. See open items.
- `approve` is `auto_approve`; `prompt` and `writes` ride in the bag [PLAN: I7].
- Callback and issuer mapping: `callback_url` is `redirect_uri`; `authorization_server_issuer` is `issuer` [PLAN: T2, raw-doc pass].
- Quote TOML keys for names with `:@/.`; names failing the runtime regex fail that server's startup.
- A misspelled key (for example `arguments`) is silently dropped by default [codex@88157066 mcp_types_tests.rs].

### Open items

- Default timeouts: source `DEFAULT_STARTUP_TIMEOUT = 30 s` and `DEFAULT_TOOL_TIMEOUT = 300 s` [codex@88157066 codex-mcp/src/rmcp_client.rs l.127-128; connection_manager.rs l.640-644] against docs "Default: 10" and "Default: 60". Not settled whether another layer applies 10 and 60 first or the docs lag [PLAN: still unverified].
- Whether one invalid `[mcp_servers.x]` aborts the whole config (inferred yes; needs a run) [PLAN: still unverified].
- `env_http_headers` behaviour when the variable is unset.
- The exact TOML key and shape of project trust (`[projects."<path>"] trust_level`); whether `cwd` resolves against the layer directory.
- The allowed values of `omit_tools_from` and `oauth.token_endpoint_auth_method`.
- Whether `codex mcp add` emits `scopes`, `oauth`, `oauth_resource`.
- IR-side handling of `protocol = sse` for a host with no SSE (a decision, not a fact).

---

## mistral-vibe

Pinned ref `mistralai/mistral-vibe@c4b1c91`. The sheet cites file names without full paths (`models.py`, `vibe_schema.py`); they are kept as given. Docs paths are in the repo (`docs/reference/configuration.md`).

### Locations and scopes

Config home: `$VIBE_HOME` (expanduser and resolve), else `~/.vibe`; identical on Windows, macOS, Linux (`Path.home()/.vibe`) [mistral-vibe@c4b1c91 vibe/utils/vibe_home.py `get_vibe_home`; vibe/core/paths/_vibe_home.py].

Layer stack, low to high [mistral-vibe@c4b1c91 docs/reference/configuration.md "Current layer stack"]:

| # | Layer | File | MCP-relevant |
|---|---|---|---|
| 4a | user fragments | `$VIBE_HOME/config.d/*.toml`, file-name order, user scope only; "a project config.d/ is not discovered" | yes; read-only for Vibe |
| 4b | **user** | `$VIBE_HOME/config.toml` (`UserConfigLayer`, always trusted) | the Hatch target and Vibe's default write target |
| 4c | **project** | the first existing `.vibe/config.toml` found walking up from cwd (`ProjectConfigLayer`, `project_config_candidates`) | yes |
| 5 | env | `VIBE_*` variables, nested delimiter `__` | `VIBE_MCP_SERVERS` would parse as a complex field (inferred, not tested) |
| 6 | session overrides | in memory; "ephemeral MCP servers" | not persisted |
| 7-8 | agent profile, approval policy | `.vibe/agents/*.toml`, keeps only agent-allowed keys | not for servers |
| 9 | managed | `managed_config.toml` in `/Library/Application Support/MistralVibe` (macOS), `/etc/mistral-vibe` (Linux), `%ProgramData%\MistralVibe` (Windows) | yes (enforced); non-goal [PLAN: I1] |
| 10 | admin (org) | remote admin config, shadows all | non-goal |

- Table pointer: top-level array of tables `[[mcp_servers]]`, one table per server with a `name` field. Format TOML [mistral-vibe@c4b1c91 vibe_schema.py l.1118-1124].
- Project walk-up: candidates are `<dir>/.vibe/config.toml` for cwd and each parent, stopping (exclusive) at `VIBE_HOME.parent` (normally `$HOME`). The first existing file wins. It loads ONLY if the folder holding `.vibe` is in the trusted-folders store (`$VIBE_HOME/trusted_folders.toml`, `TrustedFoldersManager.is_trusted`). An untrusted project layer is skipped and the user layer still applies [mistral-vibe@c4b1c91 `project_config_candidates`]. A new nested file hides the parent one [PLAN: T6].
- Combination: `mcp_servers` is `WithUnionMerge(merge_key="name")` ("Lists merged by key, higher layer wins per-key", `config_schema.py`), then `AfterValidator(_unique_by("name"))` on the merged list. User and project servers are UNIONED; the same `name` makes the higher layer's entry win. Whether the merge is whole-entry or field-level inside an entry is not verified. `enable_mcp` is a `REPLACE` bool [mistral-vibe@c4b1c91 vibe_schema.py; config_schema.py].
- Writer [mistral-vibe@c4b1c91 vibe/core/config/mcp_servers.py]: `_serialize_mcp_server` = `model_dump(mode="json", exclude_none=True, exclude_defaults=True)`; it re-adds `auth.type` and always writes `auth.scopes` for OAuth ("older versions require scopes"). It appends to the `mcp_servers` list via `orchestrator.mutate_field`. `/mcp add` refuses non-https URLs unless loopback or `--allow-insecure-http`, fragments, userinfo (these checks apply to `/mcp add` only, not to hand-edited TOML). Vibe writes to the user file even when a project file exists, because project discovery walks up [docs].
- **Supersedes** the earlier matrix reading "scope: cwd file, else user" [sheet ab1d0f0d row l.130]: both layers load and union-merge by `name`, project winning.
- Untrusted-folder and nested-shadow notes [PLAN: T6].

### Layouts and dialects

| Dialect | Shape | Status |
|---|---|---|
| current | `[[mcp_servers]]` with a `transport` discriminator; HTTP credentials in a nested `[mcp_servers.auth]` table with `type = "static"` (headers, `api_key_*`) or `type = "oauth"` | what Vibe writes |
| legacy flat | top-level `headers`, `api_key_env`, `api_key_header`, `api_key_format` directly in an HTTP entry | still read: `_promote_legacy_auth` moves them into `auth` (type static) before validation; error if `auth` is ALSO present ("cannot mix top-level ... with an explicit [auth] block"). Vibe does not write it [mistral-vibe@c4b1c91 models.py l.594-607; setting_keys.py l.148-149] |
| `http` and `streamable-http` | two distinct `transport` literals with identical fields | both current; behave identically in discovery |

No other historical shape exists in the code read; `_migration.py` has no MCP migration. Distinguish legacy from current by top-level `headers` or `api_key_*` against an `auth` table [sheet ab1d0f0d 2.2]. For stdio entries the flat keys are not meaningful.

### Entry keys

Authority: `models.py` [mistral-vibe@c4b1c91 models.py]. Common keys (`_MCPBase`, l.402-437):

| Key | Type and values | Default | Unit | Transport | IR field or bag key | Notes |
|---|---|---|---|---|---|---|
| `name` | string, required | . | . | all | the IR name (through `native_name`) | alias; tool names become `{name}_{tool}`; normalised (see validation) |
| `transport` | `"stdio"` \| `"http"` \| `"streamable-http"`, REQUIRED, no default | . | . | all | `Transport`, `Remote.protocol` | discriminator: `MCPServer = Annotated[Union, Field(discriminator="transport")]` (l.688) |
| `prompt` | string or null | null | . | all | `extensions.mistral-vibe.prompt` | usage hint appended to tool descriptions |
| `startup_timeout_sec` | float, `> 0` | `10.0` | seconds | all | `Timeouts.startup_ms` | start plus initialise |
| `tool_timeout_sec` | float, `> 0` | `60.0` | seconds | all | `Timeouts.tool_ms` | tool execution |
| `sampling_enabled` | bool | `false` | . | all | `extensions.mistral-vibe.sampling_enabled` | opt in to `sampling/createMessage` |
| `disabled` | bool | `false` | . | all | `ServerSpec.enabled` (inverted) | "Disable all tools from this MCP server. Tools are still discovered but hidden." |
| `disabled_tools` | string[] | `[]` | . | all | `ToolPolicy.deny` | tool names WITHOUT the server prefix |

stdio only (`MCPStdio`, l.632):

| Key | Type | Default | IR field | Notes |
|---|---|---|---|---|
| `command` | string or string[], required | . | `Stdio.command` (+ `Stdio.args` when split) | a string is split with `shlex.split` (POSIX) or a Windows lexer where backslash is literal and quotes group; if the first token is an absolute path that is not a file, it retries splitting at an existing file path (handles unquoted paths with spaces). A list is used as argv |
| `args` | string[] | `[]` | `Stdio.args` | appended to the split command (`argv()`) |
| `env` | table string to string | `{}` | `Stdio.env` | passed as `StdioServerParameters(env=env or None)`; the merge with the MCP SDK default env is SDK behaviour, not verified |
| `cwd` | string or null | null | `Stdio.cwd` | |

HTTP (`MCPHttp` for `http`, `MCPStreamableHttp` for `streamable-http`; both share `_MCPHttpFields`):

| Key | Type | Default | IR field | Notes |
|---|---|---|---|---|
| `url` | string, required | . | `Remote.url` | base URL |
| `auth` | table discriminated by `type`: `static` \| `oauth` | `{type="static"}` (empty) | see below | |

`auth` type `static` (`MCPStaticAuth`, `extra="forbid"`, l.463):

| Key | Type | Default | IR field | Notes |
|---|---|---|---|---|
| `type` | `"static"` | `static` | . | tag |
| `headers` | table string to string | `{}` | `Remote.headers` | header names validated against RFC 7230 token characters; duplicate names (case-insensitive) are an error |
| `api_key_env` | string matching `[A-Za-z_][A-Za-z0-9_]*`, or empty | `""` | folds into `Remote.headers` as an `EnvRef` | env var NAME holding the token |
| `api_key_header` | valid header name | `Authorization` | header name | |
| `api_key_format` | Python `str.format` template; only the field `{token}` allowed and it MUST appear (`{{`/`}}` escapes legal; `{token:>5}` legal; any other field or an invalid format is an error) | `Bearer {token}` | header value template | |

`auth` type `oauth` (`MCPOAuth`, `extra="forbid"`, l.560):

| Key | Type | Default | IR field | Notes |
|---|---|---|---|---|
| `type` | `"oauth"`, required | . | . | tag |
| `scopes` | string[] | `[]` | `OAuth.scopes` | empty or omitted means the AS default (the writer always emits it) |
| `client_id` | string min length 1, or null | null | `OAuth.client_id` | pre-registered public client (PKCE); mutually exclusive with `client_metadata_url` |
| `client_metadata_url` | HttpUrl or null | null | `OAuth.client_metadata_url` | RFC 9728 client-metadata document URL |
| `redirect_port` | int 1024..65535 | `47823` | `OAuth.callback_port` | loopback callback port |

Legacy flat aliases (HTTP only, promoted into `auth`): `headers`, `api_key_env`, `api_key_header`, `api_key_format`. Keys that do NOT exist: `type`, top-level `headers` in the current form, `timeout`, `enabled` (the inverse is `disabled`), `httpUrl`, `sse` [mistral-vibe@c4b1c91 models.py].

Outside the entry, not modelled (D4): `enable_mcp` (default true; false gives "MCP servers are disabled by your administrator"), `enable_connectors`, `experimental_enable_mistral_mcp_connector`, top-level `enabled_tools` and `disabled_tools` (glob or `re:` regex on prefixed names `{server}_{tool}`, vibe_schema.py ~l.1100-1115), `strict_config`, `[tools.*]` permission tables, `trusted_folders.toml`, the OAuth token store `$VIBE_HOME/mcp_oauth_tokens.json`, plugin-contributed servers (plugins carry `.mcp.json`; not read in depth), the `VIBE_*` env layer, `managed_config.toml`, admin config, `config.d` fragments [sheet ab1d0f0d 2.7].

### Transport rule

Explicit `transport` literal only; no inference from `command` or `url`. A missing `transport` is a validation error (inferred from the discriminated union). Supported: `stdio`; `http`; `streamable-http`. `registry.py` l.318 routes both `http` and `streamable-http` to `_discover_http`, which uses the MCP SDK `streamable_http_client` (`tools/mcp/tools.py` l.148-156), so in discovery they are identical; the tool-call path was not separately read (inferred the same). SSE as a standalone transport: NOT supported (`transport = "sse"` fails validation). WebSocket: not supported [mistral-vibe@c4b1c91 registry.py l.318; tools/mcp/tools.py l.148-156].

### Reference syntax

- None. No `${VAR}` or `$VAR` interpolation in `models.py`, `mcp/registry.py`, `mcp/tools.py` (grep for `expandvars` and `${`: no hits; negative evidence). `env` values and `command` are literal. There is no passthrough-by-name list (unlike Codex `env_vars`).
- `api_key_env` semantics (`MCPStaticAuth.http_headers`, models.py l.544-557): headers start as a copy of `headers`. If NO explicit header with the same name as `api_key_header` (case-insensitive) exists, AND `api_key_env` is non-empty, AND the variable resolves to a non-empty value (`session_getenv`: session environment, else process environment; never the stored provider keyring or `.env` key), then `api_key_header: api_key_format.format(token=value)` is added. An undefined or empty variable silently omits the header (no error). An explicit header wins over the env-derived one. `api_key_header` and `api_key_format` without `api_key_env` are ignored with a warning (`_warn_inert_api_key_fields`).
- Placeholder syntax is Python `str.format` with the single field `{token}`; literal braces are `{{ }}`.
- `api_key_*` fold into headers holding `EnvRef`s; the codec pattern-matches them back [PLAN: D10 rule]. An `EnvRef` in `command`, `args` or `env` has no spelling [PLAN: T7]. In `command` or `args` it makes the server Inexpressible; in `env` it is dropped and stated [PLAN: D15].

### Validation

- Unknown keys: `_MCPBase`, `MCPStdio`, `MCPHttp`, `MCPStreamableHttp` use the Pydantic default `extra="ignore"` (no `model_config` set), so they are silently ignored by the model. But `MCPStaticAuth` and `MCPOAuth` are `extra="forbid"`: an unknown key inside `[mcp_servers.auth]` is a validation error. Separately `VibeConfigSchema.check_layer_keys` and `find_unused_keys` (`_setting_keys.py`) report each unknown key as a WARNING (logged, shown at startup). With `strict_config = true` (in the config file) or `VIBE_STRICT_CONFIG=1`, the config is refused (`UnusedConfigKeysError`). Default is warn [mistral-vibe@c4b1c91 docs/reference/configuration.md "Settings Vibe does not use"; whether the warnings cover `[[mcp_servers]]` entry keys follows from the nested checker, inferred, not run].
- Invalid value or unknown `transport`: a Pydantic `ValidationError` while validating the merged config. The consequence for the whole config (not per server) is INFERRED from `validate_merged -> model_validate`. A TOML syntax error fails that layer (`tomllib`) [mistral-vibe@c4b1c91].
- Required: `name`, `transport`, `command` (stdio) or `url` (http). `startup_timeout_sec` and `tool_timeout_sec` must be `> 0`.
- Names (`normalize_mcp_server_name`, models.py l.395-399): every character outside `[a-zA-Z0-9_-]` becomes `_`, leading and trailing `_` and `-` are stripped, and the result is truncated to 256. `my.server` is stored as `my_server`; `"..."` normalises to empty and is an error ("MCP server name must contain letters or numbers"). The stored value is the NORMALISED name, so a round trip changes the name on write [PLAN: T4, I9].
- Duplicates: after the merge, `_unique_by("name")` raises "Duplicate name 'x'; must be unique", compared on normalised names (so `a.b` and `a_b` collide). The union merge across layers uses the `name` key; whether the merge compares raw or normalised names is not determined.

### Codec-leaf facts

- The `[mcp_servers.auth]` table is current; flat auth is legacy; never mix [PLAN: codec-leaf; models.py l.594-607].
- `http` is the same as `streamable-http`; write one consistently [PLAN: codec-leaf].
- `command` is shlex-split; the splitter depends on the OS, so the codec is built for the running platform [PLAN: codec-leaf, T5].
- Names are rewritten to `[A-Za-z0-9_-]`, max 256, and duplicates after the rewrite are rejected: `native_name` returns a changed name (stated loss) or a refusal [PLAN: T4, I9].
- Timeouts are float seconds `> 0`; host defaults 10 s and 60 s are not materialised [PLAN: T10].
- Vibe's own writer uses `exclude_defaults`; a value equal to a default may be omitted on write.
- Hatch's existing mapping of `sse` to `streamable-http` is lossy but sane, since Vibe has no SSE [sheet ab1d0f0d 2.4]. IR handling of `protocol = sse` for this host is not decided in the sources.

### Open items

- Per-key merge inside a same-name entry across layers; whether the merge key is the raw or the normalised name [sheet ab1d0f0d open question 7].
- The consequence of an invalid entry (whole config refused or entry dropped): inferred from Pydantic, not run [PLAN: still unverified lists Codex only; this item is from the sheet].
- Whether `VIBE_MCP_SERVERS` JSON is a supported way to set servers; the `env` merge with the SDK default env; whether `http` and `streamable-http` differ in the tool-call path.
- Plugin-contributed `.mcp.json` servers and their effect on the `mcp_servers` list were not read.

---

## opencode

Pinned refs: `sst/opencode@739577a` (main, V2), tag `v1.19.6` (last V1), spot check `v2.5.1`. Citations write `opencode@739577a` plus the path; the sheet abbreviated them `O:path:line`. The repo no longer has `packages/opencode`; the code is split into `packages/schema`, `packages/core`, `packages/cli`. A native Rust CLI (`cli-rs`, preview) also exists; its config behaviour was not read [sheet a500e464].

Two live generations exist. V2 (`v2.x`, latest `v2.5.1`, 2026-12-09) reads BOTH shapes and normalises in memory. V1 (last release `v1.19.6`, 2026-11-17; installed here 1.18.23) reads only the flat shape [sheet a500e464; PLAN: D11].

### Locations and scopes

| Scope | Path | Citation |
|---|---|---|
| system (managed, highest) | macOS `/Library/Application Support/opencode/opencode.json[c]`; Linux `/etc/opencode/...`; Windows `C:\ProgramData\opencode\...` (drive of the Windows install, never `%ProgramData%` from env) | [opencode@739577a packages/core/src/config/discovery.ts:31-41; services/site/src/docs/content/config.mdx:28-40]; non-goal |
| macOS MDM | `/Library/Managed Preferences/<user>/ai.opencode.managed.plist`, then `/Library/Managed Preferences/ai.opencode.managed.plist` (first present wins) | [opencode@739577a discovery.ts:44-66]; non-goal |
| Windows policy | registry `HKLM\SOFTWARE\Policies\opencode`, value `Config` | [opencode@739577a discovery.ts:69]; non-goal |
| global (user) | `$XDG_CONFIG_HOME/opencode/opencode.json[c]`, default `~/.config/opencode/` on ALL OSes (no `%APPDATA%`) | [opencode@739577a packages/util/src/global-roots.ts:7,15] |
| project direct | `opencode.json` and `opencode.jsonc` in cwd and in EVERY ancestor up to the filesystem root (not the git root) | [opencode@739577a discovery.ts:102-107,108; config.mdx:86-91] |
| project `.opencode/` | `.opencode/opencode.json[c]` in the same directories; every `.opencode` config overrides every direct config | [opencode@739577a discovery.ts:169-176; config.mdx:90-91] |
| project overlay | `<global config>/project/<project id>/` (behind the feature flag `project_overlay`) | [opencode@739577a discovery.ts:72-79] |
| explicit or inline | V1 (verified at v1.19.6): `OPENCODE_CONFIG` (file), `OPENCODE_CONFIG_DIR`, `OPENCODE_CONFIG_CONTENT` (inline JSON). V2 core has `options.file` and `options.content`; the env-var plumbing in V2 was not located | [opencode@v1.19.6 config.ts:415-489; opencode@739577a packages/core/src/config.ts:~336-358] |
| remote well-known | `.well-known/opencode` documents per login; format not read | [opencode@739577a config.ts `loadWellknown`] |

- Table pointer: V2 native `mcp.servers.<name>`; global defaults `mcp.timeout`; legacy flat `mcp.<name>` (see layouts).
- Format: JSON or JSONC; comments AND trailing commas allowed (`jsonc-parser` `parse` with `allowTrailingComma: true`) [opencode@739577a packages/core/src/config.ts:42,165]. A parse error rejects the whole document with a warning. `opencode.json` and `opencode.jsonc` in one directory are both loaded (order `opencode.json`, `opencode.jsonc`; the later wins).
- Combination: load order low to high is managed policies, integrations, well-known, global, explicit file, direct project files (farthest to closest), `.opencode` dirs, overlay, inline content, then managed settings. For MCP, servers from all documents go into one map by name; a later document replaces the entire server object (no deep merge) [opencode@739577a packages/core/src/config/plugin/mcp.ts:39-55; docs mcp-servers.mdx "A higher-precedence project config replaces the entire server object"]. `mcp.timeout` merges field-wise (`Object.assign`) across documents; a server's own `timeout` overrides per field. A layered-merge note on `Location.notes` [PLAN: T6].
- Writers: `opencode mcp add` (V2) edits with `jsonc-parser` `modify` at path `["mcp","servers",name]` (comments preserved) in the first existing file of `opencode.json`, `opencode.jsonc`, `.opencode/opencode.json`, `.opencode/opencode.jsonc` under cwd (or the global dir with `--global`), else `<dir>/opencode.json` [opencode@739577a packages/cli/src/commands/handlers/mcp/add.ts:33-70]. `Config.update` (internal patches) uses the last existing of the two names, else `opencode.jsonc` [opencode@739577a config.ts:~563]. `locate` picks the file the host's own CLI writes: the first existing of `opencode.json`, `opencode.jsonc`, `.opencode/...`, else `opencode.json` [PLAN: T6].

### Layouts and dialects

| Dialect | Shape | Distinguishing rule | Readers |
|---|---|---|---|
| V2 native | `mcp.servers.<name>: {type, ..., disabled, timeout{startup,catalog,execution}, oauth{snake_case}}`, `mcp.timeout{...}` | under `mcp`, a key named `servers` whose value is not itself a `{type: local\|remote}` entry is the native map; a key `timeout` whose value is not a typed entry is the global timeout | V2 only |
| V1 flat (legacy, still supported by V2) | `mcp.<name>: {type, ..., enabled, timeout: int, oauth{camelCase}}` | a value with `type` `local` or `remote` is a flat server, even if its name is `servers` or `timeout`; a value `{enabled: bool}` with no `type` is dropped with an "unsupported" diagnostic | V1 and V2 |
| mixed | both inside one `mcp` | allowed; on the same name with different content the NATIVE value is kept and a "conflict" diagnostic is logged (`mergeMaps`) | V2 |

[opencode@739577a packages/core/src/config/normalize.ts:273-330, 872-878]

- Dialect tags [PLAN: T3]: flat uses `enabled`, integer `timeout`, camelCase oauth; native uses `disabled`, `timeout{startup,catalog,execution}`, snake_case oauth. Entry membership is a codec test: a value with `type` local or remote is an entry even if named `servers` or `timeout`.
- V2 migration [opencode@739577a packages/core/src/v1/config/migrate.ts:86-118]: `enabled` becomes `disabled = !enabled`; integer `timeout` becomes `{startup:n, catalog:n, execution:n}`; oauth camelCase becomes snake_case. Integer timeouts inside `mcp.servers` entries are also accepted (`expandServerTimeouts`, normalize.ts:355-365). The camelCase oauth conversion is applied to legacy flat entries (normalize.ts:314, 340-352), NOT to native `mcp.servers` entries. A legacy `mcp.timeout` number is accepted and expanded (normalize.ts:305-308). `experimental.mcp_timeout` becomes the default `catalog` and `execution` (not startup).
- V2 writes native: `opencode mcp add` writes `mcp.servers.<name>`, also when the file is flat, which leaves it mixed [PLAN: D11 probe].
- **Probe, 2026-12-17, scratch XDG dirs and HOME** [PLAN: D11]: V2 2.5.1 `debug config` loads a flat and a native entry from one file and normalises flat into `servers` (`enabled: true` becomes `disabled: false`). V1 (CLI 1.18.23, app 1.18.14) REFUSES THE WHOLE FILE when `mcp.servers` exists ("Configuration is invalid ... mcp.servers"); it reads a flat-only file. **Supersedes** the sheet's statement that V1 cannot read `mcp.servers`, which was `inferred` from `packages/schema/script/config-v1.json` [sheet a500e464]. The sheet's "deprecated" question: the migration guide says "The V1 config format remains supported" and the native format is "optional" [docs opencode migrate-v1.mdx].
- D11 [PLAN]: layouts follow the file. An entry stays in its layout; a new entry goes where the file's entries already are; an empty or new file gets native `mcp.servers`. A flat entry already in a file stays flat. The plan prints a `Location.notes` item that OpenCode V1 cannot read `mcp.servers`. A file cannot tell Hatch which runtime the user has.
- The published schema `https://opencode.ai/config.json` merges the frozen V1 schema (marked deprecated) and the V2 schema (`additionalProperties: false` at top level, `allowComments`, `allowTrailingCommas`) [opencode@739577a packages/schema/script/config-schema.ts]. The served bytes returned 403 to a scripted fetch and were not read.

### Entry keys

V2 native, `Mcp.LocalConfig` and `Mcp.RemoteConfig` [opencode@739577a packages/schema/src/mcp.ts:7-79; same at v2.5.1 apart from one description sentence].

Local (`type: "local"`, stdio):

| Key | Type | Default | Unit | IR field or bag key | Notes |
|---|---|---|---|---|---|
| `type` | literal `"local"`, required | . | . | `Transport` = Stdio | discriminator |
| `command` | string[], required; first element is the executable, the rest are args; an empty array gives "command is empty" | . | . | `Stdio.command` + `Stdio.args` | |
| `cwd` | string | workspace dir | . | `Stdio.cwd` | relative paths resolve from the workspace |
| `environment` | object string to string | . | . | `Stdio.env` | added to the inherited process env |
| `disabled` | bool | false | . | `ServerSpec.enabled` (inverted) | do not connect |
| `codemode` | bool | true | . | `extensions.opencode.codemode` | expose tools through Code Mode |
| `timeout` | object `{startup, catalog, execution}`, positive ints | startup 30000, catalog 30000, execution 43,200,000 (12 h), per docs | ms | `startup` to `Timeouts.startup_ms`; `execution` to `Timeouts.tool_ms`; `catalog` to `extensions.opencode.timeout.catalog` | per-server overrides of `mcp.timeout` |
| `protocol` | `legacy` \| `2026-07-28` \| `auto` | `auto` | . | `extensions.opencode.protocol` | MCP revision negotiation, NOT the transport |
| `pool` | bool | false (local) | . | `extensions.opencode.pool` | share one connection across directories |

Remote (`type: "remote"`, Streamable HTTP):

| Key | Type | Default | IR field or bag key | Notes |
|---|---|---|---|---|
| `type` | literal `"remote"`, required | . | `Transport` = Remote | |
| `url` | string, required, must parse as an absolute URL | . | `Remote.url` | |
| `headers` | object string to string | . | `Remote.headers` | sent with every request |
| `oauth` | `false` or object | OAuth auto-detect ON | see below | `false` disables OAuth |
| `identity` | string; id of an entry in top-level `identities`; token sent as `Authorization: Bearer` instead of server OAuth | . | `extensions.opencode.identity` | the v2.5.1 schema marks it "Requires the identities flag"; main removed the sentence |
| `disabled` | bool | false | `ServerSpec.enabled` (inverted) | |
| `codemode` | bool | true | `extensions.opencode.codemode` | |
| `timeout` | `{startup, catalog, execution}` | as above | as above | ms |
| `protocol` | as above | `auto` | `extensions.opencode.protocol` | |
| `pool` | bool | true (remote) | `extensions.opencode.pool` | |

`oauth` object (V2 `Mcp.OAuthConfig`) [opencode@739577a packages/schema/src/mcp.ts]: `client_id` (`OAuth.client_id`), `client_secret` (`OAuth.client_secret`), `scope` (space-delimited string; `OAuth.scopes`), `callback_port` (int 1..65535; `OAuth.callback_port`), `redirect_uri` (`OAuth.redirect_uri`), `auth_server_metadata_url` (`OAuth.auth_server_metadata_url`). All optional strings except the port. Docs: `client_id` set means pre-registered, else CIMD or DCR; setting `redirect_uri` disables CIMD; the default redirect is `http://127.0.0.1:19876/...`. `oauth: false` is OC-only (`extensions.opencode.oauth`; representation not settled).

Legacy V1 flat entry (frozen schema, `McpLocalConfig`, `McpRemoteConfig`, `McpOAuthConfig` in `packages/schema/script/config-v1.json`; code `packages/core/src/v1/config/mcp.ts`) [opencode@739577a]:
- Local: `type`, `command[]`, `cwd`, `environment`, `enabled`, `timeout` (int ms; the schema text says "Defaults to 5000"; the V1 runtime at v1.19.6 used `mcp.timeout ?? 30_000` for connect, so the stated default and the code disagree). V2's `v1/config/mcp.ts` also knows `codemode`; the frozen V1 JSON schema has no `codemode`.
- Remote: `type`, `url`, `enabled`, `headers`, `oauth` (false or `{clientId, clientSecret, scope, callbackPort, redirectUri}`), `timeout`. All V1 schemas are `additionalProperties: false`.
- An enabled-only `{enabled: bool}` entry is a valid V1 shape, dropped by V2.
- V2 reads the integer `timeout` of a flat entry as all three phases (startup, catalog, execution), so a V2 decode fills both `startup_ms` and `tool_ms` [opencode@739577a migrate.ts:86-118]. What the V1 runtime does with the per-server integer was not read (not settled). On encode to the flat layout, one integer cannot hold `startup_ms != tool_ms`: the codec writes one of them and states the loss of the other.

Trap: `enabled` inside `mcp.servers.<name>` is NOT a V2 key. Unknown keys are ignored silently at decode (`onExcessProperty: "ignore"`, config.ts:31, normalize.ts:45), so an `enabled: false` there is silently ineffective and the server still connects (inferred); the docs say "Use `disabled`, not an `enabled` field" [opencode@739577a].

Outside the entry, not modelled (D4): `mcp.timeout{startup,catalog,execution}` and legacy `experimental.mcp_timeout`; top-level `permissions[]` (tool allow, deny and approval live here, for example action `context7_*` effect deny) and `policies`; top-level `identities`; OAuth credentials stored outside project config (`opencode mcp logout`); runtime connect and disconnect in `/mcps`; managed layers; `experimental.mcp_apps` [sheet a500e464].

### Transport rule

`type: "local"` gives stdio (command array). `type: "remote"` gives MCP Streamable HTTP only in V2 (the client files `packages/core/src/mcp/{client,connection,pool,index}.ts` contain zero `SSEClientTransport` references; "no SSE anywhere in V2" is `inferred`; the repository-wide code search was incomplete). The docs say "A remote server uses the MCP Streamable HTTP transport". V1 (v1.19.6) tries `StreamableHTTP` first, then `SSE`, for a remote server [opencode@v1.19.6 packages/opencode/src/mcp/index.ts:270-285]. No WebSocket. `protocol` selects the MCP revision, not a transport. OpenCode may dial `<url>?codemode=false` (target.ts:63-68) unless the URL is loopback, on a known host list, or already has `codemode`; a behaviour note, not config.

### Reference syntax

[opencode@739577a packages/core/src/config/variable.ts:27-96; docs config.mdx "Variables"]
- `{env:NAME}`: replaced in the raw file TEXT before JSON parsing, so it works anywhere. Regex `\{env:([^}]+)\}`. Undefined or empty gives the empty string. If the raw value would break JSON syntax, it is re-substituted JSON-escaped. No default syntax, no escape syntax. Shell `$NAME` is NOT expanded.
- `{file:path}`: replaced by the file content, trimmed and JSON-string-escaped; `~/` expands to the OS home; relative paths resolve against the directory of the config file; a missing or unreadable file gives empty plus a warning. Tokens on a line whose trimmed prefix starts with `//` are left untouched. `{file:path}` is a `HostRef` [PLAN: codec-leaf].
- Applies to every config source and any string anywhere (`command`, `url`, `headers`, `environment`, `oauth.*`), because it is text level.
- Consequence: values with `{env:...}` or `{file:...}` must round-trip as opaque strings; OpenCode resolves them before parsing, so Hatch must read the raw text, not the resolved value. An `EnvRef` default cannot be written [PLAN: D13]. No directory variable: `DirRef` is dropped, stated [PLAN: D14]. A literal `{env:X}` has no escape [PLAN: T7].

### Validation

- Decode uses `onExcessProperty: "ignore"`: unknown keys are dropped silently; the JSON schema (`additionalProperties: false`) is for editors only [opencode@739577a config.ts:31; normalize.ts:45].
- Malformed JSON or JSONC rejects the document. Malformed recognised values are skipped with an "invalid: skipped malformed recognized value" diagnostic. Whether one invalid server drops only that server or the whole document after final validation is partly unclear: `parseInfo` rejects "canonical configuration after final validation" as a whole, while per-server skipping happens in `decodeMap` during normalisation [PLAN: still unverified, "OC V2: the scope of an invalid entry"].
- Required: `type` and (`command` or `url`). An empty `command` array gives `InvalidConfigError`; an unparseable `url`, or oauth `redirect_uri` or `auth_server_metadata_url`, gives `InvalidConfigError` (target.ts:28-47). An empty string counts as unset for the oauth URLs.
- Names: no constraint at config level. Tool names become `<server>_<tool>`, with characters other than letters, digits, `_`, `-` replaced by `_` (docs "Names"); names must stay unique after normalisation. In the flat dialect the names `servers` and `timeout` are ambiguous unless the value has `type`.
- V1 refuses the whole file when `mcp.servers` exists [PLAN: D11 probe].

### Codec-leaf facts

- `{file:path}` is a `HostRef` [PLAN: codec-leaf].
- `scopes` is one space-separated string [PLAN: codec-leaf].
- Write `disabled` in native and `enabled` in flat; never `enabled` inside `mcp.servers` [opencode@739577a].
- A flat entry's integer `timeout` and camelCase oauth keys apply to flat only; a native entry needs the `timeout` object and snake_case oauth [PLAN: T3; normalize.ts].
- `command` array: join `command` and `args`; split back on read (first element is the command).
- `timeout.catalog` goes to the bag; defaults are never materialised (docs: startup 30 s, catalog 30 s, execution 12 h) [PLAN: T10].
- Replacing the whole `mcp` object destroys `mcp.servers` and `mcp.timeout` (the normaliser drops native siblings): edit only the entry [sheet a500e464, quoting R01 row D9].
- The global dir is `~/.config/opencode` on every OS, including Windows [opencode@739577a packages/util/src/global-roots.ts:7,15].

### Open items

- Which runtime (V1 or V2) the user runs cannot be read from a file [sheet a500e464; policy is D11].
- V2 env-var overrides (`OPENCODE_CONFIG`, `OPENCODE_CONFIG_DIR`, `OPENCODE_CONFIG_CONTENT`) were verified for V1 only.
- Whether one invalid entry drops only that server or the whole document in V2 [PLAN: still unverified].
- `cli-rs` behaviour; the served `https://opencode.ai/config.json` bytes; whether `identity` is flag-gated in the released v2.5.1; whether `sst/opencode` is the final canonical repo name.
- The representation of `oauth: false` in the IR (`oauth: None` cannot say "disabled"); the sources record only the key.
- IR protocol mapping for V2 remote (Streamable HTTP only) against V1 (HTTP then SSE fallback) is a decision, not a settled fact.

---

## augment

Scope: the auggie CLI and its three settings files only. Intent by Augment and the IDE extensions are out of scope and are not described here [PLAN]. (The Intent sheet shares `~/.augment/settings.json` and rewrites `mcpServers` wholesale; that is recorded in sheet a36e8499 only.) Evidence: the installed bundle `@augmentcode/auggie/augment.mjs`, 0.26.0-pre.9, minified but readable [auggie bundle 0.26.0-pre.9]; docs A1 https://docs.augmentcode.com/cli/integrations, A2 https://docs.augmentcode.com/cli/reference (WebFetch paraphrase, 2026-12-17). Where the docs and the bundle differ, the bundle is used [PLAN: bundle pass].

### Locations and scopes

| Scope | File | Table pointer | Citation |
|---|---|---|---|
| user | `<augmentCacheDir or ~/.augment>/settings.json` (`--augment-cache-dir`) | `mcpServers` | [auggie bundle 0.26.0-pre.9 `xb._getSettingsFilePaths`]; [docs A1] |
| project | `<ws>/.augment/settings.json` | `mcpServers` | [auggie bundle; docs A1 `--project`] |
| local | `<ws>/.augment/settings.local.json` | `mcpServers` | [auggie bundle; docs A1 `--local`]; fits the `local` scope [PLAN: I1] |
| managed | `/etc/augment/settings.json` (Windows `%ProgramData%\augment`); read-only | `mcpServers` | [auggie bundle]; non-goal [PLAN: I1] |

- Merge: `mcpServers` is an object-merge key: `Object.assign({}, user, project, local)`, then managed on top (`Ljn`). So managed > local > project > user, merged per server NAME, with the whole entry replaced and no field-level merge [auggie bundle `Ljn`]. **Supersedes** the docs sheet, which gave no precedence ("NOT documented") [sheet a793109b].
- `--mcp-config <json-or-path>` (repeatable): when present, settings.json servers are NOT used at all (replaces, not merges); only `--mcp-config` servers plus server-registry ones. A value starting with `{` or `[` is JSON text, else a file path. Accepted shapes: array, `{servers:[]}`, `{mcpServers:[]}`, `{servers:{}}`, `{mcpServers:{}}`, a single entry, or a bare name-to-entry record [auggie bundle; docs A2 says it overrides settings-file servers].
- Workspace root: `--workspace-root` defaults to the git root [docs A2].
- Other readers: plugin directories read `<plugin>/.mcp.json`, key `mcpServers`, type default stdio. No workspace-level `.mcp.json` or `.vscode/mcp.json` reader was found [auggie bundle].
- Format: `jsonc-parser` with `allowTrailingComma` (comments and trailing commas are fine). Each top-level key is validated separately with zod. An invalid key (the whole `mcpServers`) is ignored with a warning and the others are kept; unknown top-level keys are warned about and ignored (kept in the file). A user file with a syntax error blocks reading [auggie bundle].
- Writes: `auggie mcp add`, `add-json`, `remove` with `--project` or `--local` call `settings.set("mcpServers.<name>", value)`, which uses `jsonc-parser` `modify` plus `applyEdits`: format-preserving, keeps comments, unknown keys and other servers, and creates the directory and file. `add-json` first validates the JSON with `jJ`, which REJECTS keys outside {`name`, `title`, `type`, `command`, `args`, `env`, `url`, `headers`, `clientId`}; `add` writes what its flags give. `.augment/settings.local.json` is added to `.gitignore` [auggie bundle].
- Windows native user path: not documented [docs A1].

### Layouts and dialects

One layout, `mcpServers.<name>`. No dialects. ACP mode and sessions (`newSession({mcpServers:[]})`) ignore this file path and are not relevant [auggie bundle].

### Entry keys

Entry schema `rrt` (passthrough): `name?`, `title?`, `type?`, `disabled?`, `command?`, `args?`, `env?`, `url?`, `headers?`, `cwd?`. Normalisation `Kui`: only `name`, `disabled`, `type`, `command`, `args`, `env`, `url`, `headers`, `cwd` survive (`timeoutMs`, `clientId`, extras are dropped) [auggie bundle `rrt`, `Kui`].

| Key | Type and values | Default | Unit | Transport | IR field or bag key | Notes |
|---|---|---|---|---|---|---|
| `type` | `"stdio"` \| `"http"` \| `"sse"` | see transport rule | . | all | `Transport`, `Remote.protocol` | a bad `type` (for example `"streamable-http"`) invalidates the WHOLE `mcpServers` record of that file |
| `command` | string | . | . | stdio | `Stdio.command` | |
| `args` | `(string\|number\|boolean)[]` | . | . | stdio | `Stdio.args` | a non-scalar arg invalidates the whole record |
| `env` | `Record<string\|number\|boolean\|null>` | . | . | stdio | `Stdio.env` | values starting `$augment-<name>` resolve from the Augment secret store |
| `url` | string | . | . | http, sse | `Remote.url` | |
| `headers` | `Record<string,string>` | . | . | http, sse | `Remote.headers` | |
| `cwd` | string | workspace root | . | stdio | `Stdio.cwd` | docs: supports variable expansion; `~` expanded (docs A1) |
| `disabled` | bool | . | . | all | `ServerSpec.enabled` (inverted) | present in the bundle; the docs sheet found "Not found: timeout, disabled/enabled" [sheet a793109b]; the bundle supersedes |
| `name` | string | . | . | all | the IR name | the key wins: `{...entry, name: key}` |
| `title` | string | . | . | all | `extensions.augment.title` | |
| `useShellInterpolation` | bool; legacy, discouraged, to be deprecated | . | . | stdio | `extensions.augment.useShellInterpolation` | docs A1 only; not in the bundle's `Kui` survivor list (see open items) |

No `timeout`, OAuth keys or `clientId` survive normalisation [auggie bundle `Kui`]. Tool approval, allow and deny lists are not in the entry [sheets].

Outside the entry, not modelled (D4): `enableToolSearch` (top-level of settings), the `--enable-tool-search` flag, the `--mcp-config` override [docs A1, A2].

### Transport rule

`nC`: a valid `type` wins; else `url` gives http; else `command` gives stdio; neither is an error. An entry with both and no `type` is http [auggie bundle `nC`]. **Supersedes** the docs sheet ("no type + command gives stdio; inferring from `url` without `type`: not determinable").

Execution: for stdio, `command` and `args` are JOINED into one string (`cmd a b`, args not quoted) and spawned as `/bin/sh -c "<string>"` (`cmd.exe /c` on Windows) with `useShellInterpolation: true`. Args with spaces are split by the shell and `$VAR` gets shell semantics (inferred from the joined string) [auggie bundle `Kui`; PLAN: bundle pass].

### Reference syntax

[auggie bundle 0.26.0-pre.9; docs A1]
- Regex `/(?<!\\)\$\{([a-zA-Z_][a-zA-Z0-9_]*)(?::-([\s\S]*?))?\}/g`, then `\${` becomes `${`. The source is `process.env`. `augmentToken` and `workspaceFolder` are skipped by this stage.
- Fields: `command`, `args[]`, `cwd`, `env` values, `url`, `header` values, applied at connect time.
- `${workspaceFolder}` is replaced earlier, at load time, in `url`, `command`, `args` only; the default `cwd` is the workspace root. It is `DirRef(project)` [PLAN: T2].
- An undefined variable with no default throws `Missing environment variable "X"`: that server ends "failed" with a startup error; other servers are unaffected.
- `\${` is the escape, so a literal `${X}` is printable here, unlike on CC, GE, VS, OC.
- `~`: the docs say `~` at the start of `command` and `cwd` is expanded [docs A1]. The bundle found no MCP-specific tilde code; only the shell would expand it [auggie bundle]. The plan lists `~` as `DirRef(home)` [PLAN: T2]. Not settled which holds.
- Docs A3 (VS Code extension import, out of scope) says `${workspaceFolder}` is the only supported variable there.

### Validation

- A bad `type`, or a non-scalar arg, invalidates the WHOLE `mcpServers` record of that file, so a codec must only ever write valid values (`auto` becomes `http`, stated) [auggie bundle `rrt`; PLAN: bundle pass].
- Names: `auggie mcp add`, `add-json`, `remove` reject `__proto__`, `constructor`, `prototype`, and names containing "." (it corrupts the `mcpServers.<name>` path). The runtime sanitises names to `[^a-zA-Z0-9_-]` to `_` for tool namespacing (tool name `<tool>_<server>` truncated to 64) [auggie bundle].
- Unknown keys: the entry schema is passthrough but normalisation drops them [auggie bundle].

### Codec-leaf facts

- Quote args for the shell on write; read the joined string back as shell words on decode [PLAN: bundle pass; auggie bundle `Kui`].
- Never write an invalid `type`: `auto` is written as `http` and stated; `ws` is Inexpressible, since the type set has no `ws` [derived from the bundle's type set and PLAN: D3].
- `.augment/settings.local.json` is the local scope; the host adds it to `.gitignore` when it writes there [auggie bundle].
- The key wins over an inner `name`.
- Write with format-preserving edits (comments and other keys are kept).

### Open items

- `~` expansion: docs against bundle (above).
- Whether `useShellInterpolation` survives (docs list it; the bundle's survivor list does not).
- Windows native user path (docs: not documented).
- The IDE extensions' MCP storage (out of scope).

---

## lmstudio

Evidence: the installed LM Studio 0.4.27+1; `main/index.js` is string-array obfuscated and was decoded in memory with a vm-run decoder, nothing run [LM bundle 0.4.27]. Docs L1 https://lmstudio.ai/docs/app/mcp, L2 https://lmstudio.ai/blog/lmstudio-v0.3.17, L3 https://github.com/lmstudio-ai/lmstudio-bug-tracker/issues/1371 (a user report, open, no maintainer reply). **The bundle supersedes the docs sheet** [sheet a793109b], which found documented keys `url` and `headers` only, `type` and interpolation "not determinable", and a path `~/.lmstudio/mcp.json` (L2). [PLAN: bundle pass]

### Locations and scopes

| Item | Value | Citation |
|---|---|---|
| File | `<root>/mcp.json`, `fileInAppData("mcp.json")` | [LM bundle 0.4.27] |
| Root | the contents of `~/.lmstudio-home-pointer`; else `~/.cache/lm-studio` if that directory exists (legacy installs); else `~/.lmstudio` (which also writes the pointer) | [LM bundle 0.4.27]. `locate` reads the pointer, as T6 allows [PLAN: bundle pass]. On the researcher's Mac the pointer existed and `~/.cache/lm-studio` did not [observed] |
| Scope | a single user scope | [docs L1, L2] |
| Table pointer | `mcpServers` | [LM bundle, module 0x807a: `z.object({mcpServers: z.record(reasonableKeyString, mcpBridgeConfigSchema)})`] |
| Format | strict JSON: `JSON.parse` then `schema.parse`; comments and trailing commas FAIL | [LM bundle] |
| Empty file | `{"mcpServers":{}}`; created with that content if missing | [LM bundle] |

- The docs say Windows is `%USERPROFILE%/.lmstudio/mcp.json` (blog L2, quoted in L3) [docs]. L3 reports on macOS 26.2 / LM Studio 0.3.33 that `~/.lmstudio` did not exist and a copy sat at `~/.cache/lm-studio/mcp.json` (unconfirmed report) [docs L3]; the bundle's root rule explains it.
- The file is watched; edits by other tools are picked up live [LM bundle]. L1 advises pasting only the content after `"mcpServers": {` when adding manually [docs L1].
- The docs say LM Studio "follows Cursor's notation"; the deeplink `/install-mcp?name=..&config=<base64 of the bare entry JSON>` carries `{"url":"https://mcp.linear.app/mcp"}`; OAuth callback `http://127.0.0.1:33389/mcp-oauth-callback` [LM bundle, renderer docs bundle].

### Layouts and dialects

One layout and one dialect: `{mcpServers: {<name>: entry}}`.

### Entry keys

An entry is the union of two zod objects (module 0x3c48). It is a default zod object, so UNKNOWN KEYS ARE STRIPPED [LM bundle 0.4.27].

| Key | Type and values | Default | Unit | Transport | IR field or bag key | Notes |
|---|---|---|---|---|---|---|
| `command` | string | . | . | stdio | `Stdio.command` | |
| `args` | string[] | . | . | stdio | `Stdio.args` | |
| `cwd` | string | . | . | stdio | `Stdio.cwd` | passed through |
| `env` | `Record<string,string>` | . | . | stdio | `Stdio.env` | merged on top of `process.env` and the login-shell env (`getShellEnv()`) |
| `timeout` | number >= 1 | . | not settled | stdio and remote | `extensions.lmstudio.timeout` (provisional) | passed through; unit and meaning not settled [PLAN: still unverified] |
| `url` | string | . | . | remote | `Remote.url` | |
| `headers` | `Record<string,string>` | . | . | remote | `Remote.headers` | |
| `auth` | `{client_id, client_secret?}` or `{CLIENT_ID, CLIENT_SECRET?}` | . | . | remote | `OAuth.client_id`, `OAuth.client_secret` | both spellings are accepted |

No `type`, no `disabled`, no `enabled`. `type` is silently dropped (the researcher's own file has `type` on several entries and still works) [LM bundle].

### Transport rule

`isMCPBridgeConfigStdio = hasOwnProperty(cfg, "command")`. The union tries stdio first. An entry with both `command` and `url` is stdio. An entry with neither fails the whole file parse [LM bundle]. Remote transport (`lib/mcpbridgeworker.js`): transport "http" with `serverUrl` and `headers`. It tries `StreamableHTTPClientTransport` first; on an "unsupported" error it falls back to `SSEClientTransport`. There is no config switch to choose [LM bundle]. So remote decodes to `auto`, and `http` or `sse` both encode to `auto`, stated [PLAN: bundle pass].

### Reference syntax

None found: no `${VAR}` or env substitution in the bridge worker or main (searched `${` and env substitution) [LM bundle]. A header such as `Bearer ${GITHUB_MCP_TOKEN}` is, by inference, sent literally. L1 and L2 do not mention interpolation [docs]. **Supersedes** the docs sheet ("not determinable").

### Validation

- Key rule `reasonableKeyStringSchema`: a string of 1..1024 characters, not `__proto__`, no control characters (`\p{C}`) [LM bundle].
- Plugin id from the name: `toPluginName` = `smartBreak(name, {allowDots}).join("-").slice(0,100)`, trailing "-" trimmed, id `mcp/<that>`. Distinct names can collide after normalisation (inferred) [LM bundle].
- A parse failure shows the notification "Failed to load MCP servers" and none load: the whole file is one parse (inferred from the single schema parse). One bad entry probably fails the whole file, so the codec never emits an invalid entry [LM bundle; PLAN: bundle pass].
- Writes: the accessor serialises the PARSED data with `JSON.stringify(data, null, 2)`, so any app-initiated rewrite (UI edit or deeplink through the writable signal) drops unknown keys such as `type`, and drops comments. A per-server config change is detected by `JSON.stringify(old) !== JSON.stringify(new)`. The stripped config is written to `<plugin>/mcp-bridge-config.json` and re-parsed by the bridge process [LM bundle].

### Codec-leaf facts

- Entries are stdio `{command, args?, cwd?, env?, timeout?}` or remote `{url, headers?, auth?, timeout?}`; there is no `type` [PLAN: bundle pass].
- Write no unknown keys: the app strips them on its next rewrite.
- Encode remote `http` and `sse` as `auto`, stated [PLAN: bundle pass].
- No interpolation: any `EnvRef` or `HostRef` in a value is unprintable [PLAN: T7].
- `cwd` is supported on stdio, unlike CC and CD.

### Open items

- The unit and meaning of `timeout` (startup or tool; seconds or ms) [PLAN: still unverified].
- Whether one bad entry fails the whole file (inferred yes).
- Whether UI and deeplink writes go through `JSON.stringify` of parsed data: the accessor class was seen; the UI call site was not traced. No timing of rewrite triggers [sheet a36e8499].
- `env` merge: process env, login-shell env, then `cfg.env`; whether anything beyond that applies is not recorded.

---

## Still unverified

Consolidated across hosts. Items marked (plan) are on the plan's "Still unverified" list; the others come from the sheets' open questions. None of these is settled by the sources. Each is also under its host's "Open items". An implementer should not guess: either leave the behaviour out of the codec, or treat the item as a codec-leaf probe.

### Unknown-key handling and validation scope

- Cursor, Copilot CLI, Kiro: unknown-key handling (plan). Cursor and Kiro docs are silent; Copilot is closed source.
- Gemini: the effect of an unknown key inside an entry after `coerceValidSettings` (plan, "GE coercion").
- Codex: whether one invalid `[mcp_servers.x]` aborts the whole config (inferred yes; needs a run) (plan).
- Mistral Vibe: whether an invalid entry refuses the whole config or drops the entry (inferred from Pydantic, not run).
- OpenCode V2: the scope of an invalid entry (plan).
- LM Studio: whether one bad entry fails the whole file (inferred yes).
- Server-name constraints: Kiro, Cursor, Gemini (none in config), Claude Code name length, Copilot (no character constraint found).

### Comments and file format

- Claude Code: whether JSON comments parse (plan). Claude Desktop: same.
- Cursor: comment tolerance (plan). Kiro: comments in `mcp.json` not stated. LM Studio parses strict JSON (settled). Copilot CLI: comments in `mcp-config.json` (the workspace files tolerate them).

### Timeouts

- LM Studio: the unit and meaning of `timeout` (plan).
- Claude Code: the `timeout` minimum is 1000 in the docs and "integer > 0" in the schema (plan).
- Codex: default timeouts, 30 s start and 300 s tool in source against 10 s and 60 s in docs (plan). Hatch never materialises defaults [PLAN: T10].
- Kiro: whether `timeout` is CLI only (the paraphrase says so; the raw-doc pass does not restate it).

### Interpolation and references

- Kiro: interpolation outside `env` and `headers`, defaults, escapes, undefined behaviour (plan).
- Cursor: undefined-variable behaviour, default syntax, escapes, `${workspaceFolder}` in the global file.
- Augment: `~` expansion in MCP fields, docs against bundle.
- Gemini: the `\$` escape of dotenv-expand at connect time.
- VS Code: the full predefined-variable list; whether env KEYS are resolved.
- Codex: `env_http_headers` behaviour when the variable is unset; `~` expansion; whether `cwd` resolves against the layer directory.

### Transport and type sets

- Kiro: the set of `type` values; whether SSE is supported (plan).
- Cursor: remote `type` values (plan).
- `command` and `url` together: Copilot, Cursor (not documented) and Claude Code (not recorded in the sheets). WebSocket in the Copilot CLI.
- IR-side handling of `protocol = sse` for hosts without SSE (Codex, Mistral Vibe, OpenCode V2, Claude Desktop) is a decision for the IR, not a fact.

### Scopes, files and layering

- Claude Code: the `projects[...]` key shape for remote and Windows sessions (six observed keys of other shapes); where the OAuth client secret is stored.
- Gemini: the precedence order between scopes for a same-named server; the relative `cwd` base.
- Kiro: whether the lookup walks up from cwd.
- Mistral Vibe: per-key merge inside a same-name entry across layers; whether the merge key is the raw or the normalised name.
- Codex: the exact TOML key and shape of project trust.
- VS Code: the product data-folder name per edition; whether `.vscode/mcp.json` forwarding survives February 2027; the exact removal day.
- OpenCode: which runtime (V1 or V2) the user runs (a design input, D11); V2 env-var overrides; `cli-rs` behaviour; the representation of `oauth: false` in the IR.

### Keys with unknown meaning

- Claude Code: remote `tools`, `toolPermissions`, `role`, `bareElicitationCapability`, `oauth.xaa`, and the relation of `request_timeout_ms` to `timeout`.
- Copilot: sub-keys of `auth` beyond `redirectPort`; `env` null or number handling; the default of `tools` (`["*"]` in the CLI doc, none in the SDK doc).
- Codex: allowed values of `omit_tools_from` and `oauth.token_endpoint_auth_method`; whether `codex mcp add` emits `scopes`, `oauth`, `oauth_resource`.
- Gemini: `includeTools` matching beyond exact names; whether `type: "stdio"` with `command` behaves like no `type`.
- Augment: whether `useShellInterpolation` survives normalisation.
- Kiro: whether `env` is honoured on a remote entry.

### Other per-host items

- VS Code: `envFile` against `env` precedence; the meaning of `env: null`; the USER_REMOTE path; the default of `chat.mcp.workspaceRootConfig.enabled`; `unix://` and `pipe://` URLs.
- Cursor: `envFile` against `env` precedence.
- Claude Desktop: a first-party statement on remote entries; whether any key beyond `command`, `args`, `env`, `extensionId` is honoured.
- Augment: the Windows path of the user file.
- LM Studio: whether the app's own writes go through `JSON.stringify`.

### Candidate shared concepts (bag keys until a codec leaf settles them, see the concept table)

- GE `oauth.enabled` against OC `oauth: false`.
- CP `oauthGrantType` against KI `oauth.mode`.
- CC remote `tools` against CP `tools`.
- GE `description` against AU `title`.
- Promoted by D22, to confirm per codec leaf: VS `oauth.enterpriseManaged`, KI `oauth.mode = enterprise` and CX `auth = "ema_auth"` mean one enterprise-managed flow.
