# Foundation Rework — Architecture Analysis (v1)

Date: 2026-12-16
Supersedes: `00-foundation_rework_architecture_v0.md` (2026-08-02)
Status: draft for PI review, design session of 2026-12-16; concept matrix verified against host sources the same day; CLI Surface and the round-trip law (invariant 4) revised 2026-12-17

## Executive Summary

- **Problem:** Hatch's durable value is configuring many agent hosts from one place, but the layer that does it is unsound. The intermediate representation (`MCPServerConfig`) is a 45-field union of every host's own field names, so translating between hosts silently drops synonyms. Reading and writing live in different classes, nothing checks that a host file survives a read-then-write unchanged, and three live bugs follow from this (below). Separately, the package/environment-isolation system is obsolete (see v0 and `00-ecosystem_findings_v0.md`) and its environment JSON is still the ledger the CLI consults.
- **Proposed change:** make the IR the chokepoint it should be. Canonical types (`ServerSpec`, `Address`, `Profile`) with one symmetric codec per host, which is the only code that knows that host's field names. Then build profiles on it, move the CLI off the environment ledger, strip the package/environment/registry stack, replace `hatch mcp` with a verb-first command line over hosts and profiles (`apply`, `save`, `diff`…; see `02-cli_surface_study_v1.md`), and add scope addresses.
- **Non-goals:** agent resources beyond MCP servers (skills, plugins, hooks; the IR only leaves room for them); a snapshot/history store; a migration command; modelling hosts' scope precedence; security scanning; re-adopting Hatch-Validator (kept as an open option).
- **Biggest risks:** the IR and profile format freeze into persisted formats, so a wrong shape is expensive later (mitigated by dedicated design sittings); host formats drift under Hatch (mitigated by verification against host sources and real-shaped fixtures); breaking change for the CLI (single user; release 0.9.0 with a README/CHANGELOG note).
- **Validation approach:** a small set of guards at the cornerstones: per-host round-trip, cross-host concept preservation, host-to-host copy, write safety (backup first, nothing untargeted touched), apply idempotence. Each is seen failing before it passes.

## Delta from v0

| Topic | v0 (2026-08-02) | v1 (2026-12-16) | Why |
|---|---|---|---|
| `mcp_host_config` | Untouched, "the product core" | IR and adapters redesigned first | The IR is a union of dialects; translation loses data (verified, below) |
| History | SnapshotStore: annotated full-state snapshots, history DAG, drift check before every write | **Dropped.** Keep copy-before-mutation backups; multi-host restore enumerates hosts | PI never needed cross-host revert or change attribution in ~1 year of use |
| Migration | `hatch migrate` from environments to profiles | **Dropped.** README/CHANGELOG note | Single user |
| Write target | Host | **Address = (host, scope[, project])** | One host has several files/sections (Claude Code: `~/.claude.json` holds user and local scope; `.mcp.json` holds project scope) |
| Scope precedence | n/a | **Not modelled.** Scope is a write address; listing shows entries per scope, labelled | Resolving the effective runtime config is each host's job; re-implementing it would drift |
| Strip | Env/package stack | Same, plus the package registry, `hatch create`/`validate`, docs, on-disk leftovers; deps down to `pydantic` + `tomli-w` | Import graph showed all of it dies together |
| Toolchain | (conda/mamba) | **uv**, per-worktree `.venv` | Isolation for parallel worktrees; PI's main toolchain |
| Release | Major bump | **0.9.0** | `.releaserc.json` maps breaking → minor |
| CLI | `hatch profile` beside `hatch mcp` | **Verbs over places** (`apply`, `save`, `diff`…); `mcp` goes | Two homes for one operation (apply = sync from a profile); `mcp` stops fitting with skills (`02-cli_surface_study_v1.md`) |

## Findings That Drove v1

Reproduced on 2026-12-16 against v0.8.3 (fake `HOME`, no real files touched):

