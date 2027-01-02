# New CLI

## Context

Checkpoint unit U4 new CLI beside, level L7. `cli_frame` builds the parser, the verb registry and the one renderer that the verb leaves plug into, as new modules beside the old `hatch/cli/cli_*.py`.

## Goal

Give the new verbs a frame: parser, global flags, registry, renderer.

## Pre-conditions

- [ ] `engine` done

## Success Gates

- ⬜ `hatch.cli.frame.main(["--help"])` prints R02's top-level help
- ⬜ G3's new-CLI rows exist; the `version` row passes and the verb rows are expected-fail

## Status
```mermaid
graph TD
    verbs[Verbs]:::planned
    cli_frame[CLI frame]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `verbs/` | 📁 Directory | ⬜ Planned |
| `cli_frame.md` | 📄 Leaf Task | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A4 | 2026-12-25 | `__threads__/foundation-rework/QUESTIONS.md` Q-005; `__reports__/foundation_rework/10-test_suite_triage_v0.md` | [] | G3 widened, still 14 guards: `cli_frame` step 1 adds a `version` row (`hatch <version>` from the package metadata, exit 0), xfail until step 2 builds the frame; R06 left `--version` unguarded once `switch` deletes `tests/test_cli_version.py` |
| A5 | 2026-12-27 | `__threads__/foundation-rework/QUESTIONS.md` Q-010 | [] | Part of A5 (see `codecs/README.md`): in `cli_frame` step 1, G3's unknown-place and piped-output rows also assert what only the real `diff` prints (R02 decisions 2 and 8); a missing verb exits 2 without color too, so under `xfail(strict)` they would have passed early and failed step 2's check |
| A9 | 2026-12-28 | `__threads__/foundation-rework/QUESTIONS.md` Q-015; cycle-004's `canonical_ir` leaf and its verifier | [] | Part of A9 (logged in `core/README.md`): `cli_frame` step 3 renders a place that could not be read as failed, not as empty |
| A10 | 2026-12-28 | lens and scalability reviews of level L2 (cycle-004) | [] | Part of A10 (logged in the campaign `README.md`): `cli_frame` step 1 |
| A11 | 2026-12-31 | `__threads__/foundation-rework/QUESTIONS.md` Q-016, Q-017 | [] | Part of A11 (logged in the campaign `README.md`): `cli_frame`, a G3 row for the overlay |
| A14 | 2027-01-01 | leaf verifiers and lens reviews of level L4 (cycle-006) | [] | Part of A14 (logged in the campaign `README.md`): `cli_frame`, two G3 `noop` rows on Codex |
| A15 | 2027-01-02 | `__threads__/foundation-rework/QUESTIONS.md` Q-019, Q-020, Q-021 | [] | Part of A15 (logged in the campaign `README.md`): `cli_frame`, a G3 row for Vibe's header |
| A16 | 2027-01-02 | `__reports__/foundation_rework/12-consolidation_u2_v0.md` | [] | Part of A16 (logged in the campaign `README.md`): `cli_frame`, two G3 copy rows |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
