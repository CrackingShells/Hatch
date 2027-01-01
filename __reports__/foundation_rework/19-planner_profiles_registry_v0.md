---
type: findings
topic: foundation_rework
date: 2027-01-01
version: v0
prior-version: none
key-metric: level L4 done, 3 of 3 leaves; unit U2 complete; suite 653 passed, 5 skipped, 24 xfailed
decision-required: decide
---

# Foundation rework — plans, profiles, and the frame for the codecs (v0)

Cycle 006 is roadmap level L4, the last of unit U2 (the core). No user-visible behaviour changed: the
CLI does not call the new code yet. Tags: **obs** = read or ran it; **inf** = deduced.

Three decisions are asked. **Q-021** is a hard question: the topic waits for your answer, because the code departs from
a frozen decision there. **Q-019** and **Q-020** have defaults and wait for nothing.

## Headline Result

| Leaf | What exists now | Guard, and what it was seen to catch (obs) |
|:--|:--|:--|
| `planner` | For each server and each place, what a command would do, and the exit code of `diff` | O4 against the Lean model; 12 injected bugs, each on 10 of 10 seeds |
| `profile_store` | Profiles as TOML files: load, write, find, rename; `save` that never writes a secret unasked | G7, G8, G9 and O6; every bug the roadmap names, and the 6 implementations the model excludes |
| `codec_registry` | The shared code that turns a host's entry into Hatch's form and back, and the lookup of a host's codec | G1, in place for all twelve hosts and expected to fail until each codec is written |

Suite: 653 passed, 5 skipped, 24 expected failures, Lean guards included. The expected failures are G1's two rows for each of the twelve
hosts, which have no codec yet.

```mermaid
graph LR
    U1["U1: toolchain"]:::done --> U2["U2: core, L2 to L4"]:::done
    U2 --> C["next: U2's consolidation"]
    C --> U3["U3: the host codecs, L5"]
    U3 --> U4["U4: engine and CLI"]
    classDef done fill:#166534,color:#bbf7d0
```

## Unit U2's checkpoint

| Gate | Result (obs) |
|:--|:--|
| Full suite, Lean guards included | 653 passed, 5 skipped, 24 expected failures |
| O4 and O6; G7, G8 and G9's detection rows | pass |
| G1 in place, its rows red for want of codecs | 24 of 24 fail with `--runxfail`, each with "no codec" |

## What the reviews caught

Each leaf had its own reviewer, and four more read the merged level: harmonization, sustainability,
scalability, efficiency. Every must-fix is fixed.

| Finding | Why it mattered |
|:--|:--|
| A key inside a table, such as `oauth.foo`, was written back as one key with a dot in its name, with no warning | The setting was lost in silence |
| A very large timeout in a host file crashed the reading | One odd entry would have stopped the command |
| On a host that spells a header its own way, a second `apply` never said "nothing to do", and `unapply` never removed the entry | Found by running a simulated Codex |
| Writing a profile crashed on an invalid character, with the whole profile, secrets included, inside the error | It is now a refusal that names the key only |
| G1 could not see a wrong handling of two key names for one setting: 13 of 20 injected bugs passed | G1 now also starts from entries as a host may hold them. What it still misses has rows written into four codec leaves |
| G1 would have failed a correct codec of a host with two layouts | OpenCode and Copilot have two |
| Planning checked the same text many times | 12 hosts with 50 servers each: 773 to 496 ms (obs, simulated codec) |

The fixes that came after those reviews were read by reviewers of their own: one found no change of behaviour over about 120,000 comparisons; the other found one (a table kept before was dropped
with a warning) and two holes in the new test. All three are fixed, and the same reviewer then passed them: 48,000
entries read as before (obs, simulated codecs).

## Behaviour you will see once the commands use this code

- **`save` refuses a literal secret** and names where it is, never its value. `--redact` replaces it by a
  variable, `--keep-secrets` stores it. A suspicious argument or URL is only warned about.
- **`diff` exits** 0 when equal, 1 when everything on the left is also on the right, 3 the reverse, 4
  when they overlap, 5 when they share nothing. 2 stays the error code.
