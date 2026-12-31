# Write merge

**Goal**: Merging a batch of puts and removes into a file's entries follows `WriteMerge.model`, so untargeted entries never change and a second write changes nothing.
**Pre-conditions**:
- [x] `canonical_ir` and `oracle_harness` done
**Success Gates**:
- ✅ O3 passes locally against `WriteMerge.model`
- ✅ O3 was seen red under each implementation WriteMerge excludes (Progress notes)
**References**: [R03 §The four cornerstones (write_merge)](../../../../__reports__/future_direction/03-ir_spec_v0.md); [R03 §Decisions](../../../../__reports__/future_direction/03-ir_spec_v0.md) — D11, D16, D19, D20, I4, M2, M3; [R07 write_merge](../../../../__design__/ir_spec/write_merge/) — `WriteMerge.lean`, `intent.toml`; [R06 §Guards](../../../../__reports__/future_direction/05-roadmap_design_v1.md) — O3

## Step 1: Write O3 before the code
**Goal**: The merge has a differential guard that fails until it exists.
**Implementation Logic**:
`tests/oracle/test_o3_write_merge.py`, marked `oracle` and `xfail(strict=True, reason="O3 before hatch.ir.write_merge")`. Generated sources (missing, unparseable, or parsed: `files()` of `tests/oracle/universes.py`), batches of puts and removes, whose names come from the file's names (where a merge that compares with `==` shows) with some new ones from `entry_names` and whose values come from `opaque_values`, as those of `files()` do, and a context (`default` and `emptyRest` on the wire); the name order is not generated: it is code-point order, as the oracle fixes it (D20). The Python merge works on names, layouts and opaque entries, as the model does; bytes are the file layer's (G4). Compare outcomes (failed, refused, unchanged, write). Bias toward mixed layouts, a name twice in the batch or the file (M3), removals that empty a layout (D19), and batches in non-name order (D20).
**Deliverables**: `tests/oracle/test_o3_write_merge.py`: `test_o3_merge`
**Consistency Checks**: `uv run pytest -m oracle --runxfail tests/oracle/test_o3_write_merge.py` (expected: FAIL)
**Commit**: `test(ir): guard the write merge against its model`

## Step 2: Implement the merge
**Goal**: `hatch.ir.write_merge` agrees with the model on every generated case.
**Implementation Logic**:
`hatch/ir/write_merge.py`, generic over layout, entry and rest (names are `str`): `FileEntries(entries, rest)`, `Source` (missing, unparseable, parsed), `Put`, `Remove`, `MergeContext(default_layout, empty_rest)`, `merge(ctx, source, batch) -> MergeOutcome` (`Outcome` is taken: `hatch/ir/types.py` has one per place). Rules from the model: an unparseable file is never written (`failed`); a batch naming one entry twice, or naming an entry the file holds twice, is refused for that file (R03 M3, `WriteMerge` W9); a file may hold twice a name the batch leaves alone (A12); a replaced entry keeps its position and layout (I4); removals close their gap; new entries take the layout of the entries left after the removals, the default when none remain or they are mixed (D19, M2), and are appended in name order, code-point order of the names (D20); the rest passes through; the layout rule is its own function, `layout_for(ctx, entries)`, the model's `layoutFor`, which `merge` calls and the engine asks where a new entry would go (A9); no change gives `unchanged`, entries being compared with `equal_as_json` of `hatch/ir/types.py`, never `==`, which takes `true` for `1`. Remove the marker; apply each excluded implementation (replace by remove and append; rewrite in the default layout; unparseable as empty; dropping non-entry keys; layout before removals; batch order; always writing) and record each going red.
**Deliverables**: `hatch/ir/write_merge.py`: `FileEntries`, `Source`, `Put`, `Remove`, `MergeContext`, `MergeOutcome`, `layout_for`, `merge`
**Consistency Checks**: `uv run pytest -m oracle tests/oracle/test_o3_write_merge.py` (expected: PASS)
**Commit**: `feat(ir): merge write batches into file entries`
