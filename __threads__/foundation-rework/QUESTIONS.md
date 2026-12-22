# Questions

## Q-001 Amend the stale test baseline? The roadmap's uv_toolchain gate and campaign gate ('fewer than 683 tests') and INTENT's Done definition use 683, taken from an old line in tests/README.md. Under uv the suite collects 997 (971 passed, 26 skipped, 107 subtests) with no test file changed. Proposed amendment: baseline = 997 collected; uv_toolchain gate 1 reads 'passes with the current 997 tests'; campaign/INTENT gate reads 'fewer than 997'. Until answered, uv_toolchain gate 1 stays unticked (the suite does pass).
*asked: cycle-000*
*priority: soft*
*answer:*

## Q-002 Accept that the release job's new 'uv lock' step (semantic-release exec prepareCmd after sr-uv-plugin bumps pyproject; uv.lock added to git assets; decision of report 01) is first exercised end to end by the 0.9.0 release? Alternative: a dry-run check before the PR is marked ready (e.g. a semantic-release --dry-run on a scratch branch), at the cost of one more cycle item.
*asked: cycle-000*
*priority: soft*
*answer:*
