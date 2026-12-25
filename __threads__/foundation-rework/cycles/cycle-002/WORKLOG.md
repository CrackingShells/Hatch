# WORKLOG — foundation-rework cycle-002

## Decision record

Pre-run sync: `CrackingShells/main` has no commit missing from `umbod-main`; draft PR #59 CI
green on the last push. The PI answered Q-004 and Q-005 (2026-12-25), edited INTENT's Done
definition (683 -> 997) and acked. INBOX empty, so nothing to `inbox-ack`.

This cycle is U1's consolidation interlude (campaign README): no leaf work, no L2 dispatch.

Plan:
1. An independent read-only reviewer on U1's diff (`v0.8.5..umbod-main`), not given the
   implementers' reports. Findings go to `__reports__/foundation_rework/11-consolidation_u1_v0.md`.
2. Amendments (roadmap only): A3 (Q-004) moves the cull of `test_non_tty_integration.py`
   from L10 to this interlude; A4 (Q-005) widens G3 with a `--version` row.
3. Test cleanup: report 10's candidates 1-4 (Q-001) and candidate 5 (Q-004).
4. Toolchain fixes: the reviewer's findings plus the queue of cycles 000 and 001.
Each implementer works in its own worktree and has its own read-only verifier. As this is an
interlude and not a level merge, the campaign README's rule 4 replaces the lens verifiers: one
verifier checks that every finding is fixed or deferred, then umbod's drift verifier runs. Machine load was 24 on 12 cores at
the start, so at most three implementers run at once, only one of them running tests.

## Work executed

Report: `__reports__/foundation_rework/11-consolidation_u1_v0.md` (each finding: fixed, asked or
deferred). No file under `hatch/` changed.

- **Reviewer** (read-only, independent): 22 findings on `v0.8.5..umbod-main` and a repo sweep.
- **Amendments A3, A4** (`task/u1-amendments`, 4 commits, merged). Paired verifier:
  pass-with-fixes, all four fixes applied (extra mutants cut, a wrong sentence, `SystemExit`, a
  repeated log text). It also found an older flaw in `cli_frame` (two strict-xfail rows that would
  pass before their verb exists): asked in Q-010, not applied. The queued ".venv costs little
  disk" wording now gives the measured figure.
- **Toolchain leftovers** (`task/u1-toolchain`, 9 commits, merged). Paired verifier:
  pass-with-fixes; its one finding (the docs recommend test names pytest does not collect) fixed.
  `mkdocs build --strict` passes; the queued cause (print-site order) was wrong, `autorefs` had to
  be listed.
- **Test cleanup** (`task/u1-tests`, 7 commits, merged). Paired verifier: pass-with-fixes after 19
  mutations; one lost guard (command name in the prompt) restored by the coordinator and seen red.
  Its suggested `cache_dir` change was tried, had no effect and was dropped.
- **Integrated check** at 0127aec: `520 passed, 5 skipped`, 14.7 s wall (was 971 passed, 26
  skipped, 138.6 s); `ruff check` clean; `uv lock --check` clean.
- **Asked** (all soft): Q-006 uv pins, Q-007 publish-test on the wheel, Q-008 black and ruff
  versions, Q-009 docs dependencies, Q-010 amendment A5, Q-011 hotfix of the Gemini to Codex
  tool-list loss.
- **Given back**: the three worktrees with their `.venv`s, the task branches and the verifiers'
  scratch worktrees and site builds.

## Verifier verdict

## Continuity notes

- Next cycle (003) is L2, U2's first level: `canonical_ir`, `oracle_harness`, `host_copy_guard`.
  None depends on Q-006 to Q-011; Q-010 is needed by L7.
- `host_copy_guard`: write `run_cli` so it takes its entry point; `cli_frame` calls it with
  `hatch.cli.frame.main`, `host_copy_guard` with `hatch.cli.main`.
- `switch` step 3 does not say how `hatch/__init__.py` reads the version it exports; the frame reads
  it too. U4's interlude should settle on one reader.
- colgrep's index misses the deep roadmap levels (`ir/core/` and below): use `COLGREP_BYPASS=1`
  with a read-only grep there.
- Do not delete `forHatch-dev` yet: this checkout's git hooks still run from it (Q-006).
- The worktree `hatch-python-env-linking-08849b` is older than this campaign and was left alone.
