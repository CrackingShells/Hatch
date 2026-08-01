# Audit: Limits and Known Issues Documentation

## Context
This campaign audits all limitations documented in `docs/articles/appendices/LimitsAndKnownIssues.md` against the current codebase. The goal is to verify accuracy, update statuses, and ensure the doc reflects reality.

## Goal
Verify all limitations in `LimitsAndKnownIssues.md` for accuracy and status.

## Pre-conditions
- [ ] Codebase is checked out and accessible
- [ ] `LimitsAndKnownIssues.md` is open for reference
- [ ] Git status is clean (no uncommitted changes)

## Success Gates
- ✅ All limitations are audited and verified
- ✅ Statuses are updated in `LimitsAndKnownIssues.md`
- ✅ Roadmap is complete and valid


## Gotchas
- File paths in this roadmap are relative to the Hatch repo root.
- Use `dirtree-rdm validate <dir>` to ensure roadmap integrity after mutations.

## Status
```mermaid
graph TD
    root[root]:::planned
    critical[critical]:::planned
    significant[significant]:::planned
    moderate[moderate]:::planned
    minor[minor]:::planned
    final_report[final_report]:::planned

    classDef done fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned fill:#374151,color:#e5e7eb
    classDef amendment fill:#1e3a5f,color:#bfdbfe
    classDef blocked fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|------|------|--------|
| critical/ | 📁 Directory | ⬜ Planned |
| significant/ | 📁 Directory | ⬜ Planned |
| moderate/ | 📁 Directory | ⬜ Planned |
| minor/ | 📁 Directory | ⬜ Planned |
| final_report/ | 📁 Directory | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|------|--------|---------|-------|
