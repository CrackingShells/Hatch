# PR: dev ← fork/dev (since v0.8.1-dev.1)

## Augment MCP host support & CLI logging improvements

### Features

**Augment Code MCP host support**

Adds full MCP host support for [Augment Code](https://www.augmentcode.com/), covering the complete adapter contract:

- `MCPHostType.AUGMENT` enum value and `AUGMENT_FIELDS` constant (mirrors Claude field set: `command`, `args`, `env`, `url`, `headers`, `type`)
- `AugmentAdapter` — validates exactly-one transport (`command` XOR `url`) and `type`-field consistency; no structural transforms needed
- `AugmentHostStrategy` — extends `ClaudeHostStrategy` targeting `~/.augment/settings.json` with the `mcpServers` key; same JSON format and settings-preservation logic as the Claude family; `None` on native Windows (WSL uses the Linux path)
- Wired into all four integration points: adapter `__init__`, `AdapterRegistry`, `BackupInfo`, and `reporting`
- Auto-generates 19+ new test cases from existing fixtures (roundtrip, cross-host sync pairs, transport mutual exclusion, field filtering)

**`--log-level` global flag**

All `hatch` commands previously emitted one or more `INFO`-level log lines (with full timestamps and logger names) before any meaningful output, regardless of whether anything was actually happening. Root cause: 8 modules called `self.logger.setLevel(logging.INFO)` on their own loggers, bypassing root-level filtering entirely.

Fixed by removing the per-module `setLevel` overrides and defaulting `basicConfig` to `WARNING`. Operational logs remain fully accessible via `--log-level INFO`.

New top-level flag accepted by all commands:

```
hatch --log-level {DEBUG,INFO,WARNING,ERROR} <command>
```

Default is `WARNING` — operational `INFO` messages are available on demand without cluttering normal output.

**Transient registry cache status**

When the registry cache is stale and a network fetch is required, a dim status line now appears on `stderr` and is overwritten as soon as the table renders — no persistent log noise, fully silent when output is piped or in CI:

```
  Refreshing registry cache...
```

---

### Bug Fixes

**MCP host adapter validation and test coverage gaps** (`fix(mcp-hosts)`)

Adversarial review of the Augment integration surface revealed three pre-existing gaps:

- `EnvironmentPackageEntry.validate_host_names()` was missing `"codex"`, silently rejecting any package configured for the Codex host
- `test_adapter_protocol.py` `ALL_ADAPTERS` and `HOST_ADAPTER_MAP` still reflected the pre-Augment/OpenCode 8-host list, meaning the `AP-01…AP-06` protocol tests never exercised the two newest adapters
- `AdapterRegistry` docstring example showed stale 8-host output
