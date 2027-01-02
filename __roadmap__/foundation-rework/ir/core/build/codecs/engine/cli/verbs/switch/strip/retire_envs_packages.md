# Retire environments and packages

**Goal**: The environment manager, the installers, the Python environment manager and the template generator are deleted with their tests.
**Pre-conditions**:
- [ ] `switch` done
**Success Gates**:
- ⬜ `environment_manager.py`, `python_environment_manager.py`, `installers/` and `template_generator.py` are gone and the suite passes
- ⬜ Nothing under `hatch/` imports `hatch.environment_manager`
**References**: [R01 §Strip boundary](../../../../../../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md); [R06 §The tree, §Culled with the strip, §Probes](../../../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — PR5, the cull list; `hatch/mcp_host_config/host_management.py` — `preview_sync` and `sync_configurations` import the environment manager lazily

## Step 1: Probe which tests only exercise the stack
**Goal**: The cull list is confirmed before deletion.
**Implementation Logic**:
PR5 for this leaf. Start from R06's list (`test_env_manip.py`, `test_python_environment_manager.py`, the `test_*installer*.py` files, `test_dependency_orchestrator_consent.py`, `run_environment_tests.py`, `tests/test_data/packages/`; and `test_registry.py` and `test_online_package_loader.py`, which import the installers and the environment manager, so they break here, not at L11; R06 also lists `test_non_tty_integration.py`, already deleted in the U1 interlude, A3) and check it the same way as `switch`: delete the stack on a throwaway branch, run the suite, read each failure. Include the tests of `host_management`'s environment sync. Decision: the deletions of steps 2 and 3.
**Deliverables**: `__reports__/foundation_rework/05-retire_envs_packages_cull_findings_v0.md`
**Consistency Checks**: every test the throwaway run broke is on the list or named with the guard that replaces it (expected: PASS)
**Commit**: `report(foundation-rework): list the tests of the environment stack`

## Step 2: Cut environment sync from the old host layer
**Goal**: The old host layer no longer reaches the environment manager, so the stack can go before the layer itself.
**Implementation Logic**:
In `hatch/mcp_host_config/host_management.py`, delete `sync_environment_to_hosts` and the environment branches of `preview_sync` and `sync_configurations` (the lazy `from hatch.environment_manager import HatchEnvironmentManager`), with the tests step 1 lists for them. The layer itself goes in `retire_host_layer`.
**Deliverables**: `hatch/mcp_host_config/host_management.py`: `preview_sync`, `sync_configurations` without environment sources
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `refactor(mcp): drop environment sync from the old host layer`

## Step 3: Delete the stack
**Goal**: The environment and package code and its tests are gone.
**Implementation Logic**:
Delete `hatch/environment_manager.py`, `hatch/python_environment_manager.py`, `hatch/installers/`, `hatch/template_generator.py`, and the tests and test data on step 1's list.
**Deliverables**: the deleted modules and tests
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `refactor(envs): delete the environment and package stack`
