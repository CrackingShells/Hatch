# Parameter Analysis: Augment Code MCP Host
**Version:** v0  **Date:** 2026-02-26  **Author:** Discovery workflow

---

## 1. Discovery Summary

| Question | Answer | Source |
|---|---|---|
| A1 – Canonical name | `augment` | Dir name `~/.augment/`, docs: "the Augment settings file" |
| A2 – Config path (macOS/Linux) | `~/.augment/settings.json` | [docs.augmentcode.com/cli/integrations](https://docs.augmentcode.com/cli/integrations) |
| A2 – Config path (Windows) | `~/.augment/settings.json` (WSL only; native Windows unconfirmed) | Auggie CLI docs: "MacOS, Windows WSL, Linux" |
| A3 – Config format | JSON | Confirmed by docs examples and local `~/.augment/settings.json` |
| A4 – Root key | `mcpServers` | Docs + local file |
| A5 – Detection | `~/.augment/` directory exists | Consistent with other hosts |
| B1 – Transports | `stdio`, `sse`, `http` | Docs examples; `auggie mcp add --transport stdio\|sse\|http` |
| B2 – `type` discriminator | **Yes** (`"stdio"`, `"sse"`, `"http"`) | Docs show `"type": "http"`, `"type": "sse"` explicitly; optional for stdio |
| B3 – Host-specific fields | **None** — universal set only | No extra fields in docs or CLI options |
| B4 – Field name differences | **None** — standard names | Confirmed by docs: `command`, `args`, `env`, `url`, `headers` |
| B5 – Cross-host equivalents | None | No tool-list or feature-flag fields |

---

## 2. Config File Structure

### Confirmed Live Config (`~/.augment/settings.json` — local machine)

```json
{
  "mcpServers": {
    "Context7": {
      "type": "stdio",
      "command": "npx -y @upstash/context7-mcp@latest",
      "env": {}
    },
    "Sequential Thinking": {
      "type": "stdio",
      "command": "npx -y @modelcontextprotocol/server-sequential-thinking",
      "env": {}
    }
  }
}
```

### Official Docs Example (full transport variety)

```json
{
  "mcpServers": {
    "context7": {
      "type": "http",
      "url": "https://mcp.context7.com/mcp",
      "headers": { "CONTEXT7_API_KEY": "YOUR_API_KEY" }
    },
    "weather": {
      "type": "sse",
      "url": "https://weather-mcp.example.com/v1",
      "headers": { "X-API-Key": "your_key" }
    },
    "local-tool": {
      "command": "/usr/local/bin/custom-mcp",
      "args": ["--serve", "--port", "3000"],
      "env": { "DEBUG": "true" }
    }
  }
}
```

**Observation:** For stdio, `type` is optional (omitted in `local-tool`). For `http` and `sse`, `type` is explicit and required.

---

## 3. Field Table

| Field | Type | Transport | Required | Notes |
|---|---|---|---|---|
| `type` | `"stdio" \| "sse" \| "http"` | all | Optional for stdio, explicit for sse/http | Discriminator field |
| `command` | `str` | stdio | Yes (if stdio) | Executable path |
| `args` | `list[str]` | stdio | No | Arguments array |
| `env` | `dict[str, str]` | any | No | Environment variables |
| `url` | `str` | sse / http | Yes (if remote) | Server endpoint URL |
| `headers` | `dict[str, str]` | sse / http | No | HTTP headers |

**Conclusion:** Augment supports exactly `CLAUDE_FIELDS` = `{"command", "args", "env", "url", "headers", "type"}`.
No host-specific fields. No field-name aliases. No structural transformation.

---

## 4. Validation Rules

- **Exactly one transport:** `command` XOR `url` (same rule as Claude/LMStudio/Cursor).
- **Type consistency:** `type="stdio"` → `command` required; `type="sse"|"http"` → `url` required.
- **No conditional requirements** beyond transport.
- **No mutual exclusions** beyond transport pair.

---

## 5. Preserved Sections

The `~/.augment/` directory contains multiple files (`settings.json`, `session.json`, `rules/`, `skills/`, etc.). The `settings.json` file itself may contain non-MCP augment settings in the future. The `ClaudeHostStrategy._preserve_claude_settings()` mechanism (read-before-write, update only `mcpServers` key) fully handles preservation.

---

## 6. Shared Config Across Augment Products

### Research Status: **Partially Confirmed**

| Product | Config Source | Evidence |
|---|---|---|
| auggie CLI | `~/.augment/settings.json` | Explicit in docs; `auggie mcp add` writes to this file |
| VS Code extension | Likely `~/.augment/settings.json` | Directory named `.augment` (product-agnostic); docs page is under "Augment" umbrella |
| Intent | Likely `~/.augment/settings.json` | No separate config path found in docs |
| JetBrains extension | Likely `~/.augment/settings.json` | Same rationale |

**Decision:** Implement single `augment` host pointing to `~/.augment/settings.json`. If per-product paths are discovered later, separate entries can be added. The current evidence strongly suggests shared config was the design intent (global `~/.augment/` directory, file called `settings.json` not `auggie-settings.json`).

---

## 7. Host Spec YAML

```yaml
host:
  name: "augment"
  config_format: "json"
  config_key: "mcpServers"

paths:
  darwin: "~/.augment/settings.json"
  linux: "~/.augment/settings.json"
  windows: null  # WSL uses Linux path; native Windows unconfirmed

detection:
  method: "directory_exists"
  path: "~/.augment/"

transports:
  supported: ["stdio", "sse", "http"]
  mutual_exclusion: true

fields:
  type_discriminator: true
  host_specific: []

field_mappings: {}

validation:
  mutual_exclusions: []
  conditional_requirements: []

serialization:
  structural_transform: false

config_file:
  preserved_sections: []  # handled by ClaudeHostStrategy._preserve_claude_settings()

architecture:
  variant_of: null
  strategy_family: "ClaudeHostStrategy"
```
