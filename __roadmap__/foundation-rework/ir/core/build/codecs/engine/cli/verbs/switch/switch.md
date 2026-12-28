# Switch the entry point

**Goal**: `hatch` serves the verbs over places, the old CLI modules are gone, and host-to-host copy keeps working across the change.
**Pre-conditions**:
- [ ] U4 landed (`main` serves the old commands and holds the new CLI beside them)
**Success Gates**:
- ⬜ `uv run hatch --help` prints R02's surface and no old command
- ⬜ Every G3 row passes through the `hatch` entry point, the copy rows as `apply A --to B`
- ⬜ `hatch/__init__.py` and `hatch/cli/__init__.py` import no old CLI module, and `hatch/__init__.py` imports neither the environment manager, the package loader, the registry nor the template generator
- ⬜ The switch commit is the campaign's only breaking marker
**References**: [R01 §Strip boundary](../../../../../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md); [R02 decision 1](../../../../../../../../../../__reports__/future_direction/02-cli_surface_study_v1.md) — `apply HOST --to HOSTS` is today's `mcp sync --from-host --to-host`; [R06 §The tree, §Culled with the strip, §Probes](../../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — the import order, the switch cull list, PR5

## Step 1: Probe which tests only exercise the old CLI
**Goal**: The tests that go with the old CLI are known before anything is deleted.
**Implementation Logic**:
PR5 for this leaf. Question: which tests exercise only `hatch/cli/cli_*.py`, `hatch/cli_hatch.py` or the old `hatch.cli.__main__` handlers? Start from R06's list (`tests/integration/cli/test_cli_reporter_integration.py`, `test_mcp_sync_detailed.py`, `tests/regression/cli/*`, and `tests/test_cli_version.py`, which imports `hatch.cli_hatch` and whose `--version` output G3's `version` row guards now, A4) and check it: on a throwaway branch, delete the old CLI modules and point the entry point at the frame, run the suite, and read each failing test's imports. A test that also guards a behavior the new CLI keeps is named, with the guard that covers it now. Decision: the cull list of steps 3 and 4.
**Deliverables**: `__reports__/foundation_rework/04-switch_cull_findings_v0.md`
**Consistency Checks**: every test the throwaway run broke is on the cull list or named with the guard that replaces it (expected: PASS)
**Commit**: `report(foundation-rework): list the tests of the old CLI`

## Step 2: Point the copy rows at apply
**Goal**: The inception-era copy is guarded in its new spelling before the old one goes.
**Implementation Logic**:
In `tests/guards/test_g3_cli_workflow.py`, the `COPY_ROWS` of `host_copy_guard` run `apply SOURCE --to TARGET` through `hatch.cli.frame.main` instead of `mcp sync --from-host --to-host`: the rows' `argv` changes, and `test_host_copy` imports the frame's `main` and drops `old_cli_state`. That fixture is deleted: it only let the old CLI start offline. The two comments that describe the old code (why the sources omit `type`, and "a key today's Hatch does not model") say what holds now. The rows' files do not change, which is the point.
**Deliverables**: `tests/guards/test_g3_cli_workflow.py`: `COPY_ROWS`, `test_host_copy`; `old_cli_state` deleted
**Consistency Checks**: `uv run pytest tests/guards/test_g3_cli_workflow.py` (expected: PASS)
**Commit**: `test(cli): retarget the copy guard to apply`

## Step 3: Serve the new CLI
**Goal**: The `hatch` command is the verbs-over-places CLI.
**Implementation Logic**:
`hatch/cli/__main__.py` delegates `main` to `hatch.cli.frame.main`; `hatch/cli/__init__.py` drops its eager re-export of `hatch.cli.cli_utils` and keeps only `main(argv=None)`, imported lazily; `hatch/__init__.py` exports the version only. G3's tests now pass `hatch.cli.main` to `run_cli` of `tests/guards/cli.py`, so every row exercises the entry point. The tests on step 1's cull list that drive the old entry point are deleted in this commit: they test the removed commands. The commit body names the removed commands and their replacements (`mcp sync --from-host --to-host` → `apply A --to B`, `env` and `package` → profiles) and ends with a `BREAKING CHANGE:` footer, which makes 0.9.0.
**Deliverables**: `hatch/cli/__main__.py`: `main`; `hatch/cli/__init__.py`: `main`; `hatch/__init__.py`; the deleted tests of step 1's list
**Consistency Checks**: `uv run pytest -q` and `uv run hatch --help` (expected: PASS)
**Commit**: `feat(cli)!: serve the verbs-over-places CLI`

## Step 4: Delete the old CLI modules
**Goal**: No module of the old CLI is left, so nothing imports the environment stack.
**Implementation Logic**:
Delete `hatch/cli/cli_env.py`, `cli_mcp.py`, `cli_package.py`, `cli_system.py`, `cli_utils.py` and `hatch/cli_hatch.py` (step 3 already removed the last import of `cli_utils`), and the remaining tests of step 1's list that import them. `tests/cli_test_utils.py` goes if nothing left uses it.
**Deliverables**: the deleted modules; `hatch/cli/` holding `__init__.py`, `__main__.py`, `frame.py`, `render.py`, `verbs/`
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `refactor(cli): delete the old command modules`