| # | Finding | Evidence | Consequence |
|---|---|---|---|
| F1 | Synonyms are dropped across hosts | Kiro `disabled: true` → Codex/OpenCode output has no off flag (server enabled). Kiro `disabledTools` → Codex: dropped. Gemini `excludeTools` → Kiro: dropped | Translation matches field **names** (`generate_conversion_report`, `filter_fields`); the same concept under another name is "unsupported" |
| F2 | Entries Hatch cannot parse are deleted on the next write | Cursor file with a hand-written entry lacking `command`/`url`: after configuring an unrelated server, the entry is gone; only a log warning | Every `read_configuration` skips undecodable entries, every `write_configuration` rewrites the whole table |
| F3 | Codex servers are rewritten wrongly on every write | Existing `args = ["a"]` becomes `arguments = ["a"]` after an unrelated `configure`. Codex reads `args` and silently ignores unknown keys (`mcp_types.rs`; test `mcp_servers_toml_ignores_unknown_server_fields`), so the server starts with no arguments | Hatch's per-host knowledge is not authoritative: verification against host sources found 14 discrepancies (Concept Matrix, D1–D14) |
| F5 | Every write strips unmodelled fields from **every** server in the file | Claude Code server with `timeout`, `headersHelper`, `oauth`, `type: sse`: after configuring an unrelated server it is left with `{type: http, url}` | Writes re-serialize the whole table through the host's field set (`filter_fields`) |
| F4 | Read and write are asymmetric and split across three places | Write: adapter `serialize` (+ `OpenCodeAdapter.to_native_format` called from the strategy). Read: `MCPServerConfig(**raw)` in each strategy, with per-host pre-processing (`_flatten_toml_server`, `_pre_process_server`) | No single place owns a host's format; no round-trip check is possible |

