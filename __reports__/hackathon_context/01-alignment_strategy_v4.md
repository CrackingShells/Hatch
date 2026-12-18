# CrackingShells — Official MCP Ecosystem Alignment Strategy (v4)

Date: 2026-05-31
Supersedes: `01-alignment_strategy_v3.md`

> **v4 changelog** (deltas from v3, all confirmed since the hackathon):
> - **`_meta` publish-time filter discovered** — the official registry silently drops every `_meta` key except `io.modelcontextprotocol.registry/publisher-provided` at publish time. The Hatch extension must nest **inside** that key. This corrects Q3 below, the Scientific Extension Contract key path, and Issue #11's assertion. Source: `05-issue-server-json-scaffold-gaps-v0.md` (Gap 1).
> - **Routing field renamed** — `schema_version` → `hatch_schema_version` inside the extension block (matches Hatch-Schemas v2.0.0 + Hatch-Validator v0.9.1 routing).
> - **Status refresh** — Hatch-Validator#19 (Issue #8a) is **closed/shipped in v0.9.1**; Issue #8b is **implemented and verified** on `feat/new-pkg-schema` (2026-05-31), pending two fixture/template fixes before merge. See `../resume-status/00-hackathon_resume_status_v0.md`.

## Executive Summary

- **Problem**: CrackingShells operates a parallel MCP server catalog (Hatch-Registry) that duplicates infrastructure the official MCP ecosystem now provides, while carrying the maintenance burden of a solo developer. The official ecosystem deliberately leaves scientific/HPC dependency management and air-gapped deployment out of scope.
- **New findings since v0**: Hatch CLI has a hardcoded GitHub Releases URL with no `registry.endpoint` config — the retirement of Hatch-Registry must happen *after* CLI migration, not before. The format mismatch between the custom registry JSON and the official API response requires a full rewrite of `registry_retriever.py` and `registry_explorer.py`, not a URL swap. `hatch validate` does not exist as a CLI command — Hatch-Validator is a Python library only.
- **Strategy**: Retire duplicated infrastructure; align Hatch as a specialized sub-registry publisher and scientific installer on top of the official registry. Add a new air-gap bridge tool that serves institutional HPC deployments — a confirmed gap with no existing solution.
- **Hackathon scope**: Days 1–3 cover Milestones 1–3 (Schema Contract → Infra Alignment → CLI Migration). Phase 3 (hatch-registry-sync) and Phase 4 (ecosystem positioning) are explicitly deferred to post-hackathon. M1 opens with a Teammate morning block (Block A, before kickoff) that Eliott does not need to attend — the +7h timezone gap is exploited to have prep work done before the joint meeting starts.
- **Day 1 outcomes**: Hatch-Schemas v2.0.0 released via PRs #27 and #28 using the existing release pipeline. The semantic-release migration (Issue #1 / GitHub Issue #26) is cancelled — the current pipeline works well and migration would break consumer libraries. Milestone 1 is partially complete; Issue #5 status unconfirmed as of Day 2. Issue #8 was split into #8a and #8b and moved to Milestone 2: gap analysis (`02-issue8_validator_v200_gap_analysis_v0.md`) confirmed Hatch-Validator has no v2.0.0 support and `hatch validate` dispatches to the wrong version — Hatch-Validator GitHub Issue #19 opened to track the required implementation.
- **Non-goals**: Replacing the official registry; building a competing catalog; supporting non-scientific general-purpose MCP installation (Hatch CLI becomes additive, not exclusive).
- **Biggest risks**: Retirement ordering (Hatch-Registry must not be retired before `registry.endpoint` config exists in CLI); official registry `_meta` extension acceptance (unconfirmed); mcp-publisher auth outside GitHub Actions CI (unconfirmed).

---

## Pre-Hackathon Confirmations

These were blocking questions resolved before Day 1. They are recorded here as decision evidence — each one gates a pivot scenario in the Milestone plan.

