# resume-status

Orientation reports for resuming the official-MCP-alignment refactor after time away.

## Round 00 (2026-05-31)

- [00-hackathon_resume_status_v0.md](00-hackathon_resume_status_v0.md) — observation report: reconstructed status across all roadmaps + the Issue #53 chain, plus verification of the `feat/new-pkg-schema` branch in the `forHatch-dev` env.

## Round 01 (2026-05-31) — backlog observations (non-blockers, deal with eventually)

- [01-installer_registration_ordering_v0.md](01-installer_registration_ordering_v0.md) — **medium** — installers register only via import side effects; `test_env_manip.py` fails in isolation, passes only via sibling-test import order. Make registration deterministic.
- [01-local_dependency_validation_gaps_v0.md](01-local_dependency_validation_gaps_v0.md) — **high** — Hatch-Validator v0.9.1 still reads `hatch_metadata.json` for local/path deps + dep-graph (upstream fix needed); local add path doesn't enforce the MCP `name` regex.
- [01-obsolete_schema_version_fixtures_v0.md](01-obsolete_schema_version_fixtures_v0.md) — **low** — `schema_versions/*` fixtures flattened to v2.0.0 and unused; delete/consolidate.

## Status

- `feat/new-pkg-schema` (`7fcda7a`): both round-00 loose ends **resolved** — scaffold emits schema-valid defaults (self-cycle exits 0); 16 fixtures migrated to `server.json`. Full suite **928 passed, 0 failed**. Branch merged locally, **not pushed**.
- `hotfix/offline-registry` (`49a1c4f`): 0.8.3 offline patch, cherry-picked off `dev`, 7/7 offline tests pass. Pushed to fork; PR managed by maintainer. PR body: [`../release/00-pr-v0.8.3-offline-registry_v0.md`](../release/00-pr-v0.8.3-offline-registry_v0.md).
- Round-01 reports capture non-blocking follow-ups for later cycles.
