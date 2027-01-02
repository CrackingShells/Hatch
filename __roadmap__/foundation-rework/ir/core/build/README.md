# Planner, profiles, registry

## Context

Checkpoint unit U2 core, level L4 (the unit's last level). Needs the move's lens (`planner`, `profile_store`) and its `Carriage` (`codec_registry`), the value syntax (`profile_store`) and the template syntaxes and file formats (`codec_registry`). The leaves share no file: `planner` alone edits `hatch/ir/types.py` and `codec_registry` alone `hatch/ir/codec.py` (A9). Closing this level closes U2: run its checkpoint, then its consolidation interlude.

## Goal

Build the planner, the profile store and the codec registry on the core.

## Pre-conditions

- [x] Every `core/` leaf done

## Success Gates

- ✅ O4 and O6 pass locally; G7, G8 and G9's detection rows pass
- ✅ G1 is in place over the registry, its rows red for want of codecs
- ✅ U2's checkpoint passes on `topic/foundation-rework` (A14: nothing lands or is released per unit since 2026-12-21)

## Status
```mermaid
graph TD
    codecs[Host codecs]:::planned
    codec_registry[Codec registry]:::done
    planner[Planner]:::done
    profile_store[Profile store]:::done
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
| `codec_registry.md` | 📄 Leaf Task | ✅ Done |
| `planner.md` | 📄 Leaf Task | ✅ Done |
| `profile_store.md` | 📄 Leaf Task | ✅ Done |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A9 | 2026-12-28 | `__threads__/foundation-rework/QUESTIONS.md` Q-015; cycle-004's `canonical_ir` leaf and its verifier | [] | Part of A9 (logged in `core/README.md`): `planner` step 3 adds `PlacePlan.failed`, outside the plan model, and takes `native_name` as a function, as the model does, so O4 does not change; `codec_registry` step 1 fills `carriage` with `carriage_of` and adds `Codec.is_entry`, and its G1 fixture rows read files through that test and may expect `Undecodable`; it needs `move` |
| A10 | 2026-12-28 | lens and scalability reviews of level L2 (cycle-004) | [] | Part of A10 (logged in the campaign `README.md`): `planner`, `profile_store`, `codec_registry` |
| A11 | 2026-12-31 | `__threads__/foundation-rework/QUESTIONS.md` Q-016, Q-017 | [] | Part of A11 (logged in the campaign `README.md`): `planner`, `profile_store`, `codec_registry` |
| A12 | 2026-12-31 | lens and paired-verifier reviews of level L3 (cycle-005) | [] | Part of A12 (logged in the campaign `README.md`): `codec_registry`, `planner`, `profile_store` |
| A14 | 2027-01-01 | leaf verifiers and lens reviews of level L4 (cycle-006) | [] | Part of A14 (logged in the campaign `README.md`): `planner`, `profile_store`, the third gate |
| A16 | 2027-01-02 | `__reports__/foundation_rework/12-consolidation_u2_v0.md` | [] | Part of A16 (logged in the campaign `README.md`): `codec_registry`, G1's measured time |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `planner.md` | `task/planner` | 6 | cycle 006; O4 green, seen red under 12 injected bugs on 10/10 seeds, every excluded implementation included; O4 plans with an identity `hold`, so `hold`, `changed`, `losses` and header alignment wait for two G3 rows at L7 (A14) |
| `profile_store.md` | `task/profile_store` | 14 | cycle 006; G7, G8, G9's detection rows and O6 green, each seen red before its module and under every bug of R06's table, O6 under the 6 excluded implementations and one more, 5/5 seeds; `BatchWriter.remove` instead of `delete_profile` (A14); Q-019 comes from here |
| `codec_registry.md` | `task/codec_registry` | 11 | cycle 006; G1 over twelve hosts, 24 rows red with `--runxfail` for want of a codec; on stand-in codecs green when right and red when wrong; 0.6 to 0.9 s per host; Q-021 comes from here |
| level review | `task/l4_review`, `task/common_review` | 5, 7 | cycle 006; harmonization, sustainability, scalability and efficiency, one reviewer each, and a reviewer for each of these two branches; G1 also starts from native entries; 29 of 76 mutants of `common.py` survive it on 5 seeds: those a known host can show have rows in the codec leaves (report 19) |
