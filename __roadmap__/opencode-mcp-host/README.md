# OpenCode MCP Host Support

## Context
Adds full MCP host support for [OpenCode](https://opencode.ai) to the Hatch CLI.
`MCPHostType.OPENCODE` already exists in `models.py`; everything else (fields,
adapter, strategy, wiring, test fixtures) is absent. No architectural blockers.

## Reference Documents
- [R00 Parameter Analysis](../../__reports__/opencode_mcp_host/00-parameter_analysis_v0.md) — OpenCode config schema, field set contract, serialization pipeline, risks
- [R01 Architecture Analysis](../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — Component contracts, invariants, decisions, files changed

## Goal
Implement `OpenCodeAdapter` + `OpenCodeHostStrategy` and wire them into all
integration points so `hatch` can read/write `~/.config/opencode/opencode.json`.

## Pre-conditions
- [x] Branch `milestone/opencode-mcp-host` created from `main`
- [x] Analysis reports reviewed (R00, R01)

## Success Gates
- ✅ `OpenCodeAdapter.serialize()` produces valid OpenCode JSON (local + remote + oauth)
- ✅ `OpenCodeHostStrategy.read_configuration()` round-trips without data loss
- ✅ `python -m pytest tests/integration/mcp/ tests/unit/mcp/ tests/regression/mcp/ -v` — all pass
- ✅ `python -c "from hatch.mcp_host_config.adapters.registry import AdapterRegistry; r = AdapterRegistry(); print('opencode' in r.get_supported_hosts())"` → `True`

## Gotchas
- **Invariant I-1**: `read_configuration()` MUST pre-process raw data before `MCPServerConfig` construction — `type: "local"` and `command: [...]` are invalid Pydantic input shapes
- **Invariant I-2**: `"args"` stays in `OPENCODE_FIELDS` so `filter_fields()` does not silently drop args before `serialize()` merges them
- **Invariant I-3**: `serialize()` derives `"type"` as `"local"/"remote"` — never pass through `MCPServerConfig.type` (`"stdio"/"sse"/"http"`)

## Status
```mermaid
graph TD
    add_model_fields[Add Model Fields]:::done
    add_opencode_fields[Add OPENCODE_FIELDS]:::done
    implementation[Implementation]:::done

    classDef done fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned fill:#374151,color:#e5e7eb
    classDef amendment fill:#1e3a5f,color:#bfdbfe
    classDef blocked fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `add_model_fields.md` | 📄 Leaf Task | ✅ Done |
| `add_opencode_fields.md` | 📄 Leaf Task | ✅ Done |
| `implementation/` | 📁 Directory | ✅ Done |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `add_model_fields.md` | `milestone/adding-mcp-hosts-skill` | `b71fa2a` | opencode_oauth_scope, opencode_oauth_disable added to MCPServerConfig |
| `add_opencode_fields.md` | `milestone/adding-mcp-hosts-skill` | `13cbde3` | OPENCODE_FIELDS constant added to fields.py |
| `implementation/` | `milestone/adding-mcp-hosts-skill` | `b967dc7`–`787f04e` | All gates met; 387 MCP tests pass |
