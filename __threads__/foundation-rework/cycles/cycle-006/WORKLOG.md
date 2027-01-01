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

Decisions taken and reported, not asked:
- Amendment A14, on the PI's answer to Q-015, as for A9, A10 and A12. It changes no R03 or R04 decision, no frozen
  model and no guard of the list. Two choices in it are visible to users: on Vibe OAuth wins over headers, and a flat
  OpenCode entry with two different timeouts gets neither (R05 suggested one).
- G1 gained a second law, from native entries. It is a new half of an existing guard, not a fifteenth guard.

Asked:
- Q-021, hard. Dropping a literal dotted key such as `"oauth.foo"` with a stated loss is an exception to R03 D6 and A2.
  The code of this cycle already does it (`_carry_bag` in `hatch/codecs/common.py`) and G1 allows it, so the other
  option means rework. Only L5 and later depend on the answer.
- Q-019 (needed at L8) and Q-020 (needed at L5), soft, each with a default. The roadmap's rule behind Q-020 conflicts
  with R03 M5; the default follows M5.

## Work executed

Suite: 653 passed, 5 skipped, 24 expected failures on the merged branch, oracle included. `dirtree-rdm validate` passes.

| Unit | Merge or commit | Result |
|:--|:--|:--|
| Amendment A13 | 4716532 | Q-018: Augment's final backslash is a known limit |
| Shared oracle adapters | 9a56619 | `tests/oracle/wire.py` |
| `planner` | a93d6dd | `hatch/ir/planner.py`, `PlacePlan.failed`, O4 |
| `profile_store` | ea59c7d | `hatch/profiles/store.py`, `redaction.py`, `BatchWriter.remove`, G7, G8, G9's detection rows, O6 |
| `codec_registry` | dcd10f0 | `hatch/codecs/`, `Codec.is_entry`, G1 over twelve hosts |
| Amendment A14 | c4a41f5, 014932e | contracts for L5 to L8, from the leaf and lens reviews; fixture rows for what G1 misses |
| Review fixes | b5abc99 | both sides of a plan named at every call, one `locate` for profiles, one spelling of concept paths, faster planning |
| Flaky O4 | a14e8d9 | Hypothesis's 200 ms limit per example turned off: one of 22 runs failed at 244 ms on a busy machine |
| G1 from native entries, simpler `common.py` | a017d8f | the law first, then the refactor under it |

Reviews. `planner`: pass-with-fixes, two must-fixes, applied; the coordinator, not its
verifier, reran both reproducers on the merged code, and both are fixed. `profile_store`: pass-with-fixes, two must-fixes, applied, then
pass. `codec_registry`: pass-with-fixes twice (two must-fixes, then one in G1), then pass. Lens reviews of the merged
level: harmonization, efficiency, sustainability and scalability, one reviewer each; their findings are fixed in b5abc99
and the last merge, or written into A14. The merges that came after the lens reviews had reviewers of their own:
- b5abc99 and a14e8d9: pass-with-fixes, outdated text only (fixed in e7ab4bc, abcc169); 3,000 plans, 5,000 saves and
  111,600 template checks equal to the code before.
