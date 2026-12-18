# Foundation Rework: Strip Environments, Pivot to Profiles — Architecture Analysis (v0)

Date: 2026-08-02

## Executive Summary

- **Problem:** Hatch's multi-environment package system (conda/mamba isolation, dependency installers, Hatch package format) solves a problem the ecosystem has absorbed (uvx/npx, .mcpb, Docker MCP, official registry). Meanwhile `cli_mcp.py` depends on the environment JSON as its ledger of "what is configured where" — a ledger that drifts from reality because host config files are also edited by hands and by the hosts themselves.
- **Proposed change:** Remove the package/environment system entirely. Reorganize around three separated concerns: **profiles** (pure intent — named rosters of `MCPServerConfig`), **host config files** (single source of truth for all discoverability), and **snapshot history** (git-like, mutation-annotated, full-state snapshots per host file). `mcp_host_config` (IR, adapters, strategies) is untouched and becomes the product core.
- **Non-goals:** Agent-resource (skills/plugins) management — captured separately in `00-agent_resources_expansion_notice_v0.md`; official-MCP-registry integration; any security scanning; authoring a roadmap (this report documents the path only).
- **Biggest risks:** breaking change for existing `hatch env`/`hatch package` users; secrets embedded in profile serializations; concurrent host-file writes during apply.
- **Validation approach (high level):** existing mcp_host_config fixture-driven test suite continues to pass unchanged; new contract tests for ProfileManager and SnapshotStore; round-trip tests (apply → diff = empty; remove → diff = full roster); drift-capture test (external edit → pre-write snapshot recorded).

## Current State

```mermaid
graph TD
    CLI_MCP["cli_mcp.py<br/>(configure / list / show / sync / restore)"]
    CLI_ENV["cli_env.py / cli_package.py"]
    EM["HatchEnvironmentManager<br/>environments.json = ledger<br/>(~10 call sites from cli_mcp)"]
    PYENV["PythonEnvironmentManager<br/>(conda/mamba)"]
    INST["installers/<br/>(pip, apt, docker, hatch pkg)"]
    LOADER["package_loader.py<br/>registry_retriever.py"]
    HC["mcp_host_config/<br/>IR + adapters + strategies"]
    BK["backup.py<br/>(bare timestamped copies)"]
    HOSTS[("12+ host config files")]

    CLI_MCP --> EM
    CLI_MCP --> HC
    CLI_ENV --> EM
    EM --> PYENV
    EM --> INST
    EM --> LOADER
    HC --> HOSTS
    HC --> BK

    style EM fill:#f8d7da,stroke:#842029
    style PYENV fill:#f8d7da,stroke:#842029
    style INST fill:#f8d7da,stroke:#842029
    style LOADER fill:#f8d7da,stroke:#842029
    style CLI_ENV fill:#f8d7da,stroke:#842029
```

Red = removed. Note the load-bearing edge `cli_mcp → EnvironmentManager`: list/show/restore/remove consult the environment JSON, not the hosts, so removal is a *replacement* of that ledger, not a pure deletion. The middle-tier models (`EnvironmentData`, `EnvironmentPackageEntry`, `PackageHostConfiguration` in `mcp_host_config/models.py`) are package-shaped (`version`, `installed_at`, `type`, `source`, the `__standalone_mcp_servers__` sentinel) and go with it.

## Proposed State

```mermaid
graph TD
    subgraph INTENT["Intent"]
        PROF["Profiles<br/>named rosters of MCPServerConfig<br/>(no applied-state bookkeeping)"]
        PM["ProfileManager"]
    end
    subgraph TRUTH["Truth"]
        HC["mcp_host_config/<br/>IR + adapters + strategies (unchanged)"]
        HOSTS[("Host config files<br/>single source of truth")]
    end
    subgraph TIME["Time"]
        SNAP["SnapshotStore<br/>full-state snapshots + mutation metadata<br/>parent-linked history DAG"]
    end

    CLI["cli_mcp.py + new profile commands"]

    CLI -->|"apply / remove / diff"| PM
    CLI -->|"list / show / discover"| HC
    PM --> HC
    HC --> HOSTS
    HC -->|"pre-write hash check +<br/>post-write snapshot"| SNAP
```

- **Discoverability** (`hatch mcp list/show`) reads hosts directly — never a ledger.
- **"Where is profile X applied?"** is computed live: diff profile roster against each host's actual config.
- **backup.py evolves into SnapshotStore**: same full-copy substance, plus mutation semantics (which command, which server, which profile) and a parent pointer.

## Key Flows

Profile apply (per target host):

```mermaid
sequenceDiagram
    participant U as User / agent
    participant PM as ProfileManager
    participant HC as HostStrategy+Adapter
    participant SS as SnapshotStore
    participant HF as Host config file

    U->>PM: profile apply <name> --host <h>
    PM->>HC: read_configuration(h)
    HC->>HF: read
    HC->>SS: hash(live) == latest snapshot?
    alt drift detected
        SS->>SS: record snapshot {op: external-edit}
    end
    PM->>PM: diff(profile roster, live config) → plan
    PM->>HC: write_configuration(merged)
    HC->>HF: atomic write
    HC->>SS: record snapshot {op: profile-apply, profile, servers, parent}
    PM-->>U: per-host ConfigurationResult
```

`profile remove` is the same flow with an inverse plan; `profile diff` stops after the diff step and reports. Restore creates a *new* snapshot whose parent is the restored state (history becomes a DAG, never rewritten).

## Contracts & Invariants

**Profile model** (replaces `EnvironmentData` + `EnvironmentPackageEntry` + `PackageHostConfiguration`):

