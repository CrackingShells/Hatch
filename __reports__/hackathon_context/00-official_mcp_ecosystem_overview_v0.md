# MCP Official Ecosystem — Registry & MCPB Overview (v0)

Date: 2026-03-31

## Executive Summary

- **Mission**: Provide authoritative MCP server discoverability (Registry) and portable local-server distribution (MCPB) for the Model Context Protocol ecosystem.
- **Stage**: Registry API v0.1 frozen (2025-10-24); v1 in development. MCPB manifest v0.4 experimental.
- **Repos**: 2 — `registry` (Go REST API + PostgreSQL metadata catalog) and `mcpb` (TypeScript ZIP bundle format + CLI).
- **Key design principle**: Extreme scope minimalism — neither repo installs, executes, or hosts servers. Clients own that.
- **Key gap**: No conda/HPC/scientific package support; no multi-language dependency chains; no cross-host configuration management.

---

## Ecosystem Architecture

```mermaid
graph TD
    DEV[Developer / Maintainer]
    PUB[mcp-publisher CLI\nscaffold + publish]
    MCPB_CLI[mcpb CLI\npack · sign · validate]
    BUNDLE[.mcpb bundle\nZIP + PKCS7 sig\nhosted on GH Releases / CDN]
    REG[MCP Registry\nGo REST API + PostgreSQL\nregistry.modelcontextprotocol.io]
    GH[GitHub OAuth / OIDC]
    DNS[DNS / HTTP challenge]
    NPM[npm registry]
    PYPI[PyPI]
    NUGET[NuGet]
    OCI[OCI / Docker Hub]
    CLIENT[MCP Client\nClaude Desktop · VS Code · …]
    AGG[Subregistries / Aggregators\nSmithery · PulseMCP]

    DEV -->|mcpb pack + sign| MCPB_CLI --> BUNDLE
    DEV -->|mcp-publisher publish server.json| PUB
    PUB -->|exchange token| GH
    PUB -->|exchange proof| DNS
    GH -->|JWT 5-min| PUB
    DNS -->|JWT 5-min| PUB
    PUB -->|POST /v0.1/publish + JWT| REG
    REG -->|stores server.json metadata| REG
    REG -->|list / search / sync| AGG
    REG -->|list / get server| CLIENT
    CLIENT -->|fetch package| NPM
    CLIENT -->|fetch package| PYPI
    CLIENT -->|fetch package| NUGET
    CLIENT -->|fetch package| OCI
    CLIENT -->|fetch + verify SHA-256| BUNDLE
```

### Repo Roles

| Repo | Language | Layer | Produces | Key entry points |
|---|---|---|---|---|
| **registry** | Go | Metadata catalog | REST API (v0.1), publisher CLI | `cmd/registry/`, `cmd/publisher/`, `internal/api/`, `pkg/model/` |
| **mcpb** | TypeScript | Bundle format + tooling | `.mcpb` ZIP artifacts, manifest spec, CLI | `src/cli/`, `src/schemas/`, `src/node/` |

---

## Data Contracts

### Registry — `server.json` schema (v0.1)

```
ServerJSON {
  $schema:      URI (e.g. "2025-12-11")
  name:         reverse-DNS/slug  (e.g. "io.github.user/weather")
  version:      semver — specific only; ^/~/x/* rejected
  description:  1–100 chars
  packages[]:   Package[]
  remotes[]:    Transport[]
  _meta:        ExtensionNamespace
}

Package {
  registryType: "npm" | "pypi" | "nuget" | "oci" | "mcpb"
  identifier:   package name | image ref | download URL
  version:      specific semver (n/a for oci; optional for mcpb)
  fileSha256:   hex64  — required for mcpb
  runtimeHint:  "npx" | "uvx" | "docker" | "dnx"
  runtimeArguments[]:  KeyValueInput
  packageArguments[]:  KeyValueInput
  environmentVariables[]: { name, isSecret, isRequired, format }
}

Transport {
  type: "stdio" | "streamable-http" | "sse"
  url:  URI (templated: {API_KEY})
}
```

