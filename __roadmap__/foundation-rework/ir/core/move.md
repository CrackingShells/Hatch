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
`tests/oracle/test_o2_move.py`, marked `oracle` and `xfail(strict=True, reason="O2 before hatch.ir.move")`. Cases come from `tests/oracle/universes.py`: `moves()` for the lens, `carry_tables` and `specs` over `universes()` for the projection. The test turns a case's universe into a `Universe` and its host table into a `Carriage` (step 2), and passes its specs, concept → value mappings, as they are; no `ServerSpec` is built. Two tests: `test_o2_projection` (projection, `losses`, `blocked`) and `test_o2_lens` (`put` and `transfer`, each from a source host `a`), each comparing with the driver. The driver has no op for `targetDrops`: the expected drops are the concepts of `r` missing from its `transfer` answer, which is the model's definition, or for `put` from its `put` answer.
**Deliverables**: `tests/oracle/test_o2_move.py`: `test_o2_projection`, `test_o2_lens`
**Consistency Checks**: `uv run pytest -m oracle --runxfail tests/oracle/test_o2_move.py` (expected: FAIL)
**Commit**: `test(ir): guard projection and the move lens against the model`

## Step 2: Implement projection and losses
**Goal**: For any spec and host, the projection, its losses and whether it is blocked agree with the model.
**Implementation Logic**:
`hatch/ir/move.py` works on a concept → value mapping, an absent concept being unset, and a small `Universe(concepts, required, transport, scope)`, as the model does: `transport` names the one transport concept, `scope` says which concepts exist under which transport.

One adapter joins it to the IR, and is the only code that gets or sets a spec's value by `ConceptPath`; `planner`, `codec_registry` and `profile_store` use it: `concepts_of(spec)`, `spec_from(spec_type, concepts)`, and `universe_of(*specs)`, whose concepts are those of `concept_paths`, bag keys included and the two maps split, and whose required ones are the transport, command, args and url (D15). `concepts_of` omits a concept at its default (R03 A1): "unset keeps the target" depends on it.

`transport.env` and `transport.headers` are never concepts of a move: `concepts_of` and `universe_of` always split them into one concept per key (`transport.env.<KEY>`, `transport.headers.<NAME>`), and `spec_from` joins them. In `universe_of` the keys stand where their map stands in `concept_paths`, sorted by name, as bag keys are. So `apply` is an overlay (PI, Q-017, A11): a variable or header only the target has stays, as `save` already does (RD1), and `--replace` is the strict application. This replaces, for these two maps, R03's one concept per field path, and there is no option to choose. An empty map is an unset one. A `Carriage` is asked by key path and never by map path; `carriage_of` (`codec_registry`) answers for any key, as the field would for a map holding only that key, so a value the host cannot write loses its own key and not the whole map. A key may hold dots: it is everything after the prefix. Header names are compared without case, env keys with it. `align_headers(target, source)` renames, in the target's concepts, a header whose name equals one of the source's except for case to the source's spelling, so the source wins instead of both being kept (Mistral Vibe refuses such a pair, R05). `plan_place` and `profile_store.save` call it on each pair of entries before the move and the relation; `EntryPlan.right` stays as read. A difference of case alone is no difference.

`transport.kind` and `transport.protocol` together are the model's one transport concept, held as one value under `transport.kind`; `transport.protocol` is not a concept of the universe. `Stdio`'s other fields exist under stdio only, `Remote`'s under remote only, and every other concept under both. `transport_path(before, after)` names a difference of transport for `changed` and `losses`: `transport.protocol` when only the protocol differs, else `transport.kind`.

`Carriage` (the transport labelling, and per concept a function of transport and value to the kept value or nothing, as `THost`; a codec supplies it from its fields' `Syntax` and its transport rule, as the member `carriage: Carriage` this step adds to `Codec` in `hatch/ir/codec.py`, A9); `project(universe, carriage, concepts)`; `losses(universe, carriage, concepts) -> tuple[ConceptPath, ...]`, exactly the concepts where the spec and its projection differ, in IR order and without reasons, which come from `encode` (D7, Inv 7, `planner`); `blocked(universe, carriage, concepts)`, true exactly when a required concept is dropped (D15: `args` all or nothing). Best effort, no safe or unsafe split (D3). Remove the marker from `test_o2_projection`; apply the excluded implementations that concern it (no loss stated; refusing every lossy server; required concepts only) and record each going red.
**Deliverables**: `hatch/ir/move.py`: `Universe`, `Carriage`, `project`, `losses`, `blocked`, `concepts_of`, `spec_from`, `universe_of`, `align_headers`, `transport_path`; `hatch/ir/codec.py`: `Codec.carriage` (the sibling `file_layer` does not edit this file)
**Consistency Checks**: `uv run pytest -m oracle tests/oracle/test_o2_move.py::test_o2_projection` (expected: PASS)
**Commit**: `feat(ir): project specs onto hosts and state the losses`

## Step 3: Implement the lens
**Goal**: Every move of an entry onto another follows M5: the source wins, unset keeps the target, a transport change drops what the new transport lacks, `--replace` copies.
**Implementation Logic**:
In `hatch/ir/move.py`, as the model's `mergeAB`, `transfer` and `put`: `transfer(universe, source_carriage, target_carriage, target_entry, source_entry)` for `apply` (the merge, then projected onto the target host), and `put(universe, source_carriage, profile_entry, host_entry)` for `save`, the merge into the profile host `THost.id` (D18; `save = put ∘ redact` composes it in `profile_store`). `--replace` is not a mode of the lens: it is the plan's exact mode, which writes the carried source (M6, `planner`). Both return a `MoveResult`: the result, the source's `losses` and the target's `drops` (`targetDrops`, P25b), so the planner can fill `changed`. Under P23b, host-specific dependencies (Codex, Vibe OAuth) are not here: the target codec's `encode` applies them. Remove the marker from `test_o2_lens`; apply the remaining excluded implementations (target wins; copy in merge mode; unset overwrites; keeping the target's transport at a cost, witnessed only by a transport-dependent host; keeping the target's values across a transport change, `keepAcross`) and record each going red.
**Deliverables**: `hatch/ir/move.py`: `transfer`, `put`, `MoveResult`
**Consistency Checks**: `uv run pytest -m oracle tests/oracle/test_o2_move.py` (expected: PASS)
**Commit**: `feat(ir): move entries by one rule for apply and save`
