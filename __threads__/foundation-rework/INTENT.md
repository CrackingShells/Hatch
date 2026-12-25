---
topic: foundation-rework
created: 2026-12-21
---

# Brief

## Purpose

Implement the acked roadmap `__roadmap__/foundation-rework/` (39 leaves, 12 levels) and ship
Hatch 0.9.0: every host read and write goes through the canonical IR, profiles are TOML files,
the CLI is R02's verbs over places, and the environment, package and registry system is gone.
The design is settled in R01–R08; cycles implement it and do not redesign it.

## Deliverable(s)

- The roadmap's leaves done in BFS order, each with its status, Progress row and seen-red
  evidence for its guards, recorded through `dirtree-rdm` only.
- The code, tests and docs each leaf's Deliverables name.
- Probe and observation reports under `__reports__/foundation_rework/`, listed in its README
  at each level merge.
- A consolidation report per checkpoint unit U1–U5
  (`__reports__/foundation_rework/1<n>-consolidation_u<n>_v0.md`).
- One draft PR from `umbod-main` into `main`, opened once the topic is set up and merged
  at the end; its merge releases 0.9.0 to PyPI.

## Scope boundaries

**In scope:**

- The roadmap's leaves as written, and amendments the PI approves.
- The campaign README's Gotchas are binding: per-leaf worktrees with `uv sync --frozen`,
  at most 4 codec leaves at once (Kiro first), give-back at each merge, guards xfail-first,
  confirms culled, report numbering, the landing procedure.
- A consolidation interlude cycle after each checkpoint unit (campaign README,
  "Consolidation interlude"): review the unit's diff for duplication, leftovers and
  naive or accreting solutions, then refactor without changing behaviour.
- You are never alone. Every leaf builds on the leaves before it and is the base of the
  leaves after it, written by other agents; each output weighs on the colleagues
  downstream. Every implementer and verifier brief repeats these rules (also in the
  campaign README):
  - Before writing a helper, search `hatch/` and the merged leaves for one that exists,
    and reuse or extend it. A second implementation of a concern the codebase already
    has is a defect.
  - Before a leaf closes, delete what failed attempts left: dead functions, unused
    fixtures and helpers, commented-out code, stray scripts and scratch files.
  - Prefer the integrated solution to the accreting one: think first about how the change
    fits and how it will be maintained; one rule over a growing list of special cases,
    one read of a file per command, imports lazy per command, no work the command does
    not need. A performance claim is measured, not asserted.
  - The verifiers (below) check these alongside the leaf's Success Gates and report what
    they find; they do not fix.
- Per cycle: one roadmap level, never crossing a checkpoint unit's boundary. The cycle
  that finishes a unit's last level also runs the unit's checkpoint; its consolidation
  interlude is the next cycle. L5's twelve codecs are one cycle (at most four at once,
  Kiro first). A cycle that iterates on the PI's review of earlier work is its own cycle.
- Verification is layered, never a single verifier for a whole level:
  - each implementer is paired with its own read-only verifier, which checks the leaf
    against its spec, its Success Gates and the "never alone" rules before the leaf
    merges; the implementer fixes what it reports;
  - at each level merge the coordinator dispatches several read-only verifiers, each
    with one lens: harmonization across the level's sibling leaves (same patterns, names
    and error handling, no parallel helpers; critical at L5, where twelve codecs written
    independently must read as one), sustainability, scalability, and efficiency.
    Their findings are fixed before the merge or deferred with a stated reason;
  - umbod's drift-from-INTENT verifier runs before every `finish-cycle`.
  The number of verifiers is sized to the level and to what the machine has free.
- Landing: the coordinator pushes `umbod-main` to `CrackingShells` after each cycle's
  merge-back (never with force) and opens the draft PR into `main` once the topic is set
  up. Only the PI marks the PR ready and merges it (merge commit), or gives explicit
  authorization to merge in answer to the final hard question (campaign README,
  "Landing").

**Out of scope:**

- The campaign README's Non-goals.
- Changing an R03/R04 decision or a frozen Lean model. A cycle that finds one wrong stops
  and asks (`umbod ask --hard`) instead of working around it.
- A guard beyond R06's 14 without an approved amendment. Any roadmap amendment is drafted
  by the cycle and asked, never applied unasked.
- Committing to or pushing `main`; rebasing `umbod-main`; force-pushing anything.
- Deleting the PI's on-disk data (conda env `forHatch-dev`, registry cache, old Hatch state).
- Writes outside this repo, except the reminders named under Embedded context.

## Done definition

- [ ] All 39 leaves done; `dirtree-rdm validate` passes; every campaign Success Gate ticked
- [ ] The PR from `umbod-main` merged by the PI with a merge commit; PyPI has 0.9.0 from it
- [ ] A knowledge-transfer report for the campaign under `__reports__/foundation_rework/`
- [ ] PI reviewed the shared-concept candidates reminder (promotion is a separate decision)
- [ ] Sustainable: no leftovers of failed attempts in `hatch/` or `tests/` (dead functions,
      unused helpers and fixtures, commented-out code, stray scripts); one implementation
      per concern, no helper duplicating one the codebase already has
- [ ] Scalable: adding a host is one codec module, one fixture file and its registry entry;
      adding a verb is one module and one `VERBS` row; no engine, profile or CLI code
      branches per host
- [ ] Efficient: a command reads only the host files it targets, once; imports are lazy per
      command, so `hatch --help` loads no codec; no network calls; every performance claim
      is backed by a measurement
- [ ] Smaller than v0.8.5: fewer lines under `hatch/`, fewer than 997 tests, runtime
      dependencies `pydantic` and `tomli-w` only
- [ ] Every consolidation finding of U1–U5 is fixed or deferred with a stated reason
- [ ] The development footprint is given back: no worktree, task branch, `.venv` or
      background process left from the campaign

## Embedded context

- Remotes: `CrackingShells` (canonical, releases from `main`) and `LittleCoinCoin` (fork);
  there is no `origin`. umbod's PI branch is `umbod-main` (cut from `main`); local `main`
  mirrors `CrackingShells/main` and is not the topic's to touch.
- Machine (2026-12-21): uv 0.9.18, elan and lake, gh are installed. The `forHatch-dev`
  conda env is unused from U1 on; deleting it is the PI's call.
- Reminders, list "Hatch", scheduling-work namespace `hatch`:
  - pointer `hatch-foundation-rework-impl`: completes when the topic closes; cycles don't
    touch it;
  - `hatch-ir-shared-concepts` ("Hatch IR: shared-concept candidates"): codec leaves append
    observation-report paths to it, via scheduling-work's `sw_write.py` (append-only);
  - review reminders per scheduling-work's reminder contract: title
    `foundation-rework <item-id> — <ask>`, tag `umbod`, field lines
    `id: hatch-foundation-rework-<item-id>`, `cycle: hatch-foundation-rework#<N>`,
    `derived-from:`, and a deadline before the next run.
- Downstream: `hatch-cli-surface` (aliases audit) waits for this topic to close; nothing to do.
