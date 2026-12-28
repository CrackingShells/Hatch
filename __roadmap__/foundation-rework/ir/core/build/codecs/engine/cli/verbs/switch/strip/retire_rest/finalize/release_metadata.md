# Release metadata

**Goal**: The package declares only what it uses, ships only `hatch`, describes itself as a cross agent-system configuration tool, and the campaign's done-criteria hold.
**Pre-conditions**:
- [ ] `retire_host_layer` and `retire_registry` done
**Success Gates**:
- ⬜ Runtime dependencies are `pydantic` and `tomli-w` only; `uv build` succeeds
- ⬜ The wheel holds only `hatch/` and its `.dist-info`, and job `publish-test` of `.github/workflows/publish.yml` fails on a wheel that holds anything else
- ⬜ `cs-wobble` and `pip` are out of the dev group and no test uses them
- ⬜ The suite has fewer than 997 tests, and no test carries `@pytest.mark.confirm`
**References**: [R01 §Dependencies](../../../../../../../../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md); [R06 §Decision ledger (Deps, Metadata, Toolchain), §Confirms, §Culled with the strip](../../../../../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — the done-criteria; Q-013 (PI 2026-12-27, `__threads__/foundation-rework/QUESTIONS.md`) — no tests in the wheel

## Step 1: Declare only what the package uses
**Goal**: Installing Hatch pulls in two dependencies.
**Implementation Logic**:
In `pyproject.toml`: `dependencies` become `pydantic>=2.12.5`, the oldest version the IR types were run on (2.14.4 too), and `tomli-w` (drop `jsonschema`, `requests`, `packaging`, `docker`, `hatch-validator`); `description` becomes "Cross agent-system configuration tool"; then `uv lock`. A runtime import left of a dropped package fails the suite, which is the check.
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

## Step 3: Ship only hatch in the wheel
**Goal**: Installing Hatch puts no `tests` package in the user's site-packages, and a release that would is stopped before PyPI.
**Implementation Logic**:
In `pyproject.toml`, `[tool.setuptools.packages.find]` gets `include = ["hatch*"]` beside `where`. In `.github/workflows/publish.yml`, job `publish-test`, step "Test the wheel in a clean environment", a first line before `uv venv` lists the wheel's top-level names and fails unless `hatch` is the only one beside its metadata:

`test "$(unzip -Z1 "$GITHUB_WORKSPACE"/dist/*.whl | cut -d/ -f1 | grep -v '^hatch_xclam-.*\.dist-info$' | sort -u)" = hatch`

`publish-pypi` needs that job, so a failure uploads nothing; the tag already exists by then, so the same line is run locally here first. It checks the wheel only: the source distribution may still carry tests, which are not installed from it. It is a workflow check, not a fifteenth guard.
**Deliverables**: `pyproject.toml`: `[tool.setuptools.packages.find] include`; `.github/workflows/publish.yml`: job `publish-test`
**Consistency Checks**: with an empty `dist/`, `uv build`, then the line above with `GITHUB_WORKSPACE=$PWD`: FAIL before the `include`, PASS after it; `uv sync --frozen` and `uv run pytest -q`; the workflow parses (`actionlint` if installed) (expected: PASS)
**Commit**: `build(wheel): ship only the hatch package`
