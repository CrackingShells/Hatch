# Verbs

## Context

Checkpoint unit U4 new CLI beside, level L8 (the unit's last level). Four sibling leaves, one module each under `hatch/cli/verbs/`, each registering its verbs in `cli_frame`'s registry. Closing this level closes U4: run its checkpoint, then its consolidation interlude.

## Goal

Implement R02's verbs on the engine.

## Pre-conditions

- [ ] `cli_frame` done

## Success Gates

- ⬜ G3's new-CLI rows pass; G9's CLI rows and G11 pass
- ⬜ Every verb's `--help` matches R02's appendix
- ⬜ U4 landed by its PR, the old commands still served

## Status
```mermaid
graph TD
    switch[Switch]:::planned
    host_writes[Host write verbs]:::planned
    inspect[Read verbs]:::planned
    restore_backups[Restore and backups]:::planned
    save_profiles[Profile verbs]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `switch/` | 📁 Directory | ⬜ Planned |
| `host_writes.md` | 📄 Leaf Task | ⬜ Planned |
| `inspect.md` | 📄 Leaf Task | ⬜ Planned |
| `restore_backups.md` | 📄 Leaf Task | ⬜ Planned |
| `save_profiles.md` | 📄 Leaf Task | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A5 | 2026-12-27 | `__threads__/foundation-rework/QUESTIONS.md` Q-010 | [] | Part of A5 (see `cli/README.md`): `inspect` also cites R02 decision 2, whose unknown-profile message G3's unknown-place row now asserts |
| A9 | 2026-12-28 | `__threads__/foundation-rework/QUESTIONS.md` Q-015; cycle-004's `canonical_ir` leaf and its verifier | [] | Part of A9 (logged in `core/README.md`): in `inspect`, `list`, `show` and `diff` report a place that could not be read and exit 2; `restore_backups` has the PI's answer to Q-016 (what `restore` does with a file the command created) as a pre-condition |
| A10 | 2026-12-28 | lens and scalability reviews of level L2 (cycle-004) | [] | Part of A10 (logged in the campaign `README.md`): the test helpers in `save_profiles` and `restore_backups`; `host_writes` step 2 says `add` merges |
| A11 | 2026-12-31 | `__threads__/foundation-rework/QUESTIONS.md` Q-016, Q-017 | [] | Part of A11 (logged in the campaign `README.md`): `restore_backups` (its Q-016 pre-condition is met and removed), `host_writes` |
| A12 | 2026-12-31 | lens and paired-verifier reviews of level L3 (cycle-005) | [] | Part of A12 (logged in the campaign `README.md`): `restore_backups`, `host_writes` |
| A14 | 2027-01-01 | leaf verifiers and lens reviews of level L4 (cycle-006) | [] | Part of A14 (logged in the campaign `README.md`): `save_profiles`, `restore_backups` |
| A15 | 2027-01-02 | `__threads__/foundation-rework/QUESTIONS.md` Q-019, Q-020, Q-021 | [] | Part of A15 (logged in the campaign `README.md`): `save_profiles`, G9's CLI row on shared names |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