The file-corrupting cases (F2, F3, F5 and D6 of the matrix) shipped as the 0.8.4 hotfix (PR #55) ahead of the rework; the rework removes their cause.

## Current State

```mermaid
graph TD
    CLI["cli_mcp.py"] -->|"list / show / remove / restore"| EM["HatchEnvironmentManager<br/>environments.json = ledger"]
    CLI --> HM["MCPHostConfigurationManager"]
    HM --> ST["Strategies<br/>path + read (raw dict → MCPServerConfig)<br/>+ write"]
    ST -->|"write: serialize"| AD["Adapters<br/>filter by field name → rename"]
    AD --> IR["MCPServerConfig<br/>45-field union of host dialects"]
    ST -->|"read: MCPServerConfig(**raw)"| IR
    ST --> HF[("Host config files")]
    ST --> BK["backup.py<br/>copy before write"]
    EM --> PKG["package / env / installer / registry stack"]

    style EM fill:#f8d7da,stroke:#842029
    style PKG fill:#f8d7da,stroke:#842029
    style IR fill:#fff3cd,stroke:#997404
```

Red: removed. Amber: redesigned.

## Proposed State

```mermaid
graph LR
    subgraph FILES["File layer (strategies)"]
        HF[("Host files")]
        LOC["Address → file + section<br/>atomic write, backup first,<br/>untargeted entries pass through raw"]
    end
    subgraph CODECS["Codecs: one per host"]
        C["decode: native → ServerSpec + loss<br/>encode: ServerSpec → native + loss<br/>declares the host's scopes"]
    end
    subgraph IRB["IR (the chokepoint)"]
        SS["ServerSpec"]
        AD["Address"]
        PR["Profile"]
    end
    subgraph USE["Consumers (IR only)"]
        PM["Profile store<br/>save / list / delete / rename"]
        HC["Commands over places (host or profile)<br/>list / show / diff<br/>apply / unapply / add / remove / restore"]
    end
    HF <--> LOC <--> C <--> IRB <--> USE
```

Only codecs know host field names. Everything right of them speaks IR only.

## Key Flows

Host-to-host copy (today `hatch mcp sync --from-host A --to-host B`, after the cutover `hatch apply A --to B`), the inception-era feature that must keep working through the cutover:

```mermaid
sequenceDiagram
    participant U as User
    participant H as apply
    participant FA as File layer (A)
    participant CA as Codec A
    participant CB as Codec B
    participant FB as File layer (B)
    U->>H: apply A --to B
    H->>FA: read(address A)
    FA-->>H: raw entries
    H->>CA: decode(entry) for each selected server
    CA-->>H: ServerSpec + loss(A)
    H->>CB: encode(ServerSpec)
    CB-->>H: native entry + loss(B)
    H->>FB: write(address B, entries)  [backup first, others untouched]
    H-->>U: per-host result + concept-level loss report
```

`apply PROFILE --to …` is the same flow with a profile as the source of `ServerSpec`s; `save HOST --as PROFILE` runs it into the profile store instead of a host file; `diff` and `--dry-run` stop before writing and render the plan.

## Concept Matrix

Verified 2026-12-16 against each host's current docs and, where public, its source. Research was split across four agents, each citing its sources; the claims that change the design were re-checked against raw sources (marked ✓). Closed-source hosts (Cursor, Kiro, Augment, LM Studio, Claude Desktop) rest on docs only. Abbreviations: CD Claude Desktop, CC Claude Code, VS VS Code, CU Cursor, LM LM Studio, GE Gemini CLI, KI Kiro, CX Codex, MV Mistral Vibe, OC OpenCode, AU Augment.

### Locations and scopes

| Host | Scopes → file → key | Format | Hatch today |
|---|---|---|---|
| CD | user: `…/Claude/claude_desktop_config.json` → `mcpServers` (only stdio documented; remote servers go through the Connectors UI) | JSON | user |
| CC | user: `~/.claude.json` → `mcpServers`; local: `~/.claude.json` → `projects[<path>].mcpServers`; project: `.mcp.json`; managed: `managed-mcp.json`. Enable state lives outside the entry (`disabledMcpServers`, `enabledMcpjsonServers`…) | JSON | user |
| VS | **current (Copilot):** `~/.copilot/mcp-config.json`, workspace `.mcp.json` → `mcpServers`. **Deprecated "Local harness", removed Feb 2027 ✓:** profile `mcp.json`, `.vscode/mcp.json` → `servers`, plus top-level `inputs` and `sandbox` | current: JSON; legacy: JSONC | legacy user file only |
| CU | global `~/.cursor/mcp.json`, project `.cursor/mcp.json` → `mcpServers` (docs now served from docs.grok.com ✓) | JSON | global |
| LM | `~/.lmstudio/mcp.json` → `mcpServers` (path from secondary sources) | JSON | user |
| GE | user `~/.gemini/settings.json`, project `.gemini/settings.json`, system → `mcpServers` | JSON with comments | user |
| KI | user `~/.kiro/settings/mcp.json`, workspace `.kiro/settings/mcp.json`, agent files → `mcpServers` | JSON | user |
| CX | user `~/.codex/config.toml`, project `.codex/config.toml` (trusted projects only), profile files `~/.codex/<name>.config.toml` → `[mcp_servers.<name>]` | TOML tables | user |
| MV | user `~/.vibe/config.toml` (`VIBE_HOME`), closest project `.vibe/config.toml` (trusted only) → `[[mcp_servers]]` with `name` | TOML array of tables | cwd file, else user |
| OC | global `~/.config/opencode/opencode.json[c]`, project `opencode.json[c]` / `.opencode/` → **current:** `mcp.servers.<name>` (+ `mcp.timeout`); flat `mcp.<name>` **deprecated ✓** | JSON / JSONC | global `.json`, flat layout |
| AU | user `~/.augment/settings.json`, project `.augment/settings.json`, local `.augment/settings.local.json` → `mcpServers` | JSON | user |

### Concepts by host

"—" = the host has no per-entry field for it (often handled by a host-level permission or setting instead).

| Concept | Native spelling per host |
|---|---|
| Transport kind | CC `type`: stdio, http (`streamable-http` alias), sse (deprecated), ws · VS `type`: stdio, http, sse · CU, AU `type` · GE `url` + `type`: sse, http ✓ (`httpUrl` deprecated; `tcp` for websocket) · KI, CX inferred from `command`/`url` (CX: streamable HTTP only, no SSE) · MV `transport`: stdio, http, streamable-http (no SSE) · OC `type`: local, remote (remote = streamable HTTP) · CD stdio only · LM undocumented |
| Command, args | `command` + `args` everywhere, except OC `command: [exe, …args]` and MV `command` as string (shlex-split) or list, plus `args` |
| Env | `env` everywhere, except OC `environment`; CX `env` is stdio-only (an HTTP entry with `env` fails ✓) |
| Working dir | `cwd`: VS, GE, CX, MV, OC, AU · — CD, CC, CU, KI, LM |
| Env file | VS `envFile` (legacy format only) · CU `envFile` (stdio only) · — elsewhere |
| URL | `url` everywhere remote is supported (GE also deprecated `httpUrl`) |
| Headers | `headers`: CC, VS, CU, LM, GE, KI, OC, AU, MV (legacy flat form) · CX `http_headers` (HTTP only) · dynamic: CC `headersHelper`, CX `http_headers_helper` |
| Enabled | KI `disabled` · CX `enabled` · MV `disabled` · OC current `disabled`, legacy `enabled` · CC outside the entry · — CD, VS, CU, LM, GE, AU |
| Tool allow-list | GE `includeTools` · CX `enabled_tools` · VS (Copilot) `tools` · — elsewhere |
| Tool deny-list | GE `excludeTools` · KI `disabledTools` · CX `disabled_tools` · MV `disabled_tools` · — elsewhere |
| Approval / trust | GE `trust` (bool) · KI `autoApprove` (list, `"*"`) · CX `default_tools_approval_mode` + `tools.<tool>.approval_mode` · others: host permission rules outside the entry |
| Startup timeout | KI `timeout` (ms, CLI) · CX `startup_timeout_sec` (s) · MV `startup_timeout_sec` (s) · OC `timeout.startup` (ms) · CC env var `MCP_TIMEOUT` |
| Tool / request timeout | CC `timeout` (ms) · GE `timeout` (ms) · KI `requestTimeout` (ms) · CX `tool_timeout_sec` (s) · MV `tool_timeout_sec` (s) · OC `timeout.execution` (ms; legacy: `timeout` int) |
| OAuth | CC `oauth{clientId, callbackPort, scopes, authServerMetadataUrl}` · VS `oauth{clientId}` (Copilot: `oauthClientId`) · CU `auth{CLIENT_ID, CLIENT_SECRET, scopes}` · GE nested `oauth{enabled, clientId, …}` ✓ + `authProviderType` · KI `oauth{…}` + `oauthScopes` · CX `auth`, `scopes`, `oauth{client_id, …}`, `oauth_resource` · MV `auth{type: oauth, …}` · OC `oauth{client_id, …}` or `false` (legacy camelCase) · — CD, LM, AU |
| Secret by env reference | CX `bearer_token_env_var`, `env_http_headers`, `env_vars` · MV `api_key_env` (+ `api_key_header`, `api_key_format`) · others: interpolation inside `headers`/`env` |
| Interpolation syntax | CC, AU `${VAR}`, `${VAR:-default}` · VS legacy `${env:VAR}`, `${input:id}`, `${workspaceFolder}`; Copilot `${VAR}` · CU `${env:VAR}` · GE `$VAR`, `${VAR}` · KI `${VAR}` · OC `{env:VAR}`, `{file:path}` · CX, MV none · CD, LM undocumented |

### Discrepancies in v0.8.3

| # | What Hatch does | Reality | Severity | Basis |
|---|---|---|---|---|
| D1 | Codex: writes `args` as `arguments`, for every server on every write | Unknown keys are silently ignored ✓; the server starts with no arguments | breaks (silent) | reproduced + source |
| D2 | All hosts: entries it cannot parse are deleted on the next write | — | breaks (data loss) | reproduced |
| D3 | All hosts: every write re-serializes every server through the host's field set, stripping fields Hatch doesn't model | e.g. CC `timeout`, `headersHelper`, `oauth` lost from an untouched server | breaks (data loss) | reproduced |
| D4 | CC, CD: any URL server is written as `type: http` | An `sse` server becomes `http` | breaks (SSE servers) | reproduced |
| D5 | GE: OAuth written as flat `oauth_*` keys | GE reads only nested `oauth` ✓ | ignored | source |
| D6 | VS, GE, OC: on a parse failure (e.g. comments), write starts from `{}` and overwrites the file | These hosts allow comments; all other settings in the file are lost | breaks (data loss) | code + host docs |
| D7 | VS: targets the editor-managed format | Deprecated, removed Feb 2027 ✓; current files use `mcpServers` | breaks (Feb 2027) | docs |
| D8 | VS: `inputs` modelled per server | Top-level key beside `servers`; servers are `additionalProperties: false` | breaks | docs + VS Code source |
| D9 | OC: writes the deprecated flat layout and replaces the whole `mcp` object | Destroys `mcp.servers` / `mcp.timeout`; reads them as servers | breaks | schema ✓ |
| D10 | CX: universal `env`/`headers` can land on the wrong transport | `env` on HTTP or `http_headers` on stdio fails the entry ✓ | breaks | source |
| D11 | CX: `env_vars` modelled as strings | Structured `{name, source}` entries fail to parse, so D2 deletes the server | breaks (data loss) | source |
| D12 | CD: writes `url`/`headers`/`type` | Remote servers documented only via the Connectors UI | probably ignored | docs only, unverified |
| D13 | One scope per host | Most hosts have user and project scopes (CC also local and managed) | lossy | docs |
| D14 | OC `.jsonc`, MV project walk-up and `VIBE_HOME`, AU and LM edge paths | Wrong or missing file chosen | lossy / situational | docs |

D1, D2, D3 and D6 were fixed in 0.8.4: untargeted entries are written back as read, and a dependency-free JSONC module (`hatch/mcp_host_config/jsonc.py`) parses comments and trailing commas and replaces only the server table in the original text. Two gaps remain for the rework: comments inside the server table are lost when it is rewritten, and a file that fails even JSONC parsing is still rewritten from the server table (with a warning), which G4 forbids. D4 stays until the rework: it is a deliberate workaround (see item 4 below). The rest are fixed by the rework.

### What this means for the IR sitting

These are facts the type design has to absorb, not decisions:

1. **References need a type.** Seven interpolation syntaxes exist, and two hosts have none, where a secret can only be named through dedicated fields (CX `bearer_token_env_var`, `env_http_headers`; MV `api_key_env`). A value reference in the IR has to be encoded per host, or reported as lost.
2. **Some configuration lives outside the entry**: CC enable state, host permission rules for tool approval, OC's global `mcp.timeout`, GE's `mcp.allowed`/`excluded`. A codec may need file context, not only the entry.
3. **One host, several dialects.** VS (legacy vs Copilot), OC (flat vs `mcp.servers`), GE (`httpUrl` vs `url` + `type`). Read both, write the current one: the dialect belongs to the location.
4. **Transports** are wider than stdio/sse/http: CC `ws`, GE `tcp`; several hosts have no SSE at all. Today's IR equates a bare `url` with SSE (`MCPServerConfig.is_sse`, inherited from Gemini's old semantics), and D4 is a deliberate workaround for that: commit 904f22b and the fixture `claude_transport_regressions.json` force `sse → http` on Claude because remote servers that were really streamable HTTP were arriving labelled `sse`. The IR must make the transport explicit, so the workaround can go. Open for the sitting: SSE is deprecated in the MCP spec but still accepted by CC (deprecated), VS, CU, AU and GE. Dropping it from the IR would break the round-trip law for existing SSE entries. The recommendation is to keep it decodable and round-trippable, never a default for new servers, with a reported loss on hosts that lack it.
5. **Tool policy** has three parts: allow, deny, approval (a default plus per-tool overrides in CX).
6. **Timeouts** differ in unit (ms vs s) and kind (startup, tool, catalog).
7. **OAuth** shares a core (client id, scopes, callback/redirect, issuer/metadata) with per-host extras; some secrets never live in the file (VS).
8. **Enabled** is inverted on some hosts and absent on most. Writing a disabled server to a host that cannot express "disabled" would switch it on, so the IR sitting must decide whether that is a reported loss or a refusal.
9. **Formats**: JSON, JSONC, TOML tables, TOML arrays of tables. JSONC must be parsed, not refused (PI decision); 0.8.4 ships an in-house scanner that keeps everything outside the server table; the file layer adopts it and extends it to keep comments beside untouched entries.

