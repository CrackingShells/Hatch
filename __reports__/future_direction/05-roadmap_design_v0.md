# Roadmap design v0: from the accepted specs to the leaves

Status: draft for the PI's review, 2026-12-18. Type: architecture (pre-roadmap). Written before any roadmap node exists, so the tree, the decision ledger and the test design can be reviewed in one place. Builds on R01 ([`01-foundation_rework_architecture_v1.md`](01-foundation_rework_architecture_v1.md)), R02 ([`02-cli_surface_study_v1.md`](02-cli_surface_study_v1.md)), R03 ([`03-ir_spec_v0.md`](03-ir_spec_v0.md), companion [`03-ir_spec_v0_host_facts.md`](03-ir_spec_v0_host_facts.md)) and R04 ([`04-profile_format_v0.md`](04-profile_format_v0.md)), and on the six frozen Lean projects under `__design__/ir_spec/` and `__design__/profile_format/`.

## Executive summary

- **Problem.** R01 sketched the roadmap's tree before the IR and the profile format existed. Those two sittings took about 120 decisions (D1–D22, M1–M7, I1–I10, T1–T12, A1–A5, F1, P1–P8, N1–N11, VD1–VD4, RD1–RD5) and froze six Lean models. A leaf that misses one of them builds the wrong thing, and nothing downstream would notice. R01's tree also predates the CLI study's verbs, so its `cutover`, `ledger` and `scopes` steps no longer match the work.
- **Result.** A revised tree of 11 levels, in which every host-independent cornerstone gets its own leaf whose guard is a differential test against that cornerstone's Lean model. Every decision of R01–R04 is mapped below to the leaf that implements it, or to an explicit non-goal. The test design names 18 guards (G1–G12 and O1–O6), each with its consumer, its scope and the wrong implementation that turns it red. For the six model-checked guards, the wrong implementations the Lean already excludes become the injected bugs that prove the guard can fail.
- **Delta from R01's tree.** Copilot is the twelfth codec (I10). The scopes milestone dissolves into the codec leaves, because `scopes()` and `locate()` are codec methods (T6). The ledger leaf disappears, because the new CLI never touches the environment manager and the old CLI is deleted whole. "Cutover" becomes "build beside, then switch". An oracle harness and its probe come first.
- **Open for the PI.** Seven questions, at the end: host detection for `all` and `hosts`, the batch record that `restore` needs, where the model-checked tests run, the integration branch, a dev dependency for generators, the policy for candidate shared concepts, and what stays out of the campaign.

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
| `strip/` with three leaves | four: `retire_host_layer` added | The old IR, adapters and strategies (`models.py`, `fields.py`, `adapters/`, `strategies.py`, `host_management.py`, `reporting.py`) die after the switch |

## The tree

Depth is order: siblings run in parallel, and a deeper level starts only when the level above is done.