**Invariants:**
- One server name → many versions; max 10,000 versions per name
- `isLatest: true` on exactly one version per server name at any time
- Status transitions: active ↔ deprecated ↔ deleted (no arbitrary jumps)
- Version ranges disallowed — ensures reproducible installs

---

### MCPB — `manifest.json` schema (v0.1–v0.4)

```
McpbManifest {
  manifest_version: "0.1" | "0.2" | "0.3" | "0.4"
  name:             machine-readable id
  version:          semver
  description:      string (localizable)
  author:           { name, email?, url? }
  server: {
    type:        "node" | "python" | "binary" | "uv"  (uv: v0.4+)
    entry_point: relative path
    mcp_config: {
      command:            string
      args:               string[]  (supports ${user_config.KEY})
      env:                Record<string, string>
      platform_overrides: { darwin?, win32?, linux? }
    }
  }
  user_config?:     Record<string, UserConfigItem>
  compatibility?:   { clients?, platforms[], runtimes? }
  tools?:           ToolDescriptor[]
  prompts?:         PromptDescriptor[]
  _meta?:           Record<reverse-DNS-key, unknown>  (v0.3+)
}

UserConfigItem {
  type:      "string" | "number" | "boolean" | "directory" | "file"
  required:  bool
  sensitive: bool
  default:   string  (supports ${HOME}, ${DESKTOP}, ${DOCUMENTS})
}
```

**Invariants:**
- Icon paths must be relative (no `${__dirname}`)
- Locale strings must be BCP 47
- `_meta` keys must be reverse-DNS namespaced
- `loose` schema variants (passthrough) used for forward-compatibility reads

---

## Key Flows

### Publishing a server to the Registry

```mermaid
sequenceDiagram
    participant D as Developer
    participant CLI as mcp-publisher
    participant GH as GitHub OAuth
    participant REG as Registry API
    participant PKG as npm / PyPI / Docker

    D->>PKG: publish package (npm publish / docker push / …)
    D->>CLI: mcp-publisher init → server.json
    D->>CLI: mcp-publisher publish server.json
    CLI->>GH: request access token (browser flow)
    GH-->>CLI: access token
    CLI->>REG: POST /v0.1/auth/github-at
    REG-->>CLI: JWT (5-min, scoped to io.github.user/*)
    CLI->>REG: POST /v0.1/publish {server.json} + Bearer JWT
    REG->>REG: validate schema + semantic rules
    REG->>PKG: verify package exists + metadata
    REG-->>CLI: 201 Created
```

### Installing from a bundle (MCPB path)

```mermaid
sequenceDiagram
    participant U as End User
    participant C as MCP Client (Claude Desktop)
    participant R as Registry API
    participant CDN as CDN / GH Releases

    U->>C: search / browse MCP servers
    C->>R: GET /v0.1/servers?search=weather
    R-->>C: server.json with packages[type=mcpb, url, sha256]
    C->>CDN: download .mcpb file
    C->>C: verify SHA-256
    C->>C: unpack ZIP → manifest.json
    C->>C: render user_config UI
    U->>C: fill config values
    C->>C: launch server (node/python/binary/uv)
```

### Subregistry incremental sync

```mermaid
sequenceDiagram
    participant S as Subregistry (Smithery / PulseMCP)
    participant R as Registry API

    loop daily ETL
        S->>R: GET /v0.1/servers?updated_since=T&include_deleted=true
        R-->>S: changed servers (active + deprecated + deleted)
        S->>S: upsert local index
    end
```

---

## Key Architectural Decisions

### 1. Metaregistry-only (no code hosting)
- **Decision**: Registry stores `server.json` metadata; code lives on npm/PyPI/Docker/GitHub.
- **Why**: Avoids content moderation, scaling, legal liability. Leverages existing package ecosystems.
- **Tradeoff accepted**: Clients must integrate with N package managers; no single install path.

