# Verify

## Context
Final verification gate. Both `wire_registrations.md` and `add_test_fixtures.md`
(depth-3 siblings) must be merged before this phase begins. Runs the full MCP test
suite to confirm all OpenCode components integrate correctly end-to-end.

## Reference Documents
- [R01 §8](../../../../../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — Risk register (R-1 through R-6; tests here exercise R-1, R-2, R-4)

## Goal
Confirm zero regressions and all OpenCode test cases pass.

## Pre-conditions
- [ ] `wire_registrations.md` merged
- [ ] `add_test_fixtures.md` merged

## Success Gates
- ✅ `python -m pytest tests/integration/mcp/ tests/unit/mcp/ tests/regression/mcp/ -v` — all pass, opencode cases present
- ✅ `python -m pytest` (full suite) — no regressions

## Status
```mermaid
graph TD
    run_tests[Run Tests]:::done

    classDef done fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned fill:#374151,color:#e5e7eb
    classDef amendment fill:#1e3a5f,color:#bfdbfe
    classDef blocked fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `run_tests.md` | 📄 Leaf Task | ✅ Done |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `run_tests.md` | `milestone/adding-mcp-hosts-skill` | `787f04e` | 387 MCP tests pass; 744 total pass (1 pre-existing unrelated failure) |
