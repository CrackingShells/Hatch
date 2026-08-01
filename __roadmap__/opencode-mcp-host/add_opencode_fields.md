# Add OPENCODE_FIELDS Constant

**Goal**: Define `OPENCODE_FIELDS` in `fields.py` so `OpenCodeAdapter.get_supported_fields()` has a constant to return.
**Pre-conditions**:
- [ ] Branch `task/add-opencode-fields-constant` created from `milestone/opencode-mcp-host`
**Success Gates**:
- ✅ `from hatch.mcp_host_config.fields import OPENCODE_FIELDS` succeeds
- ✅ `"args" in OPENCODE_FIELDS` → `True` (Invariant I-2: args must survive filter_fields)
- ✅ `"type" not in OPENCODE_FIELDS` → `True` (Invariant I-3: type is derived, never passed through)
**References**:
- [R00 §4](../../__reports__/opencode_mcp_host/00-parameter_analysis_v0.md) — Field set contract
- [R01 §2](../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — Integration architecture (fields.py node)

---

## Step 1: Add `OPENCODE_FIELDS` to `fields.py`

**Goal**: Declare the field set constant for the OpenCode adapter.

**Implementation Logic**:
In `hatch/mcp_host_config/fields.py`, add an `OPENCODE_FIELDS` constant after the
existing `CODEX_FIELDS` block. The set is built as `UNIVERSAL_FIELDS` union with
OpenCode-specific additions:

```python
# Fields supported by OpenCode (local: command+args merged into array, remote: url+headers)
# Note: "type" is NOT included — derived as "local"/"remote" in serialize(), never passed through
# Note: "args" IS included so filter_fields() keeps it for the command-array merge in serialize()
# Note: "env" is in UNIVERSAL_FIELDS and gets renamed to "environment" in serialize()
OPENCODE_FIELDS: FrozenSet[str] = UNIVERSAL_FIELDS | frozenset(
    {
        "args",                   # kept for merge into command array in serialize()
        "enabled",                # enable/disable server on startup (shared with Codex)
        "timeout",                # ms for tool fetch, defaults 5000 (shared with Gemini)
        "oauth_clientId",         # reuse existing Gemini field
        "oauth_clientSecret",     # reuse existing Gemini field
        "opencode_oauth_scope",   # NEW — single space-separated scope string (not List[str])
        "opencode_oauth_disable", # NEW — bool; emits "oauth": false when True
    }
)
```

`OPENCODE_FIELD_MAPPINGS` is **not needed** — OpenCode's transforms (command merge,
environment rename, type derivation, oauth nesting) require custom logic in
`serialize()`, not a simple key-rename loop.

**References**: [R00 §4](../../__reports__/opencode_mcp_host/00-parameter_analysis_v0.md) — full field set contract with rationale
**Deliverables**: `hatch/mcp_host_config/fields.py` (~12 LOC added)
**Consistency Checks**: `python -c "from hatch.mcp_host_config.fields import OPENCODE_FIELDS; print('args' in OPENCODE_FIELDS, 'type' not in OPENCODE_FIELDS, 'enabled' in OPENCODE_FIELDS)"` (expected: `True True True`)
**Commit**: `feat(mcp-fields): add OPENCODE_FIELDS constant`
