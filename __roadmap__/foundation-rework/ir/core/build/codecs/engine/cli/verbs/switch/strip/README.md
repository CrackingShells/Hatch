# Strip

## Context

Checkpoint unit U5 0.9.0, level L10. Once the old CLI is gone, nothing imports the environment stack; its deletion and the package docs' retirement run as siblings.

## Goal

Delete the environment and package stack and its docs.

## Pre-conditions

- [ ] `switch` done

## Success Gates

- ⬜ `environment_manager`, `python_environment_manager`, `installers/` and `template_generator` are gone and the suite passes
- ⬜ No doc page describes environments, packages, installers or the registry

## Status
```mermaid
graph TD
    retire_rest[Retire host layer and registry]:::planned
    retire_docs[Retire package docs]:::planned
    retire_envs_packages[Retire environments and packages]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `retire_rest/` | 📁 Directory | ⬜ Planned |
| `retire_docs.md` | 📄 Leaf Task | ⬜ Planned |
| `retire_envs_packages.md` | 📄 Leaf Task | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
