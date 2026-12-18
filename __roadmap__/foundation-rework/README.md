# Foundation rework

## Context

Hatch 0.8 is a package manager whose host layer translates MCP server entries between twelve agent hosts by matching field names, so synonyms are lost (a Kiro server with `disabled: true` arrives enabled on Codex). This campaign replaces it with a canonical IR (R03) read and written by one codec per host, profiles stored as TOML files (R04), and a CLI of verbs over places (R02); it then deletes the environment, package and registry system (R01). Every decision of R01–R04 is mapped to a leaf in R06's decision ledger; six frozen Lean models (R07, R08) are the oracles of the host-independent logic.
The new code is built beside the old one (L2–L8), the entry point switches to it (L9), and the old code is removed in import order (L10–L12). The work lands on `main` in five release units; the last one releases 0.9.0.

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
- [ ] The pooled reminder "Hatch IR: shared-concept candidates" exists in list Hatch, seeded with R03's four candidates
- [ ] `uv` and `elan`/`lake` are installed on the machine that runs the campaign

## Success Gates

- ⬜ `hatch --help` lists R02's verbs and nothing of `env`, `package`, `mcp`, `create`, `validate`
- ⬜ The 14 guards of R06 (G1, G3, G4, G7, G8, G9, G11, G12, O1–O6) exist, and each leaf's Progress notes record it seen red before green
- ⬜ `uv run pytest` passes; `uv run pytest -m oracle` passes on a machine with `lake`; the suite has fewer tests than the 683 it started with
- ⬜ No test carries `@pytest.mark.confirm`, and every probe's answer is recorded in a report the leaf names
- ⬜ `pyproject.toml` runtime dependencies are `pydantic` and `tomli-w` only, and the description reads "Cross agent-system configuration tool"
- ⬜ Five landing PRs merged with merge commits; PyPI has 0.9.0 from the U5 landing

## Gotchas

