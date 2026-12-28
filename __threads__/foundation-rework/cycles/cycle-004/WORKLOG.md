# WORKLOG — foundation-rework cycle-004

## Decision record

Pre-run sync: `CrackingShells/main` has no commit missing from `umbod-main`; the last CI run of
draft PR #59 is green. The PI answered Q-012 to Q-015 (2026-12-27, all approvals) and acked. INBOX is
empty.

This cycle is level L2: `canonical_ir`, `oracle_harness`, `host_copy_guard`. It also records the four
approvals. INTENT gives a cycle that iterates on the PI's review of earlier work its own cycle; these
answers ask for no rework, only for amendments to leaves of L10 to L12, so they do not take a cycle.
In Q-015 the PI also asked that sound engineering decisions be reported and not asked.

Plan:
1. Amendments A6 (Q-015, reapplied), A7 (Q-012 option a) and A8 (Q-013), roadmap files only. Q-014
   needs nothing here: Zensical is a topic of its own after this one closes.
2. The three leaves in parallel, one implementer and one worktree each, each with its own read-only
   verifier. Implementers return their Progress row; the coordinator writes statuses, so siblings do
   not conflict on `ir/README.md`.
3. Merge, then the lens verifiers on the merged level, the full suite, the drift verifier.

## Work executed

Suite on the merged branch: 523 passed, 5 skipped (also with `CI=true`); `mkdocs build --strict` passes;
`dirtree-rdm validate` passes.

| Unit | Merge | Result |
|:--|:--|:--|
| `host_copy_guard` | e6de3ae | three end-to-end copy rows on today's `mcp sync`, each seen red |
| Amendments A6, A7, A8 | cb1abe7 | the approvals of Q-015, Q-012 (a) and Q-013 written into the leaves |
| `canonical_ir` | 4e1d295 | `hatch/ir/types.py`, `hatch/ir/codec.py`, `tests/strategies.py` |
| Amendment A9 | b83a835 | four gaps in the IR contract, found by the leaf's implementer and verifier |
| `oracle_harness` | e2af336 | one executable for the six Lean models, the pytest fixture, the skip hook |
| Review fixes | 71fddd1 | start-up call, pinned-toolchain check, wire table and converters, `equal_as_json`, shared guard helpers |
| Amendment A10 | de3a9a4 | contracts of the later leaves aligned with the types and the oracle as built |

Every unit had its own read-only verifier. All returned pass or pass-with-fixes, and every must-fix was
applied. Three lens reviews (harmonization; sustainability; scalability and efficiency) then read the merged level at
e2af336; their must-fixes are the last two rows. A10 went through two verifier rounds. The
last corrections of A9 and of A10 were read by the coordinator only.

Decisions taken and reported, not asked (Q-015): the contents of A7, A8, A9 and A10 (report 17).
Asked: Q-016 (does `restore` delete a file Hatch created) and Q-017 (does `apply` keep an env variable or
header only the host has). Both are soft, with a default that keeps either answer cheap.

Full account: `__reports__/foundation_rework/17-ir_oracle_copy_guard_v0.md`.

## Verifier verdict

Verbatim, from the umbod verifier at 2337329:

