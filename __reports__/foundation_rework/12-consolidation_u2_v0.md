---
type: findings
topic: foundation_rework
date: 2027-01-02
version: v0
prior-version: none
key-metric: planted bugs in G1's blind spots caught: 3 of 3 (prior: 0 of 3; one throwaway codec)
decision-required: confirm
---

# Foundation rework — U2 consolidation (v0)

Consolidation interlude of checkpoint unit U2 (core, levels L2 to L4), cycle 007. Two independent
read-only reviewers read `cycle/foundation-rework/003..HEAD` without the implementers' reports: one
the source, one the tests. Each finding is fixed or deferred below; none needed a question. Tags:
**obs** = read or ran it; **inf** = deduced.

## Headline Result

The core is sound: neither reviewer found a bug that corrupts data (obs). The weak point was in the
tests. G1, the guard of every codec, took part of its answers from the code it checks, so three
planted bugs passed it. It now catches all three, the third on most runs. This matters now, because the twelve codecs come
next and G1 is what judges them.

| | Before | After |
|:--|:--|:--|
| Planted bugs G1 catches (key no fixture shows; concept forgotten; concept no longer required) | 0 of 3 | 3 of 3 |
| Guards and oracle, wall time | 11.2 s | 5.7 s |
| Full suite | 653 passed, 5 skipped, 24 xfailed | the same |
| `hatch/` lines in the files touched | 3,091 | 3,108 |

The source did not shrink: the gain is that each rule has one owner. Times are single runs on a
shared machine, the first by a reviewer and the second by the coordinator, so read them as an order of magnitude.

## Fixed in this interlude

### Source

| Finding | Fix |
|:--|:--|
| `_write_bag` repeated the reader's rule on which key hides which | It writes the key, reads the entry back, and keeps the key if nothing else changed |
| References, syntax and home variable passed through every text constructor | One value, `Spelling` |
| The home directory was always written as `HOME` | `USERPROFILE` on Windows, as R03's M1 says. **The one intended change of behaviour**, on Windows only. No lasting test today; OpenCode's planned fixture row expects it |
| File bytes read in three places (a fourth turned up in `read_batch`), each with its own error text | `hatch/files/reading.py`; `parse_file` takes bytes already read, which `engine` needs (A12) |
| A walk through type aliases that no spec field uses | Removed; only unions are opened |
| String and comment patterns written twice in the JSONC and TOML lexers | Written once |

Evidence that nothing else changed (obs): each of the two source branches was compared with the old
code by its implementer, then by a separate verifier with other inputs, hundreds of thousands of entries for the
codecs' common code. Three unintended differences came out:

- **Text of a loss.** Two reasons for a dropped key were merged, and some cases now give the more
  exact one. The verifier found the merged text misleading in one case; it was reworded.
- **Two fields on one native key, with a third key between them.** The old code dropped a key that it
  could keep; the new code keeps it. No planned host has such a table.
- **Container types.** The first version of the alias fix would have listed the fields of a tuple's
  items as a server's own. No field does that today; it was corrected before the merge.

The first version also made every write of an entry about 30 % slower. The read-back now runs only
when the server has host-only keys: 76 µs without any, against 78 to 87 µs before.

The coordinator's own changes (the test branch, the fixes after the reviews, A16) had a separate
read-only verifier too. It found that the first version of G1's key check would have rejected a correct
OpenCode codec, and that one planned G3 row could not catch its bug. Both are fixed.

### Tests

| Finding | Fix |
|:--|:--|
| G1 accepts a native key that is wrong both ways when no fixture shows it | G1 fails when a key of a codec's `FIELDS` is in no fixture. A codec that makes up keys, as OpenCode's will, names their origin in its fixture module |
| G1 compares through `concepts_of`, so what that forgets is never missed | Where nothing is lost, the whole servers are compared too |
| G1 took the required concepts from `move` | Written by hand. Caught on 12 of 15 seeds over three checks; the `Encoding` row asked of `kiro` makes it certain |
| O3 drew 2,000 cases to catch one mutant | That case and its nested form are pinned, 400 drawn |
| O4 gave the model the mode computed by the code under test | Written by hand |
| A branch of `server_specs` no caller reaches | Deleted |

The G1 fixes change no promise. R03 says G1 catches "a codec that renames, drops or reshapes a field",
and the codec leaves already ask for these rows by hand. So they were applied and are reported here
rather than asked. There are still 14 guards.

## Deferred, with reason

Carried into the roadmap by amendment A16, except where noted.

| Finding | Reason | Handled by |
|:--|:--|:--|
| The planner projects the source twice and slows a little more than linearly (200 servers: 85 ms) | Too fast to notice; `engine` builds one universe per target | `engine`, then U4's interlude |
| `redaction.secret_places` has no caller | The output must hide secret values, and may need it | `cli_frame`: use it or delete it |
| `write_merge` raises on values nested some hundreds of levels deep | It is one more failure of a single file | `engine` |
| `store.rename_profile` losing its check would overwrite a profile with no backup, and no test sees it | Fits G12's rule, "refused before any file is touched" | `engine`, a row beside G12's |
| `locate` on a profile path could look in the profiles directory | G12 already plans the case | `engine`: the row asserts the file |
| Four planner mutants pass every guard: header case not aligned, `env` under a remote server, `changed` empty, `note` missing | They need the CLI. The last two only affect display, which R06 leaves untested | `cli_frame`: two G3 copy rows for the first two |
| G1's expected-fail marker would hide a broken codec lookup once the codecs exist | It is needed until then | `codecs/` gate |
| G1 will take about 9 s with twelve codecs, not 2.5 s | Measured on stand-ins; profile the real ones | `codecs/` gate |
| A wrong `args` length is caught on half the seeds | Needs a real codec | `kiro`, an `Encoding` row |

Left as they are:

- **"Names a host, not a profile" is checked in two places.** It is one condition; sharing it costs more lines than it saves.
- **Three test rows that duplicate others** (G9 `scheme_stays`, two G4 rows run over four formats). They cost milliseconds and read well.
- **A BOM at the start of a profile, and `transport` as a key of a server table,** are untested. Profiles now go through the same decoder as host files, whose BOM G4 covers.

## Where each reviewer finding went

| Outcome | Source reviewer | Test reviewer |
|:--|:--|:--|
| Fixed | 1, 2, 3, 4, 5, 6 | 1, 2, 3, 4, 6, 7 |
| Deferred | 7, 8, 10 | 5, the four planner mutants, `locate`, `rename_profile`, the run time |
| Declined | 9 | 8, 9, 10, and a lasting test for the codec registry, which G1 exercises for every host |

## What I am uncertain about

- No real codec exists yet. The comparisons of `common.py` and the G1 proofs use stand-in tables;
  `kiro` is the first real test.
- The Windows home variable was checked by simulating the platform, not on Windows. It follows the
  machine Hatch runs on, not the argument of `build(platform)`; the two are equal in production.
- For a host with two layouts, G1's new check covers the default layout only.
- Interlude rule 3 and INTENT ("never applied unasked", 2026-12-25) say that a change to a guard or to
  the roadmap is asked. I read both with your later answer to Q-015 (2026-12-27) and your latest remark: what a documented decision already settles is applied and
  reported. If you want such changes asked, say so and I will.

## Pointers

- `__roadmap__/foundation-rework/README.md`: "Consolidation interlude", Amendment Log (A15, A16)
- `tests/guards/test_g1_projection.py`, `hatch/codecs/common.py`, `hatch/files/reading.py`
- `__threads__/foundation-rework/QUESTIONS.md`: Q-019 to Q-021, answered