## Contracts & Invariants

These constrain the IR and profile designs. **The concrete type shapes and the profile file format are deliberately left open here and settled in two dedicated design sittings** (see Roadmap Recommendation).

Invariants:

1. **Host files are the only truth** for what is configured. No command answers that from Hatch-owned state.
2. **Profiles are intent only.** Where a profile is applied is computed by diffing against host files, never stored.
3. **Only codecs know host field names.** No consumer, CLI handler or report reads host-native keys.
4. **Round-trip law**, in two halves, because decoding is not one-to-one (a default such as `disabled: false` and its absence decode alike; Gemini's `httpUrl` and `url` + `type` mean the same):
   - `decode(encode(spec)) == spec` for every spec the host can express;
   - `encode(decode(entry))` equals `entry` up to the host's equivalent forms, and an entry the operation does not target is passed through raw.
   Host-only fields travel in a per-host `extensions` bag so the same host loses nothing.
5. **Untargeted entries are never altered.** A write changes only the entries its operation targets. Entries Hatch cannot decode pass through raw, byte-for-byte as far as the format allows. Keys outside the server table are preserved.
6. **Backup before every mutation**, then an atomic write.
7. **No silent loss.** Translating to a host that cannot express a concept reports the concept (not a field name); nothing is dropped without a report.
8. **Secrets are references by default.** Profiles store `${VAR}`-style references; literal secrets only when explicitly given.
9. **Scope is an address, not a hierarchy.** Each codec declares its scopes; Hatch never resolves precedence between them.
10. **Extensible by resource kind.** Adding skills, plugins or hooks later adds types and codecs; it does not change `ServerSpec`.

Codec contract (shape only; signatures settled in the IR sitting):

```
Codec (one per host):
  host                      -> HostId
  scopes()                  -> [ScopeDecl]            # e.g. user, project, local; how each maps to a location
  decode(native_entry)      -> Decoded{spec: ServerSpec, loss: [ConceptLoss]} | Undecodable{raw, reason}
  encode(spec)              -> Encoded{native_entry, loss: [ConceptLoss]}

File layer (strategies, slimmed to I/O):
  locate(address, project_dir) -> Location{path, section, format}   # each host's own project-root rule
  read(address)             -> RawTable{entries: {name: raw}, rest: preserved}
  write(address, changes)   -> WriteResult{backup_path}   # applies changes only; passes the rest through
```

Error model: an undecodable entry is a value (`Undecodable`), not an exception, and is shown to the user and preserved. One host failing never aborts the others: per-address results are aggregated. An unknown host, scope or profile fails before any file is touched, and so does an address whose location is the same file as another scope's (project scope run from the home directory, for most hosts).

## Strip Boundary

| Action | What |
|---|---|
| Delete: code | `environment_manager.py`, `python_environment_manager.py`, `installers/`, `package_loader.py`, `registry_retriever.py`, `registry_explorer.py`, `template_generator.py`, `cli/cli_env.py`, `cli/cli_package.py`, `hatch create` and `hatch validate` in `cli/cli_system.py`, `cli_utils.get_package_mcp_server_config`, models `EnvironmentData` / `EnvironmentPackageEntry` / `PackageHostConfiguration` / `HostConfigurationMetadata` |
| Delete: tests | the top-level installer / env / registry tests and the env-specific unit and integration tests; name-based field-filtering tests superseded by the round-trip and concept guards |
| Delete: docs | `docs/articles/` pages for packages, registry, installers, package authoring tutorials; registry sections of `SecurityAndTrust.md` and `LimitsAndKnownIssues.md`. The obsolete `__roadmap__/audits/limits_known_issues` audit is closed |
| Rewrite | `MCPHostConfigurationManager.sync_environment_to_hosts` → the profile-apply engine; `sync_configurations` loses `from_env` (host-to-host stays); `cli/__main__.py` stops building `HatchEnvironmentManager` |
| Keep | host-to-host copy (`mcp sync --from-host --to-host`, renamed `apply HOST --to HOSTS` at the cutover); backups; `MCPHostRegistry` / adapter registry (unrelated to the package registry) |
| On-disk state | Hatch never deletes the user's data. A probe lists Hatch's leftovers (registry cache, `environments.json`, Hatch-created conda environments) with sizes; the README note says what can be removed |
| Dependencies | Drop `requests`, `packaging`, `docker`, `jsonschema`, `hatch-validator` (each imported only by deleted modules). Remaining: `pydantic`, `tomli-w` |
| Metadata | pyproject description: "Cross agent-system configuration tool" |
| Toolchain | uv: `uv.lock`, a dev dependency group, CI on `setup-uv`, dev docs; conda/mamba references removed |

## CLI Surface

Direction agreed with the PI on 2026-12-17 after a five-design study and two cold probes (`02-cli_surface_study_v1.md`, which holds the full help text and mock output). `hatch mcp` goes; commands are verbs over **places**, a place being a host address `HOST[:SCOPE]` or a profile name.

| Group | Commands (aliases) | Writes |
|---|---|---|
| Inspect | `list` (`ls`), `show` (`cat`) for hosts; `diff` for any two places | nothing |
| Change hosts | `apply`, `unapply`, `add`, `remove` (`rm`), `restore` (`undo`) | hosts (`add`/`remove` also one profile) |
| Profiles | `save`, `profile list / show / delete / rename` (`ls`, `cat`, `del`/`rm`, `mv`) | profiles |
| Maintenance | `hosts`, `backups list / clean` | backups only |

Rules the IR and the apply engine must carry:
- **The verb carries the direction.** `apply` writes only hosts and `save` only profiles; `apply` from a host is host-to-host copy (today's `mcp sync --from-host --to-host`).
- **One server by hand, or a set from a source.** `add`/`remove` take a definition or names; `apply`/`unapply` take a source (profile or host). Copying one server is `apply SOURCE --to HOSTS --servers NAME`.
- **Names:** host ids are a closed set; any other name is a profile, and a profile named after a host is refused. Hosts are read with `list`/`show`, profiles with `profile list`/`profile show`; the other verbs take both.
- **Scope and directory:** `-C, --directory DIR` (default: the current directory) on every command. Reads show user scope plus that directory's project and local scopes, labelled. Writes without a scope go to user scope; a host as a source means its user scope; `HOST:*` and `all:*` mean every scope. Every output prints the directory it used. Whether a scope stays out of a repository is the host's and the user's concern, not Hatch's.
- **`unapply`** removes only entries that still match the source; differing same-name entries are kept and reported unless `--force`. **`save`** merges into an existing profile by name; `--replace` mirrors. **`restore`** infers nothing: a bare host is its user scope, `--batch ID` undoes one command's files, and each file is printed with its backup time and the command that wrote it before anything changes.
- **Preview** is `diff` (concept-level, markers `+ ~ = · !`, exit 0/1/2) and `--dry-run` on every write. There is no separate loss command.
- **Output** keeps the plan → confirm → result model of `__design__/CLI/02-implementation_manual_v0.md` with a quieter rendering (mode in the header, one colored marker column, values as the user writes them, a summary line matching the exit code). One renderer serves every verb.
- `--kind` is absent until a second resource kind exists.

## Test Plan

Following the `designing-tests` method: guards only at cornerstones and seams, so the set is small and fixed here; anything else is a confirm and is culled.

| Guard | Behaviour | Scope (consumer) | Catches |
|---|---|---|---|
| G1 Round-trip | Decoding a real-shaped host file and encoding it back yields the same entries, per host | Integration, through the codec registry; one test parameterized over the host fixture registry (`tests/test_data/mcp_adapters/host_registry.py`) | A codec that renames, drops or reshapes a field (F3-class) |
| G2 Concept preservation | Host A → host B keeps `enabled`, tool allow/deny, transport, env, headers, or names the concept in the loss report | Integration, through host commands; parameterized over host pairs that share the concept | F1-class silent loss |
| G3 Host-to-host copy | Copying from one host to another produces the expected target file (`mcp sync --from-host --to-host` before the cutover, `apply HOST --to HOSTS` after; the guard follows the command) | CLI integration (the user's entry point) | Regressions in the inception-era feature during cutover and strip |
| G4 Write safety | Every write leaves a backup of the prior file, changes only targeted entries, passes undecodable entries, unmodelled fields and non-server keys through, and never overwrites a file it could not parse | Integration, file layer, parameterized over hosts | F2/F5/D6-class data loss; clobbered unrelated keys |
| G5 Apply idempotence | `apply PROFILE` twice changes nothing; `diff PROFILE HOST` after apply exits 0 | Integration, through the apply engine | Non-idempotent merges, spurious rewrites |

Probes (each feeds a decision and is not kept): host format verification (done in this report, decides codec rules; each codec leaf re-checks its host's source at implementation time); scope locations (mostly answered by the Concept Matrix; the scopes milestone confirms the remaining docs-only hosts); JSONC round-trip (answered in 0.8.4: in-house scanner, no dependency); a read-only decode-encode pass over the PI's real host files (decides which host-only fields need `extensions`).

Trust boundaries: host formats are the seam; fixtures are real-shaped and cite the host source they were taken from. Tests never touch the real home directory (temporary `HOME`).

Deliberately not tested: host runtime precedence (not Hatch's job); how hosts parse their own files; future resource kinds.

Done-criteria: each guard seen failing before passing; confirms culled or promoted; probe answers recorded.

## Alternatives Considered

| Decision | Options | Chosen | Tradeoff accepted |
|---|---|---|---|
| IR shape | (a) union of host fields (today); (b) canonical concepts + per-host `extensions` | **(b)** | One-time rewrite of all codecs and their tests |
| Where host formats live | (a) adapter writes, strategy reads (today); (b) one codec per host, both directions | **(b)** | Strategies shrink to file I/O; a host's format is reviewable in one file |
| History | (a) SnapshotStore with DAG; (b) backups before mutation | **(b)** | No cross-host undo or change attribution, never needed in practice |
| Migration | (a) `hatch migrate`; (b) note | **(b)** | None for a single user |
| Scopes | (a) model each host's precedence chain; (b) scope as write address | **(b)** | `list` shows per-scope entries rather than the resolved runtime view |
| Isolation for parallel work | (a) shared conda env; (b) uv per-worktree `.venv` | **(b)** | One toolchain migration leaf; venvs are cheap (uv clones from its cache on macOS) |
| Source of truth (from v0) | (a) ledger; (b) host files | **(b)** | N small file reads per listing |
| Positioning (from v0) | (a) authored manifest; (b) operate between host formats | **(b)** | Profiles are the only Hatch-owned serialization |
| CLI surface | (a) `profile` + `mcp` nouns; (b) everything under `profile`; (c) git-style; (d) verbs over places | **(d)**, E″ of the 02 study | Every `hatch mcp` command changes name in one breaking release |

## Risks & Mitigations

| # | Risk | Mitigation |
|---|---|---|
| 1 | IR or profile format shaped wrongly, then frozen by persisted profiles | Dedicated plan-mode design sittings for each, acked before their leaves are written; schema version field in profile files |
| 2 | Host formats drift under Hatch (F3 shows it already has) | Concept matrix verified against host sources with citations; fixtures cite their source; G1 per host |
| 3 | Behaviour changes once synonyms translate (e.g. a disabled server now stays disabled on Codex) | That is the intended fix; listed in the CHANGELOG note |
| 4 | Undecodable entries are more common than expected | G4 passes them through; `list` shows them as undecodable instead of hiding them |
| 5 | Test churn during cutover hides regressions | G3 (host-to-host copy) and G4 (write safety) land before the cutover and stay green across it |
| 6 | Parallel leaves contaminate each other's environment | uv per-worktree `.venv`, bounded parallelism (≤4), worktree removed at merge |
| 7 | Scope locations for closed-source hosts rest on docs only | Concept Matrix marks them; the scopes milestone confirms them before declaring scopes |
| 8 | Hosts deprecate their own formats (VS Code Local harness removed Feb 2027; OpenCode flat layout) | Codecs read every live dialect and write the current one; the VS Code codec targets the Copilot files |

## Execution Model and Sustainability

Recorded in full in the roadmap's campaign README and passed on in every brief. In short: umbod runs the roadmap level by level; each leaf has its own worktree and uv `.venv`; at most four leaves run at once; worktree, venv and task branch are removed at each merge; each leaf runs the tests it touches and the full suite runs once per milestone merge; milestones integrate on `dev` and `main` receives the campaign once (single 0.9.0 release). The campaign must leave the codebase and the test suite smaller than it found them: about 3k lines in `environment_manager.py`, `cli_env.py` and `cli_package.py` alone, plus `installers/` and `registry_*`, and five dependencies go.

## Roadmap Recommendation

Order of work:

1. **This report**, with the verified concept matrix.
2. **IR types design sitting** (own plan-mode session): exact `ServerSpec`, value references, `Address`, codec protocol, loss report type, extension points for future resource kinds.
3. **Profile file format design sitting** (own plan-mode session, after 2): location, format, one file per profile, schema version, secrets and references, redaction on `save`.
4. **Roadmap** `__roadmap__/foundation-rework/` via `managing-roadmaps`:

```
foundation-rework/
├── uv_toolchain.md
└── ir/
    ├── canonical_ir.md
    └── build/
        ├── profile_store.md
        ├── codecs/            (one leaf per host)
        │   └── cutover/
        │       └── ledger/
        │           └── strip/   (retire_registry/, retire_envs_packages/, retire_docs.md)
        │               └── finalize/
        │                   ├── cli_surface.md   (verbs of the 02 study; one renderer)
        │                   ├── multi_host_restore.md
        │                   └── scopes/
```
