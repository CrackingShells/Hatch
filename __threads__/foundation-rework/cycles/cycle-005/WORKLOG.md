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
| Guard of that speed-up | d0afeb6 | G4's files gain brackets inside comments and strings; three broken patterns that passed now fail |

Every leaf's verifier returned pass-with-fixes; every must-fix was applied. The last fixes of each leaf, and the
two rows of review fixes, were checked by their implementer's own injected bugs and read by the coordinator. The lens
reviewers read the level at e01e0d0, before 6edbf04 and 5d8e55d. Those two merges got their own independent
reviewer after the drift verifier pointed at the gap: pass, no wrong edit. It compared old and new code on
40,415 generated documents and 121,245 renders, with no difference. Its minor findings: G4 did not guard three of the four cases
of the new pattern (closed, see the table); a `FileView` value changed in place is not written (now
stated on the class); the `Location` check has no test (left, see Continuity).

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

```
verdict: minor-concern
inbox-coverage:
  - No INBOX item acknowledged: `__threads__/foundation-rework/INBOX.md` holds only its heading, and WORKLOG.md:3-6 says so → nothing owed
  - PI answer consumed, Q-016 (restore deletes a file Hatch created) → `__roadmap__/foundation-rework/ir/core/build/codecs/engine/cli/verbs/restore_backups.md` (A11); `Written.created` in `hatch/ir/types.py` and `hatch/files/batch.py`. The restore verb itself is planned for L8
  - PI answer consumed, Q-017 (apply keeps a host's extra env variables and headers) → `hatch/ir/move.py` (`_MAPS`, `concepts_of`, `universe_of`, `align_headers`); `__roadmap__/foundation-rework/ir/core/move.md` and `.../build/codecs/engine/engine.md` (A11)
intent-tracking: drift-documented at `__threads__/foundation-rework/cycles/cycle-005/WORKLOG.md:18`. INTENT says a roadmap amendment is "asked, never applied unasked"; A12 was applied unasked, citing the PI's answer to Q-015, and is repeated in `__reports__/foundation_rework/18-core_and_file_layer_v0.md:66`. INTENT.md itself still has the old rule. Otherwise the work tracks INTENT: one level (L3), inside U2, as cycle-004's HANDOFF announced; no file under `__design__/` touched; the A4 contradiction raised as hard question Q-018 instead of being worked around.
work-depth: The depth matches the level's commitments. All five leaves have real modules (`hatch/ir/{move,template,write_merge}.py`, `hatch/files/{formats,batch,jsonc,toml}.py`, `hatch/profiles/value_syntax.py`) and guards with no `xfail` left: `tests/oracle/test_o{1,2,3,5}_*.py` compare against the Lean driver, and `tests/guards/test_g4_file_layer.py` has 44 cases by my count of its rows, compared byte for byte, covering backup-before-replace, concurrent edits, links and read-only files. One corner is under-reported. The lens reviews ran at e01e0d0 (WORKLOG.md:47). The review fixes (6edbf04) and the speed change (5d8e55d) landed after that, and no independent reviewer read them. The speed change rewrites the bracket walk in `hatch/files/jsonc.py` (`members`, `TO_BRACKET`) that locates every JSON entry to splice, and changes how `render` in `hatch/files/formats.py` gets its document. Mitigations: `render` re-reads its result and refuses a mismatch, and the WORKLOG reports 36,000 generated documents reading the same before and after. WORKLOG.md:43-45 discloses the missing second verifier, but its closing clause, "the lens reviewers then read all five leaves as merged", can be read as covering those fixes. Report 18 (line 40) says only that each leaf had a reviewer and four more read the merged level, and its uncertainty section omits the gap, so the PI would not learn of it there. Not verified here: I did not run the suite, so "574 passed, 5 skipped", the seen-red counts (23, 19 and 8 injected bugs) and the timings are the cycle's own statements; the mutants and fuzz runs were throwaway and are not in the repository.
recommended-action: self-correct: add one line to "What I am uncertain about" in `__reports__/foundation_rework/18-core_and_file_layer_v0.md` saying that 6edbf04 and 5d8e55d landed after the lens reviews and were checked only by their implementer and the coordinator, and make WORKLOG.md:43-45 say the lens reviewers read e01e0d0, before those commits (or have a read-only verifier read the two merges). Then finish the cycle.
```

Self-corrected: a read-only reviewer read the two merges (result under "Work executed"), and the WORKLOG and
report now say which commits each reviewer read. The line numbers above are those before this correction.

## Continuity notes

Next: level L4, `ir/core/build/`: `planner`, `profile_store`, `codec_registry`. It finishes unit U2, so
that cycle also runs U2's checkpoint; the consolidation interlude is the cycle after.

- Read A11 and A12 in the campaign README first: they changed all three leaves.
- `Q-018` blocks topic selection until answered. Its answer is needed only by the `augment` codec.
- `planner`: `transfer`, `put` and `align_headers` take keywords; `hold` before comparing, `transport_path` to
  name a transport difference.
- `codec_registry`: a `FieldMap` may carry by key and whole value (Codex, Vibe); remember `carry`'s answers.
- `profile_store`: test `ValueSyntaxError` with `isinstance`; the empty value is falsy.
- `Location` refuses a default layout outside its layouts; no test covers it. `codec_registry` builds the first real ones.
- One mutant of `move`'s scope rule is seldom drawn by `moves()`.
- The `(name, layout, native)` tuple is `Entry` of `hatch/ir/types.py`; the engine passes `view.data` as `before`.
- An array entry's native value must hold its own `name`, or `render` refuses with a misleading reason.
- Lean and `.venv` in a new worktree cost about 120 MB and 5 s; removing the worktree gives them back.
- Still open from cycle 004: the exit code of an `apply` with a stated loss (`host_writes`); `profile delete` has no
  form in `Written` (`save_profiles`); G1 does not compare `carriage` with `encode`.
- Left on disk for the PI: `hatch_o5_mutants.py` in the user's temporary directory (`$TMPDIR`), a throwaway script
  whose deletion was blocked for the agent that made it.
