# Downstream

## Context
Second implementation tier: strategy + finalization. Depends on `implement_adapter.md`
completing first (the strategy's `write_configuration()` calls `get_adapter("opencode")`
and the pre-processor contract must match the adapter's serialization exactly).
Produces `OpenCodeHostStrategy` and all wiring/test-fixture artifacts.

## Reference Documents
- [R00 §6](../../../../__reports__/opencode_mcp_host/00-parameter_analysis_v0.md) — Strategy contract (config path, key, detection)
- [R01 §4](../../../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — Deserialization sequence + pre-processor pseudocode
- [R01 §5](../../../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — NO-GO assessment (Invariant I-1 failure modes)

## Goal
Produce a working `OpenCodeHostStrategy` and complete all registration, wiring, and test fixture tasks.

## Pre-conditions
- [ ] `implement_adapter.md` merged (OpenCodeAdapter in `adapters/opencode.py`)

## Success Gates
- ✅ Strategy reads `~/.config/opencode/opencode.json` without `ValidationError`
- ✅ All wiring one-liners applied; `"opencode" in AdapterRegistry().get_supported_hosts()` → `True`
- ✅ All MCP tests pass

## Status
```mermaid
graph TD
    implement_strategy[Implement Strategy]:::done
    finalization[Finalization]:::done

    classDef done fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned fill:#374151,color:#e5e7eb
    classDef amendment fill:#1e3a5f,color:#bfdbfe
    classDef blocked fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `implement_strategy.md` | 📄 Leaf Task | ✅ Done |
| `finalization/` | 📁 Directory | ✅ Done |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `implement_strategy.md` | `milestone/adding-mcp-hosts-skill` | `afeccb1` | OpenCodeHostStrategy with JSONC read/write and pre-processor |
| `finalization/` | `milestone/adding-mcp-hosts-skill` | `882b3a9`–`787f04e` | All gates met |
