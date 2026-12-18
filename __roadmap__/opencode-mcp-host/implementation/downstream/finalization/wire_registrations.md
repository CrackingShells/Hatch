# Wire Registrations

**Goal**: Apply the 5 one-liner additions that make `OpenCodeAdapter` visible across the full system (adapter registry, backups, host validation, reporting).
**Pre-conditions**:
- [ ] Branch `task/wire-opencode-registrations` created from `milestone/opencode-mcp-host`
- [ ] `OpenCodeHostStrategy` merged (strategies.py)
**Success Gates**:
- ✅ `from hatch.mcp_host_config.adapters import OpenCodeAdapter` succeeds
- ✅ `AdapterRegistry().get_supported_hosts()` includes `"opencode"`
- ✅ `BackupInfo(hostname="opencode", file_path=Path("/tmp/x"))` raises no `ValueError` on hostname
- ✅ `_get_adapter_host_name(MCPHostType.OPENCODE)` returns `"opencode"`
- ✅ `MCPServerConfig` validation accepts `configured_hosts={"opencode": ...}` in `PackageEntry`
**References**:
- [R01 §9](../../../../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — Files changed summary
- [Adding MCP Hosts skill §Step 4](../../../../../.claude/skills/adding-mcp-hosts/SKILL.md) — Wiring integration points

---

## Step 1: Wire adapter into `__init__.py` and `registry.py`

**Goal**: Export `OpenCodeAdapter` from the adapters package and register it in the default registry.

**Implementation Logic**:

**`hatch/mcp_host_config/adapters/__init__.py`** — add import and `__all__` entry alongside the other adapters:
```python
from hatch.mcp_host_config.adapters.opencode import OpenCodeAdapter
# add "OpenCodeAdapter" to __all__
```

**`hatch/mcp_host_config/adapters/registry.py`** — add import at top and registration call in `_register_defaults()`:
```python
from hatch.mcp_host_config.adapters.opencode import OpenCodeAdapter  # at top
# inside _register_defaults():
self.register(OpenCodeAdapter())
```

**Deliverables**: `hatch/mcp_host_config/adapters/__init__.py` (~2 LOC), `hatch/mcp_host_config/adapters/registry.py` (~2 LOC)
**Consistency Checks**: `python -c "from hatch.mcp_host_config.adapters.registry import AdapterRegistry; print('opencode' in AdapterRegistry().get_supported_hosts())"` (expected: `True`)
**Commit**: `feat(mcp-registry): register OpenCodeAdapter in adapter registry and __init__`

---

## Step 2: Wire host validation in `backup.py`, `models.py`, and `reporting.py`

**Goal**: Add `"opencode"` to the three remaining validation/mapping points.

**Implementation Logic**:

**`hatch/mcp_host_config/backup.py`** — add `"opencode"` to the `supported_hosts` set in `BackupInfo.validate_hostname()`:
```python
supported_hosts = {
    # ... existing hosts ...
    "opencode",
}
```

**`hatch/mcp_host_config/models.py`** — add `"opencode"` to the `supported_hosts` set in `PackageEntry.validate_host_names()` (note: `"codex"` is also absent — add only `"opencode"` per task scope):
```python
supported_hosts = {
    # ... existing hosts ...
    "opencode",
}
```

**`hatch/mcp_host_config/reporting.py`** — add `MCPHostType.OPENCODE: "opencode"` to the `mapping` dict in `_get_adapter_host_name()`:
```python
mapping = {
    # ... existing entries ...
    MCPHostType.OPENCODE: "opencode",
}
```

**Deliverables**: `hatch/mcp_host_config/backup.py` (~1 LOC), `hatch/mcp_host_config/models.py` (~1 LOC), `hatch/mcp_host_config/reporting.py` (~1 LOC)
**Consistency Checks**: `python -c "from hatch.mcp_host_config.reporting import _get_adapter_host_name; from hatch.mcp_host_config.models import MCPHostType; print(_get_adapter_host_name(MCPHostType.OPENCODE))"` (expected: `opencode`)
**Commit**: `feat(mcp-wiring): add opencode to backup, host validation, and reporting`