**Execution.**
- Depth is order. Siblings share no file; at L5 run at most 4 codec leaves at once, Kiro first as the exemplar.
- Each leaf works in its own worktree with its own `.venv` from `uv sync --frozen`, and runs everything through `uv run`. uv's cache is shared, so a `.venv` costs little disk. From L1 on, nothing uses the `forHatch-dev` conda environment.
- Give back at each merge: remove the leaf's worktree, delete its task branch, stop any process it started. Every dispatch brief repeats this rule.
- A leaf runs the tests it touches. The full suite runs at the end of each release unit.
- Real host files are read only by probe PR3, on a temporary copy, and only key shapes are recorded, never values. Tests use a temporary `HOME` and temporary XDG directories.
- Module layout and data on disk follow R06 "Module and data layout". The old suite stays green until `switch`, because nothing before it edits an old module (except `file_layer` moving `jsonc.py`).
**Tests (designing-tests, software).**
- Guards are the 14 of R06 and no others. A leaf that wants a new guard names the plausible bug no existing guard catches, and asks the PI by amendment.
- A guard is committed before the code it guards, marked `@pytest.mark.xfail(strict=True, reason="G<n> before <module>")`. Its leaf's check runs it with `--runxfail` (expected: FAIL). The commit that makes it pass removes the marker. Seen-red evidence goes in the Progress notes.
- O guards are differential tests against the frozen models through `tests/oracle/`. They carry `@pytest.mark.oracle`, run locally and at the end of each unit, and are skipped in CI with a stated reason. Each is seen red by applying, one at a time and locally only, each implementation its model excludes (R06 "Guards" table); mutants are not committed.
- Confirms are plain pytest marked `@pytest.mark.confirm` (registered by `uv_toolchain`), deleted or promoted before the leaf closes. Wobble is deprecated: new tests do not use it.
- Generators are Hypothesis strategies, in the dev group only. No expected value for O1–O6 is written by hand.
- Probes are steps. Each answers its question in a report under `__reports__/foundation_rework/` (`findings` or `observation`), and its throwaway test is not committed. Reports are numbered by level (`01`–`02` U1, `03` codecs, `04` switch, `05` L10, `06` L11); sibling leaves do not edit that folder's `README.md`, and each level's merge lists its reports there.
- A guard file imports the module it guards inside the test, never at the top, so a guard committed before its module fails as expected instead of breaking collection.
- Guard rows that several sibling leaves turn green (G1 per codec, G3 per verb, G9 and G11 through the CLI) compute their marker at collection from whether the module or verb exists, so no sibling edits the guard file.
**Shared concepts.** A codec leaf that finds two hosts meaning the same thing by bag keys keeps the bag keys, writes an `observation` report under `__reports__/foundation_rework/`, and adds its path to the reminder "Hatch IR: shared-concept candidates". Promoting a candidate to an IR field is an amendment after U3.
**Release units.** Each unit ends with the full suite green and a shippable package.
| Unit | Levels | Nodes | Release |
|:--|:--|:--|:--|
| U1 toolchain | L1 | `uv_toolchain`, `oracle_probe` | none expected (`build`, `ci`, `test`, `report` types) |
| U2 core | L2–L4 | `ir/` down to `build/` leaves | patch; code the entry point does not reach |
| U3 codecs | L5 | `codecs/*` | patch; inert |
| U4 new CLI beside | L6–L8 | `engine/`, `cli/`, `verbs/` leaves | patch; inert |
| U5 0.9.0 | L9–L12 | `switch/` and below | minor, from the `!` on the `switch` commit |
**Landing procedure** (writing-release Reviewed PR; R06 "Release units and landing").
1. During a unit nobody pushes `main`: a push releases a partial unit. An urgent fix branches from `CrackingShells/main` and lands through its own PR.
2. The cycle that finishes a unit's last leaf runs the full suite (oracle guards included) and the unit's gates, prepares the landing, and asks `umbod ask --hard "land U<n>?"` naming the PR. The cycle ends `blocked-on-questions`.
3. Preparing the landing: sync the local `main` with `CrackingShells/main` by fast-forward, or by a merge if a fix landed; never rebase, because umbod's tags and snapshot refs hang from the cycle merges. Push the local `main` to `land/foundation-rework/u<n>` and open a PR titled `merge(foundation-rework): land U<n> <name>`, body with the why, the gates and the guards. The coordinator pushes and opens the PR only if the PI's INTENT authorizes it; otherwise the PI does.
4. The PI merges with a merge commit, never a squash.
5. The PI runs `git pull --ff-only` on `main`, deletes the landing branch, answers the question and runs `umbod ack`. The next `begin-cycle` merges `main`, bump commit included, into the topic.
Deviation from writing-release: "merge-sync before landing" replaces "rebase before merge". The landing branch already contains `CrackingShells/main`, so CI's verdict holds for what `main` will contain.
**Commits.** Types and scopes from `.commitlintrc.json`; header ≤ 72 characters. Release-type commits (`feat`, `fix`, `refactor`) only under `hatch/`, `pyproject.toml` dependencies or `README.md`; guards are `test`, probes `report`, tooling `build` or `ci`. The only breaking marker of the campaign is on the `switch` commit.
**Non-goals.** Skills, plugins, hooks or any resource kind beyond MCP servers; a snapshot store or undo history; `hatch migrate`; modelling host precedence; security scanning; Hatch-Validator re-adoption; local-scope privacy; `--resolve-env`, GUI hosts' environment, extending the secret name list, `headers_helper`/`env_file` as secret places (R04 open items, PI 2026-12-18); deleting the PI's on-disk leftovers (PR4 lists them, the README says what can go); archiving any external registry repository.

## Status
```mermaid
graph TD
    ir[IR]:::planned
    oracle_probe[Oracle probe]:::planned
    uv_toolchain[uv toolchain]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `ir/` | 📁 Directory | ⬜ Planned |
| `oracle_probe.md` | 📄 Leaf Task | ⬜ Planned |
| `uv_toolchain.md` | 📄 Leaf Task | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
