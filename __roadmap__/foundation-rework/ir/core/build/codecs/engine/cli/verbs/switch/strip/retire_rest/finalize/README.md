# Finalize 0.9.0

## Context

Checkpoint unit U5 0.9.0, level L12 (the campaign's last level). Three sibling leaves on disjoint files: release metadata, user docs, agent-facing docs; they run in parallel, but `agent_docs` merges before `user_docs`, whose strict docs build needs its link edits. Closing this level closes U5 and the campaign: run its checkpoint and consolidation interlude, then the landing, which releases 0.9.0.

## Goal

Make the stripped package releasable as 0.9.0.

## Pre-conditions

- [ ] `retire_host_layer` and `retire_registry` done

## Success Gates

- ⬜ Every campaign success gate is met
- ⬜ U5 landed by its PR and PyPI has 0.9.0

## Status
```mermaid
graph TD
    agent_docs[Agent-facing docs]:::planned
    release_metadata[Release metadata]:::planned
    user_docs[User docs]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `agent_docs.md` | 📄 Leaf Task | ⬜ Planned |
| `release_metadata.md` | 📄 Leaf Task | ⬜ Planned |
| `user_docs.md` | 📄 Leaf Task | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A5 | 2026-12-27 | `__threads__/foundation-rework/QUESTIONS.md` Q-010 | [] | Part of A5 (see `codecs/README.md`): `release_metadata` step 2 also drops the dev dependency `pip`, which only the environment and package tests use; the repository keeps no testing method of its own (designing-tests skill and pytest), so `agent_docs` cuts the test tiers and keeps only how to run the suite in `developer_onboarding.md`, and `user_docs`, which owns `mkdocs.yml`, deletes `testing_standards.md` with its nav entry |
| A6 | 2026-12-27 | `__threads__/foundation-rework/QUESTIONS.md` Q-015 (approved; follows Q-009, Q-010) | [] | Part of A6 (logged in `strip/README.md`): `agent_docs` and `user_docs` build with `--group docs` and `--strict`; `agent_docs` merges first, because the links it removes would dangle once `user_docs` deletes `testing_standards.md`; `release_metadata` step 2 deletes `tests/README.md`, a second per-repo testing guide no leaf owned |
| A7 | 2026-12-27 | `__threads__/foundation-rework/QUESTIONS.md` Q-012, Q-015 | [] | Part of A7 (logged in `strip/README.md`): `user_docs`, which owns `mkdocs.yml` at this level, points `site_url` to the Read the Docs URL, because it names the same dead github.io address as the issue forms; a sound decision reported and not asked (Q-015) |
| A8 | 2026-12-27 | `__threads__/foundation-rework/QUESTIONS.md` Q-013 | [] | `release_metadata` step 3 stops shipping the test suite: the wheel holds 74 files of a top-level `tests` package beside hatch's 45, because `packages.find` has no `include`; the release workflow's wheel test (job `publish-test`) also checks that the wheel holds only hatch |
| A9 | 2026-12-28 | `__threads__/foundation-rework/QUESTIONS.md` Q-015; cycle-004's `canonical_ir` leaf and its verifier | [] | Part of A9 (logged in `core/README.md`): the codec contract `agent_docs` step 1 teaches lists `carriage` and `is_entry` |
| A10 | 2026-12-28 | lens and scalability reviews of level L2 (cycle-004) | [] | Part of A10 (logged in the campaign `README.md`): `release_metadata` step 1 sets the `pydantic` floor; `agent_docs` step 1 tells the author of a host to announce it |
| A13 | 2027-01-01 | `__threads__/foundation-rework/QUESTIONS.md` Q-018 | [] | Part of A13 (logged in the campaign `README.md`): `user_docs` |
| A15 | 2027-01-02 | `__threads__/foundation-rework/QUESTIONS.md` Q-019, Q-020, Q-021 | [] | Part of A15 (logged in the campaign `README.md`): `user_docs` |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
