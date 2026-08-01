# Add Test Fixtures

**Goal**: Register OpenCode in the two test-data files so the data-driven test suite auto-generates serialize/filter/round-trip test cases for the new host.
**Pre-conditions**:
- [ ] Branch `task/add-opencode-test-fixtures` created from `milestone/opencode-mcp-host`
- [ ] `OpenCodeHostStrategy` merged (strategies.py)
**Success Gates**:
- ✅ `HostRegistry(fixtures_path)` loads without `ValueError` (no "no field set" error for "opencode")
- ✅ `HostRegistry` produces a `HostSpec` for `"opencode"` with `supported_fields == OPENCODE_FIELDS`
- ✅ `python -m pytest tests/ -k opencode -v` discovers and runs opencode-specific test cases
**References**:
- [Adding MCP Hosts skill — testing-fixtures reference](../../../../../.claude/skills/adding-mcp-hosts/references/testing-fixtures.md) — canonical_configs.json schema, host_registry.py additions
- [R00 §4](../../../../../__reports__/opencode_mcp_host/00-parameter_analysis_v0.md) — OPENCODE_FIELDS (determines which fields appear in canonical config)

---

## Step 1: Add `"opencode"` entry to `canonical_configs.json`

**Goal**: Define the canonical (MCPServerConfig-form) fixture for the OpenCode host.

**Implementation Logic**:
In `tests/test_data/mcp_adapters/canonical_configs.json`, add an `"opencode"` entry
after the `"codex"` entry. Use **MCPServerConfig field names** (canonical form, not
serialized OpenCode names). The fixture represents a local transport server with all
OpenCode-specific fields documented:

```json
"opencode": {
  "command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-filesystem", "/tmp"],
  "env": {"MY_VAR": "value"},
  "url": null,
  "headers": null,
  "enabled": true,
  "timeout": 5000,
  "opencode_oauth_scope": null,
  "opencode_oauth_disable": null
}
```

Notes:
- `command` is a string (MCPServerConfig.command), NOT an array — the adapter's `serialize()` merges it with `args`
- `env` uses the MCPServerConfig name — the adapter renames it to `environment` in output
- `null` values for `url`, `headers`, `opencode_oauth_scope`, `opencode_oauth_disable` document their absence
- No `"type"` field — OpenCode derives type from command/url presence; MCPServerConfig.type is not used

**Deliverables**: `tests/test_data/mcp_adapters/canonical_configs.json` (~12 LOC added)
**Consistency Checks**: `python -c "import json; d=json.load(open('tests/test_data/mcp_adapters/canonical_configs.json')); print('opencode' in d, d['opencode']['command'])"` (expected: `True npx`)
**Commit**: `test(mcp-fixtures): add opencode entry to canonical_configs.json`

---

## Step 2: Add `"opencode"` entries to `host_registry.py`

**Goal**: Register `OPENCODE_FIELDS` and `OpenCodeAdapter` in the test host registry so data-driven tests include opencode.

**Implementation Logic**:
Make three additions in `tests/test_data/mcp_adapters/host_registry.py`:

**A. Imports** — add at the top alongside existing imports:
```python
from hatch.mcp_host_config.adapters.opencode import OpenCodeAdapter
from hatch.mcp_host_config.fields import OPENCODE_FIELDS  # add to existing fields import
```

**B. `FIELD_SETS` dict** — add entry:
```python
FIELD_SETS: Dict[str, FrozenSet[str]] = {
    # ... existing entries ...
    "opencode": OPENCODE_FIELDS,
}
```

**C. `adapter_map` in `HostSpec.get_adapter()`** (or equivalent mapping) — add:
```python
"opencode": OpenCodeAdapter()
```

**D. `generate_unsupported_field_test_cases()`** — add `OPENCODE_FIELDS` to `all_possible_fields`
so unsupported-field filter tests are generated for opencode too. Check the existing pattern
in this function and follow it exactly.

No `field_mappings` entry needed for opencode — the adapter uses custom structural transforms
in `serialize()`, not a simple key-rename dict. The test framework should not attempt reverse
mapping for opencode (unlike Codex which has `CODEX_FIELD_MAPPINGS`).

**Deliverables**: `tests/test_data/mcp_adapters/host_registry.py` (~6 LOC added)
**Consistency Checks**: `python -c "import sys; sys.path.insert(0,'tests/test_data/mcp_adapters'); from host_registry import FIELD_SETS; from hatch.mcp_host_config.fields import OPENCODE_FIELDS; print(FIELD_SETS.get('opencode') == OPENCODE_FIELDS)"` (expected: `True`)
**Commit**: `test(mcp-fixtures): register opencode in host_registry.py`
