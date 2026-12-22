# WORKLOG — foundation-rework cycle-000

## Decision record

First cycle of the topic (no prior HANDOFF; INBOX and QUESTIONS empty; `umbod diff` has no
prior snapshot). Pre-run sync: `CrackingShells/main` has no commit missing from `umbod-main`;
draft PR #59 (`umbod-main` → `main`) CI green (title, tests, commits), so no CI fix comes first.

Plan, per INTENT ("one roadmap level per cycle, never crossing a checkpoint unit"): this cycle
is **L1 = checkpoint unit U1** — leaves `uv_toolchain` and `oracle_probe`, siblings sharing no
file. Because L1 is U1's only level, this cycle also runs the U1 checkpoint (full suite under
uv, unit gates) and records it in the HANDOFF; U1's consolidation interlude is the next cycle.

Execution shape: two implementers in parallel, each in its own worktree
(`/Users/hacker/Documents/tmp/claude-worktrees/Hatch/<leaf>`, branch `task/<leaf>` from
`topic/foundation-rework`); each paired with its own read-only verifier before merge; at the
level merge, lens verifiers sized to a two-leaf level (harmonization + sustainability in one,
scalability + efficiency in one); then umbod's drift verifier. Coordinator records statuses
with `dirtree-rdm`, lists the level's reports in `__reports__/foundation_rework/README.md`,
gives back worktrees and branches at merge.

Tooling notes: `dirtree-rdm` is not on PATH; it is run through the managing-roadmaps skill's
`scripts/dirtree-rdm.sh` via a session-local shim. Running `lake --version` at the repo root
made elan download its default toolchain (Lean 4.37.1); the frozen projects pin 4.36.0, which
was already installed.

## Work executed

### uv_toolchain (merged, 13c61d3)

- Implementer: 4 step commits + gate ticks (b1ec241, 57ef856, 3bae5e8, 65d72dd, 0448bef).
  - Probe (report 01): the sr-uv-plugin bump leaves `uv.lock` stale — `uv sync --locked`
    rejects it, `--frozen` accepts it. Decision: release-asset route
    (`@semantic-release/exec` `prepareCmd: "uv lock"` after the bump, `uv.lock` in the git
    assets, setup-uv in the release job). CI and leaves use `--frozen`.
  - `[dependency-groups].dev` (+ hypothesis, cs-wobble kept), `confirm`/`oracle` markers,
    `uv.lock`; CI tests/build on `astral-sh/setup-uv@36300bab… # v10.4.2` with
    `-m "not oracle"`; contributor setup docs on uv.
  - Suite under uv: `971 passed, 26 skipped, 107 subtests passed` (997 collected).
  - Deviations, judged justified by the paired verifier: `pip` in the dev group (an old
    env test runs `python -m pip install`; commented to go with the strip); `.python-version`
    = 3.12 (keeps CI and worktrees on the tested Python now setup-python is gone); the
    leaf's "683 tests" baseline is stale (997) — gate 1 left ⬜, asked as Q-001.
- Paired verifier: **pass-with-fixes**. Reproduced lock check, sync, markers, full suite,
  actionlint, `uv build`, setup-uv SHA; confirmed plugin order (bump → changelog → `uv lock`
  → git). Fixes (all applied by the implementer, bc35ef6, cc6c565, d56bf4b): stale
  `release_policy.md` tests/release lines; `run_tests.py` in onboarding "Running Tests";
  README quick setup (`pip install -e .`, `wobble`); pip comment; steering question moved
  out of report 01 (raised as Q-002); numpy-into-`.venv` side effect recorded once.
- Pre-existing, not the leaf's: `mkdocs build --strict` aborts on `print-site` plugin order
  in `mkdocs.yml`; `testing_standards.md` still names `run_tests.py` (U1 interlude).
- Worktree removed, `task/uv_toolchain` deleted.

### Questions raised (soft)

- Q-001: amend the 683 test baseline to 997 (leaf gate, campaign gate, INTENT Done).
- Q-002: accept that the release `uv lock` step is first exercised by the 0.9.0 release.

### Incident

A coordinator commit with the WORKLOG unstaged hit a pre-commit stash/auto-fix conflict
(end-of-file-fixer on `QUESTIONS.md`, as written by `umbod ask`) and rolled the WORKLOG back
to its template; it was rewritten from the coordinator's record. Lesson: commit the WORKLOG
before any other coordinator commit, or stage everything first.

## Verifier verdict

## Continuity notes
