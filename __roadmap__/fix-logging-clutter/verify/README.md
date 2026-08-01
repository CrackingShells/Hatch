# Verify

## Context
Integration gate executed after all three parallel sibling tasks complete
(`silence_module_loggers`, `cli_log_level_flag`, `registry_ux`). Confirms that
the combined effect matches the plan's success gates before milestone merge.

## Reference Documents
- [R01 §Verification](../../../../../.claude/plans/lively-riding-bengio.md) — Verification criteria

## Goal
Confirm default-quiet output, `--log-level` escalation, and transient registry status all work correctly end-to-end.

## Pre-conditions
- [ ] `silence_module_loggers.md` — done
- [ ] `cli_log_level_flag.md` — done
- [ ] `registry_ux.md` — done
- [ ] All three task branches merged into `milestone/fix-logging-clutter`

## Success Gates
- ✅ `hatch env list` shows no log lines before the table
- ✅ `hatch --log-level INFO env list` shows INFO messages
- ✅ Cache-miss run produces the dim transient status line on a TTY
- ✅ `hatch env list 2>/dev/null` stdout unchanged vs normal run

## Status
```mermaid
graph TD
    integration_verify[Integration Verify]:::done

    classDef done fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned fill:#374151,color:#e5e7eb
    classDef amendment fill:#1e3a5f,color:#bfdbfe
    classDef blocked fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `integration_verify.md` | 📄 Leaf Task | ✅ Done |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `integration_verify.md` | `task/integration-verify` | 1 | All 4 checks pass; Check 2 refined to DEBUG |
