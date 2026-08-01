# Offline Registry — Architecture Analysis (v0)

Date: 2026-04-19

---

## Executive Summary

| Field | Detail |
|---|---|
| **Problem** | Any offline invocation of `hatch` crashes with an unhandled exception because `registry_retriever.py` raises when no network and no cache exist |
| **Proposed change** | Return a well-typed sentinel `REGISTRY_UNAVAILABLE` instead of raising; guard the single call-site that would misinterpret it; prevent the sentinel from being persisted to disk |
| **Non-goals** | Partial caching strategies, offline package installation, TTL/staleness policy changes |
| **Biggest risks** | Persisting sentinel to disk (cache corruption); `RegistryService` ctor raising on sentinel; stale cache silently substituted when user expects fresh data |
| **Validation approach** | 2 new regression tests + manual smoke (`hatch mcp list servers` offline, `hatch mcp add` offline) |

---

## Current State

```mermaid
flowchart TD
    CLI["hatch CLI"] --> EM["HatchEnvironmentManager.__init__()"]
    EM --> RR["RegistryRetriever.get_registry()"]
    RR -->|"cache valid"| MEM["in-memory cache"]
    RR -->|"cache outdated"| FILE["local file cache"]
    RR -->|"cache missing/stale"| REMOTE["_fetch_remote_registry()"]
    REMOTE -->|"_registry_exists() → False (offline)"| EX["🔴 raise Exception\n'No valid registry found'"]
    REMOTE -->|"fetch success"| DATA["registry data"]
    EX -->|"inner except: cache exists?"| FALLBACK["load stale cache"]
    EX -->|"inner except: no cache"| RAISE["🔴 raise e → propagates\nthrough EM.__init__() → CLI crash"]
```

---

## Proposed State

```mermaid
flowchart TD
    CLI["hatch CLI"] --> EM["HatchEnvironmentManager.__init__()"]
    EM --> RR["RegistryRetriever.get_registry()"]
    RR -->|"cache valid"| MEM["in-memory cache ✅"]
    RR -->|"cache outdated"| FILE["local file cache ✅"]
    RR -->|"cache missing/stale"| REMOTE["_fetch_remote_registry()"]
    REMOTE -->|"fetch success"| DATA["registry data ✅"]
    REMOTE -->|"offline, cache exists"| STALE["load stale cache + WARNING ✅"]
    REMOTE -->|"offline, no cache"| SENTINEL["return REGISTRY_UNAVAILABLE\n+ WARNING ✅  (never raises)"]
    SENTINEL -->|"never written to disk"| SKIP["skip _write_local_cache()"]
    DATA --> EM2["EM stores registry_data"]
    STALE --> EM2
    SENTINEL --> EM2
    EM2 --> RS["RegistryService(registry_data)"]
    EM2 --> DO["DependencyOrchestrator(registry_data)"]
    DO -->|"remote pkg install attempt"| GUARD["status == unavailable?\n→ DependencyInstallationError\n(clear message) ✅"]
    DO -->|"local pkg"| LOCAL["local path branch\n(unaffected) ✅"]
```

---

## Key Flows

### Flow A — Offline, no cache (previously crashing, now graceful)

```mermaid
sequenceDiagram
    participant U as User
    participant CLI
    participant EM as EnvManager
    participant RR as RegistryRetriever

    U->>CLI: hatch mcp list servers
    CLI->>EM: HatchEnvironmentManager()
    EM->>RR: get_registry()
    RR->>RR: _registry_exists(today) → False (offline)
    RR->>RR: _registry_exists(yesterday) → False (offline)
    RR->>RR: raise "No valid registry found"
    Note over RR: caught by inner except
    RR->>RR: registry_cache_path.exists()? → False
    RR-->>EM: return REGISTRY_UNAVAILABLE + WARNING log
    EM->>EM: RegistryService(REGISTRY_UNAVAILABLE) → accessor=None, ok
    EM-->>CLI: init succeeds ✅
    CLI-->>U: [] (empty list)
```

### Flow B — Offline, stale cache (was already working, clarified messaging)

```mermaid
sequenceDiagram
    participant U as User
    participant RR as RegistryRetriever

    U->>RR: get_registry()
    RR->>RR: is_cache_outdated() → True (from yesterday)
    RR->>RR: _fetch_remote_registry() → raises (offline)
    Note over RR: caught by inner except
    RR->>RR: registry_cache_path.exists()? → True
    RR-->>U: stale registry data + WARNING "offline, using cache"
```

### Flow C — Offline, attempt remote install (guard fires)

```mermaid
sequenceDiagram
    participant U as User
    participant DO as DependencyOrchestrator

    U->>DO: install("some-pkg")
    DO->>DO: _resolve_and_load_package("some-pkg")
    DO->>DO: path.exists()? → False (remote pkg)
    DO->>DO: registry_data.get("status") == "unavailable"?
    DO-->>U: DependencyInstallationError:\n"registry unavailable — connect to internet"
```

### Flow D — Offline, local package install (unaffected)

```mermaid
sequenceDiagram
    participant U as User
    participant DO as DependencyOrchestrator

    U->>DO: install("./my-local-pkg")
    DO->>DO: _resolve_and_load_package("./my-local-pkg")
    DO->>DO: path.exists()? → True (local pkg)
    DO->>DO: load_package_metadata(path) ✅
    Note over DO: guard never reached
    DO-->>U: install proceeds normally ✅
```

