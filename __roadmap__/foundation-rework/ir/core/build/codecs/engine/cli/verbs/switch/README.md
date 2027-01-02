# Switch

## Context

Checkpoint unit U5 0.9.0, level L9. The first leaf that removes anything: the entry point serves the new verbs, the old CLI modules go, and the commit carries the campaign's only breaking marker.

## Goal

Make `hatch` the new CLI and delete the old CLI modules.

## Pre-conditions

- [ ] U4 landed

## Success Gates

- ⬜ `hatch --help` shows R02's verbs only
- ⬜ G3's copy rows pass on `apply A --to B`
- ⬜ `hatch/__init__.py` imports neither the environment manager nor the registry

## Status
```mermaid
graph TD
    strip[Strip]:::planned
    switch[Switch the entry point]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `strip/` | 📁 Directory | ⬜ Planned |
| `switch.md` | 📄 Leaf Task | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A4 | 2026-12-25 | `__threads__/foundation-rework/QUESTIONS.md` Q-005 | [] | Part of A4 (logged in `cli/README.md`): `switch` step 1 lists `tests/test_cli_version.py` for the cull (it imports the old CLI) and names G3's `version` row as its replacement |
| A10 | 2026-12-28 | lens and scalability reviews of level L2 (cycle-004) | [] | Part of A10 (logged in the campaign `README.md`): `switch` steps 2 and 3 |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
