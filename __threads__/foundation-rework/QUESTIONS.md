# Questions

## Q-001 Amend the stale test baseline? The roadmap's uv_toolchain gate and campaign gate ('fewer than 683 tests') and INTENT's Done definition use 683, taken from an old line in tests/README.md. Under uv the suite collects 997 (971 passed, 26 skipped, 107 subtests) with no test file changed. Proposed amendment: baseline = 997 collected; uv_toolchain gate 1 reads 'passes with the current 997 tests'; campaign/INTENT gate reads 'fewer than 997'. Until answered, uv_toolchain gate 1 stays unticked (the suite does pass).
*asked: cycle-000*
*priority: soft*
*answer:* Sure, you can ammend. The important part is to progressively make the test suite compliant with /designing-tests for software. In particular, we shouldn't hesitate to refactor duplicated tests and scratch tautological tests. We must categorize between the tests that were added only because they were probes or confirmations for verifying the development cycle and the tests that are true guards of the logic implemented in our codebase and that we own. It's not because we had a bug once that we should have a test staying in the test suite: big test suite means slower dev cycle. This is breaking both sustainability and efficiency; while scalability of the test suite make it easier to maintain.
Now, this is a big work chunk. I am not asking to have dedicated leaves or full roadmap tree to it, but I want to clean up progressively every time we spot something we can fix and put in that frame. — PI, 2026-12-23

## Q-002 Accept that the release job's new 'uv lock' step (semantic-release exec prepareCmd after sr-uv-plugin bumps pyproject; uv.lock added to git assets; decision of report 01) is first exercised end to end by the 0.9.0 release? Alternative: a dry-run check before the PR is marked ready (e.g. a semantic-release --dry-run on a scratch branch), at the cost of one more cycle item.
*asked: cycle-000*
*priority: soft*
*answer:* I agree; I find it sound and risks for bugs are small given the CI is rather well exercised already and that add is small. But if possible, could we package the uv.lock with the git modifications of the version bump? Simply to avoid too many automated commits and make it just a tiny bit more leaner. If it's not worth the cost then ignore my comment. — PI, 2026-12-23

## Q-003 Amend ir/oracle_harness.md per report 02 (oracle probe) and the L1 lens verifiers? Departures from the planned leaf: (a) one 'oracle' lean_exe dispatching on "model", started once per pytest session, instead of one lean_exe per model (TemplateMain.lean, ...) and one driver process per model: each exe measures ~101 MiB whatever it holds (libLean), so six cost ~610 MiB per worktree (~2.4 GiB at four parallel leaves) vs ~102 MiB; (b) layouts as strings and name order fixed to code-point order instead of a layout enum and a Ctx carrying the order (D20 fixes name order for every host; an enum would refuse a misspelt layout, a string accepts it silently). Additions the amendment would write into the leaf: universes capped at about 8x8 in the strategies and dense-array tables in the Lean driver (list lookup measured 0.77 s/case vs 4 ms); the lake-build session fixture requested only by oracle-marked tests (never autouse); pyproject.toml stays the single registry of the 'oracle' marker (the conftest only skips); one exclusion mechanism: the collection-time skip hook with the PI's reason, and CI drops -m 'not oracle' once it exists (contributor docs then say plain 'uv run pytest'). Open choice: should the harness delete the .lake Lake writes inside __design__/*/*/ (14.6 MiB, gitignored) at session end, or keep it as a build cache? The coordinator drafts the amendment for your approval; L2 (oracle_harness) needs the answer.
*asked: cycle-000*
*priority: soft*
*answer:* As long as the frozen Lean models specs do not change and are indeed verified, you are free to do it the way you want. Indeed, as we preach sustainability, scalability and efficiency, if you foudn a way to drive the Lean verifications to be more sustainable, then don't hesitate to do it. — PI, 2026-12-23

## Q-004 Move the cull of tests/test_non_tty_integration.py (8 tests, L10 retire_envs_packages) forward to the U1 consolidation interlude? Report 10 (test-suite triage) measured it at ~113 s of a 139 s full run (82 %), one run on a shared machine; every U2-U4 unit-end full run would then take ~25 s instead of ~2.3 min. It tests the env system the strip deletes, so no guard is lost; the cost is a roadmap amendment (L10's cull list loses one file). Default if unanswered: keep it until L10.
*asked: cycle-001*
*priority: soft*
*answer:* Yes, move it forward, it wil be a big gain to the dev cycle time. — PI, 2026-12-25

## Q-005 Guard 'hatch --version' in the new CLI? tests/test_cli_version.py (5 tests, imports hatch.cli_hatch) dies at L9 switch and none of R06's 14 guards covers --version (report 10). Options: (a) add it as a G3 row (the verb/CLI guard), which is an amendment widening an existing guard, not a 15th guard; (b) leave --version unguarded, as R06 leaves rendering. Default if unanswered: (b), revisit at the L6-L8 CLI leaves.
*asked: cycle-001*
*priority: soft*
*answer:* Seems reasonable and seems like you have it figured out so you can proceed with option a): widening an existing one (or refactoring existing tests) to guard version behavior. — PI, 2026-12-25

