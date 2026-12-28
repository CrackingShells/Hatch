# Move and losses

**Goal**: Projection onto a host, stated losses, blocking, and the moves `put` and `transfer` follow `Projection.model`, so every write between places obeys M5's one rule.
**Pre-conditions**:
- [ ] `canonical_ir` and `oracle_harness` done
**Success Gates**:
- ⬜ O2 passes locally against `Projection.model`
- ⬜ O2 was seen red under each implementation Projection excludes (Progress notes)
**References**: [R03 §The four cornerstones (projection)](../../../../__reports__/future_direction/03-ir_spec_v0.md); [R03 §Decisions](../../../../__reports__/future_direction/03-ir_spec_v0.md) — D3, D7, D15, D18, M5, M6, A2, A5, P23b; [R07 projection](../../../../__design__/ir_spec/projection/) — `Projection.lean`, `intent.toml`; [R06 §Guards](../../../../__reports__/future_direction/05-roadmap_design_v1.md) — O2

## Step 1: Write O2 before the code
**Goal**: The projection and the lens have a differential guard that fails until they exist.
**Implementation Logic**:
`tests/oracle/test_o2_move.py`, marked `oracle` and `xfail(strict=True, reason="O2 before hatch.ir.move")`. Small universes and hosts as `THost`s (`tests/oracle/universes.py`): a transport labelling and a carriage that may depend on the transport (A5), mapped to concept paths and a `Carriage`; generated hosts include ones like the model's `Hlabel`, which drops a concept under one transport only. Two tests: `test_o2_projection` (projection, `losses`, `blocked`) and `test_o2_lens` (`put` and `transfer`, each from a source host `a`), each comparing with the driver. Bias toward transport changes, unset source values, required concepts (command, args, url, transport) and hosts that keep nothing of a concept.
**Deliverables**: `tests/oracle/test_o2_move.py`: `test_o2_projection`, `test_o2_lens`
**Consistency Checks**: `uv run pytest -m oracle --runxfail tests/oracle/test_o2_move.py` (expected: FAIL)
**Commit**: `test(ir): guard projection and the move lens against the model`

## Step 2: Implement projection and losses
**Goal**: For any spec and host, the projection, its losses and whether it is blocked agree with the model.
**Implementation Logic**:
`hatch/ir/move.py`: `Carriage` (the transport labelling, and per concept a function of transport and value to the kept value or nothing, as `THost`; a codec supplies it from its fields' `Syntax` and its transport rule, as the member `carriage: Carriage` this step adds to `Codec` in `hatch/ir/codec.py`, A9); `project(carriage, spec)`; `losses(carriage, spec)`, exactly the concepts where the spec and its projection differ (D7, Inv 7); `blocked(carriage, spec)`, true exactly when a required concept is dropped (D15: `args` all or nothing). Best effort, no safe or unsafe split (D3). Remove the marker from `test_o2_projection`; apply the excluded implementations that concern it (no loss stated; refusing every lossy server; required concepts only) and record each going red.
**Deliverables**: `hatch/ir/move.py`: `Carriage`, `project`, `losses`, `blocked`; `hatch/ir/codec.py`: `Codec.carriage` (the sibling `file_layer` does not edit this file)
**Consistency Checks**: `uv run pytest -m oracle tests/oracle/test_o2_move.py::test_o2_projection` (expected: PASS)
**Commit**: `feat(ir): project specs onto hosts and state the losses`

## Step 3: Implement the lens
**Goal**: Every move of an entry onto another follows M5: the source wins, unset keeps the target, a transport change drops what the new transport lacks, `--replace` copies.
**Implementation Logic**:
In `hatch/ir/move.py`, as the model's `mergeAB`, `transfer` and `put`: `transfer(source_carriage, target_carriage, target_entry, source_entry)` for `apply` (the merge, then projected onto the target host), and `put(source_carriage, profile_entry, host_entry)` for `save`, the merge into the profile host `THost.id` (D18; `save = put ∘ redact` composes it in `profile_store`). `--replace` is not a mode of the lens: it is the plan's exact mode, which writes the carried source (M6, `planner`). Both return the result and the stated losses of the source and drops of the target (`targetDrops`, P25b), so the planner can fill `changed`. Under P23b, host-specific dependencies (Codex, Vibe OAuth) are not here: the target codec's `encode` applies them. Remove the marker from `test_o2_lens`; apply the remaining excluded implementations (target wins; copy in merge mode; unset overwrites; keeping the target's transport at a cost, witnessed only by a transport-dependent host; keeping the target's values across a transport change, `keepAcross`) and record each going red.
**Deliverables**: `hatch/ir/move.py`: `transfer`, `put`, `MoveResult`
**Consistency Checks**: `uv run pytest -m oracle tests/oracle/test_o2_move.py` (expected: PASS)
**Commit**: `feat(ir): move entries by one rule for apply and save`