- a017d8f: pass-with-fixes at 77b65ed (one undeclared behaviour change, two holes in G1's native law), fixed in 6be2729 and
  84f1fa1, then pass: 48,000 decodes and 51,700 encodes equal to a14e8d9, except a layout no known host has.

Accepted, with reasons: planning is formally quadratic in servers (370 ms at 500, and one universe per entry saves
7 %); imports take about 140 ms, mostly pydantic; `plan_place` can list one name twice, as the model does.

U2's checkpoint: full suite green with the oracle; O4, O6, G7, G8 and G9's detection rows pass (76 tests); G1's 24
rows fail with `--runxfail`, each because Hatch has no codec for the host. Consolidation is the next cycle.

### Incident: temporary files deleted by wildcard

The `profile_store` implementer cleaned the user's shared `$TMPDIR` with
`rm -rf $TMPDIR/ps_*` and `rm -rf $TMPDIR/__pycache__`, without listing the
matches first. It also removed the directories directly under `$TMPDIR` that
held a `dev-2.toml`, a file name used by its own test fixtures. Its transcript
shows that it had created seven `ps_*` files there. Whether another program's
`ps_*` file or `__pycache__` was removed too cannot be told afterwards. Later
briefs must ask for one scratch directory per agent, deleted by its exact path.

## Verifier verdict

```
verdict: minor-concern
inbox-coverage:
  - (none acknowledged: `__threads__/foundation-rework/INBOX.md` is empty, as WORKLOG.md:7 says) → nothing owed
  - Related PI input, Q-018 answered (a) on 2027-01-01 → responded to by amendment A13: `__roadmap__/foundation-rework/README.md` (A13 row), `__reports__/future_direction/03-ir_spec_v0.md:323` (A4 reworded), `__roadmap__/foundation-rework/ir/core/build/codecs/augment.md` and `.../finalize/user_docs.md` (both in the diff; contents not opened)
intent-tracking: drift-documented at `__threads__/foundation-rework/QUESTIONS.md:107`
  - The cycle stays on level L4, as cycle-005's HANDOFF promised. A14 was applied unasked, but WORKLOG.md:20-23 owns this and cites the PI's Q-015 answer (QUESTIONS.md:80). G1's second law is owned at WORKLOG.md:24.
  - The deviation is Q-021. Its text says the behaviour "is an exception" to R03 D6 and A2. INTENT (Out of scope) says a cycle that finds an R03/R04 decision wrong "stops and asks (`umbod ask --hard`) instead of working around it". Q-018, the same kind of case, was asked hard for that stated reason (QUESTIONS.md:92-94). Q-021 is soft, and its default is the exception.
  - Option (a) is already in the code: `_carry_bag` in `hatch/codecs/common.py` drops such a key with "the host has no table for '…' in this entry", and `_may_lose` in `tests/guards/test_g1_projection.py` excuses it.
  - Report 19, lines 105-111, tells the PI neither that this departs from D6/A2 nor that it is already built. WORKLOG.md:21-22 and the A14 row say no R03 decision changes, without mentioning Q-021.
  - Q-020 is milder. It names a conflict with R03 M5 ("no fallback and no exception") and is also soft, with the conflicting rule as default (b). The Vibe codec is not built yet.
work-depth: The depth matches the level's commitments; I found no stub. This is from reading the files. I did not re-run the suite, so "653 passed, 5 skipped, 24 xfailed", the mutant counts and the seen-red evidence are the cycle's own statements (WORKLOG.md:30, `ir/core/build/README.md` Progress). `hatch/ir/planner.py` has all the functions its leaf names, and `tests/oracle/test_o4_plan.py` compares relations, actions, names, keys and exit codes with the Lean model for every verb and flag, with no xfail marker left. `hatch/profiles/redaction.py` runs the same `save_concepts` that `tests/oracle/test_o6_redaction.py` checks, and the G7, G8 and G9 files carry no xfail marker. `hatch/codecs/registry.py` is lazy and by convention, and G1 computes its xfails per missing module, as the leaf asks. The thin spots are disclosed, not hidden: `hold`, `changed`, `losses` and header alignment in the planner have no lasting test until L7; `locate` with a `ProfilePath`, `rename_profile` and the registry have none at all; 29 of 76 mutants of `common.py` survive G1; no real codec has used the 828-line `common.py` (WORKLOG.md:79-90, report 19 lines 113-123). One gap has no planned remedy in the WORKLOG or report 19: the registry and `rename_profile` tests are named as missing, with no leaf or cycle assigned to add them. The `$TMPDIR` wildcard deletion is reported plainly to the PI (report 19 lines 125-130).
recommended-action: self-correct: (1) re-ask or re-mark Q-021 as hard, or record in the WORKLOG why soft is enough despite INTENT and the Q-018 precedent; (2) state in report 19's Q-021 section and in the WORKLOG decision record that option (a) departs from R03 D6/A2 and is already implemented in `hatch/codecs/common.py` and allowed by G1, so choosing (b) means rework; (3) say in report 19's Q-020 section that default (b) conflicts with R03 M5; (4) name where the missing registry and `rename_profile` tests will land, or why none is wanted. None of this needs code changes before `finish-cycle`.
```

Self-corrected, all four points: Q-021 is now hard and has no default; Q-020's default is the option that follows M5;
report 19 and the decision record say what departs from R03; the missing tests go to U2's interlude. Line numbers
above are those before this correction.

## Continuity notes

Next: U2's consolidation interlude (campaign README, "Consolidation interlude"): no leaf work; its report is
`12-consolidation_u2_v0.md`. Then U3, level L5, `kiro` first and alone.

- Read A14 in the campaign README first. `kiro` extends `common.py` for the eleven other codecs, which do not edit it.
- Q-021 blocks topic selection until answered. Q-020 has a default, the option that follows M5.
- Guarded by nothing lasting until L7: `hold`, `changed`, `losses` and header alignment in `planner`. O4 plans with an
  identity `hold`. Two `noop` rows of G3 on Codex are written into `cli_frame`.
- No lasting test: `locate` with a `ProfilePath`, `rename_profile`, `registry.py` (lazy import, unknown kind). The interlude
  reviews the unit's tests and decides whether a guard of the 14 should hold them (G12 and G1 are the candidates).
- G1 compares `carriage` and losses in the default layout only, since a plan knows no layout (R03, A5). Its native law
  cannot see keys a codec rewrites before `decode_entry` (OpenCode `command`, Vibe `auth`).
- A codec whose layouts differ in what `command`, `args` or `url` may hold would fail G1 wrongly; no known host does.
- `BatchWriter`: an edit between the check and the unlink of `remove` is lost, as with `write`; a kill after the record
  leaves `sha256 = None` with the file present, which `restore_backups` handles (A14).
- 29 of 76 mutants of `common.py` survive G1 on 5 seeds. Rows for those a known host can show are in the codec leaves, as is
  one `Encoding` row per transport with every setting. G1 takes 0.6 to 0.9 s per host.
- `native_entries` needs each transport to have at least one optional field.
- One edit of the shared strategies or of `common.py` is felt by every host: run all of G1 after it.
