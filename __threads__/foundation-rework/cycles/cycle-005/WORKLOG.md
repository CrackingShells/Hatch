# WORKLOG — foundation-rework cycle-005

## Decision record

Pre-run sync: `CrackingShells/main` has no commit missing from `umbod-main`; the last CI run of draft
PR #59 is green. The PI answered Q-016 and Q-017 (2026-12-30, both option a) and acked. INBOX is empty.

This cycle is level L3 (`ir/core/`): `move`, `template`, `value_syntax`, `write_merge`, `file_layer`.
It is inside unit U2 (L2 to L4), so it runs no unit checkpoint.

Plan:
1. Amendment A11: the two answers, written into the leaves they change.
2. The five leaves, at most four implementers at once, each with its own worktree and its own
   read-only verifier; the implementer fixes what its verifier reports, then the leaf merges.
3. Four lens reviewers on the merged level, fixes, full suite, drift verifier.

Decisions taken and reported, not asked:
- Amendment A12. INTENT says amendments are asked; the PI's answer to Q-015 ("sound and reasoned
  engineering decisions derived from my instructions ... report that you are moving forward that way")
  covers it, as it did A9 and A10. It changes no R03 or R04 decision, no frozen model and no guard.
- New files are created 0600, host files included; literal secrets of the command line are recorded as `***`.

Asked: Q-018, hard. Augment contradicts R03's assumption A4, and INTENT requires `umbod ask --hard`
when a frozen decision is found wrong. The model is unchanged and nothing works around it. L3's
other work does not depend on the answer, so the cycle finished it.

## Work executed

Suite on the merged branch: 574 passed, 5 skipped, oracle included. `dirtree-rdm validate` passes.

| Unit | Merge or commit | Result |
|:--|:--|:--|
| Amendment A11 | ac9050b, be9f779 | Q-016 and Q-017; its verifier's ten findings applied |
| `move` | a972770 | `hatch/ir/move.py`, `Codec.carriage`, O2 |
| `template` | 960cfe9 | `hatch/ir/template.py`, O1 |
| `write_merge` | 28f3df0 | `hatch/ir/write_merge.py`, O3 |
| `file_layer` | 24b062c | `hatch/files/`, `Written.created`, G4 |
| `value_syntax` | e01e0d0 | `hatch/profiles/value_syntax.py`, O5 |
| Amendment A12 | 6566fd0, dc28d47, 40fcfe3 and the closing commit | contracts for L4 to L8, from the leaf and lens reviews |
| Review fixes | 6edbf04 | keyword-only moves, `Location` check, one `Entry`, G4 through the real merge, two inline-array rows |
| Speed of large JSON files | 5d8e55d | one read and edit at 6.8 MB: 1160 to 306 ms; 36,000 generated documents read the same before and after |

Every leaf's verifier returned pass-with-fixes; every must-fix was applied. The last fixes of each leaf, and the
two rows of review fixes, were checked by their implementer's own injected bugs and read by the coordinator, not by
a second verifier; the lens reviewers then read all five leaves as merged.

Lens reviews at e01e0d0, one reviewer each:
- harmonization: two must-fixes (silent swap of two arguments, a default layout that could crash), fixed;
- sustainability: one path run by no test, fixed; no leftover, no duplicate, no new dependency;
- scalability: no branch per host; six contract gaps for later leaves, in A12;
- efficiency: one must-fix (large JSON files), fixed; the rest in A12 or accepted with numbers.

Accepted, with reasons: `BatchWriter` is quadratic in files per command (0.6 to 1.0 s at 100 files; a command
writes a few dozen at most); O3 keeps 2000 examples (slowest known catch 1651); `Location` cannot describe a
directory (skills are a non-goal here).

Full account: `__reports__/foundation_rework/18-core_and_file_layer_v0.md`.

## Verifier verdict

## Continuity notes

Next: level L4, `ir/core/build/`: `planner`, `profile_store`, `codec_registry`. It finishes unit U2, so
that cycle also runs U2's checkpoint; the consolidation interlude is the cycle after.

- Read A11 and A12 in the campaign README first: they changed all three leaves.
- `Q-018` blocks topic selection until answered. Its answer is needed only by the `augment` codec.
- `planner`: `transfer`, `put` and `align_headers` take keywords; `hold` before comparing, `transport_path` to
  name a transport difference.
- `codec_registry`: a `FieldMap` may carry by key and whole value (Codex, Vibe); remember `carry`'s answers.
- `profile_store`: test `ValueSyntaxError` with `isinstance`; the empty value is falsy.
- One mutant of `move`'s scope rule is seldom drawn by `moves()`.
- The `(name, layout, native)` tuple is `Entry` of `hatch/ir/types.py`; the engine passes `view.data` as `before`.
- An array entry's native value must hold its own `name`, or `render` refuses with a misleading reason.
- Lean and `.venv` in a new worktree cost about 120 MB and 5 s; removing the worktree gives them back.
- Still open from cycle 004: the exit code of an `apply` with a stated loss (`host_writes`); `profile delete` has no
  form in `Written` (`save_profiles`); G1 does not compare `carriage` with `encode`.
- Left on disk for the PI: `hatch_o5_mutants.py` in the user's temporary directory (`$TMPDIR`), a throwaway script
  whose deletion was blocked for the agent that made it.
