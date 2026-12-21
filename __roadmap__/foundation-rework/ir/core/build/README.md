# Planner, profiles, registry

## Context

Checkpoint unit U2 core, level L4 (the unit's last level). Needs the move's lens (`planner`, `profile_store`), the value syntax (`profile_store`) and the template syntaxes and file formats (`codec_registry`). Closing this level closes U2: run its checkpoint, then its consolidation interlude.

## Goal

Build the planner, the profile store and the codec registry on the core.

## Pre-conditions

- [ ] Every `core/` leaf done

## Success Gates

- ⬜ O4 and O6 pass locally; G7, G8 and G9's detection rows pass
- ⬜ G1 is in place over the registry, its rows red for want of codecs
- ⬜ U2 landed by its PR and released as a patch

## Status
```mermaid
graph TD
    codecs[Host codecs]:::planned
    codec_registry[Codec registry]:::planned
    planner[Planner]:::planned
    profile_store[Profile store]:::planned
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
| `codec_registry.md` | 📄 Leaf Task | ⬜ Planned |
| `planner.md` | 📄 Leaf Task | ⬜ Planned |
| `profile_store.md` | 📄 Leaf Task | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
