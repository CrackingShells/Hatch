# Planner

**Goal**: For each place, the relation of every name, the action each verb takes on it, and diff's exit code follow `Plan.model`, built on the move's lens.
**Pre-conditions**:
- [ ] `move` done (the lens the planner's targets are built from, Plan intent A9, A10)
**Success Gates**:
- ⬜ O4 passes locally against `Plan.model`
- ⬜ O4 was seen red under each implementation Plan excludes (Progress notes)
**References**: [R03 §The four cornerstones (plan)](../../../../../__reports__/future_direction/03-ir_spec_v0.md); [R03 §Places, codecs and plans and §Decisions](../../../../../__reports__/future_direction/03-ir_spec_v0.md) — D16, D17, D18, D21, I9, M4, M6, M7; [R02 decisions 5, 7, 8](../../../../../__reports__/future_direction/02-cli_surface_study_v1.md) — unapply by content, save merges, diff markers; [R07 plan](../../../../../__design__/ir_spec/plan/) — `Plan.lean`, `intent.toml`; [R06 §Guards](../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — O4

## Step 1: Write O4 before the code
**Goal**: The planner has a differential guard that fails until it exists.
**Implementation Logic**:
`tests/oracle/test_o4_plan.py`, marked `oracle` and `xfail(strict=True, reason="O4 before hatch.ir.planner")`. `moves()` of `tests/oracle/universes.py` gives the two hosts and entries, on the move's concept → value mappings; either side may also be `Undecodable` or absent. Targets are built from two hosts through the move (`Target.ofHosts a b`, a profile being `THost.id`), as `Plan.lean` runs the plan, so a merge that ignores the source and a save that copies differ from the model, with a verb (diff, apply, apply `--replace`, unapply, unapply `--force`, remove, save, save `--replace`) and, for the names, a `native_name` that renames or refuses some. Compare relations (`onlyLeft`, `differs`, `same`, `onlyRight`, `inexpressible` on the wire for `Relation`'s `+ ~ = · !`), actions, the listed names (each once), the `keys` the driver returns with them (which source entry each name stands for, or `bad` on a collision) and the exit code. Bias toward broken entries on either side (D16), shared names with different content (D21), lossy targets (the "raw left side" bug) and name collisions (I9, M4).
**Deliverables**: `tests/oracle/test_o4_plan.py`: `test_o4_relations_and_actions`, `test_o4_names_and_exit_code`
**Consistency Checks**: `uv run pytest -m oracle --runxfail tests/oracle/test_o4_plan.py` (expected: FAIL)
**Commit**: `test(ir): guard the planner against its model`

## Step 2: Implement relations and actions
**Goal**: Each entry's relation compares what the target would hold after the verb with the right side, and each verb maps relations to actions as the model does.
**Implementation Logic**:
`hatch/ir/planner.py`: `Target.of_hosts(universe, source_carriage, target_carriage)` built on the move's `transfer` (a profile is the identity host, so save is `put`); exact mode for `--replace` writes the carried source, merge mode the update (D18, M6). O4 runs on these Python targets, never on hand-made ones; `relation(target, mode, left, right)` with D16's two cases (a broken target entry is `~` and overwritten; a broken or inexpressible source is `!` and skipped); values are compared with @@SAME@@ of `hatch/ir/types.py`, never `==`; `action(verb, relation, …)`, where `verb` carries its flag as the model's does (`replace` for apply and save, `force` for unapply), given as keyword arguments because `Verb` names the command only, and `add` is `apply` without `replace`, its source being the server typed (`Plan.lean`): unapply by content with `--force` for a differing entry (R02 decision 5), remove by name, `apply --replace` removes no other entry (M7). `EntryPlan.changed` lists the concepts whose value changes on the right, target drops included (P25b). Remove the marker from `test_o4_relations_and_actions`; apply the matching excluded implementations (raw left side; skipping a broken target; unapply by name; save that copies) and record each going red.
**Deliverables**: `hatch/ir/planner.py`: `Target`, `relation`, `action`, `plan_entry`
**Consistency Checks**: `uv run pytest -m oracle tests/oracle/test_o4_plan.py::test_o4_relations_and_actions` (expected: PASS)
**Commit**: `feat(ir): plan relations and actions per verb`

## Step 3: Implement names and the exit code
**Goal**: Every name of either side appears once, names a target cannot hold are listed as `!`, and diff's exit code is the set relation.
**Implementation Logic**:
In `hatch/ir/planner.py`: `plan_place(verb, resolved, left, right, target, native_name, losses_of, *, replace=False, force=False) -> tuple[PlacePlan, tuple[Refusal, ...]]`, `resolved` being the place, its location and whether the file exists, and `target` step 2's `Target`. It builds `EntryPlan[ServerSpec]`, because the bare `EntryPlan` accepts any `left` and `right`. The refusals are one per source name refused or colliding, with its `place` and `name`; the engine adds them to `Plan.refusals`.

`losses_of(name, spec) -> tuple[ConceptLoss, ...]` fills `EntryPlan.losses`, the source's concepts the target cannot hold. The engine passes the target codec's `encode`, as R03's sequence has it, so the reasons, and the losses only `encode` knows (P23b: Codex and Vibe OAuth; OpenCode's flat timeout), reach the plan. For a profile it returns none.

`plan_names(left, right, native_name)` is the model's `names`, `key` and `stray`, which O4 compares: it keys left entries by `native_name` (I9), a function `str -> str | Refusal` that the engine passes and the planner never takes from the codec, because a name can also be refused for what the target file holds (A9); it is the model's `native : Src → Option N`, so O4 is unchanged: a rename is a stated loss on `name`, two names mapping to one skip those entries and let the rest proceed (M4), a name the target cannot hold is an entry with relation `!`, never dropped, with the refusal's reason in its `note`; `exit_code(place_plans)`: 0 equal, 1 left inside right, 3 right inside left, 4 overlap, 5 disjoint (D17); a shared name counts as overlap whatever its content (D21); 2 stays the error code, set by the engine.

`PlacePlan` in `hatch/ir/types.py` gains `failed: Failed | None = None`, for a target that could not be read while planning (A9): an empty `PlacePlan` would read as an empty place, and `diff` and `--dry-run` never reach `Applied.outcomes`. A validator refuses entries on a failed place, so `exit_code`, which reads entries, counts only the places that were read. `plan_place` is never called for a failed place and never sets the field; the engine builds that `PlacePlan`. The model has no such place and O4 generates none, so O4 is unchanged.

Remove the last marker; apply the remaining excluded implementations (exit 1 on any difference; a shared name counted disjoint; dropping a name the target cannot hold) and record each going red.
**Deliverables**: `hatch/ir/planner.py`: `plan_names`, `plan_place`, `exit_code`; `hatch/ir/types.py`: `PlacePlan.failed`
**Consistency Checks**: `uv run pytest -m oracle tests/oracle/test_o4_plan.py` (expected: PASS)
**Commit**: `feat(ir): list every name once and compute diff's exit code`
