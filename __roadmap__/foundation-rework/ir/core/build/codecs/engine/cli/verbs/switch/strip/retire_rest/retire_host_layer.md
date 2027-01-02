# Retire the old host layer

**Goal**: `hatch/mcp_host_config/` is deleted with its tests and fixtures, so only codecs know host field names.
**Pre-conditions**:
- [ ] `retire_envs_packages`, `retire_docs` and `rework_templates` done
**Success Gates**:
- ⬜ `hatch/mcp_host_config/` and `tests/test_data/mcp_adapters/` are gone and the suite passes
- ⬜ No module outside `hatch/codecs/` holds a host's native key names (Inv 3)
**References**: [R01 §Invariants, §Strip boundary](../../../../../../../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — Inv 3, the old host layer row, D4's workaround; [R06 §Culled with the strip, §Probes](../../../../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — PR5, the cull list

## Step 1: Probe which tests only exercise the old layer
**Goal**: The cull list is confirmed before deletion.
**Implementation Logic**:
PR5 for this leaf. Start from R06's list (`tests/regression/mcp/test_field_filtering*.py`, `test_claude_transport_serialization.py`, `test_validation_bugs.py`, `tests/integration/mcp/*`, `tests/unit/mcp/*`, `tests/test_data/mcp_adapters/`) and check it on a throwaway branch with the layer deleted. A test that guards a behavior the codecs keep is named with the guard that covers it now (G1, G4).
**Deliverables**: `__reports__/foundation_rework/06-retire_host_layer_cull_findings_v0.md`
**Consistency Checks**: every test the throwaway run broke is on the list or named with its replacing guard (expected: PASS)
**Commit**: `report(foundation-rework): list the tests of the old host layer`

## Step 2: Delete the layer
**Goal**: The models, field sets, adapters, strategies, host management, backup and reporting of 0.8 are gone.
**Implementation Logic**:
Delete `hatch/mcp_host_config/` (the D4 `sse → http` workaround goes with it), the tests and fixtures on step 1's list; shared helpers such as `tests/test_data_utils.py` are left to `finalize/release_metadata`, since the sibling leaf changes the test tree too. `hatch/files/jsonc.py` stays, already moved, without `replace_top_level_value`, which only the old strategies call (A12).
**Deliverables**: the deleted package, tests and fixtures
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `refactor(mcp): delete the 0.8 host layer`
