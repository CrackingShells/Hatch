# Fix Logging Clutter

## Context
Every `hatch` command currently emits one or more `INFO`-level log lines before
any meaningful output, breaking the carefully designed CLI UX. The root cause is
dual: `basicConfig(level=INFO)` in `main()` **and** `self.logger.setLevel(logging.INFO)`
in 8 modules that bypass root-level filtering entirely. No `--log-level` flag exists.

## Reference Documents
- [R01 Approved Plan](../../../../.claude/plans/lively-riding-bengio.md) — Full diagnosis, approach, and verification criteria

## Goal
Eliminate INFO log clutter from default CLI output; expose `--log-level` flag for
debugging; replace the registry fetch INFO log with a dim transient stderr status.

## Pre-conditions
- [ ] Branch `milestone/fix-logging-clutter` created from `dev`

## Success Gates
- ✅ `hatch env list` produces no INFO/DEBUG lines before the table
- ✅ `hatch --log-level INFO env list` shows operational INFO messages
- ✅ Cache-miss run shows a dim "Refreshing registry cache..." line that vanishes
- ✅ `hatch env list 2>/dev/null` output is unchanged (status is stderr-only)

## Status
```mermaid
graph TD
    silence_module_loggers[Silence Module Loggers]:::done
    cli_log_level_flag[CLI Log-Level Flag]:::done
    registry_ux[Registry UX]:::done
    verify[Verify]:::done

    classDef done fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned fill:#374151,color:#e5e7eb
    classDef amendment fill:#1e3a5f,color:#bfdbfe
    classDef blocked fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `silence_module_loggers.md` | 📄 Leaf Task | ✅ Done |
| `cli_log_level_flag.md` | 📄 Leaf Task | ✅ Done |
| `registry_ux.md` | 📄 Leaf Task | ✅ Done |
| `verify/` | 📁 Directory | ✅ Done |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `silence_module_loggers.md` | `task/silence-module-loggers` | 1 | Removed setLevel(INFO) from 7 modules |
| `cli_log_level_flag.md` | `task/cli-log-level-flag` | 1 | --log-level flag + WARNING default |
| `registry_ux.md` | `task/registry-ux` | 2 | INFO→DEBUG demotions + transient status print |
| `verify/` | `task/integration-verify` | 1 | All checks pass; Check 2 refined to DEBUG |
