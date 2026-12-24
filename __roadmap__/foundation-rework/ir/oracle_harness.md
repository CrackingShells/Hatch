# Oracle harness

**Goal**: A Python test can ask any of the six frozen Lean models for its answer on a case, through one executable started once per pytest session, so O1–O6 can be differential.
**Pre-conditions**:
- [x] `oracle_probe` done; its report gives the instance, the executable shape and the skip rule
**Success Gates**:
- ⬜ `cd tests/oracle && lake build oracle` builds one executable against the frozen projects, which answer unchanged: the six frozen projects build as they are, so their theorems check; no Lean file under `tests/oracle/` restates a model's function, and `git status --porcelain __design__` prints nothing
- ⬜ Each of the six models answered a case from Python through the one session process (recorded in the Progress notes; the smoke checks are confirms and are culled)
- ⬜ Tests marked `oracle` are skipped with the PI's reason when `lake` is absent or `CI` is set, by the conftest hook alone: CI runs plain `uv run pytest`, and no contributor doc says `-m "not oracle"`
- ⬜ A run that selects no `oracle` test never calls `lake` (the build fixture is requested only by `oracle` tests)
**References**: `__reports__/foundation_rework/02-oracle_probe_findings_v0.md` — PR1's answer: instance, wire format per model, costs, skip rule, §Decision for `oracle_harness`; Q-003 (PI 2026-12-23, `__threads__/foundation-rework/QUESTIONS.md`) — free to drive the models the most sustainable way, as long as the frozen specs do not change and are what answer; [R06 §Probes, §Trust boundaries and fixtures](../../../__reports__/future_direction/05-roadmap_design_v1.md) — the oracle as the only source of expected values; [R03 D20](../../../__reports__/future_direction/03-ir_spec_v0.md) — one name order for every host; [R07](../../../__design__/ir_spec/), [R08](../../../__design__/profile_format/)

## Step 1: Build one oracle executable for the concrete models
**Goal**: One `oracle` executable answers Template and ValueSyntax cases as JSON lines, dispatching on `"model"`.
**Implementation Logic**:
Create `tests/oracle/` as report 02 decided: `lakefile.toml` requiring the six frozen projects by relative path, `lean-toolchain` equal to theirs (`v4.36.0`), and a single `lean_exe` named `oracle`. One executable, not one per model: each executable weighs ~101 MiB whatever it holds, because importing `Lean.Data.Json` links `libLean`; six would cost ~610 MiB per worktree (~2.4 GiB at four parallel leaves) against ~102 MiB for one (report 02, build tables).

`Oracle/Json.lean` holds the shared JSON codec (`Part`, `Value`, `Atom`, `Syntax`) and the line loop: one object per line in, one per line out; a line that does not decode answers `{"error": "<reason>"}` and the loop goes on. `Syntax` is decoded from report 02's closed vocabulary of named predicates (`all`, `none`, `ident`, `noBrace`, `noOpener`, `noDollar`, `{"in": [...]}`), each written once in Lean; the harness adds a name only when an R05 field needs it. `Oracle/Main.lean` reads `"model"` and calls `Template.model` (`norm`, `carry`, `litsOK`) and `ValueSyntax.model` (`print`, `parse`) unchanged, with report 02's requests and answers.

Root `.gitignore`: `tests/oracle/.lake/` and `tests/oracle/lake-manifest.json` (the dependencies are local paths, so the manifest pins nothing the lakefile does not say). The `.lake/` that Lake writes inside each `__design__/*/*/` is already ignored by that project's own `.gitignore` and is kept, not deleted: it is the build cache that makes a warm build 0.14 s instead of ~4.4 s cold (report 02), it is 14.6 MiB for all six, and it lives inside the worktree, so removing the worktree gives it back.
**Deliverables**: `tests/oracle/lakefile.toml`, `tests/oracle/lean-toolchain`, `tests/oracle/Oracle/Json.lean`, `tests/oracle/Oracle/Main.lean`; `.gitignore`
**Consistency Checks**: `cd tests/oracle && lake build oracle` succeeds; one executable under `.lake/build/bin/`; `git status --porcelain __design__` prints nothing (expected: PASS)
**Commit**: `test(oracle): build one oracle exe for template and value syntax`

