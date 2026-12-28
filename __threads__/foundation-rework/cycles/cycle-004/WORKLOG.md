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

Suite on the merged branch: 532 passed, 5 skipped (also with `CI=true`); `mkdocs build --strict` passes;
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
applied. Three lens reviews (harmonization, sustainability, efficiency) then read the merged level at
e2af336; their must-fixes are the last two rows. A10 went through two verifier rounds. The
last corrections of A9 and of A10 were read by the coordinator only.

Decisions taken and reported, not asked (Q-015): the contents of A7, A8, A9 and A10 (report 17).
Asked: Q-016 (does `restore` delete a file Hatch created) and Q-017 (does `apply` keep an env variable or
header only the host has). Both are soft, with a default that keeps either answer cheap.

Full account: `__reports__/foundation_rework/17-ir_oracle_copy_guard_v0.md`.

## Verifier verdict

## Continuity notes

Next: level L3, `ir/core/`: `template`, `value_syntax`, `move`, `write_merge`, `file_layer`, in
parallel. They share no file: `move` alone edits `codec.py`, `file_layer` alone edits `types.py`.

- `move`: read the answer to Q-017 first. O2 must record the old-transport case through `transfer`;
  `put` never shows it.
- `write_merge`: O3 draws batch names from the file, and compares with `equal_as_json`.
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
