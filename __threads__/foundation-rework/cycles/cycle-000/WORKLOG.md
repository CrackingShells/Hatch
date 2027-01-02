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

### oracle_probe (merged, 4306eb0)

- Implementer: step commits 54c020e, a3547da, cleanup record 7c87f8b, gate ticks a0c5228.
  Report 02: all six frozen models answer JSON-lines cases unchanged from one core-Lean
  executable (`C := Fin n`, `V := Fin m` from the case; THost/Secrets as tables with
  obligations checked per case; WriteMerge over strings); 22/22 example theorems replayed.
  Measured: ~4.4 s cold build, 0.14 s warm; ~102 MiB per exe whatever it links; Lake writes
  path-dep output into `__design__/*/*/.lake` (14.6 MiB, covered by each frozen project's
  `.gitignore`); 12–113 µs per case on a persistent process, 27–46 ms per process spawn.
  Skip rule: collection hook skips `oracle` items when `CI` is set or `lake` is absent.
  `__design__` unchanged throughout (`git status --porcelain --ignored __design__` empty).
- Paired verifier: **pass-with-fixes**. Instance compatible with the Lean signatures (read
  `Universe`, `THost`, `Secrets`, `Plan.specDecEq`, `Merger`); main finding: the decision
  departs from `ir/oracle_harness.md` without saying so. Fixes applied (5aef099, 7d4fc70):
  departures listed in the report (two real: one exe/one process; string layouts and fixed
  name order), wire shapes for the ops not run, steering questions out of the body,
  pre-conditions ticked. Amendment raised as Q-003.
- Worktree removed, `task/oracle_probe` deleted.

### Level merge (16b440f)

- Statuses via `dirtree-rdm` (both `done`); Progress rows written by hand — `dirtree-rdm`
  has no command for them — and `dirtree-rdm validate` passes after. Reports listed in the
  new `__reports__/foundation_rework/README.md`.
- Lens verifiers (two, sized to a two-leaf level), both **deferrable-only**:
  - harmonization + sustainability: (1) CI's `-m "not oracle"` and the planned skip hook are
    two mechanisms; (2) docs give three test commands; (5) report 02 contradicts itself on
    where `oracle` is registered → into Q-003 before L2. (3) contributor pages still using
    `python -m pytest`/`run_tests.py` (`how_to_contribute.md:136,165`,
    `testing_standards.md`, `development_processes/index.md`, `.claude/skills/adding-mcp-hosts`);
    (4) `publish-test` job still on setup-python + pip; (6) no leaf owns dropping `pip`
    from the dev group → U1 interlude.
  - scalability + efficiency: worktree `.venv` measured ~2–3 MiB real disk, 0.1–3 s (uv
    clones from its cache) — fine at 4×; CI cache already on (`enable-cache: auto`);
    release steps acceptable. (2) venvs pick miniforge's Python from PATH (no
    `python-preference`) → U1 interlude. (5)–(7) oracle footprint, strategy cap + dense
    tables, lazy build fixture → into Q-003 before L2. (8) a few asserted figures in report
    02, none gating.
  - Deferral reason for all: nothing breaks today (no test is `oracle`-marked yet; docs
    and CI refactors are exactly the U1 interlude's focus; oracle items are the
    `oracle_harness` leaf's and need the PI's amendment first).
- Q-003 revised to carry the lens additions (cap, dense tables, lazy fixture, single marker
  registry, single exclusion mechanism).

### U1 checkpoint (last level of U1)

- Full suite at 16b440f in a scratch worktree (`uv sync --frozen`): `971 passed, 26
  skipped, 11 warnings, 107 subtests passed in 96.76s`. `-m oracle`: 997 deselected (no O
  guard exists yet; first ones come with `oracle_harness`). Scratch worktree removed.
- U1 gates: one way to run everything (`uv run`) — met for setup and CI; remaining
  contributor-page stragglers (lens finding 3) and `publish-test` (finding 4) go to the
  interlude. No conda/mamba contributor-setup instruction left; remaining mentions describe
  Hatch's own Python-environment feature (out of scope until `retire_docs`).
- Leaf gate state: `oracle_probe` 2/2 ✅; `uv_toolchain` 3/4 ✅, gate 1 waits on Q-001.

### Questions raised (soft)

- Q-001: amend the 683 test baseline to 997 (leaf gate, campaign gate, INTENT Done).
- Q-002: accept that the release `uv lock` step is first exercised by the 0.9.0 release.
- Q-003: amend `ir/oracle_harness.md` (one exe/one process, string layouts, plus the lens
  additions); open choice on cleaning `__design__/*/*/.lake`.

### Incident

A coordinator commit with the WORKLOG unstaged hit a pre-commit stash/auto-fix conflict
(end-of-file-fixer on `QUESTIONS.md`, as written by `umbod ask`) and rolled the WORKLOG back
to its template; it was rewritten from the coordinator's record. Lesson: commit the WORKLOG
before any other coordinator commit, or stage everything first.

