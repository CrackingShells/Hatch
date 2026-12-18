# Implementation

## Context
Core implementation phase: adapter and strategy. Both `add_model_fields.md` and
`add_opencode_fields.md` (depth-0 siblings) must be merged before this phase begins.
Produces `OpenCodeAdapter` (serialization logic) and `OpenCodeHostStrategy` (file I/O).
Consumed by the `finalization/` phase for wiring and test fixtures.

## Reference Documents
- [R00 §3](../../../__reports__/opencode_mcp_host/00-parameter_analysis_v0.md) — Serialization pipeline flowchart
- [R00 §6](../../../__reports__/opencode_mcp_host/00-parameter_analysis_v0.md) — Strategy contract (paths, key, detection)
- [R01 §3](../../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — Serialization sequence diagram
- [R01 §4](../../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — Deserialization sequence + pre-processor invariants
- [R01 §6](../../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — Component contracts

## Goal
Produce a working `OpenCodeAdapter` and `OpenCodeHostStrategy` that correctly
serialize/deserialize OpenCode's discriminated-union JSON format.

## Pre-conditions
- [ ] `add_model_fields.md` merged (opencode_oauth_scope, opencode_oauth_disable exist on MCPServerConfig)
- [ ] `add_opencode_fields.md` merged (OPENCODE_FIELDS importable from fields.py)

## Success Gates
- ✅ `OpenCodeAdapter().serialize(config)` produces `{"type": "local", "command": [...], "environment": {...}}` for local transport
- ✅ `OpenCodeAdapter().serialize(config)` produces `{"type": "remote", "url": "...", "oauth": false}` for remote + disable
- ✅ `OpenCodeHostStrategy().read_configuration()` round-trips a real OpenCode JSON without `ValidationError`

## Status
```mermaid
graph TD
    implement_adapter[Implement Adapter]:::done
    downstream[Downstream]:::done

    classDef done fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned fill:#374151,color:#e5e7eb
    classDef amendment fill:#1e3a5f,color:#bfdbfe
    classDef blocked fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `implement_adapter.md` | 📄 Leaf Task | ✅ Done |
| `downstream/` | 📁 Directory | ✅ Done |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `implement_adapter.md` | `milestone/adding-mcp-hosts-skill` | `b967dc7`, `787f04e` | OpenCodeAdapter; serialize() redesigned to canonical-form |
| `downstream/` | `milestone/adding-mcp-hosts-skill` | `afeccb1`–`787f04e` | All gates met |
