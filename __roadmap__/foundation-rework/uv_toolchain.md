# uv toolchain

**Goal**: Contributors, CI and every later leaf install and run Hatch with uv from a lock file, and the tests can mark confirms and oracle guards.
**Pre-conditions**:
- [ ] The PI acked the roadmap
- [ ] `uv --version` works on the machine
**Success Gates**:
- ✅ `uv sync --frozen && uv run pytest` passes with the current 997 tests (baseline amended from 683 by A1; U1 checkpoint at 16b440f: 971 passed, 26 skipped)
- ✅ `uv.lock` stays consistent with `pyproject.toml` across a release bump (answer of step 1 applied)
- ✅ CI's test and build jobs run on `astral-sh/setup-uv`; no doc or workflow tells a contributor to use conda or mamba
- ✅ The `confirm` and `oracle` pytest markers are registered, and Hypothesis is in the dev group
**References**: [R01 §Strip boundary and toolchain](../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — the uv pivot and its per-worktree `.venv`; [R06 §Test design](../../__reports__/future_direction/05-roadmap_design_v1.md) — the markers and Hypothesis

## Step 1: Probe the lock across a release bump
**Goal**: Answer whether a semantic-release bump leaves `uv.lock` stale, before the lock is committed.
**Implementation Logic**:
Question: the release job's `@artessan-devs/sr-uv-plugin` writes the new version into `pyproject.toml`, and `@semantic-release/git` commits only `CHANGELOG.md` and `pyproject.toml` (`.releaserc.json`). `uv.lock` records the root package's version. Does the bump commit leave a lock that `uv sync --locked` rejects, and does `uv sync --frozen` mind?

Method: read the plugin's documentation and source for what it writes; in a scratch copy of the repository, run `uv lock`, change the version as the plugin does, then run `uv sync --locked` and `uv sync --frozen`. Nothing is pushed and no release command runs.

Decision it feeds: either add `uv.lock` to the git assets with a step that runs `uv lock` after the bump (a release-machinery change, so it lands with U1's Reviewed PR), or have CI and leaves use `--frozen` and accept the lag. Record the answer and the choice in `__reports__/foundation_rework/01-uv_lock_probe_findings_v0.md`. The scratch copy is deleted.
**Deliverables**: `__reports__/foundation_rework/01-uv_lock_probe_findings_v0.md` (question, method, answer, decision); the U1 merge lists it in `__reports__/foundation_rework/README.md`
**Consistency Checks**: the report states one answer and one decision, and `git status` shows no other change (expected: PASS)
**Commit**: `report(foundation-rework): settle uv.lock across release bumps`

## Step 2: Lock the dependencies and register the markers
**Goal**: `uv sync --frozen` gives every worktree the same environment, with the test markers and Hypothesis in place.
**Implementation Logic**:
In `pyproject.toml`, move the `dev` extra to a PEP 735 `[dependency-groups] dev` (keep `cs-wobble` for now: the old tests import it until the strip), add `hypothesis`, and leave the `docs` extra as Read the Docs installs it. Under `[tool.pytest.ini_options]` register two markers: `confirm` ("checks one step; delete or promote before the leaf closes") and `oracle` ("differential against a frozen Lean model; needs lake"). Generate `uv.lock`. If step 1 chose the release-asset route, add `uv.lock` to `.releaserc.json`'s git assets and the `uv lock` step to the release job.

`build` releases nothing, so U1 cuts no version.
**Deliverables**: `pyproject.toml` (`[dependency-groups].dev`, `markers`); `uv.lock`; `.releaserc.json` only if step 1 says so
**Consistency Checks**: `uv sync --frozen && uv run pytest -q` passes; `uv run pytest --markers` lists `confirm` and `oracle` (expected: PASS)
**Commit**: `build(uv): lock dependencies and register test markers`

## Step 3: Run CI on uv
**Goal**: CI tests and builds with the same lock the leaves use.
**Implementation Logic**:
In `.github/workflows/publish.yml`, replace the `pip install` steps of the tests job with `astral-sh/setup-uv` (pinned by commit SHA, like every other action in the file), `uv sync --frozen` and `uv run pytest`; the build job runs `uv build`. Add `-m "not oracle"` with a comment naming the reason (CI has no `lake`; O guards run locally, PI 2026-12-18). Nothing else in the workflow changes: the release and publish logic stays as it is, apart from step 1's lock step if chosen.

A workflow change is release machinery: it lands through U1's Reviewed PR, which is where its first CI run is seen.
**Deliverables**: `.github/workflows/publish.yml` (tests job, build job)
**Consistency Checks**: `uv build` succeeds locally; the workflow parses (`uv run python -c "import yaml,sys; yaml.safe_load(open('.github/workflows/publish.yml'))"` or `actionlint` if installed) (expected: PASS)
**Commit**: `ci(uv): test and build with uv from the lock`

## Step 4: Set up contributors on uv
**Goal**: A new contributor sets up Hatch with uv, and no page tells them to use conda.
**Implementation Logic**:
Rewrite the setup part of `docs/articles/devs/development_processes/developer_onboarding.md` for uv (`uv sync`, `uv run pytest`, worktrees each with their own `.venv`). Leave the user-facing pages about Hatch's Python environments alone: they describe the feature being removed, and `retire_docs` deletes them. The `forHatch-dev` conda environment is not deleted: that is the PI's call (the memory `hatch-dev-env` is rewritten by the coordinator after this leaf).
**Deliverables**: `docs/articles/devs/development_processes/developer_onboarding.md` (Prerequisites, setup)
**Consistency Checks**: `uv run mkdocs build --strict` succeeds if the docs extra installs, else the page renders in a Markdown preview with no broken link (expected: PASS)
**Commit**: `docs(devs): set up the development environment with uv`
