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

Asked, all soft, each with a default: Q-019 (needed at L8), Q-020 and Q-021 (needed at L5).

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

Reviews. `planner`: pass-with-fixes, two must-fixes, applied. `profile_store`: pass-with-fixes, two must-fixes, applied, then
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

## Continuity notes

Next: U2's consolidation interlude (campaign README, "Consolidation interlude"): no leaf work; its report is
`12-consolidation_u2_v0.md`. Then U3, level L5, `kiro` first and alone.

- Read A14 in the campaign README first. `kiro` extends `common.py` for the eleven other codecs, which do not edit it.
- Q-020 and Q-021 are needed at L5; with no answer, their defaults apply.
- Guarded by nothing lasting until L7: `hold`, `changed`, `losses` and header alignment in `planner`. O4 plans with an
  identity `hold`. Two `noop` rows of G3 on Codex are written into `cli_frame`.
- No lasting test: `locate` with a `ProfilePath`, `rename_profile`, `registry.py` (lazy import, unknown kind).
- G1 compares `carriage` and losses in the default layout only, since a plan knows no layout (R03, A5). Its native law
  cannot see keys a codec rewrites before `decode_entry` (OpenCode `command`, Vibe `auth`).
- A codec whose layouts differ in what `command`, `args` or `url` may hold would fail G1 wrongly; no known host does.
- `BatchWriter`: an edit between the check and the unlink of `remove` is lost, as with `write`; a kill after the record
  leaves `sha256 = None` with the file present, which `restore_backups` handles (A14).
- 29 of 76 mutants of `common.py` survive G1 on 5 seeds. Rows for those a known host can show are in the codec leaves, as is
  one `Encoding` row per transport with every setting. G1 takes 0.6 to 0.9 s per host.
- `native_entries` needs each transport to have at least one optional field.
- One edit of the shared strategies or of `common.py` is felt by every host: run all of G1 after it.
