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

## Verifier verdict

## Continuity notes
