# WORKLOG — foundation-rework cycle-006

## Decision record

Pre-run sync: `CrackingShells/main` has no commit missing from `umbod-main`; the last CI run of draft
PR #59 is green. The PI answered Q-018 (2027-01-01, option a) and acked during the session, after its first
check had found no eligible topic. INBOX is empty.

This cycle is level L4 (`ir/core/build/`): `planner`, `profile_store`, `codec_registry`. It ends unit
U2, so it also runs U2's checkpoint; the consolidation interlude is the next cycle.

Plan:
1. Amendment A13: the answer to Q-018, written into R03's assumption A4, `augment` and `user_docs`.
2. The three leaves in parallel, each with its own worktree and its own read-only verifier.
3. Lens reviewers on the merged level, fixes, U2's checkpoint (full suite, oracle included), drift verifier.

Before the leaves started, the adapters from the oracle's JSON to a `Universe` and a `Carriage` moved from
`test_o2_move.py` to `tests/oracle/wire.py`, because O4 and O6 need them too.

## Work executed

## Verifier verdict

## Continuity notes
