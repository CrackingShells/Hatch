# Fix Offline Registry

## Context
Standalone bug-fix on branch `fix/offline-registry-retriever`. When offline with no local cache, `RegistryRetriever.get_registry()` raises an exception that kills `HatchEnvironmentManager.__init__()`, crashing all `hatch` commands including those that don't need the registry. Produces an offline-safe `REGISTRY_UNAVAILABLE` sentinel and a single consumer guard. Reference: `__reports__/offline_registry/00-architecture_analysis_v0.md`.

## Reference Documents
- [R01 Architecture Analysis](../../__reports__/offline_registry/00-architecture_analysis_v0.md) — Full consumer audit, contracts, invariants, risk register

## Goal
All `hatch` commands survive offline use; registry-dependent operations degrade gracefully with clear user-facing messages.

## Pre-conditions
- [ ] Branch `fix/offline-registry-retriever` exists and is the current branch
- [ ] Architecture report `__reports__/offline_registry/00-architecture_analysis_v0.md` reviewed and approved
- [ ] `pytest tests/test_registry_retriever.py` currently passes (baseline)

## Success Gates
- ✅ `pytest tests/test_registry_retriever.py -k "offline"` — 2 new regression tests pass [run]
- ✅ `pytest tests/test_registry_retriever.py` — full suite passes, no regressions [run]
- ✅ `REGISTRY_UNAVAILABLE` constant exported from `hatch/registry_retriever.py` [static]
- ✅ `hatch mcp list servers` succeeds offline with no local cache (no traceback) [behavioral]
- ✅ `hatch mcp add server some-pkg` offline fails with "registry is unavailable" message, not a traceback [behavioral]

## Gotchas
- `REGISTRY_UNAVAILABLE` must **never** be written to disk — the early `return` in the inner `except` block bypasses `_write_local_cache()`, `_registry_cache` update, and `_save_last_fetch_time()`; test explicitly asserts `registry_cache_path` does not exist after the call
- `RegistryAccessorFactory.create_accessor_for_data(REGISTRY_UNAVAILABLE)` returns `None` (chain-of-responsibility, no match) — confirmed safe; `RegistryService.is_loaded()` → False
- The consumer guard lives exclusively in `_resolve_and_load_package()` remote branch — the local-path branch is untouched

## Status
```mermaid
graph TD
    fix_offline_registry[Fix Offline Registry]:::done
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `fix_offline_registry.md` | 📄 Leaf Task | ✅ Done |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
