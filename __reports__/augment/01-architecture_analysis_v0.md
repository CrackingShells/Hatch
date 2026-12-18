# Architecture Analysis: Augment Code MCP Host Integration
**Version:** v0  **Date:** 2026-02-26  **Author:** Discovery workflow

---

## 1. Current State Inventory

| File | Current Hosts | Change Required |
|---|---|---|
| `models.py` — `MCPHostType` enum | 9 values (claude-desktop … opencode) | Add `AUGMENT = "augment"` |
| `models.py` — `EnvironmentPackageEntry.validate_host_names` | 8 hosts (no codex) | Add `"augment"` |
| `fields.py` — field sets | `CLAUDE_FIELDS` … `OPENCODE_FIELDS` | Add `AUGMENT_FIELDS = CLAUDE_FIELDS`; add `"augment"` to `TYPE_SUPPORTING_HOSTS` |
| `adapters/augment.py` | — | **Create** |
| `adapters/__init__.py` | 7 adapters + registry | Add import + `__all__` entry |
| `adapters/registry.py` | `_register_defaults()` registers 9 adapters | Add `self.register(AugmentAdapter())` |
| `strategies.py` | 9 strategies | Add `AugmentHostStrategy(ClaudeHostStrategy)` |
| `backup.py` — `BackupInfo.validate_hostname` | 9 hosts (no codex) | Add `"augment"` |
| `reporting.py` — `_get_adapter_host_name` | 9 entries | Add `MCPHostType.AUGMENT: "augment"` |
| `canonical_configs.json` | 9 entries | Add `"augment"` entry |
| `host_registry.py` — `FIELD_SETS` | 9 entries | Add `"augment": AUGMENT_FIELDS` |
| `host_registry.py` — `HostSpec.get_adapter()` | 9 entries | Add `"augment": AugmentAdapter` |
| `host_registry.py` — `generate_unsupported_field_test_cases()` | 8-field union | Add `AUGMENT_FIELDS` to union |

---

## 2. Component Contracts

### 2.1 Field Set

```python
# fields.py
AUGMENT_FIELDS: FrozenSet[str] = CLAUDE_FIELDS
# = {"command", "args", "env", "url", "headers", "type"}
```

`AUGMENT_FIELDS` is **identical** to `CLAUDE_FIELDS` and `LMSTUDIO_FIELDS`. This is intentional — Augment supports the same universal+type field set. The separate constant:
- Makes future divergence a one-line change in `fields.py`
- Keeps the pattern consistent with other hosts

Also add `"augment"` to `TYPE_SUPPORTING_HOSTS`.

### 2.2 Adapter

```
AugmentAdapter
├── host_name → "augment"
├── get_supported_fields() → AUGMENT_FIELDS
├── validate_filtered() → command XOR url; type consistency check
└── serialize() → filter → validate_filtered → return (no transforms)
```

Pattern: identical to `LMStudioAdapter`. Copy verbatim, change name and field reference.

### 2.3 Strategy

```
AugmentHostStrategy(ClaudeHostStrategy)
├── get_adapter_host_name() → "augment"
├── get_config_path() → Path.home() / ".augment" / "settings.json"
│   (no platform dispatch — same path on macOS/Linux/WSL)
└── is_host_available() → (Path.home() / ".augment").exists()
```

Inherits from `ClaudeHostStrategy`:
- `get_config_key()` → `"mcpServers"` ✓
- `_preserve_claude_settings()` preserves non-MCP keys ✓
- `read_configuration()` / `write_configuration()` with JSON I/O ✓
- `validate_server_config()` accepts command or URL ✓

---

## 3. NO-GO Assessment

| Risk | Severity | Mitigation |
|---|---|---|
| VS Code extension may use a different config path | Low | Single `augment` host covers confirmed auggie CLI use case; extend later if needed |
| Native Windows path unknown (only WSL confirmed) | Low | Return `None` for non-WSL Windows; strategy skips unavailable hosts gracefully |
| `settings.json` gains non-MCP keys in future | None | `_preserve_claude_settings()` already handles this by design |
| Field set diverges from Claude in future augment version | Low | `AUGMENT_FIELDS` is a separate constant — change in one place |

**Verdict: PROCEED.** No blocking issues. All invariants satisfied.

---

## 4. Implementation-Critical Invariants

1. **`AUGMENT_FIELDS` must be added to `all_possible_fields` union** in `generate_unsupported_field_test_cases()` — otherwise new field filtering test cases are not generated.
2. **`"augment"` must be added to `TYPE_SUPPORTING_HOSTS`** — otherwise `supports_type_field()` returns `False` in test fixtures and type-field tests break.
3. **`_preserve_claude_settings()` is inherited** — do not override `write_configuration()` in the strategy unless augment-specific write behavior is discovered.
4. **No platform dispatch needed** in `get_config_path()` — `~/.augment/settings.json` is the same path on macOS, Linux, and WSL. Return `None` only if we detect native Windows (i.e., `platform.system() == "Windows"` and not WSL-like path).

---

## 5. Risk Register

| ID | Risk | Probability | Impact | Action |
|---|---|---|---|---|
| R1 | VS Code extension uses `~/.augment/vscode/mcp.json` or similar | Low | Medium | Monitor docs; add separate host entry if confirmed |
| R2 | Augment gains host-specific fields (e.g., `disabled`, `priority`) | Low | Low | Add to `AUGMENT_FIELDS`; bump to v1 |
| R3 | Windows native support added (non-WSL) | Medium | Low | Add platform dispatch in `get_config_path()` using `%APPDATA%\augment\settings.json` or similar |
| R4 | `settings.json` root gains non-MCP keys that clash with MCP format | Very Low | Medium | Handled automatically by `_preserve_claude_settings()` |

---

## 6. Test Impact (Step 5 Preview)

Adding `augment` as host #10 (currently 9):

| Test file | Current cases | New cases | Total |
|---|---|---|---|
| `test_host_configuration.py` | 9 | +1 | 10 |
| `test_cross_host_sync.py` | 81 (9×9) | +19 (10×10 − 9×9) | 100 |
| `test_validation_bugs.py` (transport) | 9 | +1 | 10 |
| `test_validation_bugs.py` (tool lists) | 2 | +0 (no tool lists) | 2 |
| `test_field_filtering_v2.py` | ~243* | +N (fields in union not in AUGMENT_FIELDS) | ~243+N |

*Exact count depends on current union size.

Since `AUGMENT_FIELDS = CLAUDE_FIELDS`, every field in the union that isn't in `CLAUDE_FIELDS` generates a filtering test case for `augment`. This includes: `envFile`, `inputs`, `httpUrl`, `timeout`, `trust`, `cwd`, `includeTools`, `excludeTools`, `oauth_*`, `disabled`, `autoApprove`, `disabledTools`, `env_vars`, `startup_timeout_sec`, `tool_timeout_sec`, `enabled`, `enabled_tools`, `disabled_tools`, `bearer_token_env_var`, `http_headers`, `env_http_headers`, `opencode_oauth_scope`, `opencode_oauth_disable` — approximately 28 new filtering tests.
