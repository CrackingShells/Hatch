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
- **Rule 4 check** (read-only verifier): pass-with-fixes. Every finding is fixed, asked or
  deferred, all 22 reviewer findings are mapped exactly once, the numbers agree, and `hatch/` is
  unchanged. Its five fixes are applied: Q-009 moved forward to L10, the Codex `http_headers`
  fixture row and the wider issue-template scope added to Q-010, a stale count, a stale docstring.
- **Asked** (all soft): Q-006 uv pins, Q-007 publish-test on the wheel, Q-008 black and ruff
  versions, Q-009 docs dependencies, Q-010 amendment A5, Q-011 hotfix of the Gemini to Codex
  tool-list loss.
- **Given back**: the three worktrees with their `.venv`s, the task branches and the verifiers'
  scratch worktrees and site builds.

## Verifier verdict

```
verdict: minor-concern
inbox-coverage:
  - No INBOX item was acknowledged: `__threads__/foundation-rework/INBOX.md` is empty, and WORKLOG.md:7 says so. The cycle's real inputs were the PI's answers in `__threads__/foundation-rework/QUESTIONS.md`:
  - Q-004 (move the non-TTY cull to U1) → `tests/test_non_tty_integration.py` deleted (1e4f274). Replacement row `test_add_package_declined_installs_nothing` is in `tests/test_env_manip.py`. A3 is logged in `__roadmap__/foundation-rework/ir/core/build/codecs/engine/cli/verbs/switch/strip/README.md` and applied in `strip/retire_envs_packages.md`.
  - Q-005 (option a, guard `--version` in G3) → `__roadmap__/foundation-rework/ir/core/build/codecs/engine/cli/cli_frame.md` (the `version` row), `verbs/switch/switch.md`, and A4 rows in the campaign, `cli/` and `switch/` READMEs. Still 14 guards.
  - Q-001 (progressive designing-tests cleanup) → commits 3aeb208, 37db536, 7ff9cc2, b435c93, 78a6a7a; accounted for in `__reports__/foundation_rework/11-consolidation_u1_v0.md:50-74`
intent-tracking: aligned
work-depth: The depth mostly matches an interlude. `11-consolidation_u1_v0.md` sorts findings into fixed, asked and deferred with a named owner. Its step counts reconcile (997 - 472 = 525). It discloses the mutations it accepts losing (:72-74) and its uncertainties (:106-111). The diff touches nothing under `hatch/`, and A5 was asked (Q-010), not applied. I did not re-run the suite, so 520 passed / 14.7 s and the mutation results are the cycle's own figures. Two corners are cut. (1) One fix is overstated. Report :41 lists the `dev_test_*` / `regression_test_*` / `feature_test_*` names as fixed in `testing_standards.md`, and WORKLOG.md:34-35 calls that finding fixed. But `docs/articles/devs/development_processes/testing_standards.md` still recommends `dev_test_*.py` at :24, :43 and :72, and its placement tree at :62-64 shows all three uncollected names. The page now contradicts its own new line, "pytest collects no other name". Commit 500b49c changed one line there plus the tier list in `developer_onboarding.md`. The deferral at report :97 covers "unittest style, test tiers", not file names. (2) The interlude's closing check has no recorded result. The campaign README (`__roadmap__/foundation-rework/README.md:83`, rule 4) requires a verifier to check that every finding is fixed or deferred, and WORKLOG.md:19-20 plans it, but "Work executed" (:23-47) records only the three paired verifiers. WORKLOG.md:28 cites 22 reviewer findings, while the report neither numbers them nor states the count and mixes them with queued items and report 10's candidates. A reader therefore cannot confirm that all 22 were dispositioned.
recommended-action: self-correct: (a) fix the remaining names in `testing_standards.md` (:24, :43, :62-64, :72), or correct report :41 and WORKLOG :34-35 to "partly fixed" and name the rest in the deferral at report :97; (b) record the result of the rule 4 finding-coverage check in WORKLOG, running it if it has not run, and make the 22 findings traceable to report rows. Then finish-cycle.
```

Coordinator response: self-corrected, both points. (a) The remaining names in
`testing_standards.md` are fixed. (b) The rule 4 check ran in parallel with this verifier; its
result is under "Work executed", and the report now maps all 22 findings. The drift verifier was
not run again after these corrections. Outcome `open`.

## Continuity notes

- Next cycle (003) is L2, U2's first level: `canonical_ir`, `oracle_harness`, `host_copy_guard`.
  None depends on Q-006 to Q-011; Q-010 is needed by L5 (Codex fixture row) and L7, Q-009
  by L10.
- `host_copy_guard`: write `run_cli` so it takes its entry point; `cli_frame` calls it with
  `hatch.cli.frame.main`, `host_copy_guard` with `hatch.cli.main`.
- `switch` step 3 does not say how `hatch/__init__.py` reads the version it exports; the frame reads
  it too. U4's interlude should settle on one reader.
- colgrep's index misses the deep roadmap levels (`ir/core/` and below): use `COLGREP_BYPASS=1`
  with a read-only grep there.
- Do not delete `forHatch-dev` yet: this checkout's git hooks still run from it (Q-006).
- The worktree `hatch-python-env-linking-08849b` is older than this campaign and was left alone.
