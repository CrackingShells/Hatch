# Add OpenCode Model Fields

**Goal**: Extend `MCPServerConfig` with the two OpenCode-specific fields required by `OpenCodeAdapter`.
**Pre-conditions**:
- [ ] Branch `task/add-opencode-model-fields` created from `milestone/opencode-mcp-host`
**Success Gates**:
- ✅ `MCPServerConfig(opencode_oauth_scope="tools:read", opencode_oauth_disable=True)` constructs without error
- ✅ Both fields are `Optional`, default `None`, excluded from serialization by existing `EXCLUDED_ALWAYS` rules when not set
**References**:
- [R00 §5](../../__reports__/opencode_mcp_host/00-parameter_analysis_v0.md) — New MCPServerConfig fields required
- [R01 §1](../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — Current state inventory (fields missing)

---

## Step 1: Add `opencode_oauth_scope` and `opencode_oauth_disable` to `MCPServerConfig`

**Goal**: Declare the two new optional fields on the unified config model.

**Implementation Logic**:
In `hatch/mcp_host_config/models.py`, add an "OpenCode-Specific Fields" section
after the existing "Codex-Specific Fields" block (around line 160). Add:

```python
# ========================================================================
# OpenCode-Specific Fields
# ========================================================================
opencode_oauth_scope: Optional[str] = Field(
    None, description="OAuth scope string (space-separated) for OpenCode remote servers"
)
opencode_oauth_disable: Optional[bool] = Field(
    None, description="When True, serializes as 'oauth: false' to disable OAuth auto-detection"
)
```

Both fields are `Optional[str]` / `Optional[bool]` with default `None`. They are
host-prefixed (`opencode_`) to prevent name collisions with future hosts.
No validator changes needed — `MCPServerConfig` uses `extra="allow"` and minimal validation.

**References**: [R00 §5](../../__reports__/opencode_mcp_host/00-parameter_analysis_v0.md) — field types and descriptions
**Deliverables**: `hatch/mcp_host_config/models.py` (~8 LOC added)
**Consistency Checks**: `python -c "from hatch.mcp_host_config.models import MCPServerConfig; c = MCPServerConfig(opencode_oauth_scope='tools:read', opencode_oauth_disable=True); print(c.opencode_oauth_scope, c.opencode_oauth_disable)"` (expected: `tools:read True`)
**Commit**: `feat(mcp-models): add opencode_oauth_scope and opencode_oauth_disable fields`
