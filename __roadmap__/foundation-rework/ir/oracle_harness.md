# Oracle harness

**Goal**: A Python test can ask any of the six frozen Lean models for its answer on a case, so O1–O6 can be differential.
**Pre-conditions**:
- [ ] `oracle_probe` done; its report gives each model's instance, executable shape and skip rule
**Success Gates**:
- ⬜ `tests/oracle/` builds with `lake build` against the frozen projects, and no file under `__design__/` changes
- ⬜ Each of the six drivers answered a case from Python (recorded in the Progress notes; the smoke checks are confirms and are culled)
- ⬜ Tests marked `oracle` are skipped with a stated reason when `lake` is absent or `CI` is set
**References**: [R06 §Probes, §Trust boundaries and fixtures](../../../__reports__/future_direction/05-roadmap_design_v1.md) — PR1 and the oracle as the only source of expected values; `__reports__/foundation_rework/02-oracle_probe_findings_v0.md` — PR1's answer; [R07](../../../__design__/ir_spec/), [R08](../../../__design__/profile_format/)

## Step 1: Build the Lake project and the template drivers
**Goal**: The two models that need no instance answer JSON-line cases.
**Implementation Logic**:
Create `tests/oracle/` as PR1 decided: `lakefile.toml` requiring the frozen projects by path, `lean-toolchain` equal to theirs (`v4.36.0`), and one `lean_exe` per model. This step writes the shared JSON codec for `Part`, `Value`, `Atom` and `Syntax` (`Oracle/Json.lean`) and the drivers for `Template.model` (`norm`, `carry`, `litsOK`) and `ValueSyntax.model` (print, parse). Each driver reads one JSON object per line and prints one answer per line. Add the build directory to `.gitignore` as PR1 found it.
**Deliverables**: `tests/oracle/lakefile.toml`, `tests/oracle/lean-toolchain`, `tests/oracle/Oracle/Json.lean`, `tests/oracle/TemplateMain.lean`, `tests/oracle/ValueSyntaxMain.lean`; `.gitignore`
**Consistency Checks**: `cd tests/oracle && lake build` succeeds and `git status --porcelain __design__` prints nothing (expected: PASS)
**Commit**: `test(oracle): run the template and value-syntax models`

## Step 2: Add the projection and plan drivers
**Goal**: The move and the plan answer cases on the concrete universe PR1 chose.
**Implementation Logic**:
In `Oracle/Universe.lean`, the concrete instance from PR1 (concepts as strings, values as JSON scalars, a finite `all` given in each case). Drivers for `Projection.model` (`proj`, `losses`, `blocked`, `put`, `transfer`) and `Plan.model` (`relation`, `action`, `planNames`, `exitCode`); a case carries each host as a `THost` (its transport labelling `ctr` and a carriage table keyed by transport, concept and value, so carriage that depends on the transport, like the model's `Hlabel`, is expressible), and the plan driver builds targets with `Target.ofHosts a b`, as `Plan.lean` runs the plan; `Host.ofCarry` and `Target.ofCarry` serve only the small examples.
**Deliverables**: `tests/oracle/Oracle/Universe.lean`, `tests/oracle/ProjectionMain.lean`, `tests/oracle/PlanMain.lean`
**Consistency Checks**: `cd tests/oracle && lake build` succeeds (expected: PASS)
**Commit**: `test(oracle): run the projection and plan models`

## Step 3: Add the write-merge and redaction drivers
**Goal**: The merge and the save outcomes answer cases.
**Implementation Logic**:
Drivers for `WriteMerge.model` (`outcomeOf` on a `File` with names as strings, layouts as a small enum, entries and rest opaque strings, and a `Ctx` with the codec's default layout and the name order) and `Redaction.model` (`modelSave` for each `Mode` and the replace flag, with the source host as a `THost` like the Projection driver's, and `Secrets` given in the case as the secret concepts, the literal test and the `derive` table, which maps a concept and value to the derived reference). The instance types are the ones PR1 found to satisfy `DecidableEq`.
**Deliverables**: `tests/oracle/WriteMergeMain.lean`, `tests/oracle/RedactionMain.lean`
**Consistency Checks**: `cd tests/oracle && lake build` succeeds (expected: PASS)
**Commit**: `test(oracle): run the write-merge and redaction models`

## Step 4: Add the Python client and the skip rule
**Goal**: O guards call a model like a function and skip cleanly without `lake`.
**Implementation Logic**:
`tests/oracle/client.py`: `Oracle(model)` builds once per session (`lake build` if stale), keeps one driver process per model, sends a case and parses the answer; a malformed answer fails loudly. `tests/oracle/conftest.py`: a session fixture per model, and the skip of every `oracle` test with the reason "needs lake; O guards run locally (PI 2026-12-18)" when `lake` is not on `PATH` or `CI` is set. `tests/oracle/universes.py`: Hypothesis strategies for small universes, carry tables and files, biased toward each intent form's classes and the implementations each model excludes.

A smoke check per model (one case answered) is a confirm, marked `confirm`, deleted before the leaf closes once its result is in the Progress notes.
**Deliverables**: `tests/oracle/client.py`: `Oracle`; `tests/oracle/conftest.py`; `tests/oracle/universes.py`: `universes`, `carry_tables`, `files`
**Consistency Checks**: `uv run pytest -m oracle tests/oracle -q` passes locally, and `CI=1 uv run pytest -m oracle tests/oracle -q -rs` reports the skip reason (expected: PASS)
**Commit**: `test(oracle): call the models from pytest`
