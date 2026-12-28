# Release metadata

**Goal**: The package declares only what it uses, describes itself as a cross agent-system configuration tool, and the campaign's done-criteria hold.
**Pre-conditions**:
- [ ] `retire_host_layer` and `retire_registry` done
**Success Gates**:
- ⬜ Runtime dependencies are `pydantic` and `tomli-w` only; `uv build` succeeds
- ⬜ `cs-wobble` and `pip` are out of the dev group and no test uses them
- ⬜ The suite has fewer than 997 tests, and no test carries `@pytest.mark.confirm`
**References**: [R01 §Dependencies](../../../../../../../../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md); [R06 §Decision ledger (Deps, Metadata, Toolchain), §Confirms, §Culled with the strip](../../../../../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — the done-criteria

## Step 1: Declare only what the package uses
**Goal**: Installing Hatch pulls in two dependencies.
**Implementation Logic**:
In `pyproject.toml`: `dependencies` become `pydantic` and `tomli-w` (drop `jsonschema`, `requests`, `packaging`, `docker`, `hatch-validator`); `description` becomes "Cross agent-system configuration tool"; then `uv lock`. A runtime import left of a dropped package fails the suite, which is the check.
**Deliverables**: `pyproject.toml`: `dependencies`, `description`; `uv.lock`
**Consistency Checks**: `uv sync --frozen`, `uv run pytest -q` and `uv build` (expected: PASS)
**Commit**: `build(deps): keep only pydantic and tomli-w at runtime`

## Step 2: Retire Wobble and pip from the dev group
**Goal**: The deprecated test framework and the `pip` only the environment and package tests ran are gone, and the suite meets the campaign's done-criteria.
**Implementation Logic**:
Any surviving test that imports `wobble` is rewritten with plain pytest markers; test helpers nothing imports any more (`tests/test_data_utils.py`, `tests/cli_test_utils.py`) are deleted, and so is `tests/README.md` with any reference to it, a testing guide the repository no longer keeps (Q-010, Q-015; `agent_docs` holds how to run the suite); `cs-wobble` and `pip` (with its comment) leave the dev group; `uv lock`. Then check the done-criteria: `uv run pytest --collect-only -q` counts fewer than 997 tests, and `grep -rn "mark.confirm" tests/` finds nothing.
**Deliverables**: `pyproject.toml`: `[dependency-groups] dev`; `uv.lock`; any rewritten test; `tests/README.md` deleted
**Consistency Checks**: `uv run pytest -q`, fewer than 997 tests collected, and no `mark.confirm`, `wobble` or call to `pip` under `tests/` (expected: PASS)
**Commit**: `build(uv): drop cs-wobble and pip from the dev group`