```
foundation-rework/
├── uv_toolchain.md                       L1  uv.lock, dev group, CI on setup-uv, dev docs; mamba refs out
├── oracle_probe.md                       L1  PROBE: can each frozen model run as an oracle?
└── ir/
    ├── canonical_ir.md                   L2  IR types, places, codec protocol, plan, applied, batch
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
            ├── codec_registry.md         L4  lazy registry, fixture registry, G1, G2, G6 (rows red)
            └── codecs/                   L5  12 leaves, at most 4 at once; Kiro written first as the exemplar
                │   claude_code  claude_desktop  vscode  copilot  cursor  kiro
                │   gemini  codex  mistral_vibe  opencode  augment  lmstudio
                └── engine/
                    ├── engine.md         L6  plans over places, batches, refusals; G5, G12
                    └── cli/
                        ├── cli_frame.md  L7  parser, -C, --profiles-dir, verb registry, the one renderer; G10
                        └── verbs/        L8  inspect, host_writes, save_profiles, restore_backups; G9 (CLI), G11
                            └── switch/
                                ├── switch.md             L9  entry point serves the verbs; old commands out of the parser; G3 retargeted
                                └── strip/                L10
                                    ├── retire_host_layer.md
                                    ├── retire_envs_packages/
                                    ├── retire_registry/
                                    ├── retire_docs.md
                                    └── finalize/         L11 deps, description, README note, user docs,
                                                              CLI manuals v1, adding-mcp-hosts skill, release readiness
```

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
| Inv 4 | Round-trip law (superseded in form by D7, R03) | `move` (O2), `codec_registry` (G1, G2) |
| Inv 5 | Untargeted entries never altered | `write_merge` (W1, W10b; O3), `file_layer` (G4) |
| Inv 6 | Backup before every mutation, atomic write | `file_layer` (G4) |
| Inv 7 | No silent loss | `move` (P3), `codecs/*` (G2) |
| Inv 8 | Secrets are references by default | `profile_store` (P4, P5, N9; O6, G9) |
| Inv 9 | Scope is an address, not a hierarchy | `canonical_ir` (Address, I8), `codecs/*` (`scopes()`, `locate`) |
| Inv 10 | Extensible by resource kind | `canonical_ir` (`Kind` literal, generic `Codec[S]`), registry keyed by (host, kind) in `codec_registry` |
| F2, F3, F5, D1–D14 | Live bugs and discrepancies of 0.8.3 | fixed by construction in `codecs/*` (each leaf lists the D-rows of its host); D4 (`sse → http` workaround) removed with `retire_host_layer` |
| Strip: delete code | env/package stack, installers, registry, `template_generator`, `cli_env`, `cli_package`, `create`/`validate`, package models | `retire_envs_packages/`, `retire_registry/` |
| Strip: old host layer | `MCPServerConfig`, `fields.py`, adapters, strategies, `host_management`, `reporting` | `retire_host_layer` |
| Strip: tests | installer/env/registry tests; name-based filtering tests | named per strip leaf (list under "Culled with the strip") |
| Strip: docs | package, registry, installer docs and tutorials; registry sections of `SecurityAndTrust.md`, `LimitsAndKnownIssues.md`; close `__roadmap__/audits/limits_known_issues` | `retire_docs` |
| Strip: on-disk state | probe of leftovers with sizes; README note; Hatch deletes nothing | `retire_registry/` (probe step), `finalize` (note) |
| Deps | drop `requests`, `packaging`, `docker`, `jsonschema`, `hatch-validator`; keep `pydantic`, `tomli-w` | `finalize` |
| Metadata | description "Cross agent-system configuration tool" | `finalize` |
| Toolchain | uv, `uv.lock`, dev group, CI on `setup-uv` | `uv_toolchain` (also registers the pytest `confirm` marker); `finalize` drops the deprecated `cs-wobble` |
| Release | 0.9.0 by a breaking marker; one release | `finalize` (breaking footer and README note); integration branch, question Q4 |
| Execution | per-leaf worktree and `.venv`, ≤4 parallel, cleanup at merge, full suite per milestone | campaign README; every brief |
| Non-goals | skills/plugins/hooks; snapshot store; migrate; host precedence; security scanning; Hatch-Validator | campaign README "Non-goals" |

### R02: CLI surface