| # | Question | Answer | Source |
|---|---|---|---|
| Q1 | Does `registry.modelcontextprotocol.io` accept `server.json` with a Hatch `_meta` extension? | **Yes — but only under `publisher-provided`.** Registry stores the `server_json` document as PostgreSQL JSONB, but a publish-time filter (Q3) drops all `_meta` keys except `io.modelcontextprotocol.registry/publisher-provided`. The Hatch extension is nested **inside** that key: `_meta["io.modelcontextprotocol.registry/publisher-provided"]["io.crackingshells.hatch"]`. | `00-registry_architecture_v0.md` (JSONB storage) **corrected by** `05-issue-server-json-scaffold-gaps-v0.md` Gap 1 (publish-time filter) |
| Q2 | Can `mcp-publisher` authenticate outside GitHub Actions CI? | **Yes.** `mcp-publisher login` supports GitHub OAuth (interactive, local), DNS namespace verification, and HTTP namespace verification — all usable from a local dev environment. GitHub Actions OIDC (`github-oidc`) is one method among four; it is not the only path. | `00-registry_architecture_v0.md` — Authentication endpoints: `POST /v0/auth/token/github`, `POST /v0/auth/verify/dns/{namespace}`, `POST /v0/auth/verify/http/{namespace}`; Publisher CLI: `mcp-publisher login` |
| Q3 | Does the official registry return `_meta` verbatim in `GET /v0/servers/{name}`? | **Partially — corrected since v3.** Content under `io.modelcontextprotocol.registry/publisher-provided` is stored as JSONB and returned verbatim (≤4 KB limit). **All other `_meta` keys are silently dropped at publish time** (`POST /v0.1/publish`). v3 stated "no field stripping occurs" — that was true of JSONB storage but missed the application-level publish filter sitting above it. | `05-issue-server-json-scaffold-gaps-v0.md` Gap 1; `official_mcp_resources/official-registry-requirements.md` |
| Q4 | Do `citations[]` and `provenance{}` additions require a Hatch-Schemas version bump? | **Yes — v2.0.0.** Already decided. Hatch-Schemas release branch to be prepared pre-hackathon and merged on Day 1 after schema ratification. | Project decision (pre-existing) |
| Q5 | Which package owns the `hatch validate` command? | **Hatch CLI** already has `hatch package validate`. Hatch-Validator is a library only and stays that way. No new command to build; Issue #8 becomes a validation of the existing command against the v2.0.0 extension schema. | Confirmed by project maintainer |

---

## Current State — Updated

```mermaid
graph TD
    S["Hatch-Schemas<br/>Full package schema<br/>GH Releases versioned"]
    V["Hatch-Validator<br/>Python lib only<br/>No CLI entrypoint"]
    R["Hatch-Registry<br/>Proprietary catalog<br/>diff storage · GH Releases daily"]
    H["Hatch CLI<br/>Hardcoded GH Releases URL<br/>No registry.endpoint config"]
    OFF["Official MCP Registry<br/>registry.modelcontextprotocol.io<br/>server.json · REST API<br/>format incompatible with H"]

    S -->|validates against| V
    V -->|git submodule| R
    V -->|git submodule| H
    R -->|TTL-cached custom JSON · format: repositories-packages-versions| H
    OFF -.->|parallel unconnected · format: servers cursor-paginated| H
```

**Findings added since v0:**

- `registry_retriever.py` (Hatch CLI): URL hardcoded as `https://github.com/CrackingShells/Hatch-Registry/releases/download/{YYYY-MM-DD}/hatch_packages_registry.json`. No config key, no environment variable override. 24h TTL cache. Retiring Hatch-Registry while this URL is hardcoded creates a 24h window where all existing Hatch CLI installs silently break.
- **Format mismatch**: custom registry returns `{repositories: [{packages: [{versions: [{version, release_uri}]}]}]}`. Official API returns `{servers: [{qualifiedName, version, ...}], metadata: {nextCursor}}` with cursor-based keyset pagination. This is a full data model rewrite in `registry_retriever.py` and `registry_explorer.py`, not a URL substitution.
- `hatch validate <server.json>`: does not exist. Hatch-Validator is a Python library exposing `HatchPackageValidator.validate()`. The sequence diagram in v0 (showing `A->>V: hatch validate ./server.json`) is aspirational, not current. A CLI wrapper must be built before the pre-publish gate is real.
- Hatch-Validator fetches its own schemas from Hatch-Schemas GitHub Releases at runtime (not a submodule). This is fine, but means Hatch-Schemas must release before Hatch-Validator can validate v2.0.0 extension fields.

---

## Proposed State

```mermaid
graph TD
    EXT["io.crackingshells.hatch v2.0.0<br/>extension schema<br/>citations · provenance · schema_version"]
    V["Hatch-Validator<br/>pre-publish · dep graph<br/>hatch package validate"]
    PUB["mcp-publisher CLI<br/>official tooling"]
    OFF["Official MCP Registry<br/>registry.modelcontextprotocol.io<br/>single source of truth"]
    H["Hatch CLI<br/>registry.endpoint configurable<br/>rewritten retriever + explorer"]
    SYNC["hatch-registry-sync<br/>new · air-gap bridge<br/>closure expansion · mirror rewrite"]
    STATIC["Static Registry<br/>nginx · air-gapped network<br/>official API shape"]
    AGG["Subregistries<br/>Smithery · PulseMCP"]

    EXT -->|validated by| V
    V -->|pre-publish gate| PUB
    PUB -->|server.json + _meta| OFF
    OFF -->|GET /v0.1/servers| H
    OFF -->|ETL| AGG
    OFF -->|incremental sync| SYNC
    SYNC -->|static JSON files| STATIC
    STATIC -->|GET /v0.1/servers| H
    H -->|reads _meta extension| H
    H -->|conda · apt · pip · docker · hatch| H
```

---

## Repo Fate

