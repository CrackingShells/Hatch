---
type: findings
topic: foundation_rework
date: 2026-12-31
version: v0
prior-version: none
key-metric: level L3 done, 5 of 5 leaves; suite 574 passed, 5 skipped
decision-required: decide
---

# Foundation rework — the rules of a move, and safe file writes (v0)

Cycle 005 is roadmap level L3, inside unit U2. No user-visible behaviour changed: the CLI does not
call the new code yet. Tags: **obs** = read or ran it; **inf** = deduced.

One decision is asked: **Q-018**, below.

## Headline Result

| Leaf | What exists now | Guard, and what it was seen to catch (obs) |
|:--|:--|:--|
| `move` | One rule that carries a server from a source to a target, for `apply` and `save`, and states what is lost | O2 against the Lean model; red under all 8 implementations the model excludes |
| `template` | How a value with variables is written in each host's own notation, or refused | O1; the 4 excluded ones and 4 more |
| `value_syntax` | How a profile writes values: `${VAR}`, `${VAR:-default}`, `$$` | O5; 19 injected bugs, every excluded one included |
| `write_merge` | Which entries a file holds after a command | O3; the 7 excluded ones and more |
| `file_layer` | Reading JSON, JSONC and TOML and changing one entry without touching the rest, with a backup | G4, 44 cases; 23 injected bugs |

Suite: 574 passed, 5 skipped, Lean guards included.

```mermaid
graph LR
    L3["L3: move, template, value syntax, write merge, files"]:::done --> L4["L4: planner, profiles, registry"]
    L4 --> L5["L5: the host codecs"]
    L5 --> L6["L6: engine"]
    classDef done fill:#166534,color:#bbf7d0
```

## What the reviews caught

Each leaf had its own reviewer, and four more read the merged level: harmonization, sustainability,
scalability, efficiency. The fixes that followed (6edbf04, 5d8e55d) got a reviewer of their own, who compared
the old and new file code on 40,415 generated documents (obs, no difference). None found a wrong value written. Every must-fix is fixed; the rest is written
into the leaf that needs it.

| Finding | Why it mattered |
|:--|:--|
| A write could erase an edit made between Hatch's reading and its writing | The write now fails, saying the file changed. A window of an instant remains, since nothing locks the file |
| Comments between two TOML tables of one server were deleted with it | They now stay |
| Most of G4's promises were not really tested: 13 of 17 injected bugs passed | The guard has richer files; all are caught |
| Copilot's project file would have been read as one server named `mcpServers` | Written into its leaf before the codec exists |
| A server `my.server` in Vibe and a new `my_server` are one name to Vibe | The engine will refuse the second |
| One edit of a 6 MB `~/.claude.json`-shaped file took about 1 s | Now about 0.3 s: reading and changing one server at 6.8 MB went from 1160 to 306 ms (obs, synthetic file, busy machine) |

## Behaviour you will see once the commands use this code

These follow from decisions already taken, or are engineering choices reported under Q-015.

- **Q-017 applied:** `apply` keeps a host's extra environment variables and headers.
- **`unapply`** without `--force` removes a server whose host entry only adds such variables. That is the
  frozen plan's rule (a difference the profile does not mention is not a conflict); its help text says so.
- **Files Hatch creates** are readable by their owner only (0600), host files included, as they can hold secrets.
- **Read-only files** are reported and left alone.
- **A stray comma after a JSON file's end** is now an error; 0.8 accepted it.
- **`restore` shows the command** that made each backup. Literal values of `--env`, `--header` and
  `--set` are recorded as `***`.

## Amendment A12, reported rather than asked (Q-015)

INTENT says amendments are asked. Your answer to Q-015 asks for sound engineering decisions to be
reported instead, as was done for A9 and A10. A12 writes the contracts this level settled into the
leaves that use them. It changes no R03 or R04 decision, no Lean model and no guard. A11, also of
this cycle, records your answers to Q-016 and Q-017.

One correction in it: a leaf said a file holding a name twice is always refused. R03 (M3) and the model
refuse only when the command names that entry, and the code follows them.

## Q-018: Augment and values that end in a backslash

Augment reads `\${` as a literal `${`. So `C:\` is safe alone and changes meaning when a variable
follows it. R03's assumption A4 says no host behaves so, and the frozen model cannot tell the two
cases apart. It refuses both (obs).

| Option | What you would see | Cost |
|:--|:--|:--|
| (a) accept, recommended | An Augment server with such a value is listed as unreadable and left alone; copying one to Augment drops the value with a warning | one line in the docs, A4 reworded |
| (b) extend the model | Only the ambiguous case is refused | a frozen specification and its proofs reopened |

No other host is affected. It is a hard question because INTENT asks for one when a frozen decision
is found wrong. That also means the next cycle waits for the answer, although only L5 needs it.

## What I am uncertain about

- **Real host files.** Everything ran on files written by hand or generated. The codecs' probes (L5) are
  the first contact with yours.
- **Windows** was not run. Files are replaced differently there.
- **Hard links and extended attributes** of a host file are lost by a write, since it replaces the
  file (inf). Symbolic links are followed and kept (obs).
- **Backups** keep a full copy per command and grow until `backups clean`, planned for L8.
- **O3 needs 2000 examples** to catch every known bug, about 4 s of the local suite. CI skips the Lean guards.
- **A lone surrogate character** in a profile is refused; checked by hand, no guard covers it.

## Pointers

- `__roadmap__/foundation-rework/ir/core/`: the leaves, their gates and the Progress table
- `__threads__/foundation-rework/QUESTIONS.md`: Q-016 to Q-018
- `hatch/ir/`, `hatch/files/`, `hatch/profiles/`: the code