| Id | Decision | Leaf |
|---|---|---|
| 1 | Direction by verb; `apply HOST --to HOSTS` is host-to-host copy | `verbs/host_writes`, `verbs/save_profiles`; G3 |
| 2 | Host ids closed; any other name is a profile; profile named after a host refused | `canonical_ir` (`ProfileRef` never a `HostId`), `profile_store` (N1), `engine` (G12) |
| 3 | `-C, --directory`; reads show user + project + local; writes default to user; a host source means user scope; `project:` printed | `cli_frame` (flag, header), `engine` (default scopes, `HostPattern`), `codecs/*` (`locate` with `project_dir`) |
| 4 | Absence neutral (gray); refuse a scope the host lacks and an address colliding with another scope's file | `engine` (refusals, I6), renderer weights in `cli_frame`; G12 |
| 5 | `unapply` by content (`--force` for differing); `remove` by name | `planner` (V3, V3b, V4, V4b; O4), `verbs/host_writes` |
| 6 | `restore` by time and batch; refuses when the file changed since Hatch wrote it, unless `--force`; infers nothing; prints file, backup time, command | `file_layer` (batch record), `verbs/restore_backups`; G11; question Q2 |
| 7 | `save` merges; `--replace` mirrors; missing profile created | qualified by D18 and RD5; `planner` (V5), `profile_store`, `verbs/save_profiles` |
| 8 | `diff` any two places; `diff dev` against every installed host; markers `+ ~ = · !` | `planner`, `verbs/inspect`; exit codes superseded by D17 |
| 9 | Profiles are plain files in `--profiles-dir` / `$HATCH_PROFILES_DIR` | `profile_store` (resolve), `cli_frame` (flag) |
| 10 | `--kind` absent | `cli_frame` (not added) |
| 11 | `show`/`list` read hosts; `profile show` reads profiles; `show dev` points to `profile show` | `verbs/inspect`, `verbs/save_profiles` |
| Q1 | `HOST:*`, `all:*` | `canonical_ir` (`HostPattern`), `engine` |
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
| D7 | Projection law | `move` (P1, P4, P4b; O2), G1, G2 |
| D8 | Per-host facts stay out of Lean | `codecs/*` tested by G1, G6 |
| D9, T1 | `protocol: auto`; encoding auto to a host needing a label writes `http`, stated | `canonical_ir`, `codecs/*` (P12) |
| D11, T3 | OpenCode: layouts follow the file; empty file gets native; V1 note | `write_merge` (W6, E1–E3), `codecs/opencode`, `engine` (Location note) |
| D12 | Read-only bundle pass | done in R03; open items carried to codec leaves |
| D13 | EnvRef default the target cannot write: keep ref, drop default, state | `template` (T5, E1, E2; O1) |
| D14, M1 | `DirRef(home)` → `EnvRef(HOME)` (platform variable), else dropped; `DirRef(project)` dropped without a directory variable | `template` (T6, T6b, T6w, E3–E5; O1), `codecs/*` (platform choice) |
| D15 | `args` required; an unprintable argument makes the server Inexpressible | `template` (T15), `move` (P7, P8r) |
| D16 | Broken target entry overwritten (`~`); broken or inexpressible source skipped (`!`) | `planner` (R4, R5, R13, R7b; O4) |
| D17, D21 | diff exit = set relation: 0, 1, 3, 4, 5; 2 error; a shared name is overlap | `planner` (X1, X1b, X1c; O4), `verbs/inspect`; G10 |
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
| A3 | Per-field printer and parser read back every carried value; parser returns only carried values | G6 per host and field |
| A4 | Carriage depends on host and field only | `template` (Syntax per field) |
| A5, P23b | Carriage depends on value and transport; other dependencies (Codex, Vibe OAuth) applied by the target's encode and stated | `move`, `codecs/codex`, `codecs/mistral_vibe` |
| Error model | `Undecodable`, `Inexpressible`, `Refusal`, `Failed` are values; one host failing never aborts others; unknown host, scope or profile fails before any file | `canonical_ir`, `engine` |
| Plan types | `EntryPlan` with `changed` and `losses`; `Applied`; `Batch` | `canonical_ir`, `engine` |
| Future kinds | New kind adds a spec type, codecs, maybe a Layout | `canonical_ir` (generic over `S`); non-goal to build one |
| Open: codec leaves | unknown-key handling; LM `timeout`; CC `timeout` minimum and comments; Cursor remote types and comments; Kiro interpolation; Codex bad entry and defaults; OC V2 invalid entry; D22 meanings; four candidate shared concepts | probe step of each codec leaf; policy for shared concepts, question Q6 |
| Limits recorded | args all-or-nothing; no A3 instance for CC `args`; per-host `THost` from the companion | G6 rows for CC `args` (defaults and `$` in literals); `codecs/*` |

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
| Open items | `--resolve-env`; GUI-launched hosts' environment; secret name list extensions; `headers_helper`/`env_file` not secret places | non-goals, question Q7 |

## Test design

Following `designing-tests` (software). A guard states a behavior a consumer relies on and is written before the code. A confirm checks one step and is culled. A probe answers a question that feeds a decision.

### Guards