| Repo | Fate | Rationale | Hackathon action |
|---|---|---|---|
| **Hatch-Registry** | **Retired** | Official registry supersedes catalog function | Staged: stop new releases Day 2; full retirement after CLI migration complete |
| **Hatch-Schemas** | **Narrowed** | Drop all fields mirroring `server.json`; retain only scientific extension definition | Update extension schema to v2.0.0 (add `citations[]`, `provenance{}`, `schema_version`); release Day 1 |
| **Hatch-Validator** | **Repurposed** | Keep dep graph + circular-dep detection; add pre-publish validation role | Add `hatch validate` CLI entrypoint or expose command in Hatch CLI (Day 1 design decision) |
| **Hatch CLI** | **Extended** | Switch registry source to official API; add configurable endpoint; add hash verification | Add `registry.endpoint` config (Day 2); rewrite `registry_retriever.py` + `registry_explorer.py` (Day 3) |
| **hatch-registry-sync** | **New — deferred** | Air-gap bridge; post-hackathon Phase 3 | Not scheduled for Days 1–3 |

---

## The Scientific Extension Contract — v2.0.0 Proposal

Hatch's unique fields live inside the official `server.json`'s `_meta` publisher-provided namespace. Regular MCP clients ignore it; Hatch CLI reads it.

**Key in `server.json`** (corrected v4 — must nest under the only `_meta` key the registry preserves):
```
_meta → "io.modelcontextprotocol.registry/publisher-provided" → "io.crackingshells.hatch"
```
> v3 placed the extension at the top-level `_meta["io.crackingshells.hatch"]`. That key is dropped at publish time (Q3). The inner `io.crackingshells.hatch` key preserves namespace identity within the allowed `publisher-provided` container. Hatch extension payload ≈ 500–800 B, well within the 4 KB `publisher-provided` budget.

**Extension schema (v2.0.0, narrowed Hatch-Schemas):**
```
HatchExtension {
  hatch_schema_version:  string    // "2.0.0" — routing key (renamed from schema_version in v3); Hatch CLI + Validator dispatch the v2.0.0 chain on this
  entry_point: {
    mcp_server:        string   // pure FastMCP entry point file
    hatch_mcp_server:  string   // HatchMCP wrapper file
  }
  dependencies: {
    python[]:  PythonDep
    system[]:  SystemDep
    docker[]:  DockerDep
    hatch[]:   HatchDep
  }
  citations[]:  Citation          // NEW: academic citation list (required for scientific packages)
  provenance{}:  Provenance        // NEW: reproducibility metadata
}

PythonDep {
  name:             string
  version:          string        // exact pin: "==1.83"
  package_manager:  "pip" | "conda"
  channel?:         string        // "bioconda" | "conda-forge" | "colomoto" | …
  sha256?:          hex64         // hash of downloaded artifact
}

SystemDep {
  name:             string
  version:          string        // exact pin
  package_manager:  "apt" | "brew"
  sha256?:          hex64
}

DockerDep {
  name:             string
  tag:              string
  digest:           "sha256:…"   // required; OCI content-addressable
}

HatchDep {                        // peer MCP package
  name:             string        // "io.github.owner/package-name"
  version:          string        // exact pin: "==0.3.1"
  sha256?:          hex64         // hash of server.json artifact
}

Citation {                        // NEW — discriminated union; one entry per reference
  format:  string    // "doi" | "arxiv" | "pmid" | "isbn" | "url"
                     // | "bibtex" | "ris" | "csl-json" | "formatted"
                     // open-ended: Hatch-Schemas enum is the authoritative list;
                     // new formats added via schema minor version bump
  value:   string    // semantics depend on format:
                     //   doi       → "10.1234/example"
                     //   arxiv     → "2301.12345" or full https://arxiv.org/abs/...
                     //   pmid      → "12345678"
                     //   isbn      → "978-3-16-148410-0"
                     //   url       → "https://..." (fallback when no structured ID exists)
                     //   bibtex    → full BibTeX entry as a single string
                     //   ris       → full RIS entry as a single string
                     //   csl-json  → CSL-JSON object serialized as string
                     //   formatted → pre-formatted citation in any style (APA, MLA, etc.)
  note?:   string    // "primary paper" | "dataset" | "software" | "method" | free text
}

Provenance {                      // NEW — reproducibility metadata; Day 1 ratification pending
  git_sha?:    string   // exact commit hash; more precise than semver for reproducibility
  build_env?:  string   // "conda-lock" | "pip-compile" | "manual"
                        // tells air-gap sync tool which locking strategy was used
}
```

**Invariants (unchanged from v0):**
- All version fields are exact pins (`==X.Y.Z`), never ranges
- `sha256` / `digest` are optional today but required in strict mode; roadmap target: required for all
- `channel` is only valid when `package_manager == "conda"`
- Circular peer deps (`hatch[]`) are rejected by Hatch-Validator before publish
- The extension block is ignored by the official registry and by non-Hatch clients

**New invariants (v2.0.0):**
- `hatch_schema_version` must be present and must match a known Hatch-Schemas release tag (this is the field Hatch-Validator v0.9.1 routes on)
- Each `Citation` entry must have a `format` from the Hatch-Schemas enum and a non-empty `value`; Hatch-Validator pattern-checks `value` for structured formats (`doi`, `arxiv`, `pmid`, `isbn`) where a regex is defined
- `Provenance` is optional; if present, at least one of `git_sha` or `build_env` must be set

