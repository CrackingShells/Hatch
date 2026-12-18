# Implement OpenCodeAdapter

**Goal**: Create `adapters/opencode.py` with a fully working `OpenCodeAdapter` that handles OpenCode's discriminated-union serialization format.
**Pre-conditions**:
- [ ] Branch `task/implement-opencode-adapter` created from `milestone/opencode-mcp-host`
- [ ] `OPENCODE_FIELDS` importable from `hatch.mcp_host_config.fields`
- [ ] `opencode_oauth_scope` and `opencode_oauth_disable` present on `MCPServerConfig`
**Success Gates**:
- ✅ Local transport: `serialize(MCPServerConfig(command="npx", args=["-y", "pkg"]))` → `{"type": "local", "command": ["npx", "-y", "pkg"]}`
- ✅ Remote + oauth disable: `serialize(MCPServerConfig(url="http://x", opencode_oauth_disable=True))` → `{"type": "remote", "url": "http://x", "oauth": false}`
- ✅ Remote + oauth object: `serialize(MCPServerConfig(url="http://x", oauth_clientId="id", opencode_oauth_scope="tools:read"))` → `{"type": "remote", "url": "http://x", "oauth": {"clientId": "id", "scope": "tools:read"}}`
- ✅ `validate_filtered({})` raises `AdapterValidationError` (no transport)
- ✅ `validate_filtered({"command": "x", "url": "y"})` raises `AdapterValidationError` (both transports)
**References**:
- [R01 §6](../../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — OpenCodeAdapter component contract
- [R00 §3](../../../__reports__/opencode_mcp_host/00-parameter_analysis_v0.md) — Serialization pipeline flowchart
- [R01 §7 D-2](../../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — Decision: custom serialize() over apply_transformations()

---

## Step 1: Scaffold `OpenCodeAdapter` with validation methods

**Goal**: Create the file with class structure, `host_name`, `get_supported_fields`, `validate` (deprecated stub), and `validate_filtered`.

**Implementation Logic**:
Create `hatch/mcp_host_config/adapters/opencode.py`. Extend `BaseAdapter`.

```python
"""OpenCode adapter for MCP host configuration.

OpenCode has a discriminated-union format where 'type' ("local"/"remote") is
DERIVED from the presence of 'command' vs 'url' — never passed from MCPServerConfig.type.
Local transport merges command+args into a single array; env is renamed to environment.
Remote transport supports oauth config object or oauth: false to disable auto-detection.
"""
from typing import Any, Dict, FrozenSet
from hatch.mcp_host_config.adapters.base import AdapterValidationError, BaseAdapter
from hatch.mcp_host_config.fields import OPENCODE_FIELDS
from hatch.mcp_host_config.models import MCPServerConfig


class OpenCodeAdapter(BaseAdapter):

    @property
    def host_name(self) -> str:
        return "opencode"

    def get_supported_fields(self) -> FrozenSet[str]:
        return OPENCODE_FIELDS

    def validate(self, config: MCPServerConfig) -> None:
        # DEPRECATED — kept for ABC compliance until v0.9.0
        pass

    def validate_filtered(self, filtered: Dict[str, Any]) -> None:
        has_command = "command" in filtered and filtered["command"] is not None
        has_url = "url" in filtered and filtered["url"] is not None
        if not has_command and not has_url:
            raise AdapterValidationError(
                "Either 'command' (local) or 'url' (remote) must be specified",
                host_name=self.host_name,
            )
        if has_command and has_url:
            raise AdapterValidationError(
                "Cannot specify both 'command' and 'url' — choose one transport",
                host_name=self.host_name,
            )

    def serialize(self, config: MCPServerConfig) -> Dict[str, Any]:
        # Stub — implemented in Step 2
        filtered = self.filter_fields(config)
        self.validate_filtered(filtered)
        return filtered
```

**Deliverables**: `hatch/mcp_host_config/adapters/opencode.py` (~40 LOC)
**Consistency Checks**: `python -c "from hatch.mcp_host_config.adapters.opencode import OpenCodeAdapter; a = OpenCodeAdapter(); print(a.host_name)"` (expected: `opencode`)
**Commit**: `feat(mcp-adapter): scaffold OpenCodeAdapter with validation`

---

## Step 2: Implement full `serialize()` with OpenCode structural transforms

**Goal**: Replace the stub `serialize()` with complete local/remote branching, command merge, env rename, type derivation, and oauth nesting.

**Implementation Logic**:
Replace the stub `serialize()` body. Do NOT call `apply_transformations()` — the
structural complexity requires direct construction (Decision D-2 in R01 §7).

```python
def serialize(self, config: MCPServerConfig) -> Dict[str, Any]:
    filtered = self.filter_fields(config)
    self.validate_filtered(filtered)

    output: Dict[str, Any] = {}
    has_command = "command" in filtered and filtered["command"] is not None

    if has_command:
        # Local transport
        output["type"] = "local"
        cmd_array = [filtered["command"]] + (filtered.get("args") or [])
        output["command"] = cmd_array
        if filtered.get("env"):
            output["environment"] = filtered["env"]   # rename env → environment
    else:
        # Remote transport
        output["type"] = "remote"
        output["url"] = filtered["url"]
        if filtered.get("headers"):
            output["headers"] = filtered["headers"]

    # Pass-through fields present for both transports
    if filtered.get("enabled") is not None:
        output["enabled"] = filtered["enabled"]
    if filtered.get("timeout") is not None:
        output["timeout"] = filtered["timeout"]

    # OAuth handling — only for remote, but guard is explicit per spec
    if filtered.get("opencode_oauth_disable"):
        output["oauth"] = False
    else:
        oauth: Dict[str, Any] = {}
        if filtered.get("oauth_clientId"):
            oauth["clientId"] = filtered["oauth_clientId"]
        if filtered.get("oauth_clientSecret"):
            oauth["clientSecret"] = filtered["oauth_clientSecret"]
        if filtered.get("opencode_oauth_scope"):
            oauth["scope"] = filtered["opencode_oauth_scope"]
        if oauth:
            output["oauth"] = oauth

    return output
```

Key invariants enforced here:
- `output["type"]` is always `"local"` or `"remote"` (never `MCPServerConfig.type` value)
- `output["command"]` is always a list (`[cmd] + args`)
- `env` key is absent from output; renamed to `environment`
- `oauth: False` (Python `False`, JSON `false`) only when `opencode_oauth_disable=True`

**Deliverables**: `hatch/mcp_host_config/adapters/opencode.py` (~35 LOC replaced/added)
**Consistency Checks**: `python -c "from hatch.mcp_host_config.adapters.opencode import OpenCodeAdapter; from hatch.mcp_host_config.models import MCPServerConfig; r = OpenCodeAdapter().serialize(MCPServerConfig(command='npx', args=['-y','pkg'], env={'K':'V'})); print(r)"` (expected: `{'type': 'local', 'command': ['npx', '-y', 'pkg'], 'environment': {'K': 'V'}}`)
**Commit**: `feat(mcp-adapter): implement OpenCodeAdapter serialize() with full structural transforms`