```
Profile:
  name: str                          # kebab/snake identifier
  description: str
  servers: Dict[str, MCPServerConfig]   # roster keyed by server name
  # deliberately NO applied/hosts bookkeeping — computed, never stored
```

**ProfileManager** (replaces the ~10 `env_manager` call sites in `cli_mcp.py`):

```
list() -> List[ProfileSummary]
get(name) -> Profile
create(name, description, servers={}) -> Profile
create_from_host(name, host) -> Profile        # bootstrap intent from reality
delete(name) -> bool
apply(name, hosts) -> SyncResult               # idempotent vs. live host state
remove(name, hosts) -> SyncResult
diff(name, hosts) -> Dict[host, RosterDiff]    # added / missing / changed per server
```

**SnapshotStore** (evolution of backup.py):

```
record(host, file_bytes, meta: {op, server?, profile?, command}, parent_id) -> SnapshotId
latest(host) -> Snapshot | None
history(host) -> DAG[Snapshot]
diff(snap_a, snap_b) -> RosterDiff             # derived through the IR, never stored
restore(host, snapshot_id) -> SnapshotId       # writes file, records child snapshot
```

**Invariants:**

1. Host config files are the sole source of truth for discoverability; no command answers "what is configured" from Hatch-owned state.
2. Profiles carry intent only; application status is always computed by diff, never persisted.
3. Snapshots are full-state; history is append-only; restores append, never rewrite.
4. Every Hatch write is preceded by a drift check (hash of live file vs. latest snapshot) and followed by an annotated snapshot — external edits therefore always appear in history before the change that would have masked them.
5. Diffs are derived (through the IR) at query time; no stored diff may exist.
6. `mcp_host_config` adapters/strategies remain the only code that touches host file formats.

**Error model:** per-host failures surface as `ConfigurationResult(success=False, error_message=…)` inside a `SyncResult` — one host failing must not abort the others; drift-snapshot failures block the write (never write over unrecorded external state); unknown profile / unknown host fail fast before any host is touched.

## Alternatives Considered

| Decision | Options | Chosen | Rationale / tradeoff accepted |
|---|---|---|---|
| Source of truth for discoverability | (a) ledger (current); (b) host files | **(b)** | Ledgers drift (hosts + humans edit files); read paths already exist per host. Tradeoff: every `list` incurs N file reads — negligible at these sizes. |
| History mechanism | (a) event-source mutations; (b) full-state snapshots + mutation metadata | **(b)** | Event replay silently destroys out-of-band edits — the same drift argument as above. Files are KBs, so snapshot cost is nil; events become annotations. |
| Applied-state tracking | (a) `applied: Dict[host, ts]` on the profile; (b) computed by diff | **(b)** | Stored state can lie; diff-against-reality cannot. Tradeoff: "where is this applied" is O(hosts) reads — acceptable. |
| Packaging/isolation | (a) keep + rework toward registries; (b) strip entirely | **(b)** | uvx/npx, .mcpb, Docker MCP, and the official registry own this space (see `00-ecosystem_findings_v0.md`). Tradeoff: existing `hatch env/package` users face a breaking change. |
| Positioning vs. manifest-first tools (APM, ruler) | (a) authored Hatch manifest as source of truth; (b) operate between host-native formats, IR internal | **(b)** | Zero-migration adoption (bootstrap profiles *from* reality); vendors structurally won't take this position. Profiles remain available as repo-versioned declarative files for teams that want them — bidirectional subsumes unidirectional. |

## Risks & Mitigations

| # | Risk | Mitigation |
|---|---|---|
| 1 | Breaking change for `hatch env` / `hatch package` users | Major version bump; one-shot `hatch migrate` converting each environment's configured servers into a profile; loud CHANGELOG + README notice. |
| 2 | Secrets in profiles (env values, headers with tokens) serialized to disk / committed to repos | Profile schema supports env-var references from day one; redact literal secret-shaped values on `create_from_host`; document plainly. |
| 3 | Concurrent writes (host running while Hatch applies) | Existing atomic-write path + drift-check invariant no. 4; re-read-and-retry once on hash mismatch during write. |
| 4 | Hatch-Validator entanglement (registry/package services imported by the dying code) | Audit imports at strip time; keep the schema-resolution core (needed later for conformance validation), drop package-resolution only. |
| 5 | Test-suite churn (env/installer tests removed wholesale) | Delete with the code they test; add contract tests for ProfileManager/SnapshotStore; the mcp_host_config fixture suite is the regression anchor and must pass unchanged. |
| 6 | Snapshot store growth over years | Content-address snapshots (dedup identical states); optional prune command. Low priority — files are KBs. |

## Roadmap Recommendation

Per the PI: no roadmap is authored now. When one is, the milestone decomposition discussed and recorded in memory is:

- Milestone 1 — Profile model + ProfileManager (+ contract tests), coexisting with the old system.
- Milestone 2 — Migrate the ~10 `cli_mcp.py` call sites from `env_manager` to ProfileManager; discoverability commands switch to host-files-as-truth.
- Milestone 3 — Delete the package/environment stack (`environment_manager.py`, `python_environment_manager.py`, `installers/`, `package_loader.py`, `cli_env.py`, `cli_package.py`, `template_generator.py`) and its tests; ship `hatch migrate`.
- Milestone 4 — `hatch profile apply / remove / diff` commands.
- Milestone 5 — backup.py → SnapshotStore (mutation metadata, drift capture, history DAG, restore-as-child).

Milestones 1–3 are one campaign (the strip is incomplete without the ledger replacement); 4 and 5 are independently shippable afterward.