```
verdict: minor-concern
inbox-coverage:
  - INBOX.md is empty ("# Inbox" only). The acknowledged inputs are the PI's answers to Q-012..Q-015 (QUESTIONS.md, acked in d397bfb):
  - Q-012 (issue templates, option a) → amendment A7, `__roadmap__/foundation-rework/ir/core/build/codecs/engine/cli/verbs/switch/strip/rework_templates.md` (split out by A10); logged in `strip/README.md`. The templates themselves are due with the strip levels, as the question said.
  - Q-013 (tests out of the wheel) → amendment A8, step 3 of `.../strip/retire_rest/finalize/release_metadata.md`; logged in `finalize/README.md:46`. Roadmap only; the code change is due at L12.
  - Q-014 (Zensical in its own topic) → no artifact needed in this topic; WORKLOG.md:15-16 says so.
  - Q-015 (A6 approved; report sound engineering decisions, do not ask) → A6 in `strip/README.md:46` and `finalize/README.md:44`; reporting in `__reports__/foundation_rework/17-ir_oracle_copy_guard_v0.md:47-62`.
  - Prior HANDOFF's promise (L2: canonical_ir, oracle_harness, host_copy_guard) → `hatch/ir/types.py`, `hatch/ir/codec.py`, `tests/strategies.py`; `tests/oracle/`; `tests/guards/test_g3_cli_workflow.py` and `tests/test_data/guards/g3/`.
intent-tracking: drift-silent
  - Silent, one narrow item: `tests/unit/test_ir_types.py` (9 rows) is a permanent guard outside R06's 14. `ir/README.md:53` calls it a "guard". INTENT "Out of scope" bars a guard beyond the 14 without an approved amendment, and the campaign README ("Guards are the 14 of R06 and no others") requires naming the plausible bug and asking by amendment. The bug is well named in the test's docstring, but WORKLOG.md never mentions the test, no amendment covers it, and the statements that the guard list is unchanged (report 17:49; A10 row, `__roadmap__/foundation-rework/README.md:121`) do not disclose it. Whether Q-015's latitude reaches this explicit limit is not argued anywhere.
  - Documented: A7's additions, A9 and A10 were applied without being asked, against INTENT's "asked, never applied unasked". WORKLOG.md:12 and :42 and report 17:47 ground this in the Q-015 answer. The two PI-level behaviour choices were asked (Q-016, Q-017), not decided.
  - Otherwise the work stays on L2, inside U2, and `git diff --stat` shows no change under `__design__/`.
work-depth: The three leaves are real work, not stubs. `hatch/ir/types.py` holds the full type set with validators; `tests/oracle/Oracle/Main.lean` tables and dispatches all six models, and `tests/oracle/client.py` makes a dead, hung or malformed oracle raise rather than pass; the G3 rows compare whole target files, including unrelated entries and local-scope servers. The leaf READMEs record seen-red evidence, and report 17:74-81 states the limits (no O guard yet, macOS only, CI job not yet run). WORKLOG.md:39-40 openly says the last A9 and A10 corrections were read by the coordinator only. Corners I see: (1) INTENT requires a scalability lens at each level merge. WORKLOG.md:38, report 17:37 and the level-review row of `ir/README.md` name only harmonization, sustainability and efficiency, while the A10 rows cite "lens and scalability reviews"; the record does not show whether, or on what state, that lens ran. (2) Report 17:43 says `equal_as_json` "now serves every module", but no module under `hatch/` calls it yet; later leaves (`planner.md`, `write_merge.md`) are only told to use it. I did not run anything: the 532 passed / 5 skipped figure, the mutation results, the timings and the paired-verifier verdicts are the cycle's own claims.
recommended-action: self-correct: (a) name `tests/unit/test_ir_types.py` in WORKLOG and report 17 as a guard outside R06's 14, with its reason, and either ask the PI for the amendment or state explicitly why Q-015 covers it; (b) state in WORKLOG and report 17 whether the scalability lens ran and what it found, or that it was skipped and why; (c) reword report 17:43 to say later modules are to use `equal_as_json`. All three are prose fixes; then proceed to finish-cycle with outcome `open`.
```

Self-corrected after it: (a) the test is removed instead of asked, because O3 will guard the same bug
(evidence in report 17); (b) the scalability lens did run, in one review with efficiency, on e2af336:
no per-host branch, and one must-fix, the oracle's start-up cost; both records now say so; (c) reworded.

## Continuity notes

Next: level L3, `ir/core/`: `template`, `value_syntax`, `move`, `write_merge`, `file_layer`, in
parallel. They share no file: `move` alone edits `codec.py`, `file_layer` alone edits `types.py`.

- `move`: read the answer to Q-017 first. O2 must record the old-transport case through `transfer`;
  `put` never shows it.
- `write_merge`: O3 draws batch names from the file, and is the only guard of `equal_as_json`: see it red
  with a plain `==`.
- `planner`: two names mapping to one now reach `Plan.refusals` (A10).
- `profile_store`: O6 may need a strategy shaped like `moves()` to reach every excluded implementation.
- Codecs: `common.decode_entry` must turn validation errors (NaN, TOML dates) into `Undecodable`. No L5
  guard compares a codec's `carriage` with its `encode`; the L5 harmonization review has to.
- `host_writes`: the exit code of an `apply` with a stated loss is not specified yet.
- `save_profiles`: `profile delete` backs up a file and writes none, which `Written.sha256` does not model.
- IR types: `model_copy(update=)` skips the validators; `Refusal` is truthy; `ValidationError` text holds
  the input values, so never print it for a value that may be a secret.
- INTENT says 39 leaves; A10's split makes 40. INTENT is the PI's file and was not edited.
- The changed test job in `publish.yml` has its first real run on this cycle's push.
- A machine whose Lean toolchain is not the pinned one now skips the oracle tests with the install command.
