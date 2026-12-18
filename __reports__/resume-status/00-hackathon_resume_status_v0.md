# Hatch Hackathon Resume — Status Reconstruction & Branch Verification (v0)

Date: 2026-05-31

---
type: observation
topic: resume-status
spotted-during: Resuming the official-MCP-alignment refactor after ~1 month away; verifying the `feat/new-pkg-schema` branch before the follow-up hackathon
date: 2026-05-31
domain: code
confidence: confirmed
urgency: medium
deferred-because: Verify-only session by request — no merge/PR/code-edit; the two loose ends below are documented for the hackathon, not fixed here
---

## What Was Noticed

The `feat/new-pkg-schema` branch (Issue #8b / [Hatch#53](https://github.com/CrackingShells/Hatch/issues/53)) is **functionally complete and the v2.0.0 validator works**, but verification surfaced **two fixture/template loose ends — neither a core-logic bug**:

1. **The scaffold fails its own validation out of the box.** `hatch create` emits `"name": "io.github.<namespace>/selfcycle-pkg"` and `authors[0].name = "<Author Name>"` with literal angle-bracket placeholders. `<namespace>` violates the schema `name` regex `^[a-zA-Z0-9.-]+/[a-zA-Z0-9._-]+$`, so `hatch create → hatch validate` on a fresh package exits 1. Replacing placeholders with valid values → validates clean.
2. **23 test failures from an incomplete fixture migration.** 16 packages under `tests/test_data/packages/` still ship `hatch_metadata.json`; **0** have `server.json`. Since the migration replaced all reads with `load_package_metadata()` (which requires `server.json`), every `add_package` test errors `Local package missing server.json`.

Confirmed non-issues: the validator dispatches the **v2.0.0** chain correctly on both the `hatch validate` path and the `HatchInstaller` default-version path — so [Hatch#53](https://github.com/CrackingShells/Hatch/issues/53)'s "problem #3" (silent version fallback) **needs no fix**.

## Context

Work paused mid-hackathon (2026-04-14 → 04-16) on the CrackingShells official-MCP-ecosystem alignment (`__reports__/hackathon_context/01-alignment_strategy_v3.md`). The follow-up hackathon starts in ~3h. Upstream blocker is resolved: **[Hatch-Validator#19](https://github.com/CrackingShells/Hatch-Validator/issues/19) shipped in v0.9.1** (closed via PR #20). This session verified the dependent Hatch-CLI branch and reconstructed where every roadmap stands.

### Status reconstruction — issue chain

```mermaid
graph LR
    HV19["Hatch-Validator#19<br/>v2.0.0 support"]:::done
    REL["Hatch-Validator v0.9.1<br/>released · v2_0_0 module"]:::done
    I8b["Issue #8b / Hatch#53<br/>CLI server.json migration<br/>~95% on feat/new-pkg-schema"]:::wip
    VERI["Branch verified<br/>validator works · 2 fixture gaps"]:::wip
    I9["Issue #9<br/>registry.endpoint config"]:::todo
    I11["Issue #11<br/>live mcp-publisher round-trip"]:::todo
    M3["M3 CLI migration<br/>#12 #13 #14 #15"]:::todo

    HV19 --> REL --> I8b --> VERI --> I9
    VERI --> I11
    I9 --> M3
    I11 --> M3

    classDef done fill:#1b5e20,stroke:#2e7d32,color:#fff;
    classDef wip fill:#e65100,stroke:#ef6c00,color:#fff;
    classDef todo fill:#37474f,stroke:#546e7a,color:#fff;
```

### Status reconstruction — roadmaps (`__roadmap__/`)

```mermaid
graph TD
    A["hatch-mcp-alignment<br/>(Issue #8b leaf)"]:::wip
    B["fix-offline-registry"]:::done
    C["fix-logging-clutter"]:::done
    D["opencode-mcp-host"]:::done
    E["mcp-docs-refresh"]:::done
    F["adding-mcp-hosts-skill"]:::done
    G["audits/limits_known_issues"]:::todo

    classDef done fill:#1b5e20,stroke:#2e7d32,color:#fff;
    classDef wip fill:#e65100,stroke:#ef6c00,color:#fff;
    classDef todo fill:#37474f,stroke:#546e7a,color:#fff;
```

| Roadmap | Status | Notes |
|---|---|---|
| `hatch-mcp-alignment` (Issue #8b) | 🟠 in-progress | All 5 steps coded & committed; verified this session; 2 fixture gaps + not merged |
| `fix-offline-registry` | 🟢 done | `REGISTRY_UNAVAILABLE` sentinel; merged into `feat/new-pkg-schema` |
| `fix-logging-clutter` | 🟢 done | `--log-level` flag, WARNING default; all gates met |
| `opencode-mcp-host` | 🟢 done | adapter+strategy+wiring; 387 MCP tests pass |
| `mcp-docs-refresh` | 🟢 done | architecture + extension docs aligned |
| `adding-mcp-hosts-skill` | 🟢 done | `.skill` packaged |
| `audits/limits_known_issues` | ⚫ planned | never started — all nodes `planned` |

### Verification results (this session — `forHatch-dev` mamba env)

| Check | Command | Result |
|---|---|---|
| Validator in env | `pip show hatch-validator` | ✅ 0.9.1 |
| `hatch` reflects branch | `python -c "import hatch.package_loader"` | ✅ resolves to repo tree, has `load_package_metadata`/`ServerJsonNotFound` |
| Scaffold shape | inspect generated `server.json` | ✅ `_meta` key = `publisher-provided` only; `$schema` 2025-12-11; `packages[0]` has `registryBaseUrl`/`runtimeHint:uvx`/`transport.stdio`; routes on `hatch_schema_version:"2.0.0"` |
| **Self-cycle validate (raw)** | `hatch create` → `hatch validate` | ❌ exit 1 — `<namespace>` placeholder fails `name` regex |
| Self-cycle validate (placeholders filled) | re-validate after editing name/author/repo | ✅ exit 0 |
| Positive fixture | `hatch validate tests/fixtures/v200_valid` | ✅ exit 0 |
| Negative fixture | `hatch validate tests/fixtures/v200_broken` | ✅ exit 1 — names `citations.0.value` vs DOI regex |
| Installer path (#53 prob #3) | probe `HatchPackageValidator(registry_data=None)` | ✅ dispatches `target version: 2.0.0` — no fix needed |
| **Full suite** | `pytest tests/ -q` | ⚠️ **911 passed, 23 failed, 26 skipped** — all 23 are stale `hatch_metadata.json` fixtures |

## Location Map

- `hatch/template_generator.py` — `generate_server_json()`; source of the `<namespace>`/`<Author Name>` placeholders (loose end #1)
- `hatch/package_loader.py:20,36,37,40` — `ServerJsonNotFound`, `_PUBLISHER_PROVIDED_KEY`, `_HATCH_KEY`, `load_package_metadata()` (Gap-1 nested `_meta` fix, working)
- `hatch/cli/cli_system.py:106-116` — `handle_validate()` wiring (`version="latest"`, metadata override) — verified
- `hatch/installers/hatch_installer.py:39` — installer validator default-version path — verified dispatches v2.0.0
- `tests/test_data/packages/` — 16 stale `hatch_metadata.json` packages, 0 `server.json` (loose end #2)
- `tests/test_env_manip.py`, `tests/test_non_tty_integration.py` — the 23 failing tests (all consume the stale fixtures)
- `tests/fixtures/v200_valid/`, `tests/fixtures/v200_broken/` — the only correctly-migrated fixtures (smoke pair)
- `__reports__/hackathon_context/05-issue-server-json-scaffold-gaps-v0.md` — authoritative scaffold/`_meta` spec
- `__roadmap__/hatch-mcp-alignment/infra_alignment/issue_8b.md` — the in-progress leaf task
- Env: `mamba run -n forHatch-dev <cmd>` — validator 0.9.1 installed here; system python has neither

## Evidence

```
# Self-cycle (loose end #1)
hatch.schema.v2_0_0.validator - INFO - Validating package metadata using v2.0.0 validator
... Schema validation failed: 'io.github.<namespace>/selfcycle-pkg' does not match
    '^[a-zA-Z0-9.-]+/[a-zA-Z0-9._-]+$' at path: name   → exit 1

# Negative fixture (validator does its job)
... Schema validation failed: 'not-a-valid-doi' does not match '^10\.\d{4,}/\S+$'
    at path: citations.0.value   → exit 1

# Suite (loose end #2)
hatch.dependency_orchestrator - Dependency installation failed:
    Local package missing server.json: tests/test_data/packages/basic/base_pkg
23 failed, 911 passed, 26 skipped in 109.74s

# Installer path (#53 problem #3 — confirmed OK)
hatch.validator_factory - Creating validator chain for target version: 2.0.0
```

## Re-observation Steps

```bash
# Self-cycle
rm -rf /tmp/hatch-selfcycle && mkdir -p /tmp/hatch-selfcycle && cd /tmp/hatch-selfcycle
mamba run -n forHatch-dev hatch create selfcycle-pkg
mamba run -n forHatch-dev hatch validate /tmp/hatch-selfcycle/selfcycle-pkg   # exit 1 (placeholder)

# Fixtures
mamba run -n forHatch-dev hatch validate tests/fixtures/v200_valid    # exit 0
mamba run -n forHatch-dev hatch validate tests/fixtures/v200_broken   # exit 1

# Suite
mamba run -n forHatch-dev pytest tests/test_env_manip.py -q           # reproduces stale-fixture failures
```

## Hand-off Questions

Working theory: both loose ends are migration tail-work, not design problems. The v2.0.0 validator, the nested-`_meta` loader, and the validate/installer wiring are all confirmed correct.

Immediate next actions for the hackathon (to close [Hatch#53](https://github.com/CrackingShells/Hatch/issues/53)):
- **Fix loose end #1**: replace angle-bracket placeholders in `generate_server_json()` with schema-valid defaults (e.g. `your-namespace`, `Your Name`), or assert that a fresh scaffold passes `hatch validate`. Decide: should `hatch create` produce a self-valid package, or is a fill-in-the-blanks template acceptable (then drop placeholders from validated fields only)?
- **Fix loose end #2**: migrate the 16 `tests/test_data/packages/*/hatch_metadata.json` fixtures to `server.json` (same shape as `tests/fixtures/v200_valid/`); re-run `pytest tests/` to green.
- **Then**: merge `feat/new-pkg-schema` → `dev`, open the PR, close [Hatch#53](https://github.com/CrackingShells/Hatch/issues/53).

Deferred alignment (post-#53, per `01-alignment_strategy_v3.md`):
- Issue #9 — add `registry.endpoint` config key (default = current hardcoded URL).
- Issue #11 — live `mcp-publisher` round-trip. **Note**: Gap-1 changed what to assert — verify the nested `_meta["io.modelcontextprotocol.registry/publisher-provided"]["io.crackingshells.hatch"]` survives publish, not the old flat key.
- M3 — rewrite `registry_retriever.py`/`registry_explorer.py` for the official API (#12/#13), flip default endpoint (#14), e2e add test (#15).

## Scope Boundary

This report authorizes no code changes; it records verification outcomes and the two fixture/template loose ends for a hackathon work-thread. The verify-only mandate (no merge, no PR, no edits to `feat/new-pkg-schema`) stands until explicitly lifted.