**Day 1 decision gate**: the v2.0.0 schema above is a proposal. The exact field names and required/optional status are confirmed or adjusted in the Day 1 morning meeting with all hackathon participants who will use the schema (HPC team, remotemanager team).

---

## Key Flows

### 1. Publishing a Hatch-Extended Package

```mermaid
sequenceDiagram
    participant A as Author
    participant V as hatch package validate
    participant PUB as mcp-publisher
    participant GH as GitHub Auth
    participant REG as Official Registry

    A->>A: write server.json with _meta extension v2.0.0
    A->>V: hatch package validate ./server.json
    V->>V: check schema_version against Hatch-Schemas release
    V->>V: build dep graph, detect circular deps, validate citations
    V-->>A: pass / fail + error detail
    A->>PUB: mcp-publisher publish server.json
    PUB->>GH: authenticate via mcp-publisher login (GitHub OAuth, DNS, or HTTP)
    GH-->>PUB: JWT scoped to io.github.owner namespace
    PUB->>REG: POST /v0/publish with Bearer JWT
    REG->>REG: validate required fields, store full server.json verbatim in JSONB
    REG->>REG: verify package exists on PyPI/conda/docker
    REG-->>PUB: 201 Created
```

### 2. Scientific Installation (internet-connected)

```mermaid
sequenceDiagram
    participant U as User
    participant H as Hatch CLI
    participant REG as Official Registry
    participant PKG as PyPI / conda / apt / Docker

    U->>H: hatch package add io.github.owner/blast-mcp
    Note over H: registry.endpoint configurable, default is official URL
    H->>REG: GET /v0/servers/io.github.owner/blast-mcp
    REG-->>H: server.json with _meta extension v2.0.0 returned verbatim
    H->>H: check schema_version and select extension parser
    H->>H: Hatch-Validator expands full dep closure
    H->>H: check for circular deps across peer chain
    loop each dep in closure
        H->>PKG: download artifact
        H->>H: verify sha256 in strict mode
        H->>H: install via conda / pip / apt / docker
    end
    H->>H: configure host(s) via Unified Adapter
    H-->>U: server active in configured hosts
```

### 3. Air-Gap Sync (offline preparation) — Phase 3, deferred post-hackathon

```mermaid
sequenceDiagram
    participant IT as IT Security
    participant SYNC as hatch-registry-sync
    participant REG as Official Registry
    participant V as Hatch-Validator
    participant MIRRORS as Internal Mirrors
    participant AIR as Air-Gapped Network

    IT->>SYNC: seed-list.yaml (approved packages)
    SYNC->>REG: GET /v0.1/servers?updated_since=T
    REG-->>SYNC: changed server.json entries
    SYNC->>V: expand full transitive dep closure
    V-->>SYNC: complete dep graph
    loop each dep in closure
        SYNC->>MIRRORS: verify dep is available internally
        MIRRORS-->>SYNC: OK / MISSING
    end
    alt any dep MISSING
        SYNC-->>IT: FAIL — list unresolvable deps
    else all deps OK
        SYNC->>SYNC: rewrite artifact URLs → internal mirror endpoints
        SYNC->>SYNC: write static JSON (official API shape)
        SYNC->>SYNC: produce integrity manifest (SHA-256 per entry)
        SYNC-->>AIR: deploy static files + manifest via secure transfer
    end
```

---

## Key Architectural Decisions

### Decision 1 — Publish to official registry; sub-registry as institutional escape hatch (unchanged)

**Options**: A — publish `server.json` + `_meta` directly. B — run a sub-registry server.

**Decision**: A for the general internet-connected case. B is preserved as a pivot if Issue #11's live round-trip test shows `_meta` is silently stripped or rejected in practice (pre-hackathon analysis confirms JSONB storage accepts it, but the live test is the empirical gate).

**Contingency**: If live publish shows extension is rejected, pivot is: self-hosted official registry binary with `ENABLE_ANONYMOUS_AUTH`, serves as the `registry.endpoint` target. The `registry.endpoint` config key (Decision 6) is required in both paths.

---

### Decision 2 — `_meta` extension over a fork of `server.json` schema (unchanged)

Use `_meta["io.crackingshells.hatch"]` as a reverse-DNS namespaced key. The official registry accepts arbitrary JSON under any reverse-DNS key in `_meta`.

---

### Decision 3 — Static files for air-gap, not a live registry server (unchanged, deferred)

Static files for most HPC environments; full registry server for institutions that run Kubernetes. Deferred to Phase 3 (post-hackathon).

---

### Decision 4 — Hatch-Validator as hard prerequisite for `hatch-registry-sync` (unchanged, deferred)

`hatch-registry-sync` calls Hatch-Validator to expand dep closure. Deferred to Phase 3.

---

### Decision 5 — Hash pinning as strict-mode opt-in, roadmap to required (unchanged)