- **Deleting a profile** keeps a backup that `restore` can put back, readable by its owner only.
- **A profile is strict:** an unknown key, a wrong type or another `schema` is an error with file and key.

## Amendments

**A13** records your answer to Q-018 (Augment's backslash). **A14** writes what this level settled into the
leaves that use it. It is reported rather than asked, as your answer to Q-015 allows; it changes no R03 or R04
decision, no Lean model and no guard of the list (Q-021, below, is apart). Two of its choices are visible:

- **Mistral Vibe** takes either OAuth or static headers, never both. When a server has both, Hatch writes
  OAuth and states each header as lost.
- **OpenCode's old flat layout** has one number for two timeouts. When they differ, Hatch writes neither and
  says so. R05, the host facts, suggested writing one; that would silently change the other.

## The three questions

**Q-019. Two servers, one variable name.** Servers `a` and `b` hold different secrets under `API_KEY`.
`save --redact` turns both into `${API_KEY}`, and a later `apply` would give one server the other's secret.

| Option | What you would see |
|:--|:--|
| (a) refuse when the values differ — recommended, default | The command names both places and saves nothing; equal values share the name |
| (b) put the server's name in front of each variable | `A_API_KEY`; changes a decision of R04 |
| (c) only warn | The mix-up stays possible |

**Q-020. Vibe holds one header with a variable.** The profile has `X-Key: ${K}`, Vibe has
`Authorization: ${T}`. The roadmap's rule keeps `Authorization`, against R03's M5 (the source's values win).

| Option | What you would see |
|:--|:--|
| (a) the source wins, as M5 says — recommended, and the default if the frozen plan model allows it | `apply` replaces Vibe's header and shows it in the plan |
| (b) keep the rule, as an exception to M5 | `apply` writes nothing and warns; `diff` says equal; `unapply` removes the entry though its credential is another |

**Q-021. A key literally spelled `"oauth.foo"`.** In an entry without OAuth, on a host that has an `oauth` table, Hatch
cannot tell it from `foo` inside `oauth`. R03 (D6, A2) says every key of a host survives on that host, so (a) is an
exception to it. **The code already does (a)**, and G1 allows it; only L5 and later depend on the answer.

| Option | What you would see |
|:--|:--|
| (a) accept as a documented limit — recommended | The key is dropped with a warning when Hatch rewrites that entry; no host is known to use one |
| (b) keep such keys apart | Nothing lost; the shared codec code is reworked, and every codec names its keys differently |

## What I am uncertain about

- **No real codec exists.** Everything about hosts ran on simulated codecs written from R05. L5 is the first
  contact with real files.
- **Part of the planner has no lasting test:** the losses and changes it lists, and the alignment of header
  names. The Lean model does not cover them. They were checked by throwaway tests, and A14 adds rows to G3, at L7.
- **Finding and renaming a profile file, and the codec lookup,** have no lasting test either; each was run by hand. U2's
  consolidation, the next cycle, decides whether one is worth keeping.
- **G1 still misses some bugs of the shared code:** 29 of 76 injected ones passed on all 5 seeds. Those that a known
  host can show have rows written into the codec leaves; they protect nothing until the codecs exist.
- **G1 will take 7 to 10 s** for twelve hosts, against the 2.5 s estimated (inf, from 0.6 to 0.9 s measured per host).
- **Windows** was not run.

## An incident on your machine

One sub-agent cleaned your temporary folder (`$TMPDIR`) by pattern instead of by exact path: `ps_*`, `__pycache__`,
and the folders directly in it holding a file named `dev-2.toml`. These match its own test files, but it did not
list them first. I cannot tell whether a file of another program matched too. Every later agent had to use one
folder of its own and delete it by its exact path.

## Pointers

- `__roadmap__/foundation-rework/ir/core/build/`: the leaves, their gates and the Progress table
- `__threads__/foundation-rework/QUESTIONS.md`: Q-019 to Q-021
- `hatch/ir/planner.py`, `hatch/profiles/`, `hatch/codecs/`: the code
