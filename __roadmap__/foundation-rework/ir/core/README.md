# Host-independent core

## Context

Checkpoint unit U2 core, level L3. Five sibling leaves, one module each: four cornerstones checked against their Lean models (O1, O2, O3, O5) and the file layer (G4). They share no file; the engine joins them at L6.

## Goal

Implement the host-independent cornerstones and the file layer, each against its guard.

## Pre-conditions

- [ ] `canonical_ir` and `oracle_harness` done

## Success Gates

- ⬜ O1, O2, O3, O5 pass locally and were each seen red under every implementation their model excludes
- ⬜ G4 passes over JSON, JSONC, TOML tables and TOML arrays of tables

## Status
```mermaid
graph TD
    build[Planner, profiles, registry]:::planned
    file_layer[File layer]:::planned
    move[Move and losses]:::planned
    template[Template values]:::planned
    value_syntax[Profile value syntax]:::planned
    write_merge[Write merge]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `build/` | 📁 Directory | ⬜ Planned |
| `file_layer.md` | 📄 Leaf Task | ⬜ Planned |
| `move.md` | 📄 Leaf Task | ⬜ Planned |
| `template.md` | 📄 Leaf Task | ⬜ Planned |
| `value_syntax.md` | 📄 Leaf Task | ⬜ Planned |
| `write_merge.md` | 📄 Leaf Task | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A2 | 2026-12-23 | `__threads__/foundation-rework/QUESTIONS.md` Q-003; `__reports__/foundation_rework/02-oracle_probe_findings_v0.md` | [] | Part of A2 (logged in `ir/README.md`): the oracle fixes name order to code-point order (D20), so `write_merge`'s O3 generates only the default layout and empty rest, and `MergeContext` drops its order parameter |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