`sha256`/`digest` fields initially optional; `--strict` flag enforces them. Target: required within 2 schema versions.

---

### Decision 6 — `registry.endpoint` config key must precede Hatch-Registry retirement (NEW)

**Problem discovered since v0**: `registry_retriever.py` line ~81 has the Hatch-Registry GitHub Releases URL hardcoded. There is no `registry.endpoint` config key and no environment variable override. If Hatch-Registry stops publishing new daily releases while this URL is hardcoded, all existing Hatch CLI installs silently fail within 24h of cache expiry.

**Correct retirement sequence**:
1. (Day 2) Add `registry.endpoint` config key to Hatch CLI (default still points to Hatch-Registry URL).
2. (Day 2) Stop publishing new daily Hatch-Registry releases; add deprecation notice to Hatch-Registry README. Existing Hatch CLI installs continue using cached data; users who refresh hit a frozen-but-present registry.
3. (Day 3) Rewrite `registry_retriever.py` and `registry_explorer.py` for official API format; flip default `registry.endpoint` to official URL.
4. (Post-Day 3) Full Hatch-Registry retirement: archive the repo.

**What is not a URL swap**: The custom registry format (`repositories[].packages[].versions[].{version, release_uri}`) and the official API format (`servers[].{qualifiedName, version, ...}` with cursor pagination) are completely different data models. `registry_retriever.py` (fetch, TTL logic, response parsing) and `registry_explorer.py` (field access, search, filter) both require full rewrites.

---

### Decision 7 — `hatch validate` is the pre-publish gate (corrected)

**Corrected (Day 2 gap analysis)**: The command is `hatch validate <package_dir>` — not `hatch package validate`. Hatch-Validator is and remains a library only. Two distinct validation paths exist and must not be conflated:

| Path | Command | Input | Validates |
|---|---|---|---|
| Local package (existing) | `hatch validate <dir>` | Package directory with `hatch_metadata.json` | Hatch package metadata + dep graph |
| Official registry entry (to be built — `validator_gate.md` Day 2) | `hatch validate <server.json>` | `server.json` file | Extracts `_meta["io.crackingshells.hatch"]` block and validates against extension schema |

**Implication for Issue #8**: Issue #8 was incorrectly classified as a verification-only task. It was split into #8a (implementation: add v2.0.0 support to Hatch-Validator — GitHub Issue #19) and #8b (smoke test: run `hatch validate` against a v2.0.0 package after #8a merges). Both are Day 2 tasks assigned to [T].

---

## 3-Day Detailed Plan

This section is the primary addition over v0. It translates the phased roadmap into a GitHub Milestones + Issues structure for the infra sub-team (Eliott + +7h teammate), designed to support asynchronous collaboration across a ~7h timezone gap.

**Convention**:
- `[AUTO]` = task can be started fully autonomously before others are awake; designed for the +7h teammate's early start.
- `[SYNC]` = requires real-time coordination or a prior decision gate.
- `[E]` = primarily Eliott; `[T]` = primarily teammate; `[E+T]` = joint.

---

### Milestone 1 — Day 1: Schema Contract (2026-04-14) — PARTIALLY COMPLETE

Day 1 runs in two blocks. The Teammate is ~7h ahead and completes all pre-meeting work autonomously while Eliott is asleep. Eliott's Day 1 begins at the kickoff meeting.

#### Block A — Teammate Morning (before kickoff) `[T][AUTO]`

**🚫 Issue #1 — Set up `semantic-release` in Hatch-Schemas** `[T]` — CANCELLED

GitHub Issue #26 closed without migration. The existing custom release pipeline is working well across all accounts; the semantic-release migration would be more costly than beneficial and would break consumer libraries. Issue #7 was released successfully through the existing pipeline — this issue is no longer needed.

**✅ Issue #3 — Draft Hatch-Schemas v2.0.0 extension schema proposal** `[T]` — COMPLETE

Branch created and merged via PRs #27 and #28 in Hatch-Schemas. The v2.0.0 extension schema incorporating `citations[]`, `provenance{}`, and `schema_version` is now the live schema.

**✅ Issue #4 — Prepare sample `server.json` with v2.0.0 extension fields** `[T]` *(sub-issue of #3)* — COMPLETE

Sample `server.json` exercising all `Citation.format` types and `Provenance` fields authored and merged as part of PRs #27/#28.

#### Block B — Joint Kickoff Meeting `[SYNC][E+T]`

**✅ Issue #6 — Ratify `io.crackingshells.hatch` v2.0.0 extension schema** `[E+T]` — COMPLETE

Schema ratified at Day 1 kickoff. The v2.0.0 release shipping confirms all teams (HPC, remotemanager, infra) accepted the `citations[]`, `provenance{}`, and `schema_version` field definitions.

#### Block C — Post-Kickoff `[E][T]`

