# Questions

## Q-001 Amend the stale test baseline? The roadmap's uv_toolchain gate and campaign gate ('fewer than 683 tests') and INTENT's Done definition use 683, taken from an old line in tests/README.md. Under uv the suite collects 997 (971 passed, 26 skipped, 107 subtests) with no test file changed. Proposed amendment: baseline = 997 collected; uv_toolchain gate 1 reads 'passes with the current 997 tests'; campaign/INTENT gate reads 'fewer than 997'. Until answered, uv_toolchain gate 1 stays unticked (the suite does pass).
*asked: cycle-000*
*priority: soft*
*answer:*

## Q-002 Accept that the release job's new 'uv lock' step (semantic-release exec prepareCmd after sr-uv-plugin bumps pyproject; uv.lock added to git assets; decision of report 01) is first exercised end to end by the 0.9.0 release? Alternative: a dry-run check before the PR is marked ready (e.g. a semantic-release --dry-run on a scratch branch), at the cost of one more cycle item.
*asked: cycle-000*
*priority: soft*
*answer:*

## Q-003 Amend ir/oracle_harness.md per report 02 (oracle probe)? Two departures from the planned leaf: (a) one 'oracle' lean_exe dispatching on "model", started once per pytest session, instead of one lean_exe per model (TemplateMain.lean, ...) and one driver process per model: each exe measures ~101 MiB whatever it holds (libLean), so six cost ~610 MiB vs ~102 MiB; (b) layouts as strings and name order fixed to code-point order instead of a layout enum and a Ctx carrying the order (D20 fixes name order for every host; an enum would refuse a misspelt layout, a string accepts it silently). Also: should the harness delete the .lake that Lake writes inside __design__/*/*/ (14.6 MiB, already gitignored by each frozen project) at session end, or keep it as a build cache? The skip hook (tests/oracle/conftest.py) and the PI's skip reason stay as planned. The coordinator would draft the amendment for your approval; L2 (oracle_harness) needs the answer.
*asked: cycle-000*
*priority: soft*
*answer:*
