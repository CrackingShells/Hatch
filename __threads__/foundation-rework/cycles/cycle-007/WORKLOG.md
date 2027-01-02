# WORKLOG — foundation-rework cycle-007

## Decision record

Pre-run sync: `CrackingShells/main` has no commit missing from `umbod-main`; the last CI run of draft PR #59 is green.
The run first found no eligible topic (`needs-pi-review`). The PI then answered Q-019, Q-020 and Q-021 and acked, and
asked in the session for the cycle to go on. INBOX is empty.

This cycle is U2's consolidation interlude (campaign README): no leaf work. Scope: `cycle/foundation-rework/003..HEAD`.

The PI's answers, all option (a), are written into R03, R04 and the leaves (amendment A15):
- Q-019: R04's N9 is checked over the whole profile; equal values share a name.
- Q-020: R03's M5 has no exception on Vibe: the source wins over the header Vibe holds. The same correction covers OAuth
  against headers, the same conflict under M5.
- Q-021: R03's D6 and A2 have an exception for a literal dotted key such as `"oauth.foo"`.

The PI also said that Q-019 and Q-020 were mostly not worth asking: before asking, check what is documented, and ask
only about the part left open. Applied in this cycle:
- **Nothing was asked.** Interlude rule 3 says that a fix changing behaviour, a guard or the roadmap is asked. INTENT
  (2026-12-25) says the same of any roadmap amendment. Both are read with the PI's later answer to Q-015 (2026-12-27) and
  the remark above, as for A9 to A14: what a documented decision settles is applied and reported.
- Three such fixes: the home variable on Windows (R03 M1 decides it; the only intended change of behaviour; report 12 lists
  three small unintended ones); three checks in G1
  (R03 states what G1 catches, and the codec leaves already ask for the rows); amendment A16, which carries the findings
  left for later into the leaves that handle them. No R03 or R04 decision, no frozen model, no fifteenth guard.

## Work executed

Suite: 653 passed, 5 skipped, 24 expected failures on the merged branch, oracle included, as in cycle 006.
`dirtree-rdm validate` passes.

| Unit | Merge or commit | Result |
|:--|:--|:--|
| Amendment A15 | 0f686da | the three answers; no code: L5, L6 and L8 implement them |
| File layer, IR types, lexers | 110aea3 | `hatch/files/reading.py`, `parse_file`; dead alias walk and doubled patterns gone |
| Codecs' common code | c07a6c8 | one rule on hidden keys, `Spelling`, `HOME_VAR` |
| Tests | 8d1b133 | G1 no longer trusts the code it checks; O3 pinned and shorter; O4's mode by hand |
| Amendment A16 | e6cefc3 | findings deferred to L5, L6 and L7 |
| Report | 3bd0a39 | `12-consolidation_u2_v0.md`: every finding fixed, deferred or declined, with the reason |

Two independent read-only reviewers, one on the source (10 findings), one on the tests (10, four planner mutants, and the
three pieces without a lasting test). Two implementers, each in a worktree, each with a separate read-only verifier:
- files branch: pass with fixes. One applied (containers opened as if unions, e626f08), one sentence of `engine.md`
  (6cc5a65); its process remark on editing the roadmap is answered in the decision record.
- common branch: pass with fixes. Applied in 9d60b11: no read-back without a bag (encoding was about 30 % slower and is
  not any more), a reason that was misleading in one case, an unused parameter.

The coordinator wrote the fixes above, the whole test branch and A16. A separate read-only verifier read them: pass with
fixes, all applied in the last commits: G1's key check would have rejected a correct OpenCode codec (`REWRITTEN` in the
fixture modules), a planned G3 row could not catch its bug, a planned G12 row would have broken its strict marker, O3
pins a second case, and wording. Evidence for the test branch: with a throwaway codec, the new G1 passes the good one and fails on three planted bugs, and the old G1 passes all
four. O3 is red on 3 of 3 seeds for the mutant that needed 2,000 draws.

Worktrees, branches and throwaway files of this cycle are removed.

## Verifier verdict

