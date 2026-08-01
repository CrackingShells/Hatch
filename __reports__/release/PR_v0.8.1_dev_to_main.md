---
## 🎯 Features

### MCP Host Support Additions
- **OpenCode MCP Host** (#47)
  Adds full adapter + strategy implementation for OpenCode with JSONC read/write, OAuth field support, and canonical-form serialization. Includes new fields (`opencode_oauth_scope`, `opencode_oauth_disable`) and auto-generates 20+ test cases.

- **Augment Code MCP Host** (#48)
  Implements full adapter contract for Augment Code with field validation, test coverage, and integration across all host points. Adds missing validations for Codex host detection.

- **Mistral Vibe MCP Host** (#49)
  Introduces complete MCP host support with new discriminator fields (`transport`, `prompt`, `sampling_enabled`, `api_key_env`, etc.), cross-host sync capabilities, and CLI flag mappings. Adds 10+ new test cases.

---

## 🐛 Bug Fixes

- **Claude URL transport serialization** (#49)
  `ClaudeAdapter.serialize()` now explicitly includes `"type": "http"` for URL-based remote configurations, fixing downstream consumer compatibility.

- **JSONC comment regex fix** (#47)
  Anchored regex to line start (`^\s*#`) in `write_configuration()` to prevent stripping `#` characters from inline string values.

- **Adapter validation gaps** (#48)
  `EnvironmentPackageEntry.validate_host_names()` missing `"codex"` host support restored; adapter registry mappings updated for new hosts.

---

## 📚 Documentation Updates

- **Host platform documentation** (#50)
  Added OpenCode and Augment Code to all host list pages and API CLI reference; corrected LM Studio canonical name (`lmstudio` instead of `lm-studio`) to match `MCPHostType.LMSTUDIO`.

- **MCP host configuration docs refresh** (#47)
  Updated architecture and extension guides to match current adapter pattern (`validate_filtered()` pipeline), testing infrastructure (`canonical_configs.json`, `host_registry.py`), and 4-step extension workflow.

- **Known issues cleanup** (#50)
  Removed resolved v0.4.2 issues (TTY detection, hatch-validator dependency) and updated cache path references (`.hatch/cache/*` → `.hatch/packages/*`).

---

## 🔧 Developer Experience

- **Adding MCP Hosts Agent Skill** (#47)
  Packages a Claude Code skill that enables an LLM agent to autonomously add support for any new MCP host platform to Hatch, following the same workflow used to add OpenCode. The skill follows a 5-step structured process: Discover, Declare, Adapt, Strategize, Wire & Test. Includes reference files for progressive disclosure of the extension workflow.

- **CI pipeline streamlining** (#49)
  Consolidated release/publish/Discord notification workflows into a single orchestrated pipeline (`semantic-release.yml`). Renamed `publish.yml` → `pypi-publish.yml` to satisfy PyPI trusted publisher requirements.

- **Global `--log-level` flag** (#48)
  New top-level flag accepted by all commands:
  ```bash
  hatch --log-level {DEBUG,INFO,WARNING,ERROR} <command>
  ```
  Defaults to `WARNING`; operational `INFO` logs available without output clutter.

- **Transient cache refresh status** (#48)
  Brief status line (`Refreshing registry cache...`) appears on `stderr` during stale cache refresh and auto-clears on completion.

---

## 🧪 Testing

- **Auto-generated test cases** (#47, #48)
  20+ new tests per host adapter covering roundtrip, cross-host sync, transport mutual exclusion, and field filtering invariants.

- **Regression test expansion** (#49)
  Added `claude_transport_regressions.json` and `test_claude_transport_serialization.py` for URL-based serialization behavior.

- **Adapter registry updates** (#48)
  `ALL_ADAPTERS` and `HOST_ADAPTER_MAP` reflect current 11-host list, extending protocol test coverage (AP-01…AP-08).

---

### 📝 Notes

- **Breaking changes**: None — all existing commands remain functional with improved validation and error messaging.
- **Migration**: New hosts follow the 4-step extension process documented in `mcp_host_configuration_extension.md`. The agent skill provides an automated path for adding new hosts.