| Id | Behavior | Consumer → scope | Wrong implementation that turns it red | Written in |
|---|---|---|---|---|
| G1 | Decoding a real-shaped host file and writing the decoded entries back reads back the same entries, bag keys included (P6, F1: compared after decode) | the user's host files → integration through the codec registry; one test parameterized over the fixture registry | a codec that renames, drops or reshapes a field, or loses a bag key on its own host (F3-class) | `codec_registry` (rows red), `codecs/*` (rows green) |
| G2 | For any spec and target host, the losses `encode` states are exactly the concepts where the spec and its read-back differ (P3, P15a) | anyone moving a server between hosts → integration through codecs; parameterized over hosts, specs drawn from every host's fixtures | a codec that drops a shared concept silently (F1-class), or states a loss it does not cause | `codec_registry`, `codecs/*` |
| G3 | Copying servers from one host to another produces the expected target file | the user's inception-era workflow → CLI integration; one parameterized test whose rows survive the switch | a regression of host-to-host copy across the switch and strip | `host_copy_guard` (old command), `switch` (retargeted to `apply A --to B`) |
| G4 | Every write takes a backup first, changes only the targeted entries, keeps the rest of the file (comments, unknown keys, undecodable entries), and never writes a file it could not parse | the user's host files → integration over the file layer, parameterized over formats (JSON, JSONC, TOML tables, TOML arrays) | F2, F5, D6-class data loss; a JSONC rewrite dropping comments outside the table; writing over a file that fails to parse | `file_layer` |
| G5 | `apply` twice writes nothing the second time; after an apply with no `!`, `diff` exits 0 or 1 (D17) | scripts and users re-running apply → integration through the engine on real files | an engine that compares the raw source to a lossy host, reformats on every write, or takes a backup when nothing changes | `engine` |
| G6 | For each host and each value field, printing a carried value and parsing it reads back the value, and the parser returns only carried values (A3, T11, T17) | every value that crosses a host → unit over each codec's field syntaxes; generated values (references, defaults, `$`, `}`, `:`) | a missed escape (`\${` on Augment, `$$` cases), a parser reading `${X:-d}` as a name `X:-d`, CC `args` with defaults and `$` in literals (R03 limit) | `codec_registry`, `codecs/*` |
| O1 | `Value` normal form and carriage into a field agree with `Template.model` | every codec → unit, differential against the model | Template's excluded implementations: no literal merge; checking literals before merging; writing literals the field expands; pinning `${userHome}` | `template` |
| O2 | Losses, blocking and the moves `put`/`transfer` agree with `Projection.model` | every verb that writes → unit, differential | Projection's excluded implementations: no loss stated; refusing every lossy server; required concepts only; target wins; copy in merge mode; unset overwrites; keeping the target's transport at a cost | `move` |
| O3 | Merging a batch into entries agrees with `WriteMerge.model` | every write → unit, differential | WriteMerge's excluded implementations: replace by remove and append; rewrite in the default layout; unparseable as empty; dropping non-entry keys; layout before removals; batch order; always writing | `write_merge` |
| O4 | Relations, actions and the diff exit code agree with `Plan.model` | diff, dry-run, prompt and result → unit, differential | Plan's excluded implementations: raw left side; skipping a broken target; unapply by name; save that copies; exit 1 on any difference; a shared name counted disjoint; dropping a name the target cannot hold | `planner` |
| O5 | Printing and parsing profile template strings agree with `ValueSyntax.model` | profile files in git, `--env` on the CLI, `show` and `diff` output → unit, differential | ValueSyntax's excluded implementations: escaping `$` only before `{`; reading `$VAR`; unescaped `}` or `:`; escaping more than needed; lenient `$` | `value_syntax` |
| O6 | Save outcomes (refuse, redact, keep, stick, `--replace`) agree with `Redaction.model` | everyone whose profile goes to git → unit, differential | Redaction's excluded implementations: references not sticking; refusing held literals; `--redact` dropping the secret; plain save writing it; `--redact` rewriting held literals; `--replace` copying unredacted | `profile_store` |
| G7 | A profile Hatch writes reads back as the same profile, and a Hatch-written file is rewritten byte for byte (R04 invariants 1–3, N3, N4, N6) | profiles in git and dotfiles → unit over the TOML layer, generated profiles plus the R04 worked example | unsorted mappings (git churn), defaults written, `allow = []` lost, the null rule applied to the wrong key, `OAuth()` lost | `profile_store` |
| G8 | Loading a malformed profile fails with the file, the TOML key path and the reason, and nothing is written (R04 error model, N2, N5) | a user hand-editing a profile → unit, parameterized over the error classes | a lenient loader that ignores an unknown key, accepts `schema = 2`, both `command` and `url`, a date in a bag, or returns a partial profile | `profile_store` |
| G9 | A literal secret never reaches a profile or Hatch's output unasked: plain `save` exits 2, names places only, leaves the file untouched; detection and derived names follow N9; colliding names refuse | everyone saving from a host → unit for detection rows (`profile_store`), CLI integration for the refusal (`verbs/save_profiles`) | a value echoed in the refusal; `Bearer` scheme treated as a secret; a default's secret missed; a collision silently overwriting | `profile_store`, `verbs/save_profiles` |
| G10 | `hatch diff` exits with the set relation (0, 1, 3, 4, 5) and 2 on error | scripts → CLI integration, one row per code | a CLI mapping any difference to 1, or an error to 1 | `cli_frame` (rows red until `verbs/inspect`) |
| G11 | `restore --batch ID` puts every file one command wrote back as it was, profiles included (N7), and stops when a file changed since Hatch wrote it unless `--force` | a user undoing a mistake → CLI integration | restoring only the last file; skipping profile files; overwriting a file edited by hand after the write | `verbs/restore_backups` |
| G12 | Places resolve as R02 and N11 say: host ids closed, `HOST:SCOPE`, `HOST:*`, `all:*`, profile names (N1), paths relative to `-C`; a missing scope, a colliding address (I6) and a profile named after a host are refused before any file is touched | every verb → integration through the engine, parameterized over the place classes | a path resolved against the shell's directory under `-C`; `cursor:project` from `~` writing the user file; `save --as cursor` accepted | `engine` |