## Verifier verdict

```
verdict: aligned
inbox-coverage:
  - (none) INBOX.md holds only its `# Inbox` header and WORKLOG.md:5 records "INBOX and QUESTIONS empty", so no item was acked and none is owed. Work came from the roadmap level instead (L1 = U1): `uv_toolchain` → `__reports__/foundation_rework/01-uv_lock_probe_findings_v0.md`, `pyproject.toml`, `uv.lock`, `.releaserc.json`, `package.json`, `.github/workflows/publish.yml`, `docs/articles/devs/development_processes/developer_onboarding.md`; `oracle_probe` → `__reports__/foundation_rework/02-oracle_probe_findings_v0.md`; level merge → `__reports__/foundation_rework/README.md`, `__roadmap__/foundation-rework/README.md` (statuses and Progress rows)
intent-tracking: drift-documented at __threads__/foundation-rework/cycles/cycle-000/WORKLOG.md:75 (INTENT.md:18 says leaf records go "through `dirtree-rdm` only", but the Progress rows were written by hand because `dirtree-rdm` has no command for them, and `validate` passed afterwards). Everything else follows INTENT. The cycle did one level, L1, which is all of U1 and so does not cross a unit boundary, and it ran the U1 checkpoint (WORKLOG.md:98-107). Verification was layered: each leaf had a paired verifier, and two lens verifiers ran at the merge (WORKLOG.md:78-94). Changes to the roadmap were asked as Q-001 and Q-003 and not applied (QUESTIONS.md:3,13), which matches INTENT.md:79-80. `__design__` was left untouched. The next cycle is queued as U1's consolidation interlude (WORKLOG.md:127).
work-depth: The work goes as deep as the leaves required. Report 01 answers its question with a reproduced command table: `--locked` rejects the bumped lock, `--frozen` accepts it, and a plain `uv run` rewrites one line. It reads the plugin source at a pinned commit, states one decision, and that decision is applied in `.releaserc.json` (exec `prepareCmd: "uv lock"`, `uv.lock` added to the git assets) and in publish.yml (setup-uv added to the release job). Report 02 covers all six models: an instance and wire format for each, measured build, disk and per-case cost, the skip rule, its own departures from `ir/oracle_harness.md`, and a cleanup note. Three gaps, all disclosed rather than hidden: (1) `uv_toolchain` gate 2 ("uv.lock stays consistent across a release bump") is ticked although the release-job `uv lock` step has never run end to end; report 01 "What I am uncertain about" admits this and Q-002 asks about it. (2) Gate 3 is ticked while the `publish-test` job still uses setup-python and pip, and some contributor pages still say `python -m pytest`/`run_tests.py`; WORKLOG.md:83-85,103-105 defers both to the interlude with a reason. (3) Gate 1 is left ⬜ until Q-001 settles the stale 683 baseline (997 tests are collected now). Some figures in report 02 come from a single run on a loaded machine; the report says so in its Method row and the lens verifier noted it (WORKLOG.md:90). One more item: WORKLOG.md:12 says the U1 checkpoint result goes "in the HANDOFF", and no cycle-000 HANDOFF.md exists yet. That is expected before `finish-cycle`.
recommended-action: proceed (at `finish-cycle`, make sure the HANDOFF carries the U1 checkpoint result and the interlude queue from WORKLOG.md:98-107 and :125-139, as INTENT and the campaign README require)
```

Coordinator response: proceed with outcome `open`. The HANDOFF's next-decision carries the
U1 checkpoint result and points at the interlude queue in this WORKLOG's continuity notes.

## Continuity notes

- Next cycle is U1's **consolidation interlude** (no leaf work): reviewer on
  `v0.8.5..umbod-main`, report `__reports__/foundation_rework/11-consolidation_u1_v0.md`,
  refactor-only fixes. Already queued from this cycle: contributor pages still on
  `python -m pytest`/`run_tests.py`; `publish-test` job on pip; `pip` dev-dep owner (ask an
  amendment to `release_metadata`); `python-preference = "managed"` so worktree venvs do not
  depend on miniforge; "costs little disk" claim → the measured figure; pre-existing
  `mkdocs.yml` `print-site` order breaking `--strict`.
- L2 (`oracle_harness` among others) should not be dispatched before Q-003 is answered;
  Q-001 decides whether `uv_toolchain` gate 1 gets ticked as amended.
- `umbod ask` leaves a trailing blank line in `QUESTIONS.md` that the end-of-file-fixer
  hook strips: re-stage and commit again after each ask.
- Elan's default toolchain is now 4.37.1 (downloaded on first `lake --version` outside a
  frozen project); the frozen projects pin 4.36.0.
