# Implement OpenCodeHostStrategy

**Goal**: Add `OpenCodeHostStrategy` to `strategies.py` with correct path detection, JSONC comment stripping, and the Invariant I-1 pre-processor.
**Pre-conditions**:
- [ ] Branch `task/implement-opencode-strategy` created from `milestone/opencode-mcp-host`
- [ ] `OpenCodeAdapter` merged (adapters/opencode.py exists)
**Success Gates**:
- ✅ `OpenCodeHostStrategy().get_config_path()` returns `Path.home() / ".config/opencode/opencode.json"` on macOS/Linux
- ✅ `OpenCodeHostStrategy().read_configuration()` on a file containing `{"mcp": {"srv": {"type": "local", "command": ["npx", "-y", "pkg"]}}}` returns `HostConfiguration` with `servers["srv"].command == "npx"` and `servers["srv"].args == ["-y", "pkg"]`
- ✅ `OpenCodeHostStrategy().write_configuration(config)` preserves non-`mcp` keys in `opencode.json`
**References**:
- [R00 §6](../../../../__reports__/opencode_mcp_host/00-parameter_analysis_v0.md) — Strategy contract table
- [R01 §4](../../../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — Deserialization sequence + pre-processor pseudocode
- [R01 §5](../../../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — Invariant I-1 failure mode explanation
- [R01 §7 D-3](../../../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — Decision: inline regex JSONC strip (no new dependency)

---

## Step 1: Scaffold `OpenCodeHostStrategy` with path and availability methods

**Goal**: Register the strategy and implement the three path/availability methods.

**Implementation Logic**:
In `hatch/mcp_host_config/strategies.py`, add the class after `CodexHostStrategy`
(near the end of the file), decorated with `@register_host_strategy(MCPHostType.OPENCODE)`:

```python
@register_host_strategy(MCPHostType.OPENCODE)
class OpenCodeHostStrategy(MCPHostStrategy):
    """Configuration strategy for OpenCode AI coding assistant.

    OpenCode uses a discriminated-union JSON format under the 'mcp' root key.
    Each server entry has a required 'type' field ("local"/"remote") that is
    DERIVED during serialization — never stored in MCPServerConfig.type.
    read_configuration() must pre-process raw entries before MCPServerConfig
    construction (Invariant I-1).
    """

    def get_adapter_host_name(self) -> str:
        return "opencode"

    def get_config_path(self) -> Optional[Path]:
        system = platform.system()
        if system == "Windows":
            return Path.home() / "AppData" / "Roaming" / "opencode" / "opencode.json"
        # Darwin and Linux both use XDG-style ~/.config/
        return Path.home() / ".config" / "opencode" / "opencode.json"

    def get_config_key(self) -> str:
        return "mcp"

    def is_host_available(self) -> bool:
        config_path = self.get_config_path()
        return config_path is not None and config_path.parent.exists()
```

**Deliverables**: `hatch/mcp_host_config/strategies.py` (~20 LOC added)
**Consistency Checks**: `python -c "from hatch.mcp_host_config.strategies import OpenCodeHostStrategy; s = OpenCodeHostStrategy(); print(s.get_config_key(), s.get_adapter_host_name())"` (expected: `mcp opencode`)
**Commit**: `feat(mcp-strategy): scaffold OpenCodeHostStrategy with path and availability`

---

## Step 2: Implement `_pre_process_server()` and `read_configuration()`

**Goal**: Add the critical Invariant I-1 pre-processor and the full read path with JSONC comment stripping.

**Implementation Logic**:
Add a `_pre_process_server(raw: dict) -> dict` static method and implement
`read_configuration()`. The pre-processor transforms a raw OpenCode entry into
a shape that `MCPServerConfig(**clean)` can accept:

```python
@staticmethod
def _pre_process_server(raw: dict) -> dict:
    """Transform raw OpenCode server entry into MCPServerConfig-compatible dict.

    Invariant I-1: MCPServerConfig cannot accept type="local" (invalid Literal)
    or command=["npx",...] (expects str). Pre-process before construction.
    """
    result = {k: v for k, v in raw.items()}  # shallow copy

    # 1. Remove 'type' discriminator — MCPServerConfig.type uses stdio/sse/http, not local/remote
    result.pop("type", None)

    # 2. Split command array: [cmd, ...args] → command (str) + args (list)
    cmd_array = result.pop("command", None)
    if cmd_array:
        if not isinstance(cmd_array, list) or len(cmd_array) == 0:
            raise ValueError(f"OpenCode 'command' must be a non-empty array, got: {cmd_array!r}")
        result["command"] = cmd_array[0]
        result["args"] = cmd_array[1:]

    # 3. Rename 'environment' → 'env'
    if "environment" in result:
        result["env"] = result.pop("environment")

    # 4. Unnest oauth object or oauth: false
    oauth_val = result.pop("oauth", None)
    if isinstance(oauth_val, dict):
        if "clientId" in oauth_val:
            result["oauth_clientId"] = oauth_val["clientId"]
        if "clientSecret" in oauth_val:
            result["oauth_clientSecret"] = oauth_val["clientSecret"]
        if "scope" in oauth_val:
            result["opencode_oauth_scope"] = oauth_val["scope"]
    elif oauth_val is False:
        result["opencode_oauth_disable"] = True

    return result

def read_configuration(self) -> HostConfiguration:
    """Read opencode.json, stripping JSONC comments before parsing."""
    config_path = self.get_config_path()
    if not config_path or not config_path.exists():
        return HostConfiguration()
    try:
        import re
        raw_text = config_path.read_text(encoding="utf-8")
        # Strip // comment lines (Decision D-3: inline regex, no new dependency)
        stripped = re.sub(r'(?m)^\s*//.*$', '', raw_text)
        config_data = json.loads(stripped)

        mcp_servers = config_data.get(self.get_config_key(), {})
        servers = {}
        for name, server_data in mcp_servers.items():
            try:
                clean = self._pre_process_server(server_data)
                servers[name] = MCPServerConfig(**clean)
            except Exception as e:
                logger.warning(f"Skipping invalid OpenCode server '{name}': {e}")
                continue
        return HostConfiguration(servers=servers)
    except Exception as e:
        logger.error(f"Failed to read OpenCode configuration: {e}")
        return HostConfiguration()
```

**Deliverables**: `hatch/mcp_host_config/strategies.py` (~55 LOC added)
**Consistency Checks**: No runnable check without a real file; verify by inspection that `cmd_array[0]` → `command` and `cmd_array[1:]` → `args` is correctly implemented
**Commit**: `feat(mcp-strategy): add OpenCode pre-processor and read_configuration`

---

## Step 3: Implement `write_configuration()` with read-before-write

**Goal**: Write the MCP servers back to `opencode.json` while preserving non-`mcp` keys (theme, model, etc.).

**Implementation Logic**:
Implement `write_configuration()` following the Kiro/Gemini read-before-write pattern,
but using `get_adapter("opencode")` for serialization:

```python
def write_configuration(self, config: HostConfiguration, no_backup: bool = False) -> bool:
    """Write opencode.json, preserving non-'mcp' top-level keys."""
    config_path = self.get_config_path()
    if not config_path:
        return False
    try:
        # Read-before-write: preserve theme, model, and other non-mcp keys
        existing_data: Dict[str, Any] = {}
        if config_path.exists():
            import re
            raw_text = config_path.read_text(encoding="utf-8")
            stripped = re.sub(r'(?m)^\s*//.*$', '', raw_text)
            try:
                existing_data = json.loads(stripped)
            except json.JSONDecodeError:
                logger.warning("Existing opencode.json is malformed; overwriting mcp section only")

        adapter = get_adapter(self.get_adapter_host_name())
        servers_data = {}
        for name, server_config in config.servers.items():
            servers_data[name] = adapter.serialize(server_config)

        existing_data[self.get_config_key()] = servers_data

        backup_manager = MCPHostConfigBackupManager()
        atomic_ops = AtomicFileOperations()
        atomic_ops.atomic_write_with_backup(
            file_path=config_path,
            data=existing_data,
            backup_manager=backup_manager,
            hostname="opencode",
            skip_backup=no_backup,
        )
        return True
    except Exception as e:
        logger.error(f"Failed to write OpenCode configuration: {e}")
        return False
```

**Deliverables**: `hatch/mcp_host_config/strategies.py` (~30 LOC added)
**Consistency Checks**: `python -c "from hatch.mcp_host_config.strategies import OpenCodeHostStrategy; print(hasattr(OpenCodeHostStrategy, 'write_configuration'))"` (expected: `True`)
**Commit**: `feat(mcp-strategy): implement OpenCodeHostStrategy write_configuration`
