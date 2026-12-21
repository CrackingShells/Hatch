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
- ⬜ Every PR2 and PR3 answer recorded in `__reports__/foundation_rework/`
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

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