**Issue #5 — Audit `registry_retriever.py` and `registry_explorer.py` for migration scope** `[E]`
Read both files and document: (a) the exact hardcoded URL and any fallback logic, (b) every field accessed from the custom registry JSON, (c) the official API response fields that cover the same data (`GET /v0/servers`, cursor-based keyset pagination, `serverName:version` cursor format, max 100 per page). Produce a field-mapping table. This is the primary input for the Day 3 rewrite issues (#12, #13).

**✅ Issue #7 — Release Hatch-Schemas v2.0.0** `[E]` — COMPLETE

v2.0.0 released 2026-04-14 via PRs #27 and #28 using the existing pipeline. Release confirmed at https://github.com/CrackingShells/Hatch-Schemas/releases/tag/schemas-package-v2.0.0. Hatch-Validator fetches this release at runtime — no code changes needed for the new fields to be validated.

**🔀 Issue #8 — SPLIT → #8a + #8b (moved to Day 2)** `[T]`

Gap analysis (`02-issue8_validator_v200_gap_analysis_v0.md`) confirmed that Issue #8 cannot run as a verification-only task. Hatch-Validator has no v2.0.0 support, the version-dispatch key was renamed without a corresponding update to the library, and no `--strict` flag exists. Issue #8 was split into two implementation-first issues and rescheduled to Day 2. See Milestone 2 for #8a and #8b.

---

### Milestone 2 — Day 2: Infra Alignment (2026-04-15)

The goal is to decouple Hatch CLI from the hardcoded Hatch-Registry URL, stage the registry retirement, and deliver the `registry.endpoint` config key as a prerequisite for Day 3 CLI migration.

**Issue #2 — Prepare `mcp-publisher login` credentials** `[E]`
Run `mcp-publisher login` with GitHub OAuth to obtain and cache the JWT scoped to `io.github.<namespace>/*`. Confirm the token is valid and covers the namespace we plan to publish under. This makes Issue #11's live round-trip test a one-command operation.

**✅ Issue #8a — Update Hatch-Validator for v2.0.0 schema support** `[T][AUTO]` — COMPLETE
GitHub: [CrackingShells/Hatch-Validator#19](https://github.com/CrackingShells/Hatch-Validator/issues/19) — **closed via PR #20; shipped in Hatch-Validator v0.9.1** (`hatch_validator/package/v2_0_0/` module present and dispatching). Verified 2026-05-31: the v2.0.0 chain is selected on both `hatch validate` and the `HatchInstaller` default-version path. Original defect list (now resolved): (1) add `hatch_validator/package/v2_0_0/` module following the existing Chain of Responsibility pattern (schema validation strategy for `citations[]`, `provenance{}`, `hatch_schema_version`; dependency validation strategy; accessor; `__init__.py`); (2) fix `HatchPackageValidator._determine_schema_version()` to read `hatch_schema_version` instead of `package_schema_version`; (3) fix the `"latest"` fallback hardcode (`"1.1.0"`) to resolve dynamically to the highest registered version; (4) register `"2.0.0"` in `ValidatorFactory._ensure_validators_loaded()`. The existing Chain of Responsibility wiring (`validator_factory.py`, `pkg_accessor_factory.py`) is unchanged structurally — only a new version entry is added. Run `pytest tests/` in Hatch-Validator to confirm no regressions.

**🔄 Issue #8b — Re-wire Hatch CLI to use updated Hatch-Validator (v2.0.0-aware)** `[T]` — IMPLEMENTED, VERIFY-DONE, PRE-MERGE
**Status (2026-05-31)**: Fully implemented on `feat/new-pkg-schema` (11 commits) and verified — `pyproject` pinned `hatch-validator==0.9.1`, imports unified, `server.json` scaffold + nested `_meta`, all `hatch_metadata.json` reads migrated, validate wiring passes pre-extracted metadata. Smoke fixtures pass (valid→0, broken→1 naming `citations.0.value`). **Two fixture/template loose ends remain before merge**: (1) `hatch create` scaffold uses angle-bracket placeholders (`<namespace>`) that fail the `name` regex on a fresh `validate`; (2) 16 `tests/test_data/packages` fixtures still on `hatch_metadata.json` → 23 test failures. Full detail: `../resume-status/00-hackathon_resume_status_v0.md`. This work corresponds to the open issue [Hatch#53](https://github.com/CrackingShells/Hatch/issues/53). Original task scope:
Prerequisite: Issue #8a released. The critical work is in Hatch CLI, not in the test: (a) bump the Hatch-Validator dependency pin to the version that ships #8a's changes; (b) confirm `hatch/cli/cli_system.py:handle_validate()` reaches the v2.0.0 chain without falling through to the `"1.1.0"` fallback — verify by reading the dispatched validator version from logs or by adding a temporary assertion; (c) confirm the `registry_data` injection path still works correctly with the new validator chain. **Success gate** (trivial once the wiring is correct): `hatch validate <dir-with-v2.0.0-metadata>` exits 0 on a well-formed package and exits 1 with a named field path on a deliberately broken field. The smoke test is the exit criterion, not the work.

**Issue #9 — Add `registry.endpoint` config key to Hatch CLI** `[T]`
Add config key with default value = current hardcoded GitHub Releases URL. The `registry_retriever.py` URL must be read from config at construction time rather than hardcoded. No behavior change yet — existing installs continue working. This is the safety prerequisite for staged retirement.

**Issue #10 — Stage Hatch-Registry retirement** `[E]`
Stop publishing new daily Hatch-Registry releases. Add a deprecation banner to the Hatch-Registry README pointing to the official registry. Do NOT archive or remove the repo yet — cached Hatch CLI installs still hit this URL and will find the last frozen release. Document the expected migration window (until Day 3 default endpoint flip).

**Issue #11 — Live round-trip test: publish with `_meta` extension, fetch, confirm verbatim return** `[AUTO][T]`
Perform an empirical end-to-end test: publish a minimal `server.json` with the Hatch extension v2.0.0 nested at `_meta["io.modelcontextprotocol.registry/publisher-provided"]["io.crackingshells.hatch"]` using `mcp-publisher login` + `mcp-publisher publish`, then fetch via `GET /v0/servers/{name}` and confirm **that nested block** is returned byte-for-byte. **v4 correction**: the assertion target is the nested `publisher-provided` path, NOT the old top-level `_meta["io.crackingshells.hatch"]` (which the registry drops at publish time — Gap 1). Confirm the payload stays within the 4 KB `publisher-provided` limit (Hatch data ≈ 500–800 B). This live test is the concrete proof that unblocks Day 3 retriever implementation.

*Pivot (if extension stripped or rejected in practice)*: Document exact behavior. If `_meta` silently stripped: design a side-channel (e.g., fetch extension metadata from a CrackingShells CDN keyed by qualified package name). If rejected with error: activate sub-registry pivot (Decision 1 Option B).

---

### Milestone 3 — Day 3: CLI Migration (2026-04-16)

Full CLI switch to the official API endpoint. End-to-end install test. Staged Hatch-Registry retirement is already in effect from Day 2.

**Issue #12 — Rewrite `registry_retriever.py` for official API format** `[T]`
Replace the GitHub Releases fetch + custom JSON parser with: (a) `GET /v0/servers` with cursor pagination; (b) per-package fetch via `GET /v0/servers/{qualifiedName}`; (c) TTL cache updated for official API semantics; (d) `registry.endpoint` config used as base URL. Use the field-mapping table from Issue #5 as the specification. This is the largest single implementation task.

**Issue #13 — Rewrite `registry_explorer.py` for official API data model** `[T]`
Update all field access, search, and filter logic to use the official API response shape. Field names differ from the custom registry format (from Issue #5 mapping). All existing Hatch CLI `search`, `list`, and `add` command behaviors must be preserved.

**Issue #14 — Flip default `registry.endpoint` to official registry URL** `[E]`
Change the default value of `registry.endpoint` in Hatch CLI config from the hardcoded Hatch-Registry URL to `https://registry.modelcontextprotocol.io`. This is a one-line change gated on Issues #12 and #13 passing an end-to-end smoke test.

**Issue #15 — End-to-end test: `hatch package add` via official registry** `[SYNC][E+T]`
Run `hatch package add <a-known-package>` with the new retriever and confirm: (a) correct package fetched from official registry, (b) `_meta` extension fields parsed, (c) dep closure expanded by Hatch-Validator, (d) install completes. This is the hackathon demo-ready gate for the infra team's work.

---

### Post-Hackathon Deferrals

The following items from v0's roadmap sketch are **explicitly out of scope for Days 1–3**:

- Phase 3 — `hatch-registry-sync` (air-gap bridge): no implementation starts during the hackathon. The conceptual design and sequence diagrams from v0 are preserved.
- Phase 4 — Ecosystem positioning: upstream `server.json` dependencies field proposal; Smithery/PulseMCP coordination. Post-hackathon.
- Full Hatch-Registry archive: repo is staged-retired on Day 2 but not archived until CLI migration is confirmed stable (post-Day 3).
- `sha256` hash verification in Hatch CLI (`--strict` mode): Phase 2 item; deferred.
- Automated CI with `mcp-publisher` pre-publish gate: requires `hatch package validate` correctly covering v2.0.0 schema (Issue #8) plus a GitHub Actions workflow wiring it before `mcp-publisher publish`. Can be set up post-hackathon.

---

## Pivot Scenarios

| Milestone | Decision Gate | Assumption | Pivot if False |
|---|---|---|---|
| M1 Block A | `_meta` acceptance (confirmed from architecture report) | Official registry stores `_meta` as JSONB verbatim — no rejection | **Confirmed yes.** Pivot no longer needed; Decision 1 Option A proceeds |
| M1 Block A | `mcp-publisher` local auth (confirmed from architecture report) | `mcp-publisher login` works outside CI via GitHub OAuth | **Confirmed yes.** Publishing during hackathon is fully feasible |
| M1 | Issue #6 schema ratification | HPC + remotemanager teams accept `citations[]` / `provenance{}` as proposed | **Confirmed yes.** Schema ratified Day 1; v2.0.0 shipped via PRs #27/#28 |
| M2 → M3 | Issue #11 live round-trip | `_meta` returned verbatim by live registry after actual publish | If stripped in practice: side-channel CDN fetch for extension fields; if rejected: sub-registry pivot (Decision 1 Option B) |
| M3 | Issue #12 + #13 rewrite scope | Official API data model fully covered by field mapping from Issue #2 | If gaps found: extend field mapping before starting rewrite; add one issue to M3 for unmapped fields |

---

## Security Model (unchanged from v0)

| Surface | Current | After alignment |
|---|---|---|
| Metadata authenticity | None (PR-based CI) | GitHub OIDC → JWT → official registry enforces namespace ownership |
| Package source integrity | None | `sha256` per dep; Hatch CLI verifies before install |
| Registry index integrity | None (GH Release, unsigned) | Official registry: PostgreSQL-backed, HTTPS; static files: SHA-256 manifest |
| Peer dep supply chain | None | Hash-pinned HatchDep entries; Hatch-Validator rejects circular deps pre-publish |
| MCPB bundle signing | N/A | Optional for pip-only packages; PKCS#7 via `mcpb sign` |

---

## Risk Register — Updated

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Official registry `_meta` extension rejected → full pivot to sub-registry | Low | High | Confirmed accepted via architecture analysis; live round-trip in Issue #11 is the empirical gate |
| Hatch-Registry retired before `registry.endpoint` config exists → 24h CLI breakage window | Was High (v0 order) | Critical | Decision 6 enforces correct ordering; retirement staged Day 2, migration Day 3 |
| `hatch validate` not updated for v2.0.0 schema → extension fields silently pass or raise `ValueError` | **Resolved** | High | Hatch-Validator v0.9.1 ships the v2.0.0 module (#8a/#19 closed via PR #20); Hatch CLI wired + verified 2026-05-31 — `hatch validate` dispatches the v2.0.0 chain and names bad fields (e.g. `citations.0.value`) |
| Official registry drops Hatch `_meta` extension at publish time (only `publisher-provided` survives) | **Confirmed behavior — mitigated** | High | Extension nested under `io.modelcontextprotocol.registry/publisher-provided` (Gap 1); scaffold + loader already emit/read the nested path; Issue #11 live test confirms round-trip |
| `registry_retriever.py` + `registry_explorer.py` rewrite scope larger than estimated | Medium | Medium | Issue #2 produces field-mapping table before rewrite starts; no surprise scope on Day 3 |
| mcp-publisher local auth fails despite GitHub OAuth support | Low | Low | `mcp-publisher login` via GitHub OAuth confirmed; fall back to DNS/HTTP namespace verification if OAuth token issues arise |
| Hatch-Validator dep closure expansion has bugs → incomplete air-gap sync | Medium | High | Phase 3 deferred; comprehensive test suite before `hatch-registry-sync` build starts |
| conda-mirror at institution incomplete → air-gap install fails | High | Medium | Sync tool validates full closure before producing output (Phase 3) |
| Official registry `_meta` key format rules change breaking reverse-DNS keys | Low | Critical | Extension self-contained; worst case sub-registry server (Option B) restores function |
| Day 1 schema meeting produces incompatible `citations[]` / `provenance{}` requirements | Resolved | — | Schema ratified Day 1; v2.0.0 shipped via PRs #27/#28 |

---

## Roadmap Sketch — Updated Phase Assignments

**Phase 1 — Core alignment** → **Milestone 1 + Milestone 2 + Milestone 3 (Days 1–3)**
1. ~~Publish existing Hatch packages to official registry as `server.json` + `_meta` extension~~ — live round-trip confirmed in Issue #11 (Day 2)
2. Switch Hatch CLI registry source to `GET /v0.1/servers` from official API — Issues #12, #13, #14
3. Add `registry.endpoint` config key (default: official URL) — Issue #9
4. ~~Narrow Hatch-Schemas to extension-only + v2.0.0 with `citations[]`, `provenance{}`, `schema_version`~~ — **DONE** via PRs #27/#28 (Issues #3, #6, #7)

**Phase 2 — Security hardening** → **Post-hackathon**
5. Add `sha256`/`digest` fields to extension schema — defined in v2.0.0 as optional; enforcement deferred
6. Implement hash verification in Hatch CLI installers — post-hackathon
7. Add `--strict` flag enforcing required hashes — post-hackathon
8. CI: run `hatch package validate` as pre-publish gate in GitHub Actions before `mcp-publisher publish` — post-hackathon once Issue #8 smoke test confirms v2.0.0 coverage

**Phase 3 — Air-gap support** → **Post-hackathon**
9. Build `hatch-registry-sync`: seed list → closure expansion → mirror verification → static files
10. Write institutional deployment guide (nginx config, mirror setup, DMZ transfer patterns)
11. Test against a representative HPC seed list (bioinformatics stack)

**Phase 4 — Ecosystem positioning** → **Post-hackathon (optional / strategic)**
12. Contribute `hatch-registry-sync` as a community project
13. Draft upstream proposal for `dependencies` field in `server.json` v2, citing extension as reference implementation