**Distinct failures.** G1 and G6 overlap on value fields. G6 adds generated values that no fixture holds (escapes, defaults), and G1 adds the file shapes that G6 does not see. Each O guard covers a different module. G5 adds what the O guards cannot see, the wiring through real files: a reformatting file layer, or a backup taken on a no-op. G7 covers the TOML layer, and O5 only the strings. G10 covers the CLI's mapping of the plan's relations to an exit code, which O4 computes but does not deliver. G2 is the only guard that a codec stating its losses truthfully depends on.

**Seen failing.** Each O guard is seen red by injecting each wrong implementation its cornerstone excludes, one at a time. Those are the plausible bugs the Lean names, so each guard's mutation check is already written. Each G guard is seen red against today's code where the bug exists (G1 on a Codex `args` row, G4 on an unparseable file), or under an injected bug otherwise.

### Probes

| Probe | Question | Decision it feeds | Where |
|---|---|---|---|
| PR1 | Can each frozen model be built into an executable that reads cases as JSON lines and answers them? What does that need: a concrete universe instance for Projection and Plan, a build time, a footprint? | The harness design (one Lake project `tests/oracle/` requiring the frozen projects by path, so no frozen file changes), and Q3 (where the O guards run) | `oracle_probe` (L1) |
| PR2 | For this host, what do its open items in the companion answer to, on the installed version or the docs, and for VS, KI and CX what does `enterprise_managed` mean? | Implement the behavior, or leave it out of the codec and record why; D22 holds or the key moves back to the bag | step 1 of each codec leaf |
| PR3 | Does the PI's real file for this host decode, and which layout, dialect and bag keys does it hold? Read-only, on a temporary copy; only key shapes are recorded, never values | The G1 fixture rows for this host | step 1 of each codec leaf |
| PR4 | Which leftovers of the package system are on disk (registry cache, `environments.json`, Hatch-created conda environments), and how large are they? | The README cleanup note; Hatch deletes nothing | `retire_registry/` |
| PR5 | Which tests of the current suite exercise only the code a strip leaf deletes? | The cull list of that leaf | first step of each strip leaf |

### Trust boundaries and fixtures

- **Host formats are the seam.** Every fixture is real-shaped and cites the source it was taken from in the companion's citation form. No fixture is generated by the code under test. The current fixture registry (`tests/test_data/mcp_adapters/host_registry.py`) serves the old adapters until `retire_host_layer`. The new registry lives beside it, in `tests/test_data/codecs/`.
- **The models are the oracle for the host-independent logic.** No expected values are written by hand for O1–O6. The generators are biased toward each intent form's Q1 and Q3 classes and toward the excluded implementations.
- **The real home directory is never touched.** Tests use a temporary `HOME` and temporary XDG directories, as today.
- **Real host files are read once, read-only, by PR3**, and only their key shapes enter the repository.

### Confirms