### 2. Namespace ownership via existing identity providers
- **Decision**: `io.github.*` via GitHub OAuth/OIDC; `com.example.*` via DNS/HTTP challenge; no custom account system.
- **Why**: Eliminates custom auth infrastructure; ties identity to provable ownership.
- **Tradeoff accepted**: Blocks organizations without GitHub or public DNS control from publishing under custom namespaces.

### 3. Vendor-neutral design (no curation, ranking, or tags)
- **Decision**: Registry does not rank, tag, or curate. Subregistries add those layers.
- **Why**: Avoids editorial conflicts and ongoing moderation burden.
- **Tradeoff accepted**: Poor discoverability from the official endpoint alone; users route through aggregators.

### 4. MCPB as distribution-only format (no dependency resolution)
- **Decision**: Bundles contain all required runtime files (or defer to UV). No package manager integration.
- **Why**: Eliminates version conflict surface; bundles are self-contained.
- **Tradeoff accepted**: Large bundle sizes for Python (5–10 MB with venv); UV (v0.4) partially addresses this but adds host-side dependency.

### 5. PKCS#7 signing with no central CA
- **Decision**: Any X.509 certificate (self-signed or CA-issued) can sign a bundle. No registry verification of signatures.
- **Why**: Avoids CA infrastructure; keeps spec open.
- **Tradeoff accepted**: Signature only proves authenticity from a known cert — not trustworthiness. No revocation mechanism.

---

## Supported Package Types & Runtimes

| Registry type | Runtime hint | Language / Platform | Installation |
|---|---|---|---|
| `npm` | `npx` | JavaScript / TypeScript | npm registry |
| `pypi` | `uvx` | Python | PyPI + uv |
| `nuget` | `dnx` | C# / .NET | NuGet |
| `oci` | `docker` | Any (containerized) | Docker daemon |
| `mcpb` | (client-driven) | Any (bundled) | Direct download + SHA-256 verify |

MCPB bundle server types:

| Server type | Dependency strategy | Bundle size | Portability |
|---|---|---|---|
| `node` | Bundle `node_modules/` | 5–50 MB | High (JS runtime universal) |
| `python` | Bundle venv | 5–50 MB | Medium (platform binary deps) |
| `binary` | Static-linked preferred | ~5 MB | Medium (per-platform builds needed) |
| `uv` (v0.4) | `pyproject.toml` only | ~100 KB | High (host resolves via UV) |

---

## Known Gaps

| Area | Gap | Notes |
|---|---|---|
| **Conda / bioconda** | Not supported in either repo | Explicitly out-of-scope; PyPI/UV only for Python |
| **System packages (apt/brew)** | No dependency declarations for OS-level deps | Delegated entirely to client / user |
| **Multi-dependency chains** | No transitive dependency tracking | Registry stores flat metadata per server |
| **Cross-host config management** | Not in scope | Clients configure themselves from server.json |
| **Discovery quality** | Substring search only; no ranking, tags, or categories | Aggregators (Smithery, PulseMCP) expected to fill gap |
| **Python bundle portability** | Compiled deps not portable across platforms | UV (v0.4) partially addresses |
| **Signature revocation** | No revocation mechanism for MCPB bundles | Signed bundles valid indefinitely |
| **Integrity (npm/pypi/nuget)** | SHA-256 only required for mcpb type | Other registries' own integrity mechanisms relied upon |
| **HPC / non-root / GPU** | No affordances in schema | Out of scope by design |
| **Peer-package dependencies** | No concept of "requires another MCP server" | No equivalent to Hatch's peer dep model |

---

## Orientation Checklist for New Conversations

- [ ] Which repo is in scope? (registry / mcpb / both)
- [ ] Which package type is involved? (npm / pypi / nuget / oci / mcpb)
- [ ] Publisher or consumer workflow?
- [ ] Which auth path applies? (GitHub OAuth · GitHub OIDC for CI · DNS/HTTP · admin OIDC)
- [ ] Registry API version? (currently v0.1, frozen 2025-10-24)
- [ ] MCPB manifest version? (0.2 default; 0.4 experimental for UV support)
- [ ] Is conda / system packages / HPC in scope? (if yes → outside official ecosystem)
