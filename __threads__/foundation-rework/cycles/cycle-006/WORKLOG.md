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

### Incident: temporary files deleted by wildcard

The `profile_store` implementer cleaned the user's shared `$TMPDIR` with
`rm -rf $TMPDIR/ps_*` and `rm -rf $TMPDIR/__pycache__`, without listing the
matches first. It also removed the directories directly under `$TMPDIR` that
held a `dev-2.toml`, a file name used by its own test fixtures. Its transcript
shows that it had created seven `ps_*` files there. Whether another program's
`ps_*` file or `__pycache__` was removed too cannot be told afterwards. Later
briefs must ask for one scratch directory per agent, deleted by its exact path.

## Verifier verdict

## Continuity notes
