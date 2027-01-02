# Engine

## Context

Checkpoint unit U4 new CLI beside, level L6. Joins planner, codecs, write merge, file layer and profile store into plans over places, batches and refusals. Nothing in the entry point reaches it yet.

## Goal

Turn places and verbs into plans, and plans into written batches.

## Pre-conditions

- [ ] Every codec leaf done (U3 landed)

## Success Gates

- ⬜ G12 passes
- ⬜ The engine imports nothing from `hatch.mcp_host_config` or `hatch.environment_manager`

## Status
```mermaid
graph TD
    cli[New CLI]:::planned
    engine[Engine over places]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `cli/` | 📁 Directory | ⬜ Planned |
| `engine.md` | 📄 Leaf Task | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A9 | 2026-12-28 | `__threads__/foundation-rework/QUESTIONS.md` Q-015; cycle-004's `canonical_ir` leaf and its verifier | [] | Part of A9 (logged in `core/README.md`): `engine` step 3 passes the codec's `is_entry` to `read_file`, builds targets from `Codec.carriage`, refuses a new name that is a non-entry key of the table it would go to (relation `!`, the others proceed), builds the `PlacePlan` of a target that could not be read, and gives a plan with no places and one `Refusal` when the source could not be read; step 4 takes a failed place's outcome from its plan |
| A10 | 2026-12-28 | lens and scalability reviews of level L2 (cycle-004) | [] | Part of A10 (logged in the campaign `README.md`): `engine` |
| A11 | 2026-12-31 | `__threads__/foundation-rework/QUESTIONS.md` Q-016, Q-017 | [] | Part of A11 (logged in the campaign `README.md`): `engine` |
| A12 | 2026-12-31 | lens and paired-verifier reviews of level L3 (cycle-005) | [] | Part of A12 (logged in the campaign `README.md`): `engine` |
| A14 | 2027-01-01 | leaf verifiers and lens reviews of level L4 (cycle-006) | [] | Part of A14 (logged in the campaign `README.md`): `engine` |
| A15 | 2027-01-02 | `__threads__/foundation-rework/QUESTIONS.md` Q-019, Q-020, Q-021 | [] | Part of A15 (logged in the campaign `README.md`): `engine` |
| A16 | 2027-01-02 | `__reports__/foundation_rework/12-consolidation_u2_v0.md` | [] | Part of A16 (logged in the campaign `README.md`): `engine` |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
