# Roadmap design v1: from the accepted specs to the leaves

Status: accepted by the PI on 2026-12-18 with the roadmap, after one read-only review pass whose findings are folded in; revised after the PI's answers to v0. The strip order, the module layout, the uv.lock probe and the test-file conventions were added while writing the roadmap. Supersedes [`05-roadmap_design_v0.md`](05-roadmap_design_v0.md). Type: architecture (pre-roadmap). Written before any roadmap node exists, so the tree, the decision ledger and the test design can be reviewed in one place. Builds on R01 ([`01-foundation_rework_architecture_v1.md`](01-foundation_rework_architecture_v1.md)), R02 ([`02-cli_surface_study_v1.md`](02-cli_surface_study_v1.md)), R03 ([`03-ir_spec_v0.md`](03-ir_spec_v0.md), companion [`03-ir_spec_v0_host_facts.md`](03-ir_spec_v0_host_facts.md)) and R04 ([`04-profile_format_v0.md`](04-profile_format_v0.md)), and on the six frozen Lean projects under `__design__/ir_spec/` and `__design__/profile_format/`.

## Executive summary

- **Problem.** R01 sketched the roadmap's tree before the IR and the profile format existed. Those two sittings took about 120 decisions (D1–D22, M1–M7, I1–I10, T1–T12, A1–A5, F1, P1–P8, N1–N11, VD1–VD4, RD1–RD5) and froze six Lean models. A leaf that misses one of them builds the wrong thing, and nothing downstream would notice. R01's tree also predates the CLI study's verbs, so its `cutover`, `ledger` and `scopes` steps no longer match the work.
- **Result.** A revised tree of 12 levels, in which every host-independent cornerstone gets its own leaf whose guard is a differential test against that cornerstone's Lean model. Every decision of R01–R04 is mapped below to the leaf that implements it, or to an explicit non-goal. The test design names 14 guards (G1, G3, G4, G7, G8, G9, G11, G12 and O1–O6), each with its consumer, its scope and the wrong implementation that turns it red; four of v0's guards were merged into others after the PI asked which were supersets. For the six model-checked guards, the wrong implementations the Lean already excludes become the injected bugs that prove the guard can fail.
- **Delta from R01's tree.** Copilot is the twelfth codec (I10). The scopes milestone dissolves into the codec leaves, because `scopes()` and `locate()` are codec methods (T6). The ledger leaf disappears, because the new CLI never touches the environment manager and the old CLI is deleted whole. "Cutover" becomes "build beside, then switch". An oracle harness and its probe come first.
- **Landing.** The roadmap is cut into five release units. umbod's cycles merge into the local `main` as usual; nobody pushes `main` during a unit; each finished unit lands through one Reviewed PR (writing-release's lane for a campaign). U2–U4 add inert code and release patches; U5 carries the breaking change, the strip and the docs, and releases 0.9.0.
- **Decided with the PI (v0's questions).** Host detection reuses today's per-host checks; O guards are skipped in CI; Hypothesis goes in the dev group; shared-concept findings become observation reports pooled under one reminder; R04's open items are out of the campaign.
- **Restore check.** The batch record holds, per written file, a hash of the bytes Hatch wrote; `restore` compares it with the file before overwriting (R02 decision 6). Decided with the PI.

## Delta from R01's tree

| R01 (2026-12-16) | v0 | Why |
|---|---|---|
| `ir/canonical_ir.md` then everything | `canonical_ir` holds the types and protocols only; the host-independent logic gets one leaf per cornerstone (`template`, `move`, `write_merge`, `value_syntax`, `planner`) | Each cornerstone has a frozen model, so each is a unit the code can be checked against on its own (R03 "Roadmap handoff") |
| no oracle | `oracle_probe` (L1) and `oracle_harness` (L2) | R03 and R04 plan differential testing against the models; nothing in the repository can run a Lean model from a Python test yet |
| 11 codec leaves | 12 | I10 adds `copilot`; `vscode` keeps the legacy `servers` format until VS Code removes it (this replaces R01 risk 8's "the VS Code codec targets the Copilot files") |
| `cutover/` (strategies use codecs; canonical `configure` flags) | `engine/` then `cli/` built beside the old code, then `switch/` | R02 replaces `hatch mcp` with verbs over places; nothing of `configure` survives, so there is nothing to cut over field by field |
| `ledger/` (`cli_mcp` off `env_manager`) | gone | `cli_mcp.py` is deleted whole at the switch; the new CLI never imports the environment manager |
| `finalize/scopes/` | gone; each codec leaf declares and locates its scopes | `scopes()` and `locate(address)` are codec methods (T6); the host facts already give each host's locations, with open items per leaf |
| `finalize/multi_host_restore.md` | `restore_backups.md` in `cli/verbs/` | R02 decision 6 and the batch type of R03: restore is a verb over batches, built with the others |
| `profile_store.md` alone at L3 | `value_syntax` (L3) then `profile_store` (L4) | `profile_store` needs the move's `put` (redaction is `put ∘ redact`) and the value syntax |
| milestones merged into `dev`, `main` once for 0.9.0 (R01 execution model) | five release units, each landed on `main` by one Reviewed PR; cycles merge into local `main` as umbod does | umbod's `finish-cycle` merges into the PI working branch at every cycle, and Hatch releases on every push to `main`: the push, not the cycle merge, is the release boundary (see "Release units and landing") |
| `strip/` with three parallel leaves | four leaves over three levels: `retire_host_layer` added; the environment stack first, then the host layer and the registry, then `finalize` | The old IR, adapters and strategies (`models.py`, `fields.py`, `adapters/`, `strategies.py`, `host_management.py`, `reporting.py`) die after the switch; the old modules import each other, so they go in import order ("The tree") |

## The tree

Depth is order: siblings run in parallel, and a deeper level starts only when the level above is done.

```
foundation-rework/
├── uv_toolchain.md                       L1  uv.lock, dev group, CI on setup-uv, dev docs; mamba refs out
├── oracle_probe.md                       L1  PROBE: can each frozen model run as an oracle?
└── ir/
    ├── canonical_ir.md                   L2  IR types, places, codec protocol (with is_available), plan, applied, batch
    ├── oracle_harness.md                 L2  tests/oracle/ Lake project + JSONL driver + generator base
    ├── host_copy_guard.md                L2  G3 on today's `mcp sync --from-host --to-host`
    └── core/
        ├── template.md                   L3  Value normal form, carry; O1
        ├── move.md                       L3  losses, blocked, the lens put/transfer; O2
        ├── write_merge.md                L3  entry-level merge of a batch; O3
        ├── value_syntax.md               L3  profile template strings; O5
        ├── file_layer.md                 L3  JSON, JSONC, TOML; entries + rest; atomic write; backups in batches; G4
        └── build/
            ├── planner.md                L4  relations, actions, diff exit code; O4
            ├── profile_store.md          L4  profile codec, resolve, load, dump, redaction; O6, G7, G8, G9
            ├── codec_registry.md         L4  lazy registry, fixture registry, G1 (rows red)
            └── codecs/                   L5  12 leaves, at most 4 at once; Kiro written first as the exemplar
                │   claude_code  claude_desktop  vscode  copilot  cursor  kiro
                │   gemini  codex  mistral_vibe  opencode  augment  lmstudio
                └── engine/
                    ├── engine.md         L6  plans over places, batches, refusals; G12
                    └── cli/
                        ├── cli_frame.md  L7  parser, -C, --profiles-dir, verb registry, the one renderer; G3 new-CLI rows (red)
                        └── verbs/        L8  inspect, host_writes, save_profiles, restore_backups; G9 (CLI), G11
                            └── switch/
                                ├── switch.md             L9  entry point serves the verbs; old CLI modules deleted; G3 retargeted
                                └── strip/
                                    ├── retire_envs_packages.md   L10 environment manager, installers, template generator
                                    ├── retire_docs.md            L10 package, registry and installer docs
                                    └── retire_rest/
                                        ├── retire_host_layer.md  L11 old models, fields, adapters, strategies, backup
                                        ├── retire_registry.md    L11 registry retriever, explorer, package loader; PR4
                                        └── finalize/             L12 release_metadata, user_docs, agent_docs
```

**The strip runs in three levels, because the old modules import each other** (read from the imports on 2026-12-18):

- `hatch/__init__.py` imports the old CLI, `environment_manager`, `package_loader`, `registry_retriever` and `template_generator`; `cli_hatch.py` and `cli/__main__.py` import every old CLI module, and `hatch/cli/__init__.py` re-exports `cli_utils` eagerly; `cli_system` imports `template_generator` and the environment manager.
- `environment_manager` imports `registry_retriever`, `package_loader`, the installers, `python_environment_manager` and `mcp_host_config.models`; the installers import `package_loader`.
- `host_management` imports the environment manager lazily, inside `preview_sync` and `sync_configurations` (their environment sources); nothing imports `registry_explorer`.

So `switch` rewrites `hatch/__init__.py` and `hatch/cli/__init__.py`, then deletes the old CLI modules; then `retire_envs_packages` cuts the environment sync out of `host_management` and the environment stack can go (L10); then nothing imports the registry, the package loader or the old host layer (L11); `finalize` closes on a package with nothing left to remove (L12).

## Module and data layout

The specs name no module path for the new code (R01 names only `hatch/mcp_host_config/jsonc.py`). Chosen so that the old suite runs untouched until the switch, no two sibling leaves share a module, and the entry point `hatch = "hatch.cli:main"` never changes:

| Path | Leaf | Holds |
|---|---|---|
| `hatch/ir/types.py`, `hatch/ir/codec.py` | `canonical_ir` | the IR types, places, plan types, errors; the `Codec` protocol, `Syntax`, `Location` |
| `hatch/ir/template.py`, `move.py`, `write_merge.py`, `planner.py` | one leaf each | the host-independent cornerstones |
| `hatch/files/` (`formats.py`, `jsonc.py`, `batch.py`) | `file_layer` | formats, entries and rest, atomic write, backups and batch records; `jsonc.py` moves here from `hatch/mcp_host_config/` and the old strategies import it from its new place |
| `hatch/profiles/` (`value_syntax.py`, `store.py`) | `value_syntax`, `profile_store` | |
| `hatch/codecs/` (`registry.py`, one module per host) | `codec_registry`, `codecs/*` | |
| `hatch/engine.py` | `engine` | |
| `hatch/cli/frame.py`, `render.py`, `hatch/cli/verbs/*.py` | `cli_frame`, `verbs/*` | new modules beside the old `cli_*.py`; `switch` points `hatch/cli/__main__.py` at `frame` and deletes the old ones |
| `tests/oracle/` | `oracle_harness` | the Lake project and the JSON-lines driver |
| `tests/test_data/codecs/` | `codec_registry`, `codecs/*` | the new fixture registry |

Data on disk: profiles in `~/.hatch/profiles` (R04). Backups go to `~/.hatch/backups/<batch-id>/`, each batch with its record (`batch.json`: argv, start time, and the `Written` list). Today's `~/.hatch/mcp_host_config_backups/` has no batch records, so the new `restore` does not read it; PR4 lists it with the other leftovers, and the README note says it can be deleted.

Placement checks against the dependency signals:

- **Siblings share no file.** The L3 leaves write five new modules. `file_layer` and `write_merge` are siblings because the merge works on names, layouts and entries (W14, A6), and the file layer works on text. The engine joins them at L6.
- **Runtime dependencies are deeper.**
  - `planner` builds its targets from the move's lens (A9, A10).
  - `profile_store` calls `put` (RD: `save = put ∘ redact`).
  - Codecs need `template`'s per-field syntaxes and `file_layer`'s formats.
  - The engine needs everything below it.
- **The CLI verbs** each own one module. `cli_frame` creates the registry and the renderer they plug into, so the four verb leaves do not share a file.
- **The old suite stays green until the switch.** Everything up to `cli/verbs/` adds new packages beside `hatch/mcp_host_config/` and `hatch/cli/`. The switch is the first leaf that removes a command.

## Decision ledger

Every decision of R01–R04, with the leaf that carries it. "Non-goal" means the campaign deliberately does not do it. Ids are the reports' own.

### R01: invariants, strip and execution

| Id | Decision | Leaf |
|---|---|---|
| Inv 1 | Host files are the only truth | `engine` (plans read host files; no Hatch state), `switch` (no command reads `environments.json`) |
| Inv 2 | Profiles are intent only | `profile_store` (no provenance, P7), `engine` |
| Inv 3 | Only codecs know host field names | `codecs/*`; `retire_host_layer` deletes the last other holders (`fields.py`, adapters) |
| Inv 4 | Round-trip law (superseded in form by D7, R03) | `move` (O2), `codec_registry` (G1) |
| Inv 5 | Untargeted entries never altered | `write_merge` (W1, W10b; O3), `file_layer` (G4) |
| Inv 6 | Backup before every mutation, atomic write | `file_layer` (G4) |
| Inv 7 | No silent loss | `move` (P3), `codecs/*` (G1) |
| Inv 8 | Secrets are references by default | `profile_store` (P4, P5, N9; O6, G9) |
| Inv 9 | Scope is an address, not a hierarchy | `canonical_ir` (Address, I8), `codecs/*` (`scopes()`, `locate`) |
| Inv 10 | Extensible by resource kind | `canonical_ir` (`Kind` literal, generic `Codec[S]`), registry keyed by (host, kind) in `codec_registry` |
| F1–F5, D1–D14 | Live bugs and discrepancies of 0.8.3 | fixed by construction in `codecs/*` (each leaf lists the D-rows of its host); D4 (`sse → http` workaround) removed with `retire_host_layer` |
| Strip: delete code | env/package stack, installers, registry, `template_generator`, `cli_env`, `cli_package`, `create`/`validate`, package models | `retire_envs_packages`, `retire_registry` |
| Strip: old host layer | `MCPServerConfig`, `fields.py`, adapters, strategies, `host_management`, `reporting` | `retire_host_layer` |
| Strip: tests | installer/env/registry tests; name-based filtering tests | named per strip leaf (list under "Culled with the strip") |
| Strip: docs | package, registry, installer docs and tutorials; registry sections of `SecurityAndTrust.md`, `LimitsAndKnownIssues.md`; close `__roadmap__/audits/limits_known_issues` | `retire_docs` |
| Strip: on-disk state | probe of leftovers with sizes; README note; Hatch deletes nothing | `retire_registry` (probe step), `finalize` (note) |
| Deps | drop `requests`, `packaging`, `docker`, `jsonschema`, `hatch-validator`; keep `pydantic`, `tomli-w` | `finalize` |
| Metadata | description "Cross agent-system configuration tool" | `finalize` |
| Toolchain | uv, `uv.lock`, dev group, CI on `setup-uv` | `uv_toolchain` (also registers the pytest `confirm` marker and adds Hypothesis to the dev group); `finalize` drops the deprecated `cs-wobble` |
| Release | 0.9.0 by a breaking marker | the `switch` commit carries the breaking footer; `finalize` the README note; five release units, U5 cuts 0.9.0 ("Release units and landing") |
| Execution | per-leaf worktree and `.venv`, ≤4 parallel, cleanup at merge, full suite per milestone | campaign README; every brief; the full suite at the end of each release unit |
| Non-goals | skills/plugins/hooks; snapshot store; migrate; host precedence; security scanning; Hatch-Validator | campaign README "Non-goals" |

### R02: CLI surface

| Id | Decision | Leaf |
|---|---|---|
| 1 | Direction by verb; `apply HOST --to HOSTS` is host-to-host copy | `verbs/host_writes`, `verbs/save_profiles`; G3 |
| 2 | Host ids closed; any other name is a profile; profile named after a host refused | `canonical_ir` (`ProfileRef` never a `HostId`), `profile_store` (N1), `engine` (G12) |
| 3 | `-C, --directory`; reads show user + project + local; writes default to user; a host source means user scope; `project:` printed | `cli_frame` (flag, header), `engine` (default scopes, `HostPattern`), `codecs/*` (`locate` with `project_dir`) |
| 4 | Absence neutral (gray); refuse a scope the host lacks and an address colliding with another scope's file | `engine` (refusals, I6), renderer weights in `cli_frame`; G12 |
| 5 | `unapply` by content (`--force` for differing); `remove` by name | `planner` (V3, V3b, V4, V4b; O4), `verbs/host_writes` |
| 6 | `restore` by time and batch; refuses when the file changed since Hatch wrote it, unless `--force`; infers nothing; prints file, backup time, command | `file_layer` (batch record), `verbs/restore_backups`; G11; per-file hash in the batch record ("The restore check") |
| 7 | `save` merges; `--replace` mirrors; missing profile created | qualified by D18 and RD5; `planner` (V5), `profile_store`, `verbs/save_profiles` |
| 8 | `diff` any two places; `diff dev` against every installed host; markers `+ ~ = · !` | `planner`, `verbs/inspect`; exit codes superseded by D17 |
| 9 | Profiles are plain files in `--profiles-dir` / `$HATCH_PROFILES_DIR` | `profile_store` (resolve), `cli_frame` (flag) |
| 10 | `--kind` absent | `cli_frame` (not added) |
| 11 | `show`/`list` read hosts; `profile show` reads profiles; `show dev` points to `profile show` | `verbs/inspect`, `verbs/save_profiles` |
| Q1 | `HOST:*`, `all:*` | `canonical_ir` (`HostPattern`), `engine` |
| Detection | `all` means every installed host; `hosts` lists them | ported from today's `is_host_available` per strategy into each codec, the loop of `MCPHostRegistry.detect_available_hosts` into `codec_registry` ("Host detection") |
| Q2 | Restore infers nothing | `verbs/restore_backups` |
| Q3 | Local-scope privacy is not Hatch's concern | non-goal (help text describes each scope as its host does) |
| Output 1–7 | Mode in header; one marker column, color on the marker; values in template syntax; grouped by location; tree once; summary line matching the exit code; `NO_COLOR` and pipes; three weights | `cli_frame` (renderer); mocks of R02 as the reference |
| Aliases | `ls`, `cat`, `rm`, `undo`, `del`, `mv` | `cli_frame` (registry), each verb leaf |
| `backups clean` | `--older-than DAYS`, `--keep N`, `--dry-run` | `verbs/restore_backups` |
| `--json` | on `backups list` (help text); other machine outputs as the appendix gives them | each verb leaf, from R02's appendix |
| Effect on IR | Place type; Address with project dir; one plan type; batches record argv | `canonical_ir` |

### R03: the IR

| Id | Decision | Leaf |
|---|---|---|
| D1, T9 | `Stdio | Remote(protocol)`; sse and ws round-trip; ws CC only; `add --url` defaults to http | `canonical_ir`, `codecs/*`, `verbs/host_writes` |
| D2 | A value is a template of parts | `canonical_ir` (`Value`, `Part`), `template` (O1) |
| D3 | Best effort; losses stated; no safe/unsafe split | `move` (P5, P7, P15b; O2), `planner` |
| D4 | Codecs touch the entry only; out-of-entry state not modelled | `codecs/*` (each leaf names its host's out-of-entry state and leaves it alone); non-goal otherwise |
| D5, D10, T2 | OAuth core widened by the shared-concept rule; field list from the companion's Table 1 | `canonical_ir` |
| D6 | Every host-defined key decodes; host-only keys ride in `extensions[host]` | `codecs/*` (Table 2 rows per host), G1 |
| D7 | Projection law | `move` (P1, P4, P4b; O2), G1 |
| D8 | Per-host facts stay out of Lean | `codecs/*` tested by G1 |
| D9, T1 | `protocol: auto`; encoding auto to a host needing a label writes `http`, stated | `canonical_ir`, `codecs/*` (P12) |
| D11, T3 | OpenCode: layouts follow the file; empty file gets native; V1 note | `write_merge` (W6, E1–E3), `codecs/opencode`, `engine` (Location note) |
| D12 | Read-only bundle pass | done in R03; open items carried to codec leaves |
| D13 | EnvRef default the target cannot write: keep ref, drop default, state | `template` (T5, E1, E2; O1) |
| D14, M1 | `DirRef(home)` → `EnvRef(HOME)` (platform variable), else dropped; `DirRef(project)` dropped without a directory variable | `template` (T6, T6b, T6w, E3–E5; O1), `codecs/*` (platform choice) |
| D15 | `args` required; an unprintable argument makes the server Inexpressible | `template` (T15), `move` (P7, P8r) |
| D16 | Broken target entry overwritten (`~`); broken or inexpressible source skipped (`!`) | `planner` (R4, R5, R13, R7b; O4) |
| D17, D21 | diff exit = set relation: 0, 1, 3, 4, 5; 2 error; a shared name is overlap | `planner` (X1, X1b, X1c; O4), `verbs/inspect`; G3 |
| D18, M5, M6 | One move rule: source wins, unset keeps the target, transport change drops; `--replace` copies; save merges at concept level | `move` (P24–P27b, P25b, P25c, P24e; O2), `planner` (V2c, V5, V5c; O4) |
| M7 / V2d | `apply --replace` removes no other entry | `planner` (O4), `verbs/host_writes` |
| D19, M2 | New entry's layout from the entries left after removals; mixed gets the default | `write_merge` (W6, W6b, W6c, W11f, E5; O3) |
| D20, I4 | Sorted by name; new entries appended in name order; existing never move | `write_merge` (W3, W5, W5b, W5c, E6; O3), `profile_store` (N4) |
| D22 | `OAuth.enterprise_managed`; IR field wins over a conflicting bag value, stated; meaning confirmed per leaf | `canonical_ir`; probe step in `codecs/vscode`, `codecs/kiro`, `codecs/codex` |
| I1 | `ScopeName` closed: user, project, local | `canonical_ir` |
| I2, T10 | Timeouts in whole ms; others to the bag; defaults never materialised; GE `timeout` ⇔ `tool_ms`; OC `timeout.catalog` to the bag | `canonical_ir`, `codecs/*` |
| I3 | Tool lists sorted and de-duplicated | `canonical_ir` (validators) |
| I5, T7 | A literal the target would expand and cannot escape is a stated loss; an uncarried part drops the value | `template` (T4, T4b, T7; O1) |
| I6, T11 | Collision = same file and table pointer; CC project and Copilot project share `.mcp.json` | `engine` (G12), `codecs/claude_code`, `codecs/copilot` |
| I7, T8 | Codex `approve` ⇔ `auto_approve`; GE `trust` ⇔ AllTools | `codecs/codex`, `codecs/gemini` |
| I8, T6 | An Address names one file; `locate` returns the file the host's CLI writes, with notes | `codecs/*`, `engine` |
| I9, T4, M4 | Names through `native_name`; collisions skip the colliding entries | `planner` (R11, R11b, R11c, R17; O4), `codecs/mistral_vibe`, `codecs/codex` |
| I10, T12 | `copilot` host; `vscode` keeps legacy format | `canonical_ir`, `codecs/copilot`, `codecs/vscode` |
| T5 | Codecs built per platform | `codec_registry`, `codecs/*` |
| M3 | Batch naming one entry twice, or a file holding one name twice, refused for that file | `write_merge` (W8, W9; O3) |
| F1 | Spelling free; observed through decode | G1 compares after decode |
| A1 | Defaults stored as absent | `canonical_ir` (normalising validators) |
| A2 | A host carries what it carries unchanged | G1 per host (an A2 failure shows as a non-idempotent round trip) |
| A3 | Per-field printer and parser read back every carried value; parser returns only carried values | G1 per host and field |
| A4 | Carriage depends on host and field only | `template` (Syntax per field) |
| A5, P23b | Carriage depends on value and transport; other dependencies (Codex, Vibe OAuth) applied by the target's encode and stated | `move`, `codecs/codex`, `codecs/mistral_vibe` |
| Error model | `Undecodable`, `Inexpressible`, `Refusal`, `Failed` are values; one host failing never aborts others; unknown host, scope or profile fails before any file | `canonical_ir`, `engine` |
| Plan types | `EntryPlan` with `changed` and `losses`; `Applied`; `Batch`, with a per-file `Written(path, backup, sha256)` list (PI, 2026-12-18) | `canonical_ir`, `engine` |
| Future kinds | New kind adds a spec type, codecs, maybe a Layout | `canonical_ir` (generic over `S`); non-goal to build one |
| Open: codec leaves | unknown-key handling; LM `timeout`; CC `timeout` minimum and comments; Cursor remote types and comments; Kiro interpolation; Codex bad entry and defaults; OC V2 invalid entry; D22 meanings; four candidate shared concepts | probe step of each codec leaf; a shared-concept finding becomes an observation report pooled under one reminder ("Shared-concept observations") |
| Limits recorded | args all-or-nothing; no A3 instance for CC `args`; per-host `THost` from the companion | G1 rows for CC `args` (defaults and `$` in literals); `codecs/*` |

### R04: the profile format

| Id | Decision | Leaf |
|---|---|---|
| P1 | TOML, one file per profile, `tomllib` and `tomli-w` | `profile_store` |
| P2, VD1–VD4 | One template string per value; canonical printer; strict escapes; empty names rejected | `value_syntax` (O5) |
| P3, N11 | Bare name in the profiles directory; a path (`/` or `.toml`) is a place for `diff`, `apply`, `unapply`, `add`, `remove`, `save --as`, `profile show`; relative to `-C`; `profile list/delete/rename` manage the directory only | `profile_store` (`resolve`), `engine`, `verbs/*`; G12 |
| P4, RD3, RD4 | Plain save refuses new literal secrets, names them, writes nothing; `--redact` and `--keep-secrets` exclusive; held literals pass; references stick in every mode | `profile_store` (O6), `verbs/save_profiles` (G9) |
| P5 | `save = put ∘ redact` | `profile_store` (O6) |
| RD5 | `save --replace` copies the redacted entry; references stick; `diff HOST PROFILE` still shows `~` there | `profile_store` (O6), `verbs/save_profiles` (help text qualifies R02's `--replace`) |
| P6 | Defaults absent; hand-written default accepted, dropped on load, noted | `profile_store` (load), `verbs/save_profiles` (note) |
| P7 | No provenance | `profile_store` |
| P8 | Lean for value syntax and redaction; TOML tested | O5, O6, G7 |
| N1 | Name rule `[a-z0-9][a-z0-9_-]{0,63}`; host id and `all` refused | `profile_store`; G12 |
| N2 | `schema = 1` required; higher refused; older upgraded on read | `profile_store`; G8 |
| N3 | Entry shape (flattened, transport by key, snake_case, bag under `extensions.<host>`) | `profile_store`; G7 |
| N4 | Canonical bytes; mappings sorted; no write when bytes equal | `profile_store`; G7 |
| N5 | Unknown key outside a bag is a load error naming file and key | `profile_store`; G8 |
| N6 | A null in a bag drops the innermost table key, stated | `profile_store`; G7 row |
| N7 | Profile writes backed up, atomic, in the same batch; new files 0600 | `file_layer` (batch), `engine`, G11 (restore covers profiles) |
| N8 | Comments lost on rewrite, stated | `verbs/save_profiles` |
| N9, RD1 | Secret places, literal-ness, derived names, collisions refuse, `args`/`url` warn, `add --to PROFILE` stores | `profile_store` (detection), G9 |
| N10, RD2 | Hatch never resolves references; a host without reference syntax drops the value, stated | `template`, `codecs/claude_desktop`, `codecs/lmstudio` |
| Inv 1–6 | `load(dump(p)) = p`; `dump(load(b)) = b`; no default once written; no new literal; save twice is once; no value in output | G7, O6, G9 |
| Error model | load error, refusal, stated loss, note | `profile_store`, `verbs/save_profiles` |
| Open items | `--resolve-env`; GUI-launched hosts' environment; secret name list extensions; `headers_helper`/`env_file` not secret places | non-goals (PI, 2026-12-18) |

## Test design

Following `designing-tests` (software). A guard states a behavior a consumer relies on and is written before the code. A confirm checks one step and is culled. A probe answers a question that feeds a decision.

### Guards

Fourteen. v0 had eighteen; four turned out to add no failure of their own and were merged:

| Merged | Into | Why it adds no failure of its own |
|---|---|---|
| G2 (losses stated truthfully, R01) | G1 | Run over every target host, the source host among them, the projection law checks the stated losses and, on the source host, the round trip. One test sees both. |
| G6 (per-field printer and parser, A3) | G1 | G1's generated specs pass every carried value through each field's printer and parser, so a missed escape or a misread default breaks the law. Its fixture inputs cover native strings the printer never writes, which is where a parser returning an uncarried value shows. |
| G5 (apply twice writes nothing, R01) | O3, G4, G3 | "Writing a batch twice changes nothing" and "a no-op writes nothing" are WriteMerge lines (O3); no backup on an unchanged file is a G4 row; the wiring through the engine is a G3 row. |
| G10 (diff exit codes) | O4, G3 | The relation and its code are Plan's X1 (O4). What remains is the CLI handing the code to the shell: one G3 row per code. |

Close but not supersets: G7 and O5 (the TOML layer, against the strings inside it); G9 and O6 (secret detection, derived names and collisions are per-key facts the Redaction model takes as given, its line on N9, and only the decision rule is proved); G4 and O3 (bytes and the rest of the file, against entries); G1 and O1 (G1 checks that a codec is consistent with itself; O1 checks that the shared template logic is the right one, so a consistently wrong carry passes G1 and fails O1).

| Id | Behavior | Consumer → scope | Wrong implementation that turns it red | Written in |
|---|---|---|---|---|
| G1 | The projection law, per host: for every spec, `encode` states as losses exactly the concepts where the spec and its read-back differ, and an entry decoded from the host reads back unchanged, bag keys included (P3, P6, P15a, A2, A3; F1: compared after decode) | the user's host files and every move between hosts → integration through the codec registry; one test parameterized over hosts, with two input sources: real-shaped fixtures (file shapes, native spellings) and generated specs (references, defaults, `$`, `}`, `:`) | a codec that renames, drops or reshapes a field (F3-class); a shared concept dropped silently (F1-class); a loss stated that does not happen; a missed escape (`\${` on Augment, `$$` cases); a parser reading `${X:-d}` as a name `X:-d`; CC `args` with defaults and `$` in literals (R03 limit) | `codec_registry` (rows red), `codecs/*` (rows green) |
| G3 | The user's end-to-end workflow over real files: copying servers from one host to another produces the expected target file; running the same copy again writes nothing and takes no backup; `diff` then exits 0 or 1; `diff` exits with the set relation (0, 1, 3, 4, 5) and 2 on error; piped output carries no color | the inception-era host-to-host copy, and scripts → CLI integration; one parameterized test whose copy rows survive the switch | a regression of host-to-host copy across the switch and strip; an engine that rewrites or backs up on a no-op; a CLI mapping any difference to 1, or an error to 1 | `host_copy_guard` (copy rows, old command), `cli_frame` (new-CLI rows, red), `verbs/*` (green), `switch` (copy rows retargeted to `apply A --to B`) |
| G4 | Every write takes a backup first, changes only the targeted entries, keeps the rest of the file (comments, unknown keys, undecodable entries), and never writes a file it could not parse; a write that changes nothing touches no file and takes no backup | the user's host files → integration over the file layer, parameterized over formats (JSON, JSONC, TOML tables, TOML arrays) | F2, F5, D6-class data loss; a JSONC rewrite dropping comments outside the table; writing over a file that fails to parse; a backup taken on a no-op | `file_layer` |
| O1 | `Value` normal form and carriage into a field agree with `Template.model` | every codec → unit, differential against the model | Template's excluded implementations: no literal merge; checking literals before merging; writing literals the field expands; pinning `${userHome}` | `template` |
| O2 | Losses, blocking and the moves `put`/`transfer` agree with `Projection.model` | every verb that writes → unit, differential | Projection's excluded implementations: no loss stated; refusing every lossy server; required concepts only; target wins; copy in merge mode; unset overwrites; keeping the target's transport at a cost (witnessed only by a host whose carriage depends on the transport); keeping the target's values across a transport change | `move` |
| O3 | Merging a batch into entries agrees with `WriteMerge.model` | every write → unit, differential | WriteMerge's excluded implementations: replace by remove and append; rewrite in the default layout; unparseable as empty; dropping non-entry keys; layout before removals; batch order; always writing | `write_merge` |
| O4 | Relations, actions and the diff exit code agree with `Plan.model` | diff, dry-run, prompt and result → unit, differential | Plan's excluded implementations: raw left side; skipping a broken target; unapply by name; save that copies; exit 1 on any difference; a shared name counted disjoint; dropping a name the target cannot hold | `planner` |
| O5 | Printing and parsing profile template strings agree with `ValueSyntax.model` | profile files in git, `--env` on the CLI, `show` and `diff` output → unit, differential | ValueSyntax's excluded implementations: escaping `$` only before `{`; reading `$VAR`; unescaped `}` or `:`; escaping more than needed; lenient `$` | `value_syntax` |
| O6 | Save outcomes (refuse, redact, keep, stick, `--replace`) agree with `Redaction.model` | everyone whose profile goes to git → unit, differential | Redaction's excluded implementations: references not sticking; refusing held literals; `--redact` dropping the secret; plain save writing it; `--redact` rewriting held literals; `--replace` copying unredacted | `profile_store` |
| G7 | A profile Hatch writes reads back as the same profile, and a Hatch-written file is rewritten byte for byte (R04 invariants 1–3, N3, N4, N6) | profiles in git and dotfiles → unit over the TOML layer, generated profiles plus the R04 worked example | unsorted mappings (git churn), defaults written, `allow = []` lost, the null rule applied to the wrong key, `OAuth()` lost | `profile_store` |
| G8 | Loading a malformed profile fails with the file, the TOML key path and the reason, and nothing is written (R04 error model, N2, N5) | a user hand-editing a profile → unit, parameterized over the error classes | a lenient loader that ignores an unknown key, accepts `schema = 2`, both `command` and `url`, a date in a bag, or returns a partial profile | `profile_store` |
| G9 | A literal secret never reaches a profile or Hatch's output unasked: plain `save` exits 2, names places only, leaves the file untouched; detection and derived names follow N9; colliding names refuse | everyone saving from a host → unit for detection rows (`profile_store`), CLI integration for the refusal (`verbs/save_profiles`) | a value echoed in the refusal; `Bearer` scheme treated as a secret; a default's secret missed; a collision silently overwriting | `profile_store`, `verbs/save_profiles` |
| G11 | `restore --batch ID` puts every file one command wrote back as it was, profiles included (N7), and stops a file whose hash differs from the one recorded when Hatch wrote it, unless `--force`, restoring the others and exiting 1 (R02's mock); batches are written through the engine, so G11 needs no sibling verb | a user undoing a mistake → CLI integration | restoring only the last file; skipping profile files; overwriting a file edited by hand after the write | `verbs/restore_backups` |
| G12 | Places resolve as R02 and N11 say: host ids closed, `HOST:SCOPE`, `HOST:*`, `all:*`, profile names (N1), paths relative to `-C`; a missing scope, a colliding address (I6) and a profile named after a host are refused before any file is touched | every verb → integration through the engine, parameterized over the place classes | a path resolved against the shell's directory under `-C`; `cursor:project` from `~` writing the user file; `save --as cursor` accepted | `engine` |

**Distinct failures.** Each O guard covers one module, against its model. G1 is the only guard on the per-host printers, parsers and stated losses. G4 is the only one that sees bytes outside the entries. G3 is the only one through the CLI and real files, so it alone catches wiring: a reformatting write, a backup on a no-op, an exit code lost on the way to the shell. G7 covers the TOML layer and O5 only the strings inside it. G8 is the only guard on rejection, G9 the only one on detection and on what the refusal prints, G11 the only one on restore, G12 the only one on resolving places.

**Seen failing.** Each O guard is seen red by injecting each wrong implementation its cornerstone excludes, one at a time. Those are the plausible bugs the Lean names, so each guard's mutation check is already written. Each G guard is seen red against today's code where the bug exists (G1 on a Codex `args` row, G4 on an unparseable file), or under an injected bug otherwise.

### Probes

| Probe | Question | Decision it feeds | Where |
|---|---|---|---|
| PR0 | Does `uv.lock` go stale when the release job bumps the version in `pyproject.toml` (the lock records the project's own version, and `.releaserc.json` commits only `CHANGELOG.md` and `pyproject.toml`)? Does `uv sync --frozen` then fail in CI? | Whether the release job must also commit `uv.lock`, or the lock tolerates the bump | step 1 of `uv_toolchain` |
| PR1 | Can each frozen model be built into an executable that reads cases as JSON lines and answers them? What does that need: a concrete universe instance for Projection and Plan, a build time, a footprint? | The harness design (one Lake project `tests/oracle/` requiring the frozen projects by path, so no frozen file changes), and how the O guards skip when `lake` is absent | `oracle_probe` (L1) |
| PR2 | For this host, what do its open items in the companion answer to, on the installed version or the docs, and for VS, KI and CX what does `enterprise_managed` mean? | Implement the behavior, or leave it out of the codec and record why; D22 holds or the key moves back to the bag | step 1 of each codec leaf |
| PR3 | Does the PI's real file for this host decode, and which layout, dialect and bag keys does it hold? Read-only, on a temporary copy; only key shapes are recorded, never values | The G1 fixture rows for this host | step 1 of each codec leaf |
| PR4 | Which leftovers of the package system are on disk (registry cache, `environments.json`, Hatch-created conda environments, the old `mcp_host_config_backups`), and how large are they? | The README cleanup note; Hatch deletes nothing | `retire_registry` |
| PR5 | Which tests of the current suite exercise only the code a strip leaf deletes? | The cull list of that leaf | first step of each strip leaf |

### Trust boundaries and fixtures

- **Host formats are the seam.** Every fixture is real-shaped and cites the source it was taken from in the companion's citation form. No fixture is generated by the code under test. The current fixture registry (`tests/test_data/mcp_adapters/host_registry.py`) serves the old adapters until `retire_host_layer`. The new registry lives beside it, in `tests/test_data/codecs/`.
- **The models are the oracle for the host-independent logic.** No expected values are written by hand for O1–O6. The generators are biased toward each intent form's Q1 and Q3 classes and toward the excluded implementations.
- **The real home directory is never touched.** Tests use a temporary `HOME` and temporary XDG directories, as today.
- **Real host files are read once, read-only, by PR3**, and only their key shapes enter the repository.
- **Generators** are Hypothesis strategies, in the dev dependency group only; they shrink a failing case before it is replayed on the model.

### Test files

- Guards live in `tests/guards/test_g<n>_*.py`, O guards in `tests/oracle/test_o<n>_*.py`; fixtures for G guards in `tests/test_data/guards/`, for G1 in `tests/test_data/codecs/`; shared Hypothesis strategies in `tests/strategies.py`.
- A guard is committed before its code, marked `xfail(strict=True)`; the leaf's check runs it with `--runxfail` (expected: FAIL), and the commit that makes it pass removes the marker. The suite stays green at every cycle merge while the red state is still recorded.
- Rows that sibling leaves turn green one by one (G1 per codec, G3 per verb, G9 and G11 through the CLI) compute their marker at collection from whether the codec module or the verb exists, so no sibling edits a guard file.
- The oracle instance carries hosts as `THost`s (transport labelling and a carriage that may depend on the transport) and runs the plan on `Target.ofHosts`, as the models do; the Python `transfer`, `put`, `Target` and `save` take the source host the same way, so the mutants that need a transport-dependent host or a source-aware merge (`resTrOld`, `keepAcross`, `exactSave`, a merge that ignores the source) can turn O2, O4 and O6 red.
- A guard file imports the module it guards inside the test, never at the top, so a guard committed before its module is an expected failure, not a collection error. A verb's rows look its module up with `importlib.util.find_spec`; `cli_frame` holds the static verb table, and a verb leaf adds only its module.
- Probe reports go under `__reports__/foundation_rework/`, numbered by level; sibling leaves leave that folder's README to the level's merge.

### Confirms

Confirms are not listed in the leaves. Implementers write them while building, mark them `@pytest.mark.confirm` (a marker registered in `pyproject.toml` by `uv_toolchain`), and delete or promote them before the leaf closes. New tests are plain pytest: Wobble is deprecated, so its decorators are not used in new code, and `cs-wobble` leaves the dev group in `finalize`, once the strip has deleted the last test that imports it. A leaf's done-check is mechanical: `grep -r "mark.confirm" tests/` finds nothing the leaf added.

### Deliberately not tested

- **Host runtime precedence**, and how hosts parse their own files: not Hatch's job (R01).
- **Rendering layout:** colors, alignment, the exact words. These are reviewed by the PI against R02's mocks. A snapshot accepted without reading would guard nothing. What scripts rely on is guarded: exit codes and the absence of color when output is piped (G3 rows).
- **Per-host `THost` facts beyond what G1 exercises:** R03 records that they are not proved. A codec that declares the wrong syntax for a field is consistent with itself and passes G1; the companion's citations and PR2 are what stand against it.
- **Lazy imports for `hatch --help`** and no network after the strip: confirms in `cli_frame` and `retire_registry`. Nobody's behavior is hurt if `--help` imports a codec.
- **Future resource kinds.**

### Culled with the strip

| Leaf | Tests removed (PR5 confirms each list) |
|---|---|
| `switch` | `tests/integration/cli/test_cli_reporter_integration.py`, `test_mcp_sync_detailed.py`; `tests/regression/cli/*` (old reporter); `tests/test_cli_version.py` if it imports the old CLI |
| `retire_host_layer` | `tests/regression/mcp/test_field_filtering*.py`, `test_claude_transport_serialization.py`, `test_validation_bugs.py`; `tests/integration/mcp/*`; `tests/unit/mcp/*`; `tests/test_data/mcp_adapters/` |
| `retire_envs_packages` | `test_env_manip.py`, `test_python_environment_manager.py`, the `test_*installer*.py` files, `test_dependency_orchestrator_consent.py`, `test_non_tty_integration.py`, `run_environment_tests.py`, `tests/test_data/packages/`; `test_registry.py` and `test_online_package_loader.py` (they import the installers and the environment manager) |
| `retire_registry` | `test_registry_retriever.py` |

Done-criteria for the campaign: every guard was seen red before green; no `confirm` marker is left; every probe's answer is recorded in its leaf, and its test is deleted; the suite is smaller than the 683 tests it started with.

## Release units and landing

umbod's `finish-cycle` merges `topic/foundation-rework` into the PI working branch (`main`, the default) with `--no-ff` at every cycle, and pushes nothing. Hatch releases on every push to `main` (semantic-release; `feat` and `refactor` give a patch, a breaking footer a minor). The cycle merge is therefore not the release boundary: the push of `main` is. The roadmap is cut so that every push lands a shippable state through the lane writing-release requires for a campaign, a Reviewed PR.

| Unit | Levels | Leaves | What users get | Release |
|---|---|---|---|---|
| U1 toolchain | L1 | `uv_toolchain`, `oracle_probe` | nothing; uv for contributors, CI on `setup-uv` | none expected; its own unit because it changes CI and release machinery, which writing-release always reviews, and a broken release job must surface before code depends on it |
| U2 core | L2–L4 | `canonical_ir`, `oracle_harness`, `host_copy_guard`, `core/*`, `build/{planner, profile_store, codec_registry}` | an inert package beside the old one | patch |
| U3 codecs | L5 | the 12 codecs | inert | patch |
| U4 new CLI beside | L6–L8 | `engine`, `cli_frame`, `verbs/*` | inert: the entry point still serves the old commands | patch |
| U5 0.9.0 | L9–L12 | `switch`, `strip/*`, `finalize/*` | the new CLI and the stripped package | minor, 0.9.0, from the breaking footer on the `switch` commit |

Each unit ends where the full suite is green and the package is shippable. U2–U4 add code the entry point does not reach, so their patch releases change nothing for users and exercise the build and publish path early, while the change is small. The breaking change, the strip and the docs ship together in U5, so 0.9.0 is the first version with the new CLI and no half-stripped release exists. Each unit is a milestone in the roadmap: the campaign README lists the units with their levels, and each level's README says which unit it belongs to.

**Landing procedure** (written into the campaign README for the coordinator):

1. **During a unit, nobody pushes `main`.** A push would release a partial unit through the Direct lane. The PI's own reports and notes made meanwhile stay on the local `main` and land with the unit, a heavier lane than they need, which writing-release allows. An urgent fix branches from `CrackingShells/main` and lands through its own PR.
2. **Closing a unit.** The cycle that finishes a unit's last leaf runs the full suite and the unit's success gates, prepares the landing, then asks a hard question (`umbod ask --hard`, "land U<n>?", naming the PR). The cycle ends `blocked-on-questions`, so the topic waits for the PI under either review cadence.
3. **Preparing the landing.** Sync the local `main` with `CrackingShells/main`: a fast-forward is expected, since only the release job's bump commits move it; if a fix landed, merge it in. Do not rebase: a rebase rewrites the cycle merge commits that umbod's tags and snapshot refs hang from. Push the local `main` to `land/foundation-rework/<unit>` and open a PR titled `merge(foundation-rework): land <unit>`. The `merge` type releases nothing of its own (Hatch's #57 precedent); the body carries the why, the unit's gates and its guards. The coordinator pushes the landing branch and opens the PR only if the PI's INTENT authorizes it; otherwise the PI does.
4. **The PI reviews and merges** with a merge commit, never a squash.
5. **After the merge,** the PI runs `git pull --ff-only` on `main`, which brings in the merge commit and the release job's bump commit. The PI deletes the landing branch, answers the question and runs `umbod ack`. The next `begin-cycle` merges `main` into the topic, bump included.

**One deviation from writing-release, and why.** Its "rebase before merge" becomes "merge-sync before landing" (step 3). The rebase exists so that CI's verdict describes what `main` will contain. The landing branch already contains `CrackingShells/main`, so the verdict holds, and umbod's history stays intact.

## Host detection

Hatch already does this. `MCPHostRegistry.detect_available_hosts` (`hatch/mcp_host_config/host_management.py`) loops over the strategies and keeps those whose `is_host_available()` is true. Each strategy checks a directory or file:

- `~/.claude.json` (Claude Code);
- `~/.cursor`, `~/.kiro/settings`, `~/.gemini`, `~/.codex`, `~/.augment`;
- the parent of the config path (Claude Desktop, LM Studio, Mistral Vibe);
- VS Code's user directory, and either of OpenCode's two config parents.

The rework reuses these checks. Each codec leaf ports its host's check verbatim as `Codec.is_available()`, per platform (T5). `codec_registry` takes over the loop. `copilot`, which has no strategy, writes its check from its section of the companion. One change: the loop's bare `except Exception: continue` becomes "not available", with the reason kept as a note that `hosts` can show, because errors are values (R03). No Lean is touched: no cornerstone mentions detection.

## Shared-concept observations

A codec leaf may find that two hosts mean the same thing by a key that the IR keeps in their bags. That covers R03's four candidate shared concepts and any new one. The leaf keeps the bag key, so the types do not change in a leaf. It writes an `observation` report (writing-reports) under `__reports__/foundation_rework/`, citing both hosts' sources in the companion's citation form. It then adds the report's path to one pooled reminder, **"Hatch IR: shared-concept candidates"** (list Hatch), following the scheduling-work reminder contract. That reminder is created once, when the roadmap is acked, already holding R03's four candidates. Promoting a candidate to an IR field is a type change: an amendment with the PI after U3, not a decision for a leaf.

## PI answers to v0 (2026-12-18)

| # | Question | Answer |
|---|---|---|
| Q1 | Host detection | Reuse today's per-host checks ("Host detection") |
| Q2 | The batch record `restore` needs | A hash per written file ("The restore check") |
| Q3 | Where the O guards run | Skipped in CI with a stated reason; run locally and at the end of each unit |
| Q4 | Integration branch | Not a branch merged once: umbod's cycles stay intact and the roadmap is cut into release units that land by Reviewed PR ("Release units and landing") |
| Q5 | Generators | Hypothesis, dev group only (left to me) |
| Q6 | Candidate shared concepts | Observation reports pooled under one reminder ("Shared-concept observations") |
| Q7 | R04's open items | Out of the campaign; listed as non-goals |

## The restore check

What is settled:

- R02 decision 6 says that if something else changed a file since Hatch wrote it, `restore` shows the difference and stops unless `--force`.
- R02 question 2 settled that restore infers nothing and that Hatch keeps no memento history.
- R03's `Batch(id, argv, started_at)` is the record a batch already needs, so that restore can print the command that wrote each file.

What is not settled is how Hatch knows that a file changed. Today's `restore_backup` (`hatch/mcp_host_config/backup.py`) checks nothing: it copies the backup over the file atomically.

The difficulty is that a backup holds the file as it was before Hatch wrote it, not the bytes Hatch wrote. Every mechanism therefore records one value per written file at write time:

| Mechanism | Records | Gets wrong |
|---|---|---|
| Content hash | per file in the batch record: path, backup path, hash of the bytes written | nothing that matters; an outside edit that restores the exact bytes Hatch wrote passes, which is harmless |
| Modification time | per file: the mtime right after the write | `touch`, sync tools and editors that rewrite without changing content give false stops; tools that restore mtime and coarse filesystem clocks give false passes |
| No check | nothing | drops R02 decision 6: restore silently overwrites a hand edit made after Hatch's write |

**Decided with the PI: the hash.** It adds one field per file to a record that must exist anyway, and the "difference" restore shows is the one between the current file and the backup, which needs no stored after-image. Type change to R03, carried by `canonical_ir`: `Batch(id, argv, started_at, files)`, with `files` a tuple of `Written(path, backup, sha256)`, one per file the batch wrote, profiles included (N7). `file_layer` fills it at each atomic write; `verbs/restore_backups` compares the current file's hash before overwriting and stops on a difference unless `--force` (G11).

## Next

1. Write the roadmap with `dirtree-rdm`. The campaign README carries the execution rules, the non-goals, the release units and the landing procedure. Kiro is written in full as the exemplar codec leaf; the other eleven follow its pattern, each citing its section of the companion.
2. Run `dirtree-rdm validate`, then one read-only reviewer pass that checks this ledger against the leaves.
3. Get the PI's ack. Then create the pooled reminder, and set up umbod (it waits on umbod's crates.io release).
