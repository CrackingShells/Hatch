# New CLI

## Context

Checkpoint unit U4 new CLI beside, level L7. `cli_frame` builds the parser, the verb registry and the one renderer that the verb leaves plug into, as new modules beside the old `hatch/cli/cli_*.py`.

## Goal

Give the new verbs a frame: parser, global flags, registry, renderer.

## Pre-conditions

- [ ] `engine` done

## Success Gates

- ⬜ `hatch.cli.frame.main(["--help"])` prints R02's top-level help
- ⬜ G3's new-CLI rows exist and are red

## Status
```mermaid
graph TD
    verbs[Verbs]:::planned
    cli_frame[CLI frame]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `verbs/` | 📁 Directory | ⬜ Planned |
| `cli_frame.md` | 📄 Leaf Task | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
