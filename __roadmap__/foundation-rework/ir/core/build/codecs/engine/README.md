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

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
