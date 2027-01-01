# Planner, profiles, registry

## Context

Checkpoint unit U2 core, level L4 (the unit's last level). Needs the move's lens (`planner`, `profile_store`) and its `Carriage` (`codec_registry`), the value syntax (`profile_store`) and the template syntaxes and file formats (`codec_registry`). The leaves share no file: `planner` alone edits `hatch/ir/types.py` and `codec_registry` alone `hatch/ir/codec.py` (A9). Closing this level closes U2: run its checkpoint, then its consolidation interlude.

## Goal

Build the planner, the profile store and the codec registry on the core.

## Pre-conditions

- [ ] Every `core/` leaf done

## Success Gates

- ⬜ O4 and O6 pass locally; G7, G8 and G9's detection rows pass
- ⬜ G1 is in place over the registry, its rows red for want of codecs
- ⬜ U2's checkpoint passes on `topic/foundation-rework` (A14: nothing lands or is released per unit since 2026-12-21)

## Status
```mermaid
graph TD
    codecs[Host codecs]:::planned
    codec_registry[Codec registry]:::inprogress
    planner[Planner]:::inprogress
    profile_store[Profile store]:::inprogress
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `codecs/` | 📁 Directory | ⬜ Planned |
| `codec_registry.md` | 📄 Leaf Task | 🔄 In Progress |
| `planner.md` | 📄 Leaf Task | 🔄 In Progress |
| `profile_store.md` | 📄 Leaf Task | 🔄 In Progress |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A9 | 2026-12-28 | `__threads__/foundation-rework/QUESTIONS.md` Q-015; cycle-004's `canonical_ir` leaf and its verifier | [] | Part of A9 (logged in `core/README.md`): `planner` step 3 adds `PlacePlan.failed`, outside the plan model, and takes `native_name` as a function, as the model does, so O4 does not change; `codec_registry` step 1 fills `carriage` with `carriage_of` and adds `Codec.is_entry`, and its G1 fixture rows read files through that test and may expect `Undecodable`; it needs `move` |
| A10 | 2026-12-28 | lens and scalability reviews of level L2 (cycle-004) | [] | Part of A10 (logged in the campaign `README.md`): `planner`, `profile_store`, `codec_registry` |
| A11 | 2026-12-31 | `__threads__/foundation-rework/QUESTIONS.md` Q-016, Q-017 | [] | Part of A11 (logged in the campaign `README.md`): `planner`, `profile_store`, `codec_registry` |
| A12 | 2026-12-31 | lens and paired-verifier reviews of level L3 (cycle-005) | [] | Part of A12 (logged in the campaign `README.md`): `codec_registry`, `planner`, `profile_store` |
| A14 | 2027-01-01 | leaf verifiers and lens reviews of level L4 (cycle-006) | [] | Part of A14 (logged in the campaign `README.md`): `planner`, `profile_store`, the third gate |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
