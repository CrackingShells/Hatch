# Issues #9 and #11 — Implementation Handoff (v0)

Date: 2026-04-16
Context: Deferred from Issue #8b planning session (Day 3). Captured so the implementer can
pick up either issue cold without repeating the exploration work.

---

## Executive Summary

- **What was established**: Both issues are fully unblocked and independent of each other and
  of #8b. All prerequisites are confirmed done (credentials for #11; confirmed dependency chain
  for #9).
- **Primary outcome of this capture**: The exploration work — retriever line numbers, URL
  patterns, config gap, mcp-publisher interface, and pivot criteria — is recorded here so Day 3
  implementers can act immediately without re-reading codebases or architecture docs.

---

## Issue #9 — Add `registry.endpoint` Config Key

### Why this matters

Decision 6 in `01-alignment_strategy_v3.md`: Hatch-Registry **must not** be retired before
`registry.endpoint` exists. Without it, all existing Hatch CLI installs silently break within
24 h of cache expiry once Hatch-Registry stops publishing daily releases.

**Blocks**: Issue #10 (stage retirement), Issues #12/#13 (Day 3 retriever rewrite — flips the
default value to the official registry URL).

### Current State

```
RegistryRetriever.__init__()
  constructor args: cache_ttl, local_cache_dir, simulation_mode, local_registry_cache_path
  URL: HARDCODED — 4 construction sites, zero config hook

~/.hatch/
  envs/        cache/        registry/    ← directories already exist
  (no hatch.toml, no config.json, nothing global)

pyproject.toml deps: tomli-w  ← TOML writer already present
```

### Hardcoded URL Sites

| File | Line | Pattern |
|:-----|:-----|:--------|
| `hatch/registry_retriever.py` | ~81 | Primary daily fetch |
| `hatch/registry_retriever.py` | ~203 | Fallback — today's release |
| `hatch/registry_retriever.py` | ~220 | Fallback — yesterday's release |
| `hatch/registry_retriever.py` | ~248 | HEAD check — release existence |

All four are variants of:
`https://github.com/CrackingShells/Hatch-Registry/releases/download/{YYYY-MM-DD}/hatch_packages_registry.json`

### Implementation Contract

```
[1] New file: hatch/config.py
    HatchConfig.load() → reads ~/.hatch/hatch.toml, writes defaults if absent
    Default: [registry] endpoint = "https://github.com/CrackingShells/Hatch-Registry/releases"

[2] hatch/environment_manager.py  (line ~79-84)
    Before: RegistryRetriever(cache_ttl=..., local_cache_dir=..., ...)
    After:  cfg = HatchConfig.load()
            RegistryRetriever(..., base_url=cfg.registry.endpoint)

[3] hatch/registry_retriever.py  (4 sites listed above)
    Before: "https://github.com/CrackingShells/Hatch-Registry/releases/download/{date}/..."
    After:  f"{self.base_url}/download/{date}/hatch_packages_registry.json"
```

### Behavior Change

None for existing installs. Default value equals the current hardcoded URL.
Day 3: Issues #12/#13 change the default to `https://registry.modelcontextprotocol.io`.

### Success Gate

```bash
cat ~/.hatch/hatch.toml
# [registry]
# endpoint = "https://github.com/CrackingShells/Hatch-Registry/releases"

hatch package list   # same behavior as before — no registry change yet
```

---

## Issue #11 — Live Round-Trip Test: `_meta` Extension Verbatim Return

### Why this matters

Pre-hackathon architecture analysis (Q1/Q3 in `01-alignment_strategy_v3.md`) confirms the
official registry stores `_meta` as JSONB verbatim. This live test is the **empirical gate**:
if `_meta` is stripped or rejected in practice, Issues #12/#13 need a different design (pivot).

**Unblocks**: Day 3 Issues #12/#13 — retriever rewrite assumes JSONB verbatim return.

### Prerequisites (all confirmed done)

| Item | Status |
|:-----|:-------|
| `mcp-publisher login` credentials | Done (Issue #2, GitHub OAuth, namespace confirmed) |
| Sample `server.json` with `_meta` extension | Derive from Hatch-Schemas PR #29 sample |
| Architecture analysis of JSONB storage | Confirmed — `00-official_mcp_ecosystem_overview_v0.md` |

### `mcp-publisher` CLI Reference

```
mcp-publisher publish --file=./server.json   # publish
mcp-publisher publish --dry-run              # validate schema only, no network write
```

Auth: already cached from `mcp-publisher login` (GitHub OAuth). No additional steps.

### Minimal `server.json` for the Test

Required fields: `$schema`, `name` (reverse-DNS), `version`, and `packages[]` OR `remotes[]`.
`_meta` is free-form JSONB — no constraints enforced by publisher.

Note on PyPI ownership verification: publisher checks for `mcp-name: <server-name>` in the
package README. Use DNS or HTTP namespace verification as fallback if PyPI check blocks.

```
server.json schema:
  $schema    → "https://static.modelcontextprotocol.io/schemas/2025-07-09/server.schema.json"
  name       → "io.github.<namespace>/hatch-roundtrip-test"
  version    → "0.1.0"
  packages[] → [{registry_type: "pypi", identifier: "hatch-roundtrip-test", version: "0.1.0"}]
  _meta["io.crackingshells.hatch"] → v2.0.0 extension block (see alignment strategy §Contract)
```

### Test Procedure

```bash
# 1. Publish
mcp-publisher publish --file=./server.json

# 2. Fetch
curl https://registry.modelcontextprotocol.io/v0/servers/io.github.<namespace>/hatch-roundtrip-test \
  | python -c "import json,sys; d=json.load(sys.stdin); \
               ext = d.get('_meta',{}).get('io.crackingshells.hatch'); \
               print('PASS' if ext else 'FAIL — _meta missing'); \
               print(json.dumps(ext, indent=2))"
```

### Pass / Fail Decision Table

| Outcome | Diagnosis | Action |
|:--------|:----------|:-------|
| `_meta` present, byte-for-byte match | PASS | Day 3 retriever rewrite proceeds as planned |
| `_meta` absent, no publish error | Extension silently stripped | Design side-channel CDN fetch keyed by qualified package name (Decision 1 pivot A) |
| Publish rejected with error | Extension format rejected | Activate sub-registry pivot — self-hosted registry binary with `ENABLE_ANONYMOUS_AUTH` (Decision 1 Option B) |

---

## Artifacts to Preserve

| Artifact | Location | Relevance |
|:---------|:---------|:----------|
| Alignment strategy (Day 3 version) | `01-alignment_strategy_v3.md` | Issues #9, #11, #12, #13 sequencing |
| Registry migration field mapping | `03-registry_migration_scope_v0.md` | Input spec for Issues #12/#13 rewrite |
| Official registry architecture | `00-official_mcp_ecosystem_overview_v0.md` | JSONB storage confirmation, auth methods |

## Open Questions

| # | Question | Blocks |
|:--|:---------|:-------|
| Q1 | Does PyPI ownership verification pass for the test package, or is DNS/HTTP fallback needed? | Issue #11 publish step |
| Q2 | Should `~/.hatch/hatch.toml` be created automatically on first run, or only on explicit `hatch config init`? | Issue #9 UX decision |
| Q3 | For Issue #12: does `GET /v0/servers` cursor pagination require `serverName:version` cursor format or is a plain string accepted? | Issues #12/#13 design |
