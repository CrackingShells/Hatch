# WORKLOG — foundation-rework cycle-001

## Decision record

Pre-run sync: `CrackingShells/main` has no commit missing from `umbod-main`; draft PR #59 CI
green (title, tests, commits) on the last push. The PI answered Q-001–Q-003 and acked
(2026-12-23); INBOX empty, so nothing to `inbox-ack`. `umbod diff`: QUESTIONS only (the
three answers); INTENT unchanged.

INTENT: "A cycle that iterates on the PI's review of earlier work is its own cycle." This
cycle is that iteration, so cycle-000's queued U1 consolidation interlude moves to cycle-002.
No leaf work and no L2 dispatch this cycle.

Plan:
1. Amendment A1 (Q-001, approved): the test baseline becomes 997 collected (uv_toolchain gate 1,
   campaign gate); the PI's test-suite frame goes into the campaign README's Tests gotchas as a
   standing rule: clean up progressively toward designing-tests (probe/confirm/guard roles,
   duplicated and tautological tests removed when spotted), no dedicated leaves.
2. Amendment A2 (Q-003, approved, PI free on the shape provided the frozen models stay
   unchanged and verified): rewrite `ir/oracle_harness.md` per report 02 and the L1 lens
   additions; decide the open `.lake` choice.
3. Q-002: check whether `uv.lock` already rides in the release commit (the PI's ask).
4. A read-only triage of the current suite against designing-tests, as the first concrete
   step of the PI's frame: what the strip leaves delete anyway, what survives and which role
   it has, and the cleanup candidates for the U1 interlude. Report
   `__reports__/foundation_rework/10-test_suite_triage_v0.md` (10: free between the level
   reports 01–06 and the interludes 11–15).
Steps 1–2 go to one sub-agent (roadmap files only), step 4 to a read-only sub-agent; each is
paired with a read-only verifier, and umbod's drift verifier runs before `finish-cycle`.
INTENT.md's Done definition also says 683; it is the PI's file, so the cycle flags it rather
than editing it.

## Work executed

### Q-002 (no change needed)

`.releaserc.json`: `@semantic-release/exec` (`prepareCmd: "uv lock"`) runs in the prepare
phase before `@semantic-release/git`, whose assets are `CHANGELOG.md`, `pyproject.toml` and
`uv.lock` under one message `chore(release): ${nextRelease.version} [skip ci]`. So the lock
already rides in the single version-bump commit the PI asked for; there is no extra automated
commit. [obs: config read; inf: phase order per semantic-release's plugin lifecycle, not
exercised end to end until 0.9.0, as Q-002 accepted]

### Amendments A1, A2 (roadmap only)

- Implementer sub-agent, commits 5352fc6 (A1), e125981 (A2).
  - A1: `uv_toolchain` gate 1 reads 997 and is ticked (evidence: cycle-000 U1 checkpoint at
    16b440f); campaign gate "fewer than the 997"; a Tests gotcha carries the PI's progressive
    designing-tests frame (no dedicated leaves; interludes review the unit's tests).
  - A2: `ir/oracle_harness.md` rewritten (4 steps): one `oracle` exe dispatching on
    `"model"`, one process per session; string layouts, code-point name order (D20); dense
    tables, ~8×8 strategy cap; non-autouse lake fixture; `pyproject.toml` single marker
    registry; skip hook as the only exclusion, step 4 drops CI's `-m "not oracle"` and the
    docs' variants. Open choice settled: `__design__/*/*/.lake` kept as a build cache (0.14 s
    warm vs ~4.4 s cold, 14.6 MiB, gitignored, given back with the worktree). The implementer
    also gitignores `tests/oracle/lake-manifest.json` [assumption: path deps pin nothing
    beyond the lakefile; the leaf's implementer verifies].
- Paired verifier: **pass-with-fixes**, no figure misquoted, `__design__` untouched,
  `dirtree-rdm validate` OK. Fixes applied by the implementer (4e3e79f, 8edeb35):
  `release_metadata.md` still said 683 (×3); step 4 missed the root `README.md`'s
  `-m "not oracle"`; `ir/core/write_merge.md` O3 still generated a name order (now default
  layout and rest only, `MergeContext` drops `order`; A2 row in `ir/core/README.md`); the
  "22 cases" wording; the PI's "verified" condition made explicit (the six frozen projects
  build unchanged, so their theorems check); `10` added to the report-numbering rule.
  Deferred: "the driver" wording in `move.md`, `template.md`, `profile_store.md` (harmless;
  the next amendment touching those leaves aligns it).

### Test-suite triage (report 10)

- Read-only sub-agent; report `__reports__/foundation_rework/10-test_suite_triage_v0.md`
  (25b7465), listed in the reports README.
- Headline: all 997 collected tests are on R06's strip cull lists (L9 178, L10 190, L11 629),
  so cleanup buys runtime during U2–U4 and removes tests that look like guards but are not.
  One full run with `--durations`: 971 passed, 26 skipped, 138.6 s wall;
  `test_non_tty_integration.py` (L10) is ~113 s of it.
- Interlude candidates 1–4 (≈446 tests after the paired verifier kept AP06: two permanently skipped "Deprecated" files,
  `test_field_filtering_v2.py` whose expectations are derived from the table the filter
  reads, `test_host_configuration.py` duplicating `test_cross_host_sync`'s diagonal, ≈43
  tautological rows). No question: the PI's Q-001 answer already asks for this.
- Raised soft: Q-004 (move the non-TTY env tests' cull from L10 to U1, ~113 s per full run);
  Q-005 (`hatch --version` has no successor guard after L9: G3 row or unguarded). The
  report's own steering section was rewritten to point at them, and its frontmatter moved to
  the top.
- Side finding for the interlude: `tests/README.md:134` still says "683 passed".
- Paired verifier: **pass-with-fixes**. Counts re-collected for 7 files (match, 997 total);
  cull attribution matches R06; tautology of `test_field_filtering_v2` confirmed (cases and
  filter both read the `fields.py` sets). Fixes applied by the coordinator: AP06 is a guard
  (all 11 hosts → adapter class; AR02 covers 9), so it leaves candidate 4 (≈ −446 total);
  filter citation corrected to `base.py:243–258`; "one row per host" instead of "a single
  row"; AP04's duplication made conditional on every host being a `to_host`.

### Verification layers

No level merge this cycle (no leaf work), so no lens verifiers: each of the two units had its
paired read-only verifier (above), and umbod's drift verifier runs below.

## Verifier verdict

## Continuity notes

- Next cycle (002) is U1's **consolidation interlude**, no leaf work: reviewer on
  `v0.8.5..umbod-main`, report `11-consolidation_u1_v0.md`, refactor-only fixes. Queue:
  cycle-000's continuity list (contributor pages on `python -m pytest`/`run_tests.py`;
  `publish-test` on pip; `pip` dev-dep owner; `python-preference = "managed"`; the "costs
  little disk" claim → measured ~2–3 MiB; `mkdocs.yml` `print-site` order) plus report 10's
  candidates 1–4 (≈ −446 tests) and `tests/README.md:134` "683 passed"; candidate 5 only if
  Q-004 says so.
- L2 (`oracle_harness` and siblings) may be dispatched after the interlude: A2 settles its shape.
- INTENT.md Done definition still reads "fewer than 683 tests"; A1 makes it 997. The PI's file.
- Optional wording alignment ("the driver" → "the `oracle` fixture") in `move.md`,
  `template.md`, `profile_store.md` with the next amendment touching them.
- `dirtree-rdm.sh` with a binary: managing-roadmaps 1.3.0 plugin cache
  (`~/.claude/plugins/cache/cracking-shells/managing-roadmaps/1.3.0/skills/managing-roadmaps/scripts/dirtree-rdm.sh`).
