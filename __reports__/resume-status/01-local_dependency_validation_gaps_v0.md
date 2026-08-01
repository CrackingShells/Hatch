# Local Package Identity & Dependency Validation Gaps Post server.json Migration — Observation (v0)

Date: 2026-05-31

---
type: observation
topic: resume-status
spotted-during: Migrating test_data fixtures to server.json; a peer-dependency fixture could not keep its path-based form
date: 2026-05-31
domain: code
confidence: confirmed
urgency: high
deferred-because: Root fix lives upstream in Hatch-Validator (a pinned dependency); cannot be addressed from the Hatch worktree, and not a blocker for the green suite
---

## What Was Noticed

Two related gaps exposed by the `hatch_metadata.json` → `server.json` migration:

1. **Hatch-Validator v0.9.1 still resolves local/path-based dependencies by reading `hatch_metadata.json`.** Hatch CLI now ships only `server.json`, so a package that declares a **path-based local peer dependency** (e.g. `../../basic/base_pkg`) will fail validation: the validator looks for a `hatch_metadata.json` that no longer exists. During fixture migration, `simple_dep_pkg`'s peer dep had to be rewritten from the path form to a bare registry name (`base_pkg`) to avoid this dead code path.
2. **The local-package add/install path does not enforce the official MCP `name` regex.** The migrated fixtures use bare `name` values (e.g. `base_pkg`, no `/`), which violate the schema regex `^[a-zA-Z0-9.-]+/[a-zA-Z0-9._-]+$`, yet `hatch package add`/install accepts them — only `hatch validate` (full schema validation) rejects them. So there is an inconsistency between what `validate` enforces and what the install path accepts.

## Context

Found while migrating `tests/test_data/packages` to `server.json` (commit `df57ac8`). Gap (1) forced a fixture-semantics change; gap (2) is why the bare-name fixtures pass the add-path tests at all. Both are validation-coverage gaps that became visible once `server.json` became the sole package descriptor.

## Location Map

Hatch-Validator (separate repo: `/Users/hacker/Documents/src/CrackingShells/Hatch-Validator`, v0.9.1):
- `hatch_validator/package_validator.py:149` — falls back to loading `hatch_metadata.json` when `metadata=` not supplied
- `hatch_validator/utils/hatch_dependency_graph.py:47` — dep-graph traversal reads `path / "hatch_metadata.json"`
- `hatch_validator/package/v1_2_2/dependency_validation.py:331`, `v1_2_0/...:240`, `v1_1_0/...:243` — local-dependency resolution reads `hatch_metadata.json`; error string `"Local dependency '<dep>' missing hatch_metadata.json"`
- `hatch_validator/package/v2_0_0/dependency_validation.py` — confirm whether the v2.0.0 dep path reads `server.json` for local deps or shares the old behavior (the grep for `hatch_metadata.json` did **not** match v2_0_0 — so its local-dep handling needs explicit inspection)

Hatch CLI:
- `hatch/installers/hatch_installer.py:39` — `HatchPackageValidator(registry_data=...)` (validation entry on install)
- `hatch/installers/dependency_installation_orchestrator.py` — local vs remote package branch; local packages validated here
- `tests/test_data/packages/dependencies/simple_dep_pkg/server.json` — the fixture whose peer dep was changed path→name
- `tests/test_data/packages/*/server.json` — bare-name `name` fields (gap 2 evidence)

## Evidence

```
# Hatch-Validator v0.9.1 local-dep resolution still keyed on hatch_metadata.json:
package/v1_2_2/dependency_validation.py:333  errors.append(f"Local dependency '{dep_name}' missing hatch_metadata.json: {metadata_path}")
# Fixture agent note:
"simple_dep_pkg's hatch dependency was changed from the relative path ../../basic/base_pkg to the bare
 name base_pkg. The path form forces hatch-validator 0.9.1 down its local-dependency code path, which
 still reads hatch_metadata.json (now deleted) — unfixable from this worktree."
# Gap 2: bare-name fixtures pass install/add tests (928 passed) but would fail `hatch validate` name regex.
```

## Re-observation Steps

```bash
# Gap 1: craft a local package with a path-based peer dep and a server.json (no hatch_metadata.json), then:
mamba run -n forHatch-dev hatch validate <pkg-with-path-dep>   # expect failure citing missing hatch_metadata.json
# Gap 2:
mamba run -n forHatch-dev hatch validate <pkg-with-bare-name>  # expect name-regex failure
# ...but the same package added/installed locally currently succeeds.
```

## Hand-off Questions

Working theory: Hatch-Validator's v2.0.0 schema support was added, but the *dependency-graph / local-dependency* layer was not migrated to `server.json` — it still assumes `hatch_metadata.json`. This is an upstream (Hatch-Validator) fix, likely a follow-up to #19.

- Does `hatch_validator/package/v2_0_0/dependency_validation.py` read `server.json` for local/path deps, or inherit the `hatch_metadata.json` assumption? (Decides whether path-based local deps work at all under v2.0.0.)
- Should this be a new Hatch-Validator issue (port dep-graph + local-dep traversal to `server.json`), analogous to #19 for schema validation?
- Gap 2: is bypassing the `name` regex on the local install/add path intended (local packages aren't published) or a coverage hole that should validate identity consistently with `hatch validate`?
- Once fixed upstream, revert `simple_dep_pkg` to a path-based dep to restore that test's original intent.

## Scope Boundary

This report authorizes investigation and an upstream Hatch-Validator fix plus the eventual `simple_dep_pkg` revert; it does not authorize editing the pinned Hatch-Validator dependency from within the Hatch repo or changing the 0.9.0 branch's current behavior.
