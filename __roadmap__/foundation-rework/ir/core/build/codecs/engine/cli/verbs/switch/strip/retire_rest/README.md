# Retire host layer and registry

## Context

Checkpoint unit U5 0.9.0, level L11. With the environment manager gone, nothing imports the registry, the package loader or the old host layer; the two deletions share no file.

## Goal

Delete the old host layer and the package registry.

## Pre-conditions

- [ ] `retire_envs_packages`, `retire_docs` and `rework_templates` done

## Success Gates

- ⬜ `hatch/mcp_host_config/` and `registry_*`, `package_loader` are gone and the suite passes
- ⬜ PR4's answer recorded

## Status
```mermaid
graph TD
    finalize[Finalize 0.9.0]:::planned
    retire_host_layer[Retire the old host layer]:::planned
    retire_registry[Retire the registry]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `finalize/` | 📁 Directory | ⬜ Planned |
| `retire_host_layer.md` | 📄 Leaf Task | ⬜ Planned |
| `retire_registry.md` | 📄 Leaf Task | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A10 | 2026-12-28 | lens and scalability reviews of level L2 (cycle-004) | [] | Part of A10 (logged in the campaign `README.md`): the pre-conditions name `rework_templates` |
| A12 | 2026-12-31 | lens and paired-verifier reviews of level L3 (cycle-005) | [] | Part of A12 (logged in the campaign `README.md`): `retire_host_layer` |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