Confirms are not listed in the leaves. Implementers write them while building, mark them `@pytest.mark.confirm` (a marker registered in `pyproject.toml` by `uv_toolchain`), and delete or promote them before the leaf closes. New tests are plain pytest: Wobble is deprecated, so its decorators are not used in new code, and `cs-wobble` leaves the dev group in `finalize`, once the strip has deleted the last test that imports it. A leaf's done-check is mechanical: `grep -r "mark.confirm" tests/` finds nothing the leaf added.

### Deliberately not tested

- **Host runtime precedence**, and how hosts parse their own files: not Hatch's job (R01).
- **Rendering layout:** colors, alignment, the exact words. These are reviewed by the PI against R02's mocks. A snapshot accepted without reading would guard nothing. What scripts rely on is guarded: exit codes (G10), and the absence of color when output is piped (a G10 row).
- **Per-host `THost` facts beyond what G1, G2 and G6 exercise:** R03 records that they are not proved.
- **Lazy imports for `hatch --help`** and no network after the strip: confirms in `cli_frame` and `retire_registry/`. Nobody's behavior is hurt if `--help` imports a codec.
- **Future resource kinds.**

### Culled with the strip

| Leaf | Tests removed (PR5 confirms each list) |
|---|---|
| `switch` | `tests/integration/cli/test_cli_reporter_integration.py`, `test_mcp_sync_detailed.py`; `tests/regression/cli/*` (old reporter); `tests/test_cli_version.py` if it imports the old CLI |
| `retire_host_layer` | `tests/regression/mcp/test_field_filtering*.py`, `test_claude_transport_serialization.py`, `test_validation_bugs.py`; `tests/integration/mcp/*`; `tests/unit/mcp/*`; `tests/test_data/mcp_adapters/` |
| `retire_envs_packages/` | `test_env_manip.py`, `test_python_environment_manager.py`, the `test_*installer*.py` files, `test_dependency_orchestrator_consent.py`, `test_non_tty_integration.py`, `run_environment_tests.py`, `tests/test_data/packages/` |
| `retire_registry/` | `test_registry.py`, `test_registry_retriever.py`, `test_online_package_loader.py` |

Done-criteria for the campaign: every guard was seen red before green; no `confirm` marker is left; every probe's answer is recorded in its leaf, and its test is deleted; the suite is smaller than the 683 tests it started with.

## Questions for the PI

| # | Question | My reading |
|---|---|---|
| Q1 | `all` means "every installed host" (R02) and `hosts` lists them, but the `Codec` protocol has no way to tell whether a host is installed. | Add `Codec.detect() -> bool`, per platform, from the host's configuration directory, as today's strategies do. It touches no Lean, since no cornerstone mentions it. |
| Q2 | `restore` stops when a file changed since Hatch wrote it (R02 decision 6). `Batch(id, argv, started_at)` cannot tell. | Each batch records, per file, the path, the backup path and a hash of the bytes Hatch wrote. |
| Q3 | Where do O1–O6 run? They need Lean v4.36.0, which is installed here but not in CI. | Locally, and at every milestone merge, skipped with a stated reason when `lake` is missing; CI unchanged (no new CI ceremony). PR1 may change this. |
| Q4 | Which branch integrates the campaign? `.releaserc.json` releases from `main` only, and a stale local `dev` branch exists. | umbod's `topic/foundation-rework` branch, merged into `main` once, which cuts the single 0.9.0. `dev` is not used. |
| Q5 | Differential tests need a generator. | Add Hypothesis to the dev dependency group only; no runtime dependency changes. |
| Q6 | A codec leaf may find that two hosts mean the same by one of the four candidate shared concepts. | The leaf records the finding and keeps the bag key. Promoting it to an IR field changes the types, and that is an amendment with the PI after the codecs land, not a leaf's decision. |
| Q7 | R04's open items: `--resolve-env`, warnings about GUI-launched hosts' environment, extending the secret-name list. | All three are out of this campaign and listed as non-goals. A codec leaf may record a host's own secret list (Gemini's) in its notes without acting on it. |

## Next

On the PI's answers: update this report (v1), then write the roadmap with `dirtree-rdm`. The campaign README carries the execution rules and the non-goals. Kiro is written in full as the exemplar codec leaf, and the other eleven follow its pattern, each citing its section of the companion. After that come `dirtree-rdm validate`, one read-only reviewer pass that checks this ledger against the leaves, and the PI's ack.
