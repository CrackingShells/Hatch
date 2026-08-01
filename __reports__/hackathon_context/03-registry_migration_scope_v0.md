# Issue #5 — Registry Migration Scope Analysis (v1)

Date: 2026-04-15
Scope: `hatch/registry_retriever.py`, `hatch/registry_explorer.py`, and the full chain they feed
Consumer issues: #12 (rewrite retriever), #13 (rewrite explorer), #14 (flip default endpoint)

> **v1 correction**: mcpb was dropped. `release_uri` has no equivalent in the v2.0.0 `_meta` schema — the concept is gone entirely. Package code arrives via `server.json.packages[].identifier` (PyPI/conda/apt/docker); `_meta` carries metadata only. See §4 field mapping and §7 Risk #5.

---

## Executive Summary

- **Problem**: Hatch CLI fetches a custom Hatch-Registry JSON from a hardcoded GitHub Releases URL with no config override. The official MCP registry uses a completely different data model. A URL swap is insufficient — both files require full rewrites.
- **Why now**: Hatch-Schemas v2.0.0 (released Day 1, PRs #27–#29) establishes `_meta["io.crackingshells.hatch"]` as the complete install contract. The `release_uri` download-URL model is replaced by a metadata-first model where the `_meta` extension carries the full dependency tree. This is the architectural gate that unblocks the migration.
- **Proposed change**: Rewrite `registry_retriever.py` to fetch from `GET /v0.1/servers/{qualifiedName}` and normalize to the internal data model; rewrite `registry_explorer.py` to access the new field layout.
- **Non-goals for Issues #12/#13**: Retriever and explorer rewrites only. The install chain below `RegistryService` is largely unchanged — `DependencyInstallerOrchestrator` still calls `get_package_uri()`; `HatchInstaller` still handles `hatch`-type deps. What changes is that `hatch` deps are resolved via an official-registry fetch + recursive `_meta` dep install instead of a ZIP download from `release_uri`. This is enabled by the retriever/explorer rewrite itself.
- **Biggest risks**: (1) No `registry.endpoint` config key yet — retirement ordering must hold; (2) accessor chain in `hatch_validator` (external package) is coupled to the current format — see Decision 1 below; (3) API version prefix (`/v0/` vs `/v0.1/`) unconfirmed against live endpoint.
- **Validation**: Issue #15 end-to-end test: `hatch package add <known-package>` resolves via official registry and installs correctly.

---

## Current State

```mermaid
graph TD
    RR["RegistryRetriever\nhardcoded GH Releases URL\n86400s TTL cache\nreturns raw Dict"]
    RS["RegistryService\nhatch_validator external pkg\naccepts raw Dict"]
    RAF["RegistryAccessorFactory\nChain of Responsibility\nv1.1.0 only (v1.2.0 empty stub)"]
    ACC["v1.1.0 RegistryAccessor\nnavigates repositories[].packages[].versions[]\nreads release_uri directly\ndifferential dep reconstruction"]
    DIO["DependencyInstallerOrchestrator\ncalls get_package_uri() → URI\ncalls find_compatible_version()"]
    PL["HatchPackageLoader\nHTTP GET release_uri → ZIP\nvalidates hatch_metadata.json"]
    HI["HatchInstaller\nconsumes dependency.uri"]

    RR -->|"Dict{repositories[.packages[.versions[{release_uri}]]]}"| RS
    RS --> RAF
    RAF --> ACC
    ACC -->|"release_uri string"| DIO
    DIO --> PL
    DIO --> HI
```

**Hardcoded URL chain** (all in `registry_retriever.py`):

| Line | Pattern | Purpose |
|:-----|:--------|:--------|
| 81 | `GH Releases/download/{YYYY-MM-DD}/hatch_packages_registry.json` | Primary daily fetch |
| 203, 220 | Same, today / yesterday | After existence check |
| 248 | `GH Releases/tag/{YYYY-MM-DD}` | HEAD existence probe |

Zero config hooks. Zero env var overrides.

---

## Proposed State

```mermaid
graph TD
    RR2["RegistryRetriever (rewritten)\nregistry.endpoint configurable\nGET /v0.1/servers/{qualifiedName}\nnormalizes to internal model\n86400s TTL cache"]
    RS2["RegistryService\nunchanged (Option A)\nOR new v2.0.0 accessor (Option B)"]
    DIO2["DependencyInstallerOrchestrator\nUNCHANGED\nstill calls get_package_uri()"]
    PL2["HatchPackageLoader\nUNCHANGED\nHTTP GET mcpb identifier URL → bundle"]
    HI2["HatchInstaller\nUNCHANGED"]

    OFF["Official MCP Registry\nregistry.modelcontextprotocol.io\nserver.json + _meta JSONB verbatim"]
    OFF -->|"GET /v0.1/servers/{qualifiedName}"| RR2
    RR2 -->|internal model| RS2
    RS2 -->|"entry_point + dep tree from _meta\n(no release_uri — see Risk #5)"| DIO2
    DIO2 --> PL2
    DIO2 --> HI2
```

---

## Key Flows

### Current: Package Install

```mermaid
sequenceDiagram
    participant U as User
    participant DIO as DependencyOrchestrator
    participant RS as RegistryService
    participant ACC as v1.1.0 Accessor
    participant RR as RegistryRetriever (cache)
    participant PL as PackageLoader

    U->>DIO: hatch package add blast-mcp
    DIO->>RS: package_exists("blast-mcp")
    RS->>ACC: navigate repositories[].packages[]
    ACC-->>RS: true
    DIO->>RS: find_compatible_version("blast-mcp", ">=1.0")
    DIO->>RS: get_package_uri("blast-mcp", "1.2.3")
    ACC-->>RS: versions[].release_uri (literal string)
    RS-->>DIO: "https://github.com/.../v1.2.3/blast-mcp.zip"
    DIO->>PL: download_package(release_uri)
    PL->>PL: HTTP GET → extract ZIP → validate hatch_metadata.json
```

### Proposed: Package Install (New Model)

```mermaid
sequenceDiagram
    participant U as User
    participant DIO as DependencyOrchestrator
    participant RS as RegistryService
    participant RR as RegistryRetriever
    participant OFF as Official Registry
    participant PL as PackageLoader

    U->>DIO: hatch package add io.github.owner/blast-mcp
    DIO->>RS: package_exists(...)
    RR->>OFF: GET /v0.1/servers/io.github.owner/blast-mcp
    OFF-->>RR: server.json {packages[{registryType,identifier}], _meta["io.crackingshells.hatch"]}
    Note over RR: normalize → internal model\n_meta.dependencies replaces hatch_dependencies_*\nNO release_uri equivalent in _meta
    RS-->>DIO: true
    DIO->>RS: get_package_uri("blast-mcp", "1.2.3")
    Note over RS,DIO: hatch deps: recursive GET /v0.1/servers/{name}\n→ parse _meta.dependencies\n→ install via existing python/system/docker installers\n(no ZIP download; release_uri concept gone)
```

---

## Contracts & Invariants

### Field Mapping: Custom Format → Official API

| Custom JSON Path | Accessed at (file:line) | Role | Official API Equivalent | Source endpoint |
|:-----------------|:------------------------|:-----|:------------------------|:----------------|
| `repositories[]` | retriever:371, explorer:24,39,55,78 | Namespace grouping | No direct equivalent — `servers[]` is flat | `GET /v0.1/servers` |
| `repositories[].name` | explorer:25,39,57 | Namespace identity | Owner prefix of `qualifiedName` (e.g. `io.github.CrackingShells`) | — |
| `repositories[].packages[]` | explorer:59,82 | Package list per namespace | `servers[]` filtered by `qualifiedName` prefix | `GET /v0.1/servers` |
| `packages[].name` | explorer:60,83 | Package identity key | `servers[].qualifiedName` | Official API |
| `packages[].latest_version` | explorer:96,151 | Default install target | `isLatest: true` on exactly one version per server name | Official API invariant |
| `packages[].versions[]` | explorer:146 | All versions list | Cursor-paginated `GET /v0.1/servers` results | Keyset pagination, max 100/page |
| `versions[].version` | explorer:153,157,162,169 | Version string for PEP 440 matching | `servers[].version` | Official API |
| `versions[].release_uri` | explorer:193; v1.1.0 accessor:234 | **Download URL — install artifact** | **No equivalent in `_meta`.** Package code installed via `server.json.packages[].{registryType, identifier}` (e.g. PyPI). `_meta` contains no download URL. mcpb dropped. | `GET /v0.1/servers/{qualifiedName}` — `packages[]` section |
| `hatch_dependencies_added/removed/modified` | v1.1.0 accessor (chain walk) | Dep tree reconstruction | `_meta["io.crackingshells.hatch"].dependencies` — **flat, complete per version** (no diffs) | `_meta` extension |
| `registry_schema_version: "1.1.0"` | v1.1.0 accessor (version detection) | Accessor selector | `_meta["io.crackingshells.hatch"].hatch_schema_version: "2.0.0"` | `_meta` extension |
| `hatch_metadata.json` (inside ZIP) | package_loader:125–137 | Full manifest post-download | Replaced by `_meta["io.crackingshells.hatch"]` in registry response (pre-download) | `_meta` extension |
| `last_updated` | retriever:372 | Cache freshness signal | Unused — `metadata.nextCursor` is a keyset, not a timestamp | Pagination only |

### Official API: `server.json` Schema (v0.1, relevant fields)

```
ServerJSON {
  qualifiedName:  reverse-DNS/slug            // "io.github.owner/blast-mcp"
  name:           string                      // "blast-mcp"  (short)
  version:        semver                      // "1.2.3"
  description:    string
  packages[]: [{
    registryType: "pypi" | "npm" | "nuget" | "oci"   // NOTE: mcpb dropped
    identifier:   package-name | image-ref    // e.g. PyPI name for the MCP server code
    version?:     semver
  }]
  _meta: {
    "io.crackingshells.hatch": {              // ← v2.0.0 Hatch extension (authoritative schema below)
      hatch_schema_version: "2.0.0"          // REQUIRED — routes parser
      authors[]:   [{ name, email? }]         // REQUIRED
      entry_point: {                          // REQUIRED
        mcp_server:       "*.py"             // FastMCP script (inside the installed package)
        hatch_mcp_server: "*.py"             // HatchMCP wrapper
      }
      name?:        reverse-DNS/slug
      version?:     semver
      description?: string
      dependencies?: {
        python[]:  [{ name, version_constraint?, package_manager?, channel? }]
        system[]:  [{ name, version_constraint?, package_manager? }]  // apt only
        docker[]:  [{ name, digest, tag? }]                           // digest required
        hatch[]:   [{ name, version_constraint? }]                    // peer MCP packages
      }
      citations[]:  [{ format, value, note? }]    // NEW v2.0.0; format-specific patterns
      provenance?:  { git_sha?, build_env? }      // NEW v2.0.0; anyOf — ≥1 field required
      tags?:        string[]
      license?:     { name, uri? }
      tools?:       [{ name, desc }]
      documentation?: URI
    }
  }
}
```

**Critical**: `_meta["io.crackingshells.hatch"]` carries **no download URL**. There is no `release_uri` equivalent. The package code (the Python scripts) is installed via `server.json.packages[].{registryType, identifier}` — e.g. a PyPI package install. `_meta` carries only metadata: entry points, scientific dep tree, citations, provenance.

### Pagination Contract

```
GET /v0.1/servers?search=<q>&cursor=<serverName:version>
→ { servers: [...], metadata: { nextCursor: "serverName:version" | null } }
```
- Max 100 servers per page
- Cursor format: `serverName:version` (keyset, not offset)
- `nextCursor == null` → last page

### Key Invariants

- `isLatest: true` on **exactly one** version per `qualifiedName` at any time
- `packages[registryType=mcpb].fileSha256` — required for mcpb; use for artifact integrity
- `_meta` returned verbatim from PostgreSQL JSONB — no stripping (confirmed pre-hackathon)
- `hatch_schema_version` must be `"2.0.0"` for v2.0.0 extension parsing
- `dependencies.*[]` are **complete flat lists per version** — no differential reconstruction needed

---

## Alternatives Considered

### Decision 1 — How to handle the RegistryService / accessor chain

The `RegistryService` (from `hatch_validator`, external package) receives the raw registry dict and routes it through `RegistryAccessorFactory`. Currently only `v1_1_0.RegistryAccessor` is registered; it understands `repositories[].packages[].versions[].release_uri` and differential dep storage. A `v1_2_0` accessor stub exists but is empty.

**Option A — Normalize in `registry_retriever.py` (adapter pattern)**
Convert official API response to v1.1.0-compatible custom format before returning from `get_registry()`. `RegistryService` / `RegistryAccessorFactory` / v1.1.0 accessor unchanged.
- ✅ Zero changes to `hatch_validator` (external package, separate release)
- ✅ `DependencyInstallerOrchestrator`, `HatchInstaller`, `HatchPackageLoader` untouched
- ⚠️ Must fake differential fields: put flat dep list in `hatch_dependencies_added` with empty base
- ⚠️ v2.0.0 fields (`citations[]`, `provenance{}`) inaccessible through current accessor

**Option B — New accessor in `hatch_validator`**
Add `v2_0_0.RegistryAccessor` (or use the `v1_2_0` stub slot) understanding `_meta` extension layout. Register in factory. v1.1.0 accessor kept for backward compat.
- ✅ No lossy normalization; `_meta` fields (`citations[]`, `provenance{}`) accessible natively
- ✅ Chain-of-responsibility pattern already in place — extension point ready
- ⚠️ Requires updating `hatch_validator` (external package, separate release cycle)
- ⚠️ Larger change surface for hackathon Day 3 timeline

**Decision**: **Option A for hackathon (Day 3 timeline)**; Option B as post-hackathon follow-up for full `_meta` field exposure. The normalization adapter is a bounded change in `registry_retriever.py` and keeps all downstream components stable.

### Decision 2 — Pagination strategy (lazy vs eager)

**Option A — On-demand per package** (`GET /v0.1/servers/{qualifiedName}` only):
- ✅ Minimal network traffic; most commands only need 1–2 packages
- ⚠️ `hatch package list` / `search` must page through all results

**Option B — Eager preload with cursor walk** (fetch all pages on init):
- ✅ Matches current "full registry in memory" model; `list` and `search` work without extra requests
- ⚠️ Expensive on startup if registry grows; defeats TTL caching granularity

**Decision**: **Hybrid** — preload a page-based index for `list`/`search`; fetch full `server.json` on-demand per package for `add`. Matches the official client behavior.

---

## Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|:-----|:-----------|:-------|:-----------|
| API prefix `/v0/` vs `/v0.1/` mismatch | Medium | High | Issue #12 must confirm against live endpoint before implementing URL construction |
| `registry.endpoint` config key not added (Issue #9) before retriever rewrite | Low (sequenced) | Critical | Decision 6 in alignment strategy enforces ordering: Issue #9 Day 2, Issues #12/13 Day 3 |
| Normalization adapter (Option A) breaks differential dep reconstruction | Low | Medium | v2.0.0 `_meta` deps are flat per version — inject as `hatch_dependencies_added` with empty base; accessor's chain-walk still works (single step) |
| `isLatest` flag not returned in list endpoint (requires per-package fetch) | Unknown | Medium | Confirm in Issue #11 live round-trip; fallback: treat highest semver as latest |
| `_meta` extension stripped in practice despite JSONB analysis | Low (Issue #11 gate) | High | Issue #11 live round-trip confirms verbatim return; Decision 1 Option B (sub-registry) is the contingency |
| Package identity change (`name` → `qualifiedName`) breaks CLI UX | Medium | Medium | Issue #12 must decide primary key; short `name` accepted as unqualified lookup; fully qualified for disambiguation |
| `hatch` dep resolution changes from ZIP download to recursive registry fetch | Medium | Medium | `HatchInstaller` still handles `hatch`-type deps. New resolution path: `GET /v0.1/servers/{name}` → parse `_meta.dependencies` → install via existing python/system/docker installers. No new issue needed — enabled by the retriever/explorer rewrite (Issues #12/#13). |

---

## Open Decisions for Issue #12

The following must be resolved at the start of Issue #12 before implementation begins:

1. **API prefix**: confirm `/v0/` vs `/v0.1/` on `registry.modelcontextprotocol.io`
2. **`isLatest` flag availability**: does it appear in the list endpoint or only in per-package fetch?
3. **Primary identity key**: accept short `name` ("blast-mcp") or require `qualifiedName` ("io.github.owner/blast-mcp") from CLI users?
4. **Accessor strategy**: confirm Option A (normalize in retriever) vs Option B (new accessor) — Option A assumed for Day 3 timeline
5. **`fileSha256` enforcement**: implement in Issue #12 (`--strict` flag) or defer to Phase 2?
6. **Cache granularity**: one file per package vs single merged file (current model)?
7. **`hatch` dep resolution in `HatchInstaller`**: confirm the recursive fetch path (`GET /v0.1/servers/{name}` → parse `_meta` → install deps) fits within Issues #12/#13, or flag any gaps at the start of Issue #12.
