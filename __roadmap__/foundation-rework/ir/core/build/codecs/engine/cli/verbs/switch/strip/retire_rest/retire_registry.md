# Retire the package registry

**Goal**: The registry retriever, the registry explorer and the package loader are deleted with their tests, Hatch makes no network call, and the PI knows what the package system left on disk.
**Pre-conditions**:
- [ ] `retire_envs_packages`, `retire_docs` and `rework_templates` done
**Success Gates**:
- ⬜ `registry_retriever.py`, `registry_explorer.py` and `package_loader.py` are gone and the suite passes
- ⬜ No module under `hatch/` imports `requests`
- ⬜ PR4's answer is recorded, with sizes and no values, and Hatch deleted nothing
**References**: [R01 §Strip boundary](../../../../../../../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — on-disk state; [R06 §Probes, §Culled with the strip, §Module and data layout](../../../../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — PR4, PR5, the old backups directory

## Step 1: Probe what the package system left on disk
**Goal**: The README's cleanup note has facts behind it.
**Implementation Logic**:
PR4. Question: which leftovers of the package system are on the PI's machine, and how large are they? Read-only listing with sizes: the registry cache, `environments.json` and the environments directory under `~/.hatch`, conda or mamba environments Hatch created (names matching Hatch's pattern), and `~/.hatch/mcp_host_config_backups/`. Record paths and sizes only, never contents. Decision: the cleanup note `finalize/user_docs` writes; Hatch deletes nothing.
**Deliverables**: `__reports__/foundation_rework/06-registry_leftovers_findings_v0.md`
**Consistency Checks**: the report lists each candidate with its size or its absence (expected: PASS)
**Commit**: `report(foundation-rework): list what the package system left on disk`

## Step 2: Probe which tests only exercise the registry
**Goal**: The cull list is confirmed before deletion.
**Implementation Logic**:
PR5 for this leaf. Start from R06's list (`test_registry_retriever.py`; `test_registry.py` and `test_online_package_loader.py` already went in `retire_envs_packages`) and check it on a throwaway branch with the three modules deleted.
**Deliverables**: `__reports__/foundation_rework/06-retire_registry_cull_findings_v0.md`
**Consistency Checks**: every test the throwaway run broke is on the list (expected: PASS)
**Commit**: `report(foundation-rework): list the tests of the package registry`

## Step 3: Delete the registry client
**Goal**: Hatch no longer reaches the network.
**Implementation Logic**:
Delete `hatch/registry_retriever.py`, `hatch/registry_explorer.py`, `hatch/package_loader.py` and the tests on step 2's list. That no module imports `requests` is a confirm, deliberately not a guard (R06).
**Deliverables**: the deleted modules and tests
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `refactor(registry): delete the package registry client`
