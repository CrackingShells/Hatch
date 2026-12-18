# CLI surface study: how intent (profiles) and live state (hosts) share one command line

Status: superseded by `02-cli_surface_study_v1.md` (2026-12-17). Findings for PI decision, 2026-12-16. Feeds the IR sitting (the `Address`/location type) and the roadmap's cutover and finalize leaves. Type: findings.

## Question

R01's CLI Surface keeps `hatch mcp` for live state and adds `hatch profile` for intent. That makes two homes for one operation: applying a profile is a sync whose source is a profile. The `mcp` noun also stops fitting once skills, plugins and hooks arrive. Which surface removes the overlap while staying close to today's feel, and does it actually work for someone who has only its `--help`?

## Method

1. **Prior art**, from official docs: chezmoi, stow, mise, git, kubectl, Terraform, rclone, and the agent-config tools APM, ruler and add-mcp.
2. **Five candidate surfaces.** Each was written by one agent as a complete `--help` tree, without seeing the tasks. All five share the address syntax `HOST[:SCOPE]`, `--project DIR`, comma lists or `all`, one canonical server-option set, and backups grouped by batch.
3. **Cold-use probe.** Five fresh agents (sonnet) each got one help text and the same 14 tasks, and nothing else. The tasks cover host-to-host copy, saving and applying a set, drift, multi-host undo, scope, loss preview, editing a set without touching hosts, and one impossible task (copying a skill).
4. **Answer keys.** I wrote them from the help texts before reading any probe answer, and graded each command as correct, near, wrong or miss.

## Results

**All five designs scored 14/14 correct.** No probe wrote to an unintended place, swapped source and destination, or invented a command for the impossible task. The probe confirms that every candidate is learnable from its help text. It does **not** separate them: there was a ceiling effect (see Limits).

The same tasks in each design:

| Task | A: all under `profile` | B: `profile` + `mcp` (R01) | C: verbs over locations | D: git-style | E: `host` + `profile` + relation verbs |
|---|---|---|---|---|---|
| see everything | `profile show @all` | `mcp list` | `list` | `status` | `host list` |
| host → hosts | `profile apply @claude-code --to @cursor,@codex` | `mcp sync --from-host claude-code --to-host cursor,codex` | `copy claude-code cursor,codex` | `push cursor,codex --from-host claude-code` | `copy claude-code cursor,codex` |
| one-off add | `profile add @claude-code,@vscode fs --command …` | `mcp configure fs --host claude-code,vscode …` | `add claude-code,vscode fs …` | `config claude-code,vscode fs …` | `host add claude-code,vscode fs …` |
| save a set | `profile create dev --from @claude-code` | `profile create dev --from-host claude-code` | `copy claude-code profile:dev` | `pull claude-code --profile dev --create` | `copy claude-code profile:dev` |
| apply a set | `profile apply dev --to @kiro,@opencode` | `profile apply dev --host kiro,opencode` | `copy profile:dev kiro,opencode` | `push kiro,opencode --profile dev` | `copy profile:dev kiro,opencode` |
| drift | `profile diff dev @cursor` | `profile diff dev --host cursor` | `diff profile:dev cursor` | `diff cursor --profile dev` | `diff profile:dev cursor` |
| loss preview | `profile loss @claude-code --to @codex` | `mcp sync … --loss-report` | `loss claude-code codex` | `loss codex --from-host claude-code` | `loss claude-code codex` |
| take a set off | `profile unapply dev --from @gemini` | `profile unapply dev --host gemini` | `remove gemini --matching profile:dev` | `prune gemini --profile dev` | `host remove gemini --matching profile:dev` |
| undo 2 hosts | `profile backup restore @cursor,@codex` | `mcp backup restore --host cursor,codex` | `restore cursor,codex` | `undo cursor,codex` | `host backup restore cursor,codex` |
| top-level commands | 1 | 2 | 12 | 13 | 5 |

### What the probe did find: gaps shared by every design

Each of these made at least four of the five probes hesitate, whatever the design. They are spec gaps, not surface choices, and they have to be decided whatever surface is chosen:

1. **Default scope of a bare host as a source.** Does `claude-code` mean user scope only, or every scope?
2. **How a profile reaches dotfiles and a new machine.** Every probe guessed `--profiles-dir ~/dotfiles/…`. Nothing says profiles are portable files, or what their format is (this is the profile-format sitting's job).
3. **Removing from `all`.** Is a host that lacks the server skipped or an error? Does it cover project and local scopes?
4. **Undo versus restore.** "Restore the latest backup" equals "undo hatch's last change" only if nothing else wrote the file since. Batches make it precise, but no help text said so plainly.
5. **project versus local** for "this project only" on Claude Code.
6. **`--kind` defaulting to "all kinds"** (C and E). Both probes added `--kind mcp` defensively, which shows the default isn't obvious.

## Comparison on structure (where the probe could not discriminate)

| Criterion | A | B | C | D | E |
|---|---|---|---|---|---|
| One home per operation (no apply/sync double) | yes | **no** | yes | yes | yes |
| The two places named as nouns, the pattern prior art finds clearest (chezmoi, stow, Terraform) | no (hosts hidden as `@ref`) | yes | no (only a string prefix) | half (profile noun; hosts as "remotes") | yes |
| Danger of a one-character slip | high: `cursor` vs `@cursor` switches between writing a profile and writing a host | low | medium: missing `profile:` makes an unknown host, which fails before writing | medium: `push`/`pull` inverted | medium: argument order of `copy` (as in rclone) |
| Loss preview first-class | yes | no (a flag) | yes | yes | yes |
| A new resource kind without new nouns | `--kind` everywhere | needs a `skill` noun beside `mcp` (duplicated list/show/sync/backup) | `--kind` | `--kind`, metaphor strains | `--kind` |
| Closeness to today | far (one noun) | **closest** | far (flat verbs) | far (new vocabulary) | close: `mcp` → `host`, `sync --from-host X --to-host Y` → `copy X Y` |
| Misleading metaphor | "profile" also means a live host | none | none | git semantics expected (merge, history, `rm`, `config`) | none |

## Recommendation: E, with five corrections

E (`hatch host …`, `hatch profile …`, plus `copy`, `diff` and `loss` over `HOST[:SCOPE]` or `profile:NAME`) is the only design that is yes on the first two rows and keeps today's feel:
- `host` replaces `mcp` and is kind-agnostic.
- The daily host-to-host path gets shorter.
- `profile` is a place you copy to and from, not a second command family that rewrites hosts.

This also answers the concern about adding the keyword `profile`: it stays, but only for the things that exist only for profiles (create, list, show, add, remove, delete). Everything that moves entries between two places is one verb.

Corrections to E before it goes into R01:
1. `host remove --matching` takes a location (`profile:dev`), like every other argument that names a source, not a bare `PROFILE`. The E probe already used `profile:dev`.
2. `copy` into a missing profile fails unless given `--create` (from D). It avoids a typo silently creating a new profile, and makes recording from a host explicit.
3. `copy` prints its direction before writing (`claude-code → profile:dev`), and so does `--dry-run`. This is the mitigation rclone's docs rely on for swapped arguments.
4. Until a second kind exists, `--kind` is absent rather than defaulting to "all kinds". It arrives with skills.
5. The six shared gaps above are decided in the IR and profile-format sittings and stated in the help: default source scope, portable profile files, `all` semantics, undo as batch restore, project versus local.

What E costs:
- Two ways can write a host: `host add` (a one-off definition) and `copy` (from another place).
- `profile` has no copy command of its own; entries reach and leave a profile through `copy`.

That split is the intended one: nouns own a place, verbs relate two places.

## Effect on the IR sitting

If E is chosen, "location" (a host address or a profile) becomes a type, and `Address` is one case of it. `copy`, `diff` and `loss` then take a source and destinations of that type. That should be fixed in the IR sitting rather than discovered at the cutover.

## Limits

- **Ceiling effect.** Capable agents read the whole help text before answering, which people don't. A discriminating probe would need a weaker model (haiku), help revealed in steps (top level first, then only the subcommand chosen), or tasks phrased in the user's words without the design's vocabulary. Each costs about five more agent runs. Not done.
- The help texts are hand-written, not generated by argparse, so their wrapping is approximate.
- The canonical server-option set in every design is the design agent's assumption. It needs its own decision.
- Prior art on user confusion is partly community sources, which are weaker evidence (marked as such in the prior-art notes).

## Evidence

All of it is in the session scratchpad (`cli_study/`): the five help texts (`design_[A-E]_help.txt`), the design rationale, the prior-art notes with URLs, the task list, the answer keys, and the five probe answer files. It was deleted once v1 was written.
