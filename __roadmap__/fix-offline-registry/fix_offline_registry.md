# Fix Offline Registry

**Goal**: Make all `hatch` commands survive offline use by returning a typed sentinel instead of raising when the registry is unavailable.
**Pre-conditions**:
- [ ] Branch `fix/offline-registry-retriever` is active
- [ ] Architecture report `__reports__/offline_registry/00-architecture_analysis_v0.md` reviewed
- [ ] `pytest tests/test_registry_retriever.py` passes (clean baseline)
**Success Gates**:
- ✅ `pytest tests/test_registry_retriever.py -k "offline"` passes (2 new tests)
- ✅ `pytest tests/test_registry_retriever.py` full suite, no regressions
- ✅ `REGISTRY_UNAVAILABLE` importable from `hatch.registry_retriever`
- ✅ Offline smoke: `hatch mcp list servers` succeeds with no traceback
- ✅ Offline smoke: `hatch mcp add server x` fails with "registry is unavailable", no traceback
**References**: [R01 Architecture Analysis](../../__reports__/offline_registry/00-architecture_analysis_v0.md) — consumer audit, contracts, invariants, sentinel design

---

## Step 1: Write failing regression tests

**Goal**: Pin expected offline behaviour with two failing tests before touching production code.

**Implementation Logic**:
Add two methods inside `RegistryRetrieverTests` in `tests/test_registry_retriever.py`, both decorated with `@regression_test`.

Test A — `test_offline_no_cache_returns_unavailable_sentinel`: Create `RegistryRetriever(local_cache_dir=self.cache_dir, simulation_mode=False)`. Patch `_registry_exists` to always return `False`. Call `get_registry()`. Assert result equals `REGISTRY_UNAVAILABLE` (imported from `hatch.registry_retriever`). Assert `retriever.registry_cache_path.exists()` is False (sentinel must not be persisted). Currently fails: `get_registry()` raises because no cache + offline.

Test B — `test_offline_stale_cache_returns_stale_data_not_sentinel`: Pre-populate `cache_dir/registry/hatch_packages_registry.json` with a known stale dict. Create retriever. Patch `_registry_exists` → False and `is_cache_outdated` → True. Call `get_registry()`. Assert `result.get("status") != "unavailable"` and repositories match the stale dict. This covers the existing working stale-cache path and pins the invariant.

**Deliverables**: `tests/test_registry_retriever.py` — methods `test_offline_no_cache_returns_unavailable_sentinel`, `test_offline_stale_cache_returns_stale_data_not_sentinel`
**Consistency Checks**: `pytest tests/test_registry_retriever.py -k "test_offline_no_cache" -v` (expected: FAIL)
**Commit**: `test(registry): add offline regression tests for no-cache and stale-cache scenarios`

---

## Step 2: Add `REGISTRY_UNAVAILABLE` sentinel and fix `get_registry()`

**Goal**: Make Test A pass by returning the sentinel on offline-no-cache with an early return that bypasses all cache side-effects.

**Implementation Logic**:
Three co-located changes in `hatch/registry_retriever.py`.

Change 2a — module-level constant after imports, before class: `REGISTRY_UNAVAILABLE: Dict[str, Any] = {"status": "unavailable", "repositories": []}`. Export at module level so tests and future consumers can import it directly.

Change 2b — inner except block in `get_registry()` (the `else: raise e` path): Replace with `_clear_registry_status()` call (spinner was printed before the failed fetch and never cleared) plus an early `return REGISTRY_UNAVAILABLE`. The early return is the critical invariant — it bypasses `_write_local_cache()`, `_registry_cache` update, and `_save_last_fetch_time()`, so the sentinel is never persisted anywhere. Also improve the stale-cache warning to "Registry unreachable (offline?) — falling back to cached registry (may be stale)." for clarity.

Change 2c — `_fetch_remote_registry()`: Downgrade the `self.logger.error(f"Yesterday's registry ... also not found, cannot proceed")` to `self.logger.warning(...)` with a message mentioning offline possibility. WHY: this is a normal offline condition, not a program error. The `raise` still propagates to trigger the `get_registry()` fallback.

**Deliverables**: `hatch/registry_retriever.py` — `REGISTRY_UNAVAILABLE` constant, modified `get_registry()` inner except block, modified `_fetch_remote_registry()` log level
**Consistency Checks**: `pytest tests/test_registry_retriever.py -k "offline" -v` (expected: PASS)
**Commit**: `fix(registry): return REGISTRY_UNAVAILABLE sentinel when offline with no cache`

---

## Step 3: Add consumer guard in dependency orchestrator

**Goal**: Ensure remote-package install attempts produce a clear actionable error when `REGISTRY_UNAVAILABLE` propagates downstream, instead of the misleading "package does not exist in registry".

**Implementation Logic**:
In `hatch/installers/dependency_installation_orchestrator.py`, inside `_resolve_and_load_package()`, at the top of the `else` branch (remote package path, after the `if path.exists() and path.is_dir():` local-package branch):

Add: `if self.registry_data.get("status") == "unavailable": raise DependencyInstallationError(f"Cannot install '{package_path_or_name}': registry is unavailable. Connect to the internet and retry, or use a local package path.")`

WHY this is the only guard needed: Without it, `RegistryService.package_exists()` returns False (accessor=None since factory chain returns None for unknown schema), giving the user a misleading "package not found" error. No other consumer needs a guard: `RegistryService` constructor is safe (factory returns None, no raise); `_get_install_ready_hatch_dependencies()` with `repositories: []` returns empty dep list (correct); `HatchPackageValidator` with empty registry validates schema but skips cross-registry dep checks (acceptable degradation). The local-path branch is entirely untouched.

**Deliverables**: `hatch/installers/dependency_installation_orchestrator.py` — modified `_resolve_and_load_package()` remote branch with status guard
**Consistency Checks**: `pytest tests/test_registry_retriever.py` (expected: PASS)
**Commit**: `fix(installer): guard remote install against unavailable registry sentinel`

---

## Step 4: Full verification

**Goal**: Confirm no regressions across all related test suites and validate offline behaviour.

**Implementation Logic**:
Run the two directly affected test suites. Then confirm the disk-persistence invariant: after running the offline test, `~/.hatch/registry/hatch_packages_registry.json` must not contain `"status": "unavailable"` — the sentinel was never written there. If network can be simulated, manual smoke: delete `~/.hatch/registry/hatch_packages_registry.json`, disable network, run `hatch mcp list servers` (expect: exits 0, empty list, WARNING in logs), then `hatch mcp add server fake-pkg` (expect: exits non-0 with "registry is unavailable" message, no traceback).

**Deliverables**: No source files modified — verification step only
**Consistency Checks**: `pytest tests/test_registry_retriever.py tests/test_online_package_loader.py -v` (expected: PASS)
**Commit**: `chore(registry): verify offline registry fix no regressions`
