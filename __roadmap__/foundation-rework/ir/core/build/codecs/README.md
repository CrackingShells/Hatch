# Host codecs

## Context

Checkpoint unit U3 codecs, level L5 (the whole unit). Twelve sibling leaves, one module and one fixture file each under `hatch/codecs/` and `tests/test_data/codecs/`; at most four run at once, `kiro` first as the exemplar whose pattern the others follow. Each leaf cites its section of R05. Closing this level closes U3: run its checkpoint, then its consolidation interlude.

## Goal

Write one codec per host, each turning its rows of G1 green.

## Pre-conditions

- [ ] `codec_registry` done; G1 in place with rows red
- [ ] `kiro` done before the other eleven start

## Success Gates

- ⬜ G1 passes for all twelve hosts, fixture rows and generated rows
- ⬜ Every codec ports or writes its `is_available()` check
- ⬜ Every codec sets `carriage` with `carriage_of` from its `FIELDS`, and `is_entry`, which is `every_key` for every host but `opencode` and `copilot`
- ⬜ Every PR2 and PR3 answer recorded in `__reports__/foundation_rework/`
- ⬜ Every key of every codec's `FIELDS` is in a fixture of that host, as G1 checks; a key the codec makes up by rewriting the entry is named in the fixture module's `REWRITTEN` (A16)
- ⬜ G1's `_row` no longer marks a host without a codec as expected-fail, so that a codec the registry cannot find fails (A16)
- ⬜ G1's run time is measured with the twelve codecs; if its generated rows take more than a few seconds, `max_examples=300` of `native_law` is the first thing to look at (A16)
- ⬜ U3 landed by its PR

## Status
```mermaid
graph TD
    engine[Engine]:::planned
    augment[Augment codec]:::planned
    claude_code[Claude Code codec]:::planned
    claude_desktop[Claude Desktop codec]:::planned
    codex[Codex codec]:::planned
    copilot[Copilot CLI codec]:::planned
    cursor[Cursor codec]:::planned
    gemini[Gemini codec]:::planned
    kiro[Kiro codec]:::planned
    lmstudio[LM Studio codec]:::planned
    mistral_vibe[Mistral Vibe codec]:::planned
    opencode[OpenCode codec]:::planned
    vscode[VS Code codec]:::planned
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `engine/` | 📁 Directory | ⬜ Planned |
| `augment.md` | 📄 Leaf Task | ⬜ Planned |
| `claude_code.md` | 📄 Leaf Task | ⬜ Planned |
| `claude_desktop.md` | 📄 Leaf Task | ⬜ Planned |
| `codex.md` | 📄 Leaf Task | ⬜ Planned |
| `copilot.md` | 📄 Leaf Task | ⬜ Planned |
| `cursor.md` | 📄 Leaf Task | ⬜ Planned |
| `gemini.md` | 📄 Leaf Task | ⬜ Planned |
| `kiro.md` | 📄 Leaf Task | ⬜ Planned |
| `lmstudio.md` | 📄 Leaf Task | ⬜ Planned |
| `mistral_vibe.md` | 📄 Leaf Task | ⬜ Planned |
| `opencode.md` | 📄 Leaf Task | ⬜ Planned |
| `vscode.md` | 📄 Leaf Task | ⬜ Planned |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A5 | 2026-12-27 | `__threads__/foundation-rework/QUESTIONS.md` Q-010; `__reports__/foundation_rework/11-consolidation_u1_v0.md` | [] | `codex` step 2 gains a hand-written HTTP row with a static `http_headers` table: G1's generated rows only check a codec against itself, so a wrong native key would pass them; the rest of A5 is logged in `engine/cli/README.md` (`cli_frame`) and in the `finalize/README.md` of L12 |
| A9 | 2026-12-28 | `__threads__/foundation-rework/QUESTIONS.md` Q-015; cycle-004's `canonical_ir` leaf and its verifier | [] | Part of A9 (logged in `core/README.md`): each codec also has `carriage` and `is_entry`; `kiro` shows the common case, the new gate holds the other leaves to it, and `opencode` writes the one real membership test (only an untyped flat `servers` or `timeout` is not an entry), with fixture rows in G1 |
| A10 | 2026-12-28 | lens and scalability reviews of level L2 (cycle-004) | [] | Part of A10 (logged in the campaign `README.md`): R03 assumption ids in every codec leaf; `cursor` step 1 may change G3's stdio rows |
| A11 | 2026-12-31 | `__threads__/foundation-rework/QUESTIONS.md` Q-016, Q-017 | [] | Part of A11 (logged in the campaign `README.md`): `mistral_vibe`, one header with a reference per entry |
| A12 | 2026-12-31 | lens and paired-verifier reviews of level L3 (cycle-005) | [] | Part of A12 (logged in the campaign `README.md`): `augment`, `gemini`, `copilot`, `mistral_vibe` |
| A13 | 2027-01-01 | `__threads__/foundation-rework/QUESTIONS.md` Q-018 | [] | Part of A13 (logged in the campaign `README.md`): `augment` |
| A14 | 2027-01-01 | leaf verifiers and lens reviews of level L4 (cycle-006) | [] | Part of A14 (logged in the campaign `README.md`): all twelve codecs (`FIELDS`); `kiro`, `codex`, `copilot`, `mistral_vibe`, `opencode` |
| A15 | 2027-01-02 | `__threads__/foundation-rework/QUESTIONS.md` Q-019, Q-020, Q-021 | [] | Part of A15 (logged in the campaign `README.md`): `kiro`, `mistral_vibe` |
| A16 | 2027-01-02 | `__reports__/foundation_rework/12-consolidation_u2_v0.md` | [] | Part of A16 (logged in the campaign `README.md`): `Spelling` in all twelve codecs; `kiro`; two gates on G1 |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
