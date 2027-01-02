# Strip

## Context

Checkpoint unit U5 0.9.0, level L10. Once the old CLI is gone, nothing imports the environment stack; its deletion, the package docs' retirement and the rework of the issue and pull request templates run as siblings.

## Goal

Delete the environment and package stack and its docs, and rework the issue and pull request templates.

## Pre-conditions

- [ ] `switch` done

## Success Gates

- ⬜ `environment_manager`, `python_environment_manager`, `installers/` and `template_generator` are gone and the suite passes
- ⬜ No doc page and no issue form describes environments, packages, installers or the registry

## Status
```mermaid
graph TD
    retire_rest[Retire host layer and registry]:::planned
    retire_docs[Retire package docs]:::planned
    retire_envs_packages[Retire environments and packages]:::planned
    rework_templates[Rework issue and PR templates]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `retire_rest/` | 📁 Directory | ⬜ Planned |
| `retire_docs.md` | 📄 Leaf Task | ⬜ Planned |
| `retire_envs_packages.md` | 📄 Leaf Task | ⬜ Planned |
| `rework_templates.md` | 📄 Leaf Task | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A3 | 2026-12-25 | `__threads__/foundation-rework/QUESTIONS.md` Q-004; `__reports__/foundation_rework/10-test_suite_triage_v0.md` | [] | The cull of `tests/test_non_tty_integration.py` moves from `retire_envs_packages` to the U1 consolidation interlude (cycle-002): ~113 s of a 139 s full run (82 %, one run), and it tests only the environment system this level deletes; R06's cull list still names it |
| A6 | 2026-12-27 | `__threads__/foundation-rework/QUESTIONS.md` Q-015 (approved; follows Q-009) | [] | `retire_docs` builds the site with `--group docs` and `--strict`: a locked `docs` group on Python 3.12 replaces the `docs` extra (which lacks the theme and plugin `mkdocs.yml` needs) and `docs/requirements.txt`. The PI asked for one version that satisfies every condition; the coordinator's analysis gave 3.12 (Read the Docs has no default Python, and it is the highest MkDocs declares). Strict fails on links from kept pages to deleted ones, so step 2 cuts them; the rest of A6 is logged in `retire_rest/finalize/README.md` |
| A7 | 2026-12-27 | `__threads__/foundation-rework/QUESTIONS.md` Q-012 (option a) | [] | Issue templates are reworked, not only deleted: `retire_docs` step 4 replaces `environment_issue.yml` and `package_issue.yml`, which ask for conda versions and output of commands 0.9.0 removes, with one `host_issue.yml`, and cuts the environment, package and registry fields of the three forms that stay; step 5 adds the pull request template the repository lacks, from the merge rules the PR Title check enforces. Two additions beyond Q-012, sound decisions reported and not asked (Q-015): the dead docs link `https://crackingshells.github.io/Hatch/` becomes the Read the Docs URL in the forms and `config.yml`, and the forms drop `assignees: []`, which the forms schema rejects; the rest of A7 is logged in `retire_rest/finalize/README.md` |
| A10 | 2026-12-28 | lens and scalability reviews of level L2 (cycle-004) | [`rework_templates.md`] | Part of A10 (logged in the campaign `README.md`): the issue forms and pull request template leave `retire_docs` |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
