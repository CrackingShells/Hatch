---
type: findings
topic: foundation_rework
date: 2026-12-28
version: v0
prior-version: none
key-metric: level L2 done, 3 of 3 leaves; suite 523 passed, 5 skipped
decision-required: steer
---

# Foundation rework — IR types, Lean oracle, host-copy guard (v0)

Cycle 004 is roadmap level L2, the first level of unit U2. No user-visible behaviour changed: the
new code is not called by the CLI yet. Tags: **obs** = read or ran it; **inf** = deduced.

## Headline Result

| Leaf | What exists now | Evidence (obs) |
|:--|:--|:--|
| `canonical_ir` | `hatch/ir/`: the host-independent server type, the codec contract, the plan types; Hypothesis strategies for them | 3000 generated specs checked, then the throwaway checks deleted |
| `oracle_harness` | One executable through which a Python test asks any of the six frozen Lean models for the right answer | the 22 cases of report 02 answered as recorded; 0.05–0.1 ms a case; the frozen models are unchanged |
| `host_copy_guard` | Three end-to-end rows of today's `hatch mcp sync --from-host --to-host` | each row seen red under an injected bug |

Suite: 523 passed, 5 skipped, in about 10 s. The documentation builds.

```mermaid
graph LR
    L2["L2: types, oracle, copy guard"]:::done --> L3["L3: template, value syntax, move, write merge, file layer"]
    L3 --> L4["L4: planner, profiles, registry"]
    L4 --> L5["L5: the host codecs"]
    classDef done fill:#166534,color:#bbf7d0
```

## What the reviews caught

Each leaf had its own reviewer. Three more then read the merged level: one for harmonization, one for
sustainability, one for scalability and efficiency together. All their must-fix findings are fixed. The
scalability part found no per-host branch in the new code.

| Finding | Why it mattered |
|:--|:--|
| The first oracle test after each build failed on a time limit (about 1 s against 200 ms) | Every L3 leaf starts from a fresh build, so each would have met a false red |
| Python says `True == 1` | A user changing `true` to `1` would have been told "unchanged" and nothing written. One comparison, `equal_as_json`, is there for every later module to use; nothing calls it yet |
| With elan installed but not the pinned Lean, a plain test run started a toolchain download (3.0 GB once installed) | The Lean tests now skip and give the install command |
| Several later leaves named functions that could not be called as written | Amendment A10 |

## Amendments, reported rather than asked (Q-015)

None changes a decision of R03 or R04, a Lean model, or the list of 14 guards.

- **A6, A7, A8** record the answers to Q-015, Q-012 and Q-013. Choices made inside A7: the dead
  documentation link in the issue forms becomes the Read the Docs address, also in `mkdocs.yml`; the
  empty `assignees` go; the host is a free-text field; the pull request template has no checklist. A8
  covers the wheel; the source archive may still carry the tests.
- **A9** closes four gaps in the IR contract: a codec hands out what it can carry; a file that cannot
  be read has a form in the plan; keys that are not servers are told apart from servers; a written
  file records whether Hatch created it.
- **A10** aligns later leaves with the types and the oracle as built. The one with a visible effect:
  the plan compares what a host will really hold after the write. As first drafted, a setting a host
  cannot keep would have shown as a difference after every `apply`, which the frozen intents forbid.
  `add` on an existing name merges, as decided in R03 (M5); R02's older help text said "replaced".
  Issue forms and the pull request template move to a leaf of their own, so there are 40 leaves.

## What the next levels should know

- An oracle worktree costs about 120 MB and 4–5 s to build once; removing the worktree gives it back.
- Loading the new types adds about 9 ms to `import hatch`. Start-up time today is mostly the old `hatch/__init__.py`,
  which `switch` removes.
- G1's generated rows will add an estimated 2.5 s to the suite for twelve hosts.
- Adding a host later takes one codec module, one fixture file and one line in the host list (inf:
  the registry does not exist yet). A user's profile with that name then stops resolving, so the
  release notes must name the host.

## What I am uncertain about

- `equal_as_json` has no committed test. It agreed with the Lean model on 4000 and then 6000 generated
  pairs, in throwaway checks. A unit test was written and removed, because it would have been a guard
  beyond the approved 14. O3, in the next level, covers it: in simulated runs it caught a plain `==` in
  200 of 200.
- No oracle guard exists yet. The harness is proven by throwaway checks; O1 to O6 come with L3 and L4.
- The changed test job in `publish.yml` was checked locally with `CI=true` and `actionlint`. Its first
  real run is the push of this cycle to draft PR #59.
- Lean tests were run on macOS only.
- `equal_as_json` treats `1` and `1.0` as equal, as the model does. TOML tells them apart; whether a
  host cares was not checked.

## Open questions

- **Q-016**: when Hatch created a file, should `hatch restore` delete it? Recommended: yes, if its
  content is still exactly what Hatch wrote. Nothing waits on it before L8.
- **Q-017**: when `apply` meets an environment variable or header that only the host has, does it stay?
  R04 settles this for `save` (it stays). For `apply`, R03 says both "one rule for every move" and that
  all variables together are one value. Recommended: it stays. It is needed by L4.

## Pointers

- `__roadmap__/foundation-rework/ir/`: the level's leaves and Progress notes
- `__threads__/foundation-rework/QUESTIONS.md`: Q-012 to Q-017
- `__reports__/foundation_rework/02-oracle_probe_findings_v0.md`: where the oracle design came from
