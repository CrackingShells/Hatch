# fix(pkg-schema): address official registry `_meta` restriction and complete server.json scaffold

**Branch**: `feat/new-pkg-schema`
**Date**: 2026-04-16
**Affects**: Change 3b (`load_package_metadata`), Change 3c (6 read sites), Change 4 (validate wire-up)

---

## Context

During Issue #8b implementation (branch `feat/new-pkg-schema`), three gaps were discovered between
the original scaffold output and the official MCP registry requirements. Found by cross-referencing:

- `__reports__/hackathon_context/official_mcp_resources/generic-server-json.md`
- `__reports__/hackathon_context/official_mcp_resources/official-registry-requirements.md`

against the primary pre-hackathon analysis `__reports__/hackathon_context/00-official_mcp_ecosystem_overview_v0.md`.

The primary analysis correctly described the JSONB storage architecture but was written before
`official-registry-requirements.md` was available. It missed an application-level publish-time filter.

---

## Gap 1 — CRITICAL: `_meta` key restriction

### What the official registry does

At `POST /v0.1/publish` time, the registry **silently drops all `_meta` keys** except
`"io.modelcontextprotocol.registry/publisher-provided"`. Only content under that exact key is
stored in JSONB and returned by `GET /v0/servers/{name}`.

### What the original scaffold produced

```json
"_meta": {
  "io.crackingshells.hatch": { ... }
}
```

This would be silently dropped at publish time — the Hatch extension fields would never reach the database.

### Fix already applied (commit `5c91f6f` amended by gap-fix commit on `feat/new-pkg-schema`)

Hatch extension fields are now nested under the allowed key:

```json
"_meta": {
  "io.modelcontextprotocol.registry/publisher-provided": {
    "io.crackingshells.hatch": {
      "schema_version": "2.0.0",
      ...all Hatch extension fields...
    }
  }
}
```

The inner `io.crackingshells.hatch` key preserves namespace identity within the allowed container.

### Downstream impact on Change 3b

`load_package_metadata()` (to be written in `hatch/package_loader.py`) **must** extract from the
new nested path:

```python
ext = server_json["_meta"]["io.modelcontextprotocol.registry/publisher-provided"]["io.crackingshells.hatch"]
```

**NOT** from the old path `server_json["_meta"]["io.crackingshells.hatch"]`.

### Impact on Issue #11 (deferred live round-trip test)

The original plan tested `_meta["io.crackingshells.hatch"]` verbatim return. With the new nesting,
the round-trip test must verify that
`_meta["io.modelcontextprotocol.registry/publisher-provided"]["io.crackingshells.hatch"]` is returned
intact. The 4KB size limit on `publisher-provided` applies — Hatch extension data is approximately
500–800 bytes, well within budget.

### Impact on pre-hackathon alignment strategy

The March 2026 confirmation "no field stripping occurs" was correct about JSONB storage but missed
the publish-time filter above it. Q3 of `01-alignment_strategy_v3.md` should be amended: the correct
statement is "content under `publisher-provided` is returned verbatim; all other `_meta` keys are
dropped at publish time."

---

## Gap 2 — SECONDARY: `$schema` URL outdated

| | Value |
|:--|:--|
| **Original** | `"https://static.modelcontextprotocol.io/schemas/2025-07-09/server.schema.json"` |
| **Correct** | `"https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json"` |

**Fix already applied.**

---

## Gap 3 — SECONDARY: Incomplete `packages[]` entry

The official registry validates `packages[]` entries at publish time. The original scaffold was
missing fields required for a PyPI entry to pass validation:

| Field | Original scaffold | Correct value | Notes |
|:------|:-----------------|:-------------|:------|
| `registryBaseUrl` | absent | `"https://pypi.org"` | Only trusted base URL allowed for PyPI |
| `runtimeHint` | absent | `"uvx"` | Standard hint for Python/PyPI packages |
| `transport` | absent | `{"type": "stdio"}` | Hatch = FastMCP local process; stdio is correct |

> **stdio vs streamable-http**: Hatch packages are FastMCP-based local processes — `stdio` is
> always correct for the template. Switch to `streamable-http` only for deployed remote servers.

**Fix already applied.**

---

## Scaffold enhancements also applied

Beyond the gap fixes, the scaffold was enriched with fields that help users reach a publish-ready state:

| Field | Status | Value |
|:------|:-------|:------|
| `title` | Added | Auto-generated from `package_name` (title-cased, hyphens/underscores → spaces) — user should refine |
| `repository.url` | Added | Placeholder `"https://github.com/<namespace>/<package_name>"` |
| `repository.source` | Added | `"github"` |

---

## What the generated scaffold now looks like

Running `hatch create my-blast-mcp` produces:

```json
{
  "$schema": "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json",
  "name": "io.github.<namespace>/my-blast-mcp",
  "title": "My Blast Mcp",
  "version": "0.1.0",
  "description": "A Hatch MCP package for my-blast-mcp",
  "repository": {
    "url": "https://github.com/<namespace>/my-blast-mcp",
    "source": "github"
  },
  "packages": [
    {
      "registryType": "pypi",
      "registryBaseUrl": "https://pypi.org",
      "identifier": "my-blast-mcp",
      "version": "0.1.0",
      "runtimeHint": "uvx",
      "transport": {"type": "stdio"}
    }
  ],
  "_meta": {
    "io.modelcontextprotocol.registry/publisher-provided": {
      "io.crackingshells.hatch": {
        "schema_version": "2.0.0",
        "entry_point": {
          "mcp_server": "mcp_server.py",
          "hatch_mcp_server": "hatch_mcp_server_entry.py"
        },
        "dependencies": {"python": [], "system": [], "docker": [], "hatch": []},
        "citations": [
          {"format": "url", "value": "https://example.com", "note": "primary paper — replace with actual reference"}
        ],
        "provenance": {"build_env": "manual"}
      }
    }
  }
}
```

---

## Remaining work for the implementer

### Change 3b — `load_package_metadata()` in `hatch/package_loader.py`

`hatch/package_loader.py` **already exists** and contains `HatchPackageLoader` (downloads packages
from the registry). Add `load_package_metadata()` and `ServerJsonNotFound` to this same file — do
**not** create a new file.

The extraction path **must** be:

```python
ext = server_json["_meta"]["io.modelcontextprotocol.registry/publisher-provided"]["io.crackingshells.hatch"]
```

Full function contract:

```python
class ServerJsonNotFound(FileNotFoundError):
    """Raised when server.json is absent from a package directory."""

def load_package_metadata(pkg_dir: Path) -> dict:
    """Read server.json, extract Hatch extension, merge top-level name+version.

    Returns a flat dict with all fields from
    _meta["io.modelcontextprotocol.registry/publisher-provided"]["io.crackingshells.hatch"]
    PLUS top-level "name" and "version" from server.json.

    This is the exact shape PackageService already expects.

    Raises:
        ServerJsonNotFound: if server.json is absent from pkg_dir.
        KeyError: with a descriptive message if _meta nesting is malformed.
    """
```

Return value shape (flat merged dict):

```python
{
    "name": server_json["name"],        # top-level from server.json
    "version": server_json["version"],  # top-level from server.json
    "schema_version": "2.0.0",          # from io.crackingshells.hatch
    "entry_point": {...},
    "dependencies": {...},
    "citations": [...],
    "provenance": {...},
}
```

### Change 3c — Replace 6 `hatch_metadata.json` read sites

Each site pattern: `open(pkg_path / "hatch_metadata.json")` → `load_package_metadata(pkg_path)`

Add import `from hatch.package_loader import load_package_metadata` at each file's top.

| File | Approx. line(s) |
|:-----|:----------------|
| `hatch/cli/cli_package.py` | ~175, ~220, ~486 |
| `hatch/cli/cli_utils.py` | ~1250 |
| `hatch/installers/dependency_installation_orchestrator.py` | ~280–315 |
| `hatch/environment_manager.py` | ~1183 |

### Change 4 — Wire `validate_package` in `cli_system.py`

File: `hatch/cli/cli_system.py`, line ~112.

```python
# Before:
validator.validate_package(package_path)

# After:
validator.validate_package(package_path, metadata=load_package_metadata(package_path))
```

Add at top of file:

```python
from hatch.package_loader import load_package_metadata
```

This uses HV v0.9.1's new `metadata=` param — the validator skips its own file I/O and receives
the pre-extracted flat dict. v2.0.0 chain dispatch works on `hatch_schema_version: "2.0.0"` in
the merged dict.

---

## Success Gates

| Gate | Command | Expected |
|:-----|:--------|:---------|
| Scaffold generates valid JSON | `hatch create my-pkg && python3 -m json.tool my-pkg/server.json` | exit 0 |
| Old file not generated | `ls my-pkg/hatch_metadata.json` | file not found |
| `_meta` key is correct | `cat my-pkg/server.json \| python3 -c "import sys,json; d=json.load(sys.stdin); print(list(d['_meta'].keys()))"` | `['io.modelcontextprotocol.registry/publisher-provided']` |
| Valid package passes | `hatch validate tests/fixtures/v200_valid` | exit 0 |
| Broken citation caught | `hatch validate tests/fixtures/v200_broken` | exit 1, stderr contains `citations` |
| No old read sites remain | `grep -r "hatch_metadata.json" hatch/` | zero matches |

---

## Reference files on disk

| File | Purpose |
|:-----|:--------|
| `hatch/template_generator.py` | `generate_server_json()` — already updated and committed |
| `hatch/package_loader.py` | Add `load_package_metadata()` + `ServerJsonNotFound` here (Change 3b) |
| `hatch/cli/cli_package.py` | Change 3c read sites ~175, ~220, ~486 |
| `hatch/cli/cli_utils.py` | Change 3c read site ~1250 |
| `hatch/installers/dependency_installation_orchestrator.py` | Change 3c read site ~280–315 |
| `hatch/environment_manager.py` | Change 3c read site ~1183 |
| `hatch/cli/cli_system.py` | Change 4 validate wire-up ~112 |
| `__reports__/hackathon_context/official_mcp_resources/official-registry-requirements.md` | Authoritative source for `_meta` restriction and registry base URL constraints |
| `__reports__/hackathon_context/official_mcp_resources/generic-server-json.md` | Full server.json spec with field descriptions and examples |