```
verdict: minor-concern
inbox-coverage:
  - (none acknowledged: `__threads__/foundation-rework/INBOX.md` is empty, and WORKLOG.md says so) → nothing owed
  - Related PI input, Q-019 answered (a) → amendment A15: `__reports__/future_direction/04-profile_format_v0.md` (N9), `__roadmap__/foundation-rework/ir/core/build/codecs/engine/engine.md`, `.../engine/cli/verbs/save_profiles.md`
  - Related PI input, Q-020 answered (a) → amendment A15: `.../codecs/kiro.md:57` (`give_way` hook), `.../codecs/mistral_vibe.md:49`, `.../engine/cli/cli_frame.md` (`copy_vibe_header` row)
  - Related PI input, Q-021 answered (a) → amendment A15: `__reports__/future_direction/03-ir_spec_v0.md` (D6, A2), `.../finalize/user_docs.md`
  - Related PI remark "check what is documented before asking" → `__threads__/foundation-rework/cycles/cycle-007/WORKLOG.md:17-23`, `__reports__/foundation_rework/12-consolidation_u2_v0.md:114-116`
intent-tracking: drift-documented at `__threads__/foundation-rework/cycles/cycle-007/WORKLOG.md:19-23`
  - The cycle is the U2 interlude that INTENT and cycle-006's HANDOFF call for, with no leaf work.
  - Deviation: amendment A16, the G1 changes and the Windows home variable were applied without asking. The WORKLOG and report 12 (lines 114-116) cite interlude rule 3, the PI's Q-015 answer and the PI's latest remark. Neither cites the stricter line in INTENT.md:79-80: "Any roadmap amendment is drafted by the cycle and asked, never applied unasked."
work-depth: The depth matches an interlude; I found no stub. This is from reading the diff `77ebbb4..HEAD`. I did not run anything, so the suite result, the timings, the planted-bug and seed counts and the old/new comparisons are the cycle's own statements. The claimed fixes are in the code: `hatch/files/reading.py` is used by `batch.py`, `formats.py` and `profiles/store.py`; `Spelling` and the read-back in `_write_bag` are in `hatch/codecs/common.py`; `_options` is gone from `hatch/ir/types.py`; G1 has hand-written `REQUIRED`, the whole-server comparison and the unseen-`FIELDS`-key check; O3's case is pinned. The line counts 3,091 and 3,108 are right. The A16 items I looked up are in `engine.md`, `cli_frame.md`, `kiro.md` and `codecs/README.md`, and cycle-006's open points on `rename_profile` and `locate` are now G12 rows. Four corners remain.
  (1) Review gap not told to the PI. WORKLOG.md:46-47 says no separate verifier read the whole test branch or the coordinator's post-review fixes. Report 12 does not say so; its line 48 says "each branch was compared ... then by a separate verifier". The unread part includes the new G1 checks, which will judge all twelve codecs, and 9d60b11, which touches the shared `common.py`.
  (2) Behaviour claim too strong. WORKLOG.md:21 and report 12 line 43 call the Windows variable the only change of behaviour. Report 12 lines 51-55 then list a changed loss text and a key that is now kept where it was dropped. Both are disclosed, and the report says no planned host has such a table, but the statements conflict.
  (3) The Windows fix has no lasting test. `HOME_VAR` appears only in `hatch/codecs/common.py` (lines 63 and 209), not in the guards, oracle tests, strategies or codec fixtures. Report 12 line 111 says it was checked by simulation, but not that nothing keeps it checked.
  (4) One deferral has no carrier. The planner's double projection goes to "U4's interlude; not in A16" (report 12 line 83), and the WORKLOG's continuity notes do not mention it. It can be lost, because interlude reviewers are not given the implementers' reports.
recommended-action: self-correct: (1) have a separate read-only verifier read the test branch (261035b..80e05a9) and the coordinator's fixes (e626f08, 9d60b11), or state in report 12 that none did, and limit line 48 to the two source branches; (2) reword "the one change of behaviour" in report 12 and the WORKLOG to match report 12 lines 51-55; (3) say that `HOME_VAR` has no lasting test, and name where one lands or why none is wanted; (4) record the double projection in the continuity notes or the roadmap; (5) cite INTENT.md:79-80 beside interlude rule 3 where the unasked A16 is explained. Only the first option of (1) needs more than text edits before `finish-cycle`.
```

Self-correction, all five points: (1) a separate read-only verifier read the test branch, the coordinator's fixes and A16,
and its findings are applied; (2), (3) and (5) the wording is corrected here and in report 12; (4) the double projection is
in the `engine` leaf. These corrections came after the verdict and were not judged again; the suite passes on them.

## Continuity notes

- Next: L5, `kiro` first and alone. It extends `hatch/codecs/common.py` and adds `give_way` to the planner (A14, A15), then
  the other eleven codecs start.
- `kiro` is the first real codec: what was shown with stand-in tables in this cycle is confirmed or not there. Its step 1
  reads the PI's own Kiro files, read-only, on a copy; only key shapes are recorded.
- From `kiro` on, G1 fails when a key of `FIELDS` is in no fixture entry.