---

## Contracts & Invariants

### `REGISTRY_UNAVAILABLE` sentinel

```python
# registry_retriever.py — module-level constant
REGISTRY_UNAVAILABLE: Dict[str, Any] = {
    "status": "unavailable",
    "repositories": [],
}
```

**Invariants:**
- `REGISTRY_UNAVAILABLE` is a module-level constant — never mutated
- `REGISTRY_UNAVAILABLE` is **never written to disk** via `_write_local_cache()`
- `REGISTRY_UNAVAILABLE` is **never stored in the in-memory cache** (`_registry_cache`)
- `REGISTRY_UNAVAILABLE` is **never written to the `.last_fetch_time` timestamp file**
- The sentinel is returned by `get_registry()` as an **early return** — no cache side-effects

### `get_registry()` — updated contract

| Scenario | Return | Side-effect |
|---|---|---|
| In-memory cache valid | Real registry dict | None |
| File cache fresh | Real registry dict | Updates in-memory cache |
| Fetch success | Real registry dict | Writes file cache, updates in-memory cache + timestamp |
| Fetch fails, stale cache exists | Stale real registry dict + WARNING | Writes stale to file cache (harmless re-write), updates in-memory |
| Fetch fails, no cache (offline) | `REGISTRY_UNAVAILABLE` + WARNING | **None** — no disk write, no in-memory cache, no timestamp |
| Simulation mode failure | Raises `Exception` | (unchanged behaviour) |

**Invariant**: `get_registry()` only raises for `simulation_mode=True` failures. In online mode, it always returns a dict.

### Status-check contract for consumers

```
if registry_data.get("status") == "unavailable":
    # registry is not available — only local package paths are functional
```

| Consumer | Guard required? | What happens without guard |
|---|---|---|
| `DependencyOrchestrator._resolve_and_load_package()` **remote branch** | **YES** | `RegistryService.package_exists()` returns False → wrong error message |
| `DependencyOrchestrator._resolve_and_load_package()` **local branch** | No | Takes local path — never consults registry |
| `DependencyOrchestrator._get_install_ready_hatch_dependencies()` | No | Empty `repositories` → dep graph finds no hatch deps → returns `[]` |
| `HatchInstaller(registry_data)` → `HatchPackageValidator` | No | Validator receives empty registry → schema checks still run, cross-registry dep checks yield no results |
| `cli_system.handle_validate()` | No | `hatch validate ./pkg` still validates structure/schema; dep resolution against empty registry is acceptable degradation |
| `RegistryService.__init__()` | No | `RegistryAccessorFactory.create_accessor_for_data()` returns `None` (chain of responsibility, no match → `None`); `is_loaded()` → False; all lookups return False/None |
| `environment_manager.refresh_registry()` | No | Propagates sentinel; downstream services updated; no crash |

---

## Alternatives Considered

| Option | Description | Why rejected |
|---|---|---|
| **A — Raise + user docs** | Document "run once while online" | Fails the hard UX constraint: offline users can't use hatch at all |
| **B — Bundle a static fallback registry** | Ship a minimal JSON inside the package | Adds maintenance burden; registry diverges from bundled file; gives false sense of real data |
| **C — `is_available` flag on retriever** | Boolean flag; callers inspect `retriever.is_available` | Sentinel key in dict is self-describing and travels with the data; flag requires callers to have a `retriever` reference |
| **D — Return `None` on failure** | Callers check `if registry_data is None` | `None` is ambiguous with "not yet loaded"; multiple `None`-checks needed; type signature widens to `Optional[Dict]` everywhere |
| **E — Sentinel key in dict (chosen)** | `{"status": "unavailable", "repositories": []}` | Self-describing; structurally valid (empty list is a no-op for all `.get("repositories", [])` patterns); single guard point at the only call-site that misinterprets it |

---

## Risks & Mitigations

| Risk | Severity | Mitigation |
|---|---|---|
| Sentinel persisted to disk | HIGH | Early `return REGISTRY_UNAVAILABLE` before `_write_local_cache()` — verified by test |
| `RegistryService` ctor raises on sentinel | MEDIUM | `RegistryAccessorFactory.create_accessor_for_data()` returns `None` (chain-of-responsibility, no match); confirmed by reading `registry_accessor_base.py:217` |
| Stale cache used silently after coming online | LOW | Existing `is_cache_outdated()` date-boundary check forces a refresh next day; acceptable tradeoff |
| Local pkg with registry-declared deps fails with confusing "not in registry" | LOW | Acceptable degradation; dep graph builder returns empty list when registry has no repos; follow-on work can add a status-aware message there |
| `refresh_registry()` propagates sentinel on forced refresh while offline | LOW | No crash; downstream services receive updated sentinel; correct behavior |

---

## Summary of File Changes

| File | Lines changed | Description |
|---|---|---|
| `hatch/registry_retriever.py` | +6 / ~5 | Add `REGISTRY_UNAVAILABLE` constant; replace `raise e` in no-cache branch with `return REGISTRY_UNAVAILABLE`; add `_clear_registry_status()` in except; downgrade ERROR→WARNING in `_fetch_remote_registry()` |
| `hatch/installers/dependency_installation_orchestrator.py` | +5 | Guard at entry of remote-package branch in `_resolve_and_load_package()` |
| `tests/test_registry_retriever.py` | +30 | 2 regression tests: offline-no-cache and offline-stale-cache |
