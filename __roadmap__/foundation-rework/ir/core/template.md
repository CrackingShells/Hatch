# Template values

**Goal**: Values have one normal form, and carrying a value into a host field follows `Template.model` exactly, so every codec translates references the same way.
**Pre-conditions**:
- [x] `canonical_ir` and `oracle_harness` done
**Success Gates**:
- ✅ O1 passes locally against `Template.model`
- ✅ O1 was seen red under each implementation Template excludes, applied one at a time (Progress notes)
**References**: [R03 §The four cornerstones (template)](../../../../__reports__/future_direction/03-ir_spec_v0.md) — what it fixes and what it excludes; [R03 §Decisions](../../../../__reports__/future_direction/03-ir_spec_v0.md) — D2, D13, D14, M1, D15, I5, T7, A4; [R07 template](../../../../__design__/ir_spec/template/) — `Template.lean`, `intent.toml`, `decisions.toml`; [R06 §Guards](../../../../__reports__/future_direction/05-roadmap_design_v1.md) — O1

## Step 1: Write O1 before the code
**Goal**: The template logic has a differential guard that fails until it exists.
**Implementation Logic**:
`tests/oracle/test_o1_template.py`, marked `oracle` and `xfail(strict=True, reason="O1 before hatch.ir.template")`. Generated values and generated syntaxes go to both `hatch.ir.template` and the `Template` driver, through `value_to_wire` and `value_from_wire` of `tests/oracle/wire.py`. Values for `carry` are `values()` of `tests/strategies.py` and values that are not normal, without which a check before merging would pass; the normal form takes `st.lists(parts())`, because `values()` is already normal. The cases that decide each excluded implementation are pinned with `@example` (A12). A syntax is generated in the wire's fields (`env`, `envDefault`, `dirVar`, `hostRefs`, and the named predicates `varOK`, `defaultOK`, `litOK`) and mapped to `Syntax`; normal forms and carry results must be equal, `None` included. Bias the generator toward adjacent literals, `$` followed by a literal `{X}` (the "checking literals before merging" bug), `${userHome}`, defaults on fields without default syntax, and parsers' `${X:-d}`.
**Deliverables**: `tests/oracle/test_o1_template.py`: `test_o1_normal_form`, `test_o1_carry`
**Consistency Checks**: `uv run pytest -m oracle --runxfail tests/oracle/test_o1_template.py` (expected: FAIL)
**Commit**: `test(ir): guard the template algebra against its model`

## Step 2: Implement normal form and carriage
**Goal**: `hatch.ir.template` agrees with the model on every generated case.
**Implementation Logic**:
`hatch/ir/template.py`: `Syntax` with the model's fields (`env`, `env_default`, `dir_var`, `host_refs`, `var_ok`, `default_ok`, `lit_ok`); `normalize(value)` (adjacent literals merged, empty ones dropped, D2); `carry(syntax, value)`, part by part (D13: keep the reference, drop a default the field cannot write; D14/M1: `DirRef(home)` becomes `EnvRef` of the home variable where the field has env references, else dropped; `DirRef(project)` dropped without a directory variable), all or nothing (T7), and only when the merged literals survive the field (I5, checked after merging). `carry` also returns, for each dropped part or default, a reason a codec turns into a `ConceptLoss`. The home variable is not a field of `Syntax`: the model fixes `HOME`, so `carry` takes `home_var="HOME"`, which a codec sets for its platform (M1) and O1 leaves alone. A value is a field's concern only (R03 A4): nothing here knows hosts.

Remove the `xfail` marker. Then apply each of Template's excluded implementations in turn (no literal merge; literals checked before merging; writing literals the field expands; pinning `${userHome}`), see O1 go red each time, and record it.
**Deliverables**: `hatch/ir/template.py`: `Syntax`, `normalize`, `carry`, `CarryResult`
**Consistency Checks**: `uv run pytest -m oracle tests/oracle/test_o1_template.py` (expected: PASS)
**Commit**: `feat(ir): normalise values and carry them into fields`

## Step 3: Add the shared reference syntaxes
**Goal**: Codecs build each field's printer and parser from a few shared reference syntaxes instead of twelve copies.
**Implementation Logic**:
In `hatch/ir/template.py`, printer and parser pairs for the reference syntaxes several hosts share (R05 §Reference syntax per host): `${VAR}`, `${VAR:-default}`, `${env:VAR}`, `{env:VAR}`, `$VAR`, and their escapes. Each pair takes a `Syntax` and must read back every value the field carries and return only carried values (R03 A3); a parser never reads `${X:-d}` as a variable named `X:-d`. Codecs compose these per field; a host whose syntax is its own writes its own pair in its leaf.

These are tested per host by G1, not by a guard of their own (R03 A3 is a per-host fact). Confirms while building are culled.
**Deliverables**: `hatch/ir/template.py`: `RefSyntax`, `DOLLAR_BRACE`, `DOLLAR_BRACE_DEFAULT`, `ENV_COLON`, `BRACE_ENV`, `DOLLAR_BARE`, `print_value`, `parse_value`
**Consistency Checks**: `uv run pytest -m oracle tests/oracle/test_o1_template.py` and `uv run pytest -q` (expected: PASS)
**Commit**: `feat(ir): add the shared reference syntaxes`
