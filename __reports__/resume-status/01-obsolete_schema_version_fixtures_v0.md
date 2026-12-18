# Obsolete `schema_versions` Test Fixtures — Observation (v0)

Date: 2026-05-31

---
type: observation
topic: resume-status
spotted-during: Migrating test_data fixtures to server.json; the version-specific fixtures got homogenized to v2.0.0
date: 2026-05-31
domain: code
confidence: confirmed
urgency: low
deferred-because: Cleanup only — no test depends on them, so it doesn't affect correctness or the 0.9.0 branch
---

## What Was Noticed

Three fixture packages exist specifically to represent **older schema versions** — `schema_v1_1_0_pkg`, `schema_v1_2_0_pkg`, `schema_v1_2_1_pkg` (under `tests/test_data/packages/schema_versions/`). During the `server.json` migration they were all converted to identical `hatch_schema_version: "2.0.0"` packages, erasing the very distinction they were created to test. No Hatch test references them by name or walks their directory, so the change is invisible to the suite — but it leaves three near-duplicate fixtures whose name still implies version-specific coverage they no longer provide.

## Context

Surfaced during the fixture migration (commit `df57ac8`). Because Hatch CLI's `load_package_metadata()` now reads only the v2.0.0 `server.json` shape, a meaningfully "v1.1.0" fixture can't be expressed as a `server.json` anyway. Multi-version coverage, if still wanted, properly belongs in Hatch-Validator (which retains `v1_1_0`/`v1_2_0`/`v1_2_2`/`v2_0_0` validator + test modules), not in Hatch CLI fixtures.

## Location Map

- `tests/test_data/packages/schema_versions/schema_v1_1_0_pkg/server.json` — now `hatch_schema_version: 2.0.0`
- `tests/test_data/packages/schema_versions/schema_v1_2_0_pkg/server.json` — now `hatch_schema_version: 2.0.0`
- `tests/test_data/packages/schema_versions/schema_v1_2_1_pkg/server.json` — now `hatch_schema_version: 2.0.0`
- No references found in `tests/**/*.py` (only the fixtures' own `main.py`/`mcp_server.py` mention their names)
- Contrast (where multi-version coverage actually lives): `Hatch-Validator/tests/test_package_validator_for_v1_2_0.py`, `.../for_v2_0_0.py`

## Evidence

```
schema_v1_1_0_pkg -> name: schema_v1_1_0_pkg | hatch_schema_version: 2.0.0
schema_v1_2_0_pkg -> name: schema_v1_2_0_pkg | hatch_schema_version: 2.0.0
schema_v1_2_1_pkg -> name: schema_v1_2_1_pkg | hatch_schema_version: 2.0.0
# grep schema_v1_*_pkg / schema_versions across tests/*.py → no consuming test
```

## Re-observation Steps

```bash
cd /Users/hacker/Documents/src/CrackingShells/Hatch
COLGREP_BYPASS=1 grep -rn "schema_v1_1_0_pkg\|schema_versions" tests/ --include="*.py"   # → no consumer
```

## Hand-off Questions

Working theory: these fixtures are dead weight after the migration and should simply be deleted.

- Delete the `schema_versions/` fixture directory outright, or keep one as a generic v2.0.0 sample (folding into `tests/fixtures/v200_valid` instead)?
- Confirm no out-of-repo consumer (CI script, docs example) references `schema_versions/` before deleting.

## Scope Boundary

This report authorizes deleting/consolidating the obsolete `schema_versions` fixtures only; it does not authorize broader fixture restructuring or any change to the 0.9.0 branch's passing suite.