## Step 2: Answer the parametric models from the same executable
**Goal**: Projection, Plan, WriteMerge and Redaction answer cases from the `oracle` executable, on the instance PR1 found.
**Implementation Logic**:
`Oracle/Universe.lean`: the `Fin`-indexed instance of report 02 (`C := Fin n`, `V := Fin m` from the case's `concepts` and `values`; hosts as `THost` tables of `ctr` and transport-keyed carriage, unlisted = kept; `Secrets` as tables). Obligations (`carry_stable`, `ctr_stable`, `ctr_scope`, `derive_ref`, `secret_tr`) are decided per case; a table that breaks one answers an error line, never a silent answer. Tables are dense arrays indexed by `Fin`: list lookup measured 0.77 s for one 12 × 16 host, arrays 4 ms (report 02, step 2 observations).

Wire `Projection.model` (`proj`, `encode`, `decode`, `losses`, `blocked`, `put`, `transfer`), `Plan.model` (`relation`, `action`, `planNames`, `exitCode`; targets built with `Target.ofHosts a b`, as `Plan.lean` runs the plan), `WriteMerge.model` (`outcomeOf`) and `Redaction.model` (`modelSave` per `Mode` and the replace flag) into `Oracle/Main.lean`, with report 02's wire format. WriteMerge runs on `N = L = String` and opaque compact JSON for entries and rest: layouts are strings, and the name order is fixed to code-point order (`decide (a ≤ b)` on `String`, Python's `str` order), because D20 gives every host the same order. There is no layout enum and no `Ctx` field for the order; if a codec ever needs another order, the case gains an `"order"` field from a closed vocabulary, as `Syntax` does.
**Deliverables**: `tests/oracle/Oracle/Universe.lean`; `tests/oracle/Oracle/Main.lean` (the four parametric models)
**Consistency Checks**: `cd tests/oracle && lake build oracle` succeeds; the 22 cases of report 02 (16 example theorems, 6 others) answer as report 02 records; `git status --porcelain __design__` prints nothing (expected: PASS)
**Commit**: `test(oracle): answer the four parametric models from one exe`

## Step 3: Call the oracle from pytest
**Goal**: O guards call a model like a function, through one process per session, and skip cleanly without `lake`.
**Implementation Logic**:
`tests/oracle/client.py`: `Oracle` runs `lake build oracle` once (a failing build when `lake` is present is a failure, not a skip), starts the executable once, sends a case with its `"model"`, and parses the answer; an error line or a malformed answer fails loudly. `tests/oracle/conftest.py` holds a session fixture `oracle` that builds and starts it; it is not autouse and is requested only by `oracle`-marked tests, so a run that selects none never calls `lake`. The same file holds the collection hook that adds `pytest.mark.skip(reason="needs lake; O guards run locally (PI 2026-12-18)")` to every `oracle` item when `lake` is not on `PATH` or `CI` is set. It does not register the marker: `pyproject.toml` stays its single registry, next to `confirm`.

`tests/oracle/universes.py`: Hypothesis strategies for universes (capped at about 8 concepts × 8 values, the scale of the models' own examples, where the excluded implementations already show), carry tables (only the rows that differ from "kept"), secrets and files; text excludes category `Cs` (a lone surrogate is read by Lean as U+FFFD, so the oracle would answer another case); `ValueSyntax.print` is compared only on normal, well-formed values. Biased toward each intent form's classes and the implementations each model excludes.

A smoke check per model (one case answered) is a confirm, marked `confirm`, deleted before the leaf closes once its result is in the Progress notes.
**Deliverables**: `tests/oracle/client.py`: `Oracle`; `tests/oracle/conftest.py`: the `oracle` fixture and the skip hook; `tests/oracle/universes.py`: `universes`, `carry_tables`, `secrets`, `files`
**Consistency Checks**: `uv run pytest -m oracle tests/oracle -q` passes locally; `CI=1 uv run pytest -m oracle tests/oracle -q -rs` reports the PI's skip reason and does not call `lake`; `uv run pytest --markers` lists `oracle` once (expected: PASS)
**Commit**: `test(oracle): call the models from pytest`

## Step 4: Leave one exclusion mechanism
**Goal**: CI and contributors run plain `uv run pytest`, and the skip hook is the only thing that keeps O guards out of CI.
**Implementation Logic**:
In `.github/workflows/publish.yml`, the tests job runs `uv run --frozen pytest` without `-m "not oracle"`, and its comment says the conftest hook skips O guards in CI (CI sets `CI=true`) with the PI's reason. The contributor pages and the root `README.md` that tell readers to pass `-m "not oracle"` say plain `uv run pytest` and that O guards skip themselves without `lake`. A workflow change is release machinery: its first CI run is seen on the draft PR after the level's merge.
**Deliverables**: `.github/workflows/publish.yml` (tests job); `docs/articles/devs/development_processes/developer_onboarding.md`, `docs/articles/devs/contribution_guides/how_to_contribute.md`, `docs/articles/devs/contribution_guides/release_policy.md`, root `README.md` (test commands)
**Consistency Checks**: `CI=true uv run --frozen pytest -q -rs` passes and lists the `oracle` skips; `git grep -n 'not oracle' -- .github docs README.md` prints nothing; the workflow parses (`actionlint` if installed) (expected: PASS)
**Commit**: `ci(oracle): skip O guards by the conftest hook alone`
