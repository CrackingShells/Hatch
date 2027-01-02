# Foundation rework

## Context

Hatch 0.8 is a package manager whose host layer translates MCP server entries between twelve agent hosts by matching field names, so synonyms are lost (a Kiro server with `disabled: true` arrives enabled on Codex). This campaign replaces it with a canonical IR (R03) read and written by one codec per host, profiles stored as TOML files (R04), and a CLI of verbs over places (R02); it then deletes the environment, package and registry system (R01). Every decision of R01–R04 is mapped to a leaf in R06's decision ledger; six frozen Lean models (R07, R08) are the oracles of the host-independent logic.
The new code is built beside the old one (L2–L8), the entry point switches to it (L9), and the old code is removed in import order (L10–L12). The work accumulates on `umbod-main` behind one draft PR, is checked and consolidated at five checkpoint units, and lands on `main` once, releasing 0.9.0.

## Reference Documents

- [R01 Foundation rework architecture v1](../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — invariants, strip boundary, dependencies, uv, execution model, risks
- [R02 CLI surface study v1](../../__reports__/future_direction/02-cli_surface_study_v1.md) — verbs over places, output rules, help texts (appendix), restore by batch
- [R03 IR spec v0](../../__reports__/future_direction/03-ir_spec_v0.md) — types, codec protocol, move rule, write merge, plan, error model, decisions D/M/I/T/A
- [R04 Profile format v0](../../__reports__/future_direction/04-profile_format_v0.md) — TOML profile files, value syntax, redaction, decisions P/N/VD/RD
- [R05 IR host facts](../../__reports__/future_direction/03-ir_spec_v0_host_facts.md) — per-host tables, locations, open items and citations; each codec leaf cites its section
- [R06 Roadmap design v1](../../__reports__/future_direction/05-roadmap_design_v1.md) — decision ledger, the 14 guards, probes, release units, landing, module layout
- [R07 IR Lean models](../../__design__/ir_spec/) — `projection`, `template`, `write_merge`, `plan`: frozen; oracles of O1–O4
- [R08 Profile Lean models](../../__design__/profile_format/) — `value_syntax`, `redaction`: frozen; oracles of O5, O6

## Goal

Ship Hatch 0.9.0: a cross agent-system configuration tool whose every host read and write goes through the canonical IR, with profiles, R02's verbs, and no environment, package or registry code.

## Pre-conditions

- [x] R03 and R04 accepted by the PI and their Lean models frozen (merged in CrackingShells/Hatch#57)
- [ ] The PI acked this roadmap
- [ ] umbod installed from crates.io and the `foundation-rework` topic set up by the PI (INTENT, interview, cadence)
- [ ] `.commitlintrc.json` and `.releaserc.json` on `CrackingShells/main` accept umbod's commits and release nothing for them (`pi-ack`, `feat(<slug>): scaffold topic`)
- [ ] The pooled reminder "Hatch IR: shared-concept candidates" exists in list Hatch, seeded with R03's four candidates
- [ ] `uv` and `elan`/`lake` are installed on the machine that runs the campaign

## Success Gates

- ⬜ `hatch --help` lists R02's verbs and nothing of `env`, `package`, `mcp`, `create`, `validate`
- ⬜ The 14 guards of R06 (G1, G3, G4, G7, G8, G9, G11, G12, O1–O6) exist, and each leaf's Progress notes record it seen red before green
- ⬜ `uv run pytest` passes; `uv run pytest -m oracle` passes on a machine with `lake`; the suite has fewer tests than the 997 it started with
- ⬜ No test carries `@pytest.mark.confirm`, and every probe's answer is recorded in a report the leaf names
- ⬜ `pyproject.toml` runtime dependencies are `pydantic` and `tomli-w` only, and the description reads "Cross agent-system configuration tool"
- ⬜ Each checkpoint unit U1–U5 has its consolidation report, and every finding in it is fixed or deferred with a stated reason
- ⬜ One PR from `umbod-main` into `main` merged with a merge commit; PyPI has 0.9.0 from it

## Gotchas

**Execution.**
- Depth is order. Siblings share no file; at L5 run at most 4 codec leaves at once, Kiro first as the exemplar.
- Each leaf works in its own worktree with its own `.venv` from `uv sync --frozen`, and runs everything through `uv run`. uv clones from its shared cache, so a `.venv` takes about 2–3 MiB of real disk (measured in cycle-000). From L1 on, nothing uses the `forHatch-dev` conda environment.
- Give back at each merge: remove the leaf's worktree, delete its task branch, stop any process it started. Every dispatch brief repeats this rule.
- A leaf runs the tests it touches. The full suite runs at the end of each checkpoint unit.
- Real host files are read only by probe PR3, on a temporary copy, and only key shapes are recorded, never values. Tests use a temporary `HOME` and temporary XDG directories.
- Module layout and data on disk follow R06 "Module and data layout". The old suite stays green until `switch`, because nothing before it edits an old module (except `file_layer` moving `jsonc.py`).
**Tests (designing-tests, software).**
- Guards are the 14 of R06 and no others; G3 also guards the output of `--version` (A4). A leaf that wants a new guard names the plausible bug no existing guard catches, and asks the PI by amendment.
- A guard is committed before the code it guards, marked `@pytest.mark.xfail(strict=True, reason="G<n> before <module>")`. Its leaf's check runs it with `--runxfail` (expected: FAIL). The commit that makes it pass removes the marker. Seen-red evidence goes in the Progress notes.
- O guards are differential tests against the frozen models through `tests/oracle/`. They carry `@pytest.mark.oracle`, run locally and at the end of each unit, and are skipped in CI with a stated reason. Each is seen red by applying, one at a time and locally only, each implementation its model excludes (R06 "Guards" table); mutants are not committed.
- Confirms are plain pytest marked `@pytest.mark.confirm` (registered by `uv_toolchain`), deleted or promoted before the leaf closes. Wobble is deprecated: new tests do not use it.
- Generators are Hypothesis strategies, in the dev group only. No expected value for O1–O6 is written by hand.
- Probes are steps. Each answers its question in a report under `__reports__/foundation_rework/` (`findings` or `observation`), and its throwaway test is not committed. Reports are numbered by level (`01`–`02` U1, `03` codecs, `04` switch, `05` L10, `06` L11; `10` the test-suite triage; `11`–`15` the consolidation interludes of U1–U5); sibling leaves do not edit that folder's `README.md`, and each level's merge lists its reports there.
- A guard file imports the module it guards inside the test, never at the top, so a guard committed before its module fails as expected instead of breaking collection.
- Guard rows that several sibling leaves turn green (G1 per codec, G3 per verb, G9 and G11 through the CLI) compute their marker at collection from whether the module or verb exists, so no sibling edits the guard file.
- The suite is brought toward designing-tests progressively (PI 2026-12-23). A leaf or interlude that touches tests and spots a duplicated or tautological test, or one that was a probe or confirm of past development rather than a guard of logic we own, refactors or deletes it in the same change. A past bug alone does not keep a test: suite size costs dev-cycle time. No dedicated leaves; each consolidation interlude reviews its unit's tests with this lens. Running inventory: `__reports__/foundation_rework/10-test_suite_triage_v0.md`.
**Shared concepts.** A codec leaf that finds two hosts meaning the same thing by bag keys keeps the bag keys, writes an `observation` report under `__reports__/foundation_rework/`, and adds its path to the reminder "Hatch IR: shared-concept candidates". Promoting a candidate to an IR field is an amendment after U3.
**You are never alone.** Every leaf builds on the leaves before it and is the base of the leaves after it, written by other agents. Every implementer and verifier brief repeats these rules.
- Before writing a helper, search `hatch/` and the merged leaves for one that exists (colgrep), and reuse or extend it. A second implementation of a concern the codebase already has is a defect.
- Before the leaf closes, delete what failed attempts left: dead functions, unused fixtures and helpers, commented-out code, stray scripts and scratch files.
- Prefer the integrated solution to the accreting one: one rule over a growing list of special cases, one read of a file per command, imports lazy per command, no work the command does not need. A performance claim is measured, not asserted.
- The verifiers check these alongside the leaf's Success Gates and report what they find; they do not fix.
**Verification** (PI, 2026-12-21). Layered, never one verifier for a whole level:
- Each implementer is paired with its own read-only verifier, which checks the leaf against its spec, its Success Gates and the rules above before the leaf merges; the implementer fixes what it reports.
- At each level merge the coordinator dispatches several read-only verifiers, each with one lens: harmonization across the level's sibling leaves (same patterns, names and error handling, no parallel helpers; critical at L5, where twelve codecs written independently must read as one), sustainability, scalability, efficiency. Findings are fixed before the merge or deferred with a stated reason.
- umbod's drift-from-INTENT verifier runs before every `finish-cycle`. The number of verifiers is sized to the level and to what the machine has free.
**Checkpoint units** (amended 2026-12-21: no release per unit; they are checkpoints on `umbod-main`). Each unit ends with the full suite green (oracle guards included), its gates met, and a consolidation interlude.
| Unit | Levels | Nodes | Consolidation focus |
|:--|:--|:--|:--|
| U1 toolchain | L1 | `uv_toolchain`, `oracle_probe` | one way to run everything (`uv run`); no conda or mamba reference left |
| U2 core | L2–L4 | `ir/` down to `build/` leaves | one write and merge path, one value-syntax parser, IR types declared once; profile store reuses the file layer |
| U3 codecs | L5 | `codecs/*` | code repeated across codecs extracted once all twelve exist; no codec-local file I/O; bag handling shared |
| U4 new CLI beside | L6–L8 | `engine/`, `cli/`, `verbs/` leaves | verbs go through the engine, no verb-local I/O or printing rules; imports lazy per verb |
| U5 0.9.0 | L9–L12 | `switch/` and below | nothing of the old stack left: dead imports, unused fixtures and test helpers, docs references; final size against v0.8.5 |
**Consolidation interlude.** The cycle that finishes a unit's last leaf runs the full suite and the unit's gates and records the result in its HANDOFF. The next cycle is an interlude: no leaf work.
1. A read-only reviewer sub-agent gets the unit's diff (from the previous unit's last cycle tag, or `v0.8.5` for U1, to `umbod-main`) and this section, not the implementers' reports. It lists duplicated helpers and reimplementations of existing code, leftovers of failed attempts, naive or accreting solutions (repeated reads, loops that grow with hosts times entries, eager imports, special cases where one rule fits), and growth no leaf asked for. Each finding names the place, its cost, and the fix.
2. The coordinator writes the findings report `__reports__/foundation_rework/1<n>-consolidation_u<n>_v0.md` and applies the fixes that are refactors: no behaviour change, the 14 guards green, the old suite green before `switch`, one commit per fix.
3. A fix that would change behaviour, a guard, an R03 or R04 decision, or the roadmap is asked (`umbod ask`), not applied. A fix too large for the interlude is deferred with its reason in the report.
4. The verifier checks that every finding is fixed or deferred with a reason. U5's interlude is the last cycle before the PR is marked ready.
**Landing** (writing-release Reviewed PR for a campaign branch; amended 2026-12-21: one draft PR from `umbod-main`, merged once at the end; this replaces R06 "Release units and landing").
1. umbod's PI branch is `umbod-main` (`git config --local umbod.pi.branch umbod-main`), cut from `main` before `umbod init`. Cycles merge into `umbod-main`, never into `main`. Local `main` stays a mirror of `CrackingShells/main` and keeps serving work in the Direct lane; nobody merges `umbod-main` into it by hand. An urgent fix branches from `CrackingShells/main` and lands through its own PR.
2. Once the topic is set up, `umbod-main` is pushed to `CrackingShells` and a draft PR from `umbod-main` into `main` is opened, titled `merge(foundation-rework): land the foundation rework`, body with the why, a link to this roadmap, and the checkpoint units with their status. CI runs on every push to `umbod-main` (tests, commitlint over the range, title check) and releases nothing; a draft cannot be merged.
3. `umbod-main` is pushed after every cycle's merge-back, never with force. A red CI run on the PR is the next cycle's first item.
4. When `CrackingShells/main` moves (a fix, a Direct-lane push), the next cycle fetches it and merges it into `umbod-main` before `begin-cycle`; never rebase, because umbod's tags and snapshot refs hang from the cycle merges.
5. After U5's interlude, the cycle runs the full suite and every Success Gate, updates the PR body, and asks `umbod ask --hard "mark the PR ready and merge?"`. The cycle ends `blocked-on-questions`.
6. The PI marks the PR ready and merges it with a merge commit, never a squash; semantic-release cuts 0.9.0 from the `!` on the `switch` commit. The PI runs `git pull --ff-only` on `main`, answers the question, runs `umbod ack`, and closes the topic.
Who pushes `umbod-main` and opens the draft PR is set by the PI's INTENT; without its authorization the coordinator prepares them and the PI does it.
Deviation from writing-release: "merge-sync" replaces "rebase before merge". `umbod-main` contains `CrackingShells/main` whenever a cycle starts, so CI's verdict on the PR holds for what `main` will contain. Every commit umbod writes passes `.commitlintrc.json` (`pi-ack` type, hyphenated types parsed) and releases nothing (`feat(<slug>): scaffold topic` is a no-release rule in `.releaserc.json`).
**Commits.** Types and scopes from `.commitlintrc.json`; header ≤ 72 characters. Release-type commits (`feat`, `fix`, `refactor`) only under `hatch/`, `pyproject.toml` dependencies or `README.md`; guards are `test`, probes `report`, tooling `build` or `ci`. The only breaking marker of the campaign is on the `switch` commit.
**Non-goals.** Skills, plugins, hooks or any resource kind beyond MCP servers; a snapshot store or undo history; `hatch migrate`; modelling host precedence; security scanning; Hatch-Validator re-adoption; local-scope privacy; `--resolve-env`, GUI hosts' environment, extending the secret name list, `headers_helper`/`env_file` as secret places (R04 open items, PI 2026-12-18); deleting the PI's on-disk leftovers (PR4 lists them, the README says what can go); archiving any external registry repository.

## Status
```mermaid
graph TD
    ir[IR]:::inprogress
    oracle_probe[Oracle probe]:::done
    uv_toolchain[uv toolchain]:::done
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `ir/` | 📁 Directory | 🔄 In Progress |
| `oracle_probe.md` | 📄 Leaf Task | ✅ Done |
| `uv_toolchain.md` | 📄 Leaf Task | ✅ Done |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A1 | 2026-12-23 | `__threads__/foundation-rework/QUESTIONS.md` Q-001 | [] | Test baseline 683 was stale (an old `tests/README.md` line); measured 997 collected under uv in cycle-000, so `uv_toolchain` gate 1, the campaign gate and `release_metadata` (gate, logic, check) use 997; adds the progressive test-triage rule |
| A4 | 2026-12-25 | `__threads__/foundation-rework/QUESTIONS.md` Q-005 | [] | Part of A4 (logged in `ir/core/build/codecs/engine/cli/README.md`): the guard rule says G3 also guards the output of `--version`, still 14 guards |
| A10 | 2026-12-28 | lens and scalability reviews of level L2 (cycle-004) | [] | Contracts between leaves that a reviewer could not implement as written; no R03 or R04 decision, frozen model or guard is added or changed. `move` works on concept → value mappings and owns the one adapter to `ServerSpec`; the plan compares and writes what the target codec reads back of the moved entry, with `encode`'s losses and reasons; `plan_place` states its target, flags and refusals, and what `add` and `remove` plan; O6 runs the `save_concepts` that `save` wraps, and a move into a profile takes env and headers key by key (RD1), host targets waiting on Q-017; `execute` returns `Applied` and `ExecutionResult` goes; `read_file` takes the `Location` alone and TOML has no classes of its own; one JSON comparison and shared test helpers and generators are named where they are used. `retire_docs` steps 4 and 5 move to the new leaf `rework_templates`; R03 and Plan-intent assumption ids in leaves are written with their source, since A1 to A10 also name amendments |
| A11 | 2026-12-31 | `__threads__/foundation-rework/QUESTIONS.md` Q-016, Q-017 | [] | The PI's two answers. Q-017 (a): `apply` is an overlay, so env and headers are one concept per key in every move, and `move`'s `by_key` option goes; this overrides R03's concept list for these two maps only. The frozen models are parametric in the concepts and do not change. `move`, `profile_store`, `codec_registry` and `engine` follow. Q-016 (a): `restore` deletes a file the command created if its bytes are still what Hatch wrote, else stops unless `--force`: `restore_backups`, with rows in G11, no new guard |
| A12 | 2026-12-31 | lens and paired-verifier reviews of level L3 (cycle-005) | [] | Contracts the five L3 leaves settled, written where later leaves use them; no R03 or R04 decision, frozen model or guard is added or changed. `BatchWriter.write` takes the bytes an edit was made from and fails when the file changed since; batches are recorded before each replace; new files are 0600. Entries are plain `(name, layout, native)` tuples from `read_file` to `render`. The recorded command line hides literal `--env`, `--header` and `--set` values. `encode` carries before it prints, and a text a field cannot mean is `Undecodable`. A file may hold a name twice if the command leaves it alone (R03 M3 as decided; the leaf had shortened it). Codec facts for Augment, Gemini, Copilot and Vibe found while building `template` and `file_layer`. From the lens reviews: a `FieldMap` may carry by key and whole value, Copilot has two layouts and its own `is_entry`, a name that a host would read as one it already holds is refused, the engine builds the `MergeContext` and reads each file once, and `carriage_of` remembers its answers |
| A13 | 2027-01-01 | `__threads__/foundation-rework/QUESTIONS.md` Q-018 | [] | The PI's answer, option (a): on Augment, a value ending in a backslash is refused whether or not a reference follows it, as a known limit. R03's assumption A4 is reworded to say so, the frozen Template model does not change, `augment` states the limit instead of waiting for the answer, and `user_docs` tells the user |
| A14 | 2027-01-01 | leaf verifiers and lens reviews of level L4 (cycle-006) | [] | Contracts the three L4 leaves settled and gaps the reviews found, written where later leaves use them; no R03 or R04 decision, frozen model or guard is added or changed. `engine` redacts before it plans a `save`, and a profile's `hold` drops nulls. Removing a profile is `BatchWriter.remove`, with a record `restore` can undo; `delete_profile` goes. `kiro` extends `common.py` for the other eleven codecs (`TableCodec`, `every`, number bounds), and `FIELDS` has a stated shape. Two choices: on Vibe, OAuth wins over headers, and on a flat OpenCode entry two different timeouts are both refused, where R05 writes one. G3's `noop` rows cover what O4 does not. `build`'s gate on landing per unit is replaced by U2's checkpoint |
| A15 | 2027-01-02 | `__threads__/foundation-rework/QUESTIONS.md` Q-019, Q-020, Q-021 | [] | The PI's three answers, each following a decision already taken. Q-019 (a): R04's N9 is checked over the whole profile, and equal values share a name; `engine`, `save_profiles`. Q-020 (a): R03's M5 has no exception, so on Vibe the source wins over the entry Vibe holds; the tie-breaks of A11 and A14 stay only for two settings of one server, and the same correction covers OAuth against headers. The target's concepts give way before the move, as `align_headers` does, so the frozen Plan model does not change; `kiro` adds the hook, `mistral_vibe` uses it, G3 gains a row. Q-021 (a): R03's D6 and A2 state the exception for a literal dotted key; `user_docs`. No guard is added |
| A16 | 2027-01-02 | `__reports__/foundation_rework/12-consolidation_u2_v0.md` | [] | What U2's consolidation asks of later leaves; no decision changes. `codecs/`: each text field takes a `Spelling`, and R03's M1 is applied as written, the home directory being `USERPROFILE` on Windows; G1 wants every key of `FIELDS` in a fixture, and loses its expected-fail marker when the twelve exist; its run time estimate is corrected. `engine`: the call that takes bytes already read is `parse_file`, and G12 asserts the file located and the refusal to rename over a profile. `cli_frame`: two more G3 copy rows, for plan mutants that no guard catches; `secret_places` is used or deleted. G1's own changes make it catch what R03 and the leaves already say it does, so the guards stay 14 |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `uv_toolchain.md` | `task/uv_toolchain` | 8 | cycle 000; report 01: release-asset route (`uv lock` after the bump); suite under uv 971 passed, 26 skipped (997 collected); gate 1 ticked by A1 (Q-001: baseline 997; U1 checkpoint at 16b440f); adds `pip` (dev group, goes with the strip) and `.python-version` 3.12 |
| `oracle_probe.md` | `task/oracle_probe` | 6 | cycle 000; report 02: one core-Lean exe answers all six frozen models; `__design__` unchanged; two departures from `oracle_harness` asked as Q-003 |
