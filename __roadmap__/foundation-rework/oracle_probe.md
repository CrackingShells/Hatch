# Oracle probe

**Goal**: Find out how each of the six frozen Lean models can answer test cases from Python, so `oracle_harness` is designed on facts.
**Pre-conditions**:
- [ ] The PI acked the roadmap
- [ ] `lake --version` works and reports the toolchain of the frozen projects (`leanprover/lean4:v4.36.0`)
**Success Gates**:
- ✅ PR1's answer is recorded: per model, the executable, its input and output shape, the concrete instance it needs, build time and disk footprint
- ✅ The answer names how O guards skip when `lake` is absent, and no frozen file under `__design__/` changed
**References**: [R06 §Probes](../../__reports__/future_direction/05-roadmap_design_v1.md) — PR1; [R07](../../__design__/ir_spec/) and [R08](../../__design__/profile_format/) — the six projects, each with `model` named in its `spec.toml`

## Step 1: Probe the concrete models
**Goal**: Answer whether `Template.model` and `ValueSyntax.model`, which need no instance, can run as an executable reading JSON lines.
**Implementation Logic**:
Question (PR1, first half): in a scratch Lake project outside the repository that `require`s `__design__/ir_spec/template` and `__design__/profile_format/value_syntax` by path, can a `lean_exe` read one JSON object per line (core `Lean.Json`, no Mathlib, as the frozen projects use none), call `norm`, `carry` and the `ValueSyntax` printer and parser, and print one JSON answer per line? Where does Lake put the build output of a path dependency (inside `__design__/…/.lake`, or in the requiring project)? How long does a cold build take, and how large is `.lake`?

Decision it feeds: the harness layout (one Lake project `tests/oracle/` requiring the frozen projects by path, or a copy step), what `.gitignore` needs, and whether the build may run inside each leaf worktree.

The scratch project is deleted after the answer is written. No file under `__design__/` may change: run `git status __design__` before and after.
**Deliverables**: `__reports__/foundation_rework/02-oracle_probe_findings_v0.md` (question, method, answer per model, sizes and times, decision); the U1 merge lists it in `__reports__/foundation_rework/README.md`
**Consistency Checks**: `git status --porcelain __design__` prints nothing (expected: PASS)
**Commit**: `report(foundation-rework): probe running the template models as oracles`

## Step 2: Probe the parametric models
**Goal**: Answer which concrete instance lets `Projection.model`, `Plan.model`, `WriteMerge.model` and `Redaction.model` answer cases, and how a Python test skips without `lake`.
**Implementation Logic**:
Question (PR1, second half): the four models are generic (a `Universe` with concept and value types, `Target S`, `File N L E R`, `Secrets U`). Which concrete instance covers what the O guards need: concepts as strings, values as JSON scalars, names as strings, layouts as a small enum, the rest of a file as an opaque string? Do the models' `DecidableEq` and finite `Universe.all` requirements allow it with core Lean only? Can one executable per model decode such an instance from JSON?

Also answer: how does a pytest marker skip the O guards with a stated reason when `lake` is missing or `CI` is set, and how long does one oracle round trip take (so a Hypothesis run of a few hundred cases stays under a minute)?

Decision it feeds: the drivers `oracle_harness` writes and the generator bias. Append to the step 1 report.
**Deliverables**: `__reports__/foundation_rework/02-oracle_probe_findings_v0.md` (section per parametric model; the skip rule; the per-case cost)
**Consistency Checks**: `git status --porcelain __design__` prints nothing (expected: PASS)
**Commit**: `report(foundation-rework): probe instances for the parametric models`
