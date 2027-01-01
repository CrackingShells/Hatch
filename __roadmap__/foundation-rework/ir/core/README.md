# Host-independent core

## Context

Checkpoint unit U2 core, level L3. Five sibling leaves, one module each: four cornerstones checked against their Lean models (O1, O2, O3, O5) and the file layer (G4). They share no file: of the two that extend `hatch/ir/`, `move` edits `codec.py` only and `file_layer` edits `types.py` only (A9); the engine joins them at L6. Value types added from here on extend the public `Frozen` of `hatch/ir/types.py` and hold mappings as `FrozenDict`.

## Goal

Implement the host-independent cornerstones and the file layer, each against its guard.

## Pre-conditions

- [x] `canonical_ir` and `oracle_harness` done

## Success Gates

- ✅ O1, O2, O3, O5 pass locally and were each seen red under every implementation their model excludes
- ✅ G4 passes over JSON, JSONC, TOML tables and TOML arrays of tables

## Status
```mermaid
graph TD
    build[Planner, profiles, registry]:::inprogress
    file_layer[File layer]:::done
    move[Move and losses]:::done
    template[Template values]:::done
    value_syntax[Profile value syntax]:::done
    write_merge[Write merge]:::done
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `build/` | 📁 Directory | 🔄 In Progress |
| `file_layer.md` | 📄 Leaf Task | ✅ Done |
| `move.md` | 📄 Leaf Task | ✅ Done |
| `template.md` | 📄 Leaf Task | ✅ Done |
| `value_syntax.md` | 📄 Leaf Task | ✅ Done |
| `write_merge.md` | 📄 Leaf Task | ✅ Done |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A2 | 2026-12-23 | `__threads__/foundation-rework/QUESTIONS.md` Q-003; `__reports__/foundation_rework/02-oracle_probe_findings_v0.md` | [] | Part of A2 (logged in `ir/README.md`): the oracle fixes name order to code-point order (D20), so `write_merge`'s O3 generates only the default layout and empty rest, and `MergeContext` drops its order parameter |
| A9 | 2026-12-28 | `__threads__/foundation-rework/QUESTIONS.md` Q-015; cycle-004's `canonical_ir` leaf and its verifier | [] | Four gaps in the IR contract of `canonical_ir`, closed by the leaves that need them; no R03 or R04 decision changes. (1) `Codec` could not hand out its `Carriage`: `move` step 2 adds the member. (2) A place that failed to read had no form in a `Plan`: `PlacePlan.failed`, added by `planner`; an unreadable source is a `Refusal` and no places. (3) Entry membership is a codec test (T3), but `read_file` saw no codec: `file_layer` step 2 gives it an `is_entry` callable, with new rows in G4, no new guard; a new name that is a non-entry key of its table is skipped as `!` like any name the target cannot hold (I9, M4), which needs `FileView.non_entries` and `write_merge`'s `layout_for`. (4) `Written.backup=None` meant both `--no-backup` and a created file: `file_layer` step 4 adds `created`; what `restore` does with a created file is Q-016. The rest is logged in the READMEs of `build/`, `codecs/`, `engine/`, `cli/`, `verbs/` and `finalize/` |
| A10 | 2026-12-28 | lens and scalability reviews of level L2 (cycle-004) | [] | Part of A10 (logged in the campaign `README.md`): `move`, `template`, `value_syntax`, `write_merge`, `file_layer` |
| A11 | 2026-12-31 | `__threads__/foundation-rework/QUESTIONS.md` Q-016, Q-017 | [] | Part of A11 (logged in the campaign `README.md`): `move` |
| A12 | 2026-12-31 | lens and paired-verifier reviews of level L3 (cycle-005) | [] | Part of A12 (logged in the campaign `README.md`): `template`, `write_merge`, `file_layer` |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `move.md` | `task/move` | 4 | cycle 005; O2 green, seen red under all 8 excluded implementations, the old transport through `transfer`; A11's split by key and `align_headers` in; the review fix makes `moves()` draw a target value that must give way |
| `template.md` | `task/template` | 5 | cycle 005; O1 green, seen red under Template's 4 excluded implementations and 4 more, each on 5/5 seeds once their deciding cases were pinned; `syntax_of` and `BACKSLASH_ESCAPE` added; Q-018 (Augment, final backslash) comes from here |
| `value_syntax.md` | `task/value_syntax` | 5 | cycle 005; O5 green, seen red under 19 mutants on 6/6 seeds, every excluded implementation included; an unknown host and a lone surrogate are parse errors (the oracle cannot carry a surrogate: checked by hand) |
| `write_merge.md` | `task/write_merge` | 3 | cycle 005; O3 green, seen red under all 7 excluded implementations, a wrong name order, and `==` in `equal_as_json` at the top level, in tables and in lists; needs its 2000 examples (slowest catch 1651) |
| `file_layer.md` | `task/file_layer` | 13 | cycle 005; G4 at 42 cases, seen red under 23 mutants, unparseable-as-empty and backup-on-no-op included; 11,000 fuzz edits gave no wrong value (throwaway); old suite green after `jsonc.py` moved; not run on Windows or as root |
| level review | `task/level3_review`, `task/jsonc_speed` | 6, 2 | cycle 005; harmonization, sustainability, scalability and efficiency, one reviewer each; every must-fix fixed in code or by A12 (report 18) |
