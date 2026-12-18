# CrackingShells / Hatch — Ecosystem Overview (v0)

Date: 2026-03-30

## Executive Summary

- **Mission**: Solve MCP server discoverability, packaging, and cross-platform installation — with first-class support for scientific/research environments (conda, Docker, multi-language deps).
- **Stage**: v0.8.1-dev, actively developed, 9+ AI host platforms supported.
- **Repos**: 4 — Hatch-Schemas (contracts), Hatch-Validator (enforcement), Hatch-Registry (catalog), Hatch (CLI).
- **Key gap**: No public-facing registry UI; registry automation is GitHub-Action-gated; concurrent access not locked.

---

## Ecosystem Architecture

```mermaid
graph TD
    S[Hatch-Schemas\nJSON Schema, versioned\nGH Releases] -->|validates against| V[Hatch-Validator\nPython lib\ndep graph · circular-dep detection]
    V -->|git submodule| R[Hatch-Registry\npackage catalog\ndiff storage · GH Releases daily]
    V -->|git submodule| H[Hatch CLI\n~18.5 K lines Python\nenv isolation · multi-host deploy]
    R -->|registry.json consumed by| H
```

### Repo Roles

| Repo | Layer | Produces | Key files |
|---|---|---|---|
| **Hatch-Schemas** | Contract | Versioned JSON Schemas (GH Releases) | `package/v*/hatch_pkg_metadata_schema.json`, `registry/v*/hatch_all_pkg_metadata_schema.json` |
| **Hatch-Validator** | Enforcement | Python lib: validation results, dep graphs | Submodule in Registry and Hatch |
| **Hatch-Registry** | Catalog | `hatch_packages_registry.json` (GH Release, daily) | `hatch_registry/{core,updater,validator,diff,cli}.py` |
| **Hatch** | CLI | Installed envs, host config files | `hatch/{cli/,installers/,mcp_host_config/,environment_manager.py}` |

---

## Package Metadata Schema (Hatch-Schemas)

Latest: `v1.2.2` (package), `v1.2.0` (registry).

### Supported dependency types
| Type | Manager(s) | Notes |
|---|---|---|
| Python | pip, conda/mamba | conda channel support (bioconda, conda-forge, colomoto) added in v1.2.2 |
| System | apt (Debian), brew | Version constraints simplified to "latest" for complex specs |
| Docker | — | Image + tag |
| Hatch | Hatch-Registry | Peer MCP packages; circular-dep detection enforced |

### Entry point model (v1.2.1+)
```
entry_point:
  mcp_server: "mcp_server.py"          # pure FastMCP, reusable
  hatch_mcp_server: "hatch_mcp_server.py"  # HatchMCP wrapper
```

---

## Package Lifecycle Flow

```mermaid
sequenceDiagram
    participant A as Author
    participant H as Hatch CLI
    participant V as Hatch-Validator
    participant R as Hatch-Registry
    participant U as End User

    A->>H: hatch create <name>
    A->>H: hatch validate ./pkg
    H->>V: validate metadata + dep graph
    V-->>H: pass / fail
    A->>R: PR with package artifact
    R->>V: CI validate-package
    V-->>R: result posted as PR comment
    R->>R: add-package (diff storage)
    R->>R: daily GH Release
    U->>H: hatch package add <name>
    H->>R: fetch registry.json (TTL 24h)
    H->>V: resolve deps
    H->>H: install (system/python/docker/hatch)
    H->>H: configure host(s)
```

---

## Key Architectural Decisions

### 1. Unified Adapter Pattern (Hatch MCP host config)
- Single `MCPServerConfig` Pydantic model holds all fields from all 9+ hosts (`extra="allow"`).
- Per-host adapters: `filter_fields → validate_filtered → apply_transformations → serialize`.
- Adding a host = one new adapter + `@register_host_strategy` decorator; no model changes.

### 2. Differential Storage (Hatch-Registry)
- Only the base version stores full deps; subsequent versions store `{field}_added/removed/modified` diffs.
- Reconstruction walks the chain from latest back to base, applying diffs in reverse.
- ~70–80% storage reduction for multi-version packages.

### 3. Schema-as-Contract (Hatch-Schemas)
- Schemas are versioned independently from packages.
- Distributed via raw GitHub URLs and GH Releases; local caching via `schema_updater.py`.
- Each schema version ships a migration guide.

### 4. Scientific-first dependency model
- Conda channel specification enables bioinformatics/scientific packages unavailable on PyPI.
- Docker dep type covers GPU/HPC workloads.
- Designed for non-root install contexts (research clusters).

---

## Supported MCP Hosts (Hatch CLI v0.8.1-dev)

Claude Desktop · Claude Code · VS Code · Cursor · Kiro · Codex · LM Studio · Gemini CLI · Mistral Vibe · OpenCode · Augment

---

## Known Gaps

| Area | Gap | Notes |
|---|---|---|
| Concurrency | No file locking on registry/env JSON | Race condition under parallel ops |
| Integrity | No checksum/signature on downloaded packages | Supply-chain risk |
| System deps | Complex version constraints simplified to "latest" | May install wrong version |
| Error recovery | Partial installs can leave inconsistent state | No rollback |
| Discoverability | No public registry UI | Only GH Releases + CLI |
| Coupling | Hatch-Validator pulled as git URL dep | Fragile in CI |

---

## Orientation Checklist for New Conversations

- [ ] Which repo is in scope? (Schemas / Validator / Registry / CLI)
- [ ] Schema version in play? (package `v1.2.2`, registry `v1.2.0`)
- [ ] Dep type involved? (python pip/conda · system apt/brew · docker · hatch)
- [ ] Host platform(s) targeted?
- [ ] Is this a new package author, registry maintainer, or end user workflow?
