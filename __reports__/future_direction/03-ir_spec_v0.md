# IR spec v0: the types of the foundation rework

Status: accepted by the PI on 2026-12-17, after the IR types sitting; Lean specs frozen. Type: architecture. Feeds the profile-format sitting (phase 3) and the roadmap (phase 4). Companion: [`03-ir_spec_v0_host_facts.md`](03-ir_spec_v0_host_facts.md), the evidence for every codec. Formal specs: [`__design__/ir_spec/`](../../__design__/ir_spec/).

## Executive summary

- **Problem.** R01 fixed the facts, invariants and guards of the rework and left the type shapes open. R02 fixed the CLI as verbs over places and put four demands on the IR: a Place type, an Address that carries the project directory, one plan type for every renderer, and batches that record the command line.
- **Result.** A canonical `ServerSpec`, one codec per (host, kind) doing both directions, and one law the codecs obey. Writing a server to host B and reading it back gives π_B(s), the part of s that B carries. Every concept where s and π_B(s) differ is a stated loss (D7). Values are templates of parts, so `Bearer ${TOKEN}` translates between reference syntaxes (D2). One `Plan` type serves diff, `--dry-run`, the prompt and the result. Every move of an entry onto another follows one rule, whether `save` writes a host into a profile or `apply` writes a profile or a host into a host. It is a merge: the source's values are written, the target keeps what the source leaves unset or cannot hold, and `--replace` copies exactly (D18, M5, M6). `diff` exits with the set relation of its two sides (D17, D21).
- **Formalized.** Four host-independent cornerstones are written in Lean 4 with existence, uniqueness, excluded wrong implementations and the PI's examples as corollaries: the projection law, the template algebra, the write merge and the plan relation. Per-host facts stay out of Lean (D8) and live in the companion.
- **Non-goals.** No code. The profile file format belongs to phase 3, the roadmap to phase 4. Also out: CC `managed` scope, Codex profile files, Kiro agent files, GE system settings (I1), and Intent by Augment and the IDE extensions.
- **Biggest risks.** Per-host reference syntaxes and escapes are tested, not proved (A3). Some docs-only hosts have unsettled validation behaviour (open items). The move rule assumes a host's carriage of a concept depends only on the value and the transport (A5): every host in the companion fits it, and a codec's round-trip tests would catch one that does not.
- **Validation.** Each cornerstone passes the formalizing-specs gates and an adversarial review by a separate reviewer. The codecs are checked against the models by differential testing and against real-shaped files by G1 and G4.

## Delta from R01's contract

| R01 | v0 | Why |
|---|---|---|
| `decode(encode(spec)) == spec` for every spec the host can express | `decode_B(encode_B(s)) = π_B(s)` for **every** s; π_B idempotent; losses computed as the concepts where s ≠ π_B(s) | D7: the law is a projection, not an inverse; A → B → A is lossy and nobody expects otherwise |
| `decode` returns a loss list | `decode` returns a spec or `Undecodable`, no losses | D6: every key a host defines decodes; host-only keys ride in `extensions[host]` |
| `encode` always returns a native entry | `Encoded(native, losses)` or `Inexpressible(losses)` | D3, D15: only a missing required concept blocks a server |
| one codec per host, `locate` in the file layer | one codec per (host, kind), built for the running platform; `locate` and `native_name` are codec methods | T4, T5: names and paths are per-host and per-platform facts |
| two scopes collide when they resolve to the same file | they collide when they resolve to the same file **and table pointer** | I6: CC user and local share `~/.claude.json` legitimately |
| an undecodable entry is preserved | preserved when untouched; **overwritten** when a same-name entry is written (the backup keeps it) | D16: apply may be exactly the fix for a broken entry |
| one layout per file | an entry stays in its layout; a new one joins the file's; an empty or mixed file gets the default | D11, T3: OpenCode V2 reads flat and native in one file |
| secrets by dedicated fields (CX `bearer_token_env_var`, MV `api_key_env`) | folded into headers and env holding `EnvRef`s; codecs pattern-match them back | D2: one meaning, one field |
| G5: diff after apply exits 0 | after an apply whose plan had no `!`, diff exits 0 (equal) or 1 (the target holds other entries too) | D17: R02's diff exit codes become set relations, so the guard is restated in their terms |

Three changes to R02 follow from this sitting:

| R02 | v0 | Why |
|---|---|---|
| `diff` exits 1 when the sides differ | 0 equal, 1 left ⊂ right, 3 left ⊃ right, 4 overlap, 5 disjoint, 2 error; the default output ends with a verdict line (`dev ⊂ claude-code`) | D17: a script can ask "is everything in A also in B?" without parsing output |
| `save` merges servers, `--replace` mirrors | `save` merges servers **and concepts** (a host's view never erases what it cannot hold); `--replace` copies the host exactly at both levels | D18: apply then save lost data otherwise (review finding R-1) |
| `apply` overwrites a same-name entry | `apply` merges into it like `save`: the source's values win, the target keeps what the source leaves unset or cannot hold (a server disabled on the target stays disabled); `apply --replace` writes the source's projection exactly and removes no other entry | M5, M6: one rule for every move, as `hatch mcp configure` already does today |

## Vocabulary

| Term | Meaning |
|---|---|
| **concept** | A meaning, named by its IR field path (`transport.headers`, `enabled`, `extensions.codex.required`). The list is computed from the types, never maintained by hand. |
| **native entry** | One server as a host spells it in its file. |
| **spec** | The IR value for one entry of a kind; for MCP servers, `ServerSpec`. |
| **codec** | The object that reads (`decode`) and writes (`encode`) one kind for one host, on the running platform. |
| **layout** | Where entries sit in a file and in which dialect: OpenCode flat `mcp.<name>` vs native `mcp.servers.<name>`. |
| **projection π_H** | What host H keeps of a spec: `decode_H(encode_H(s))`. Projecting twice is projecting once. |
| **loss** | A concept where s and π_H(s) differ, stated to the user with a reason. |
| **bag** | `extensions[host]`: keys only one host defines, written back only to that host. |
| **place** | Where specs live: a host address or a profile. |
| **address** | `(host, scope, project_dir)`, which names exactly one file. |
| **plan** | For each entry name of one place: the relation between the two sides and the action the verb takes. |

## Proposed state

```mermaid
classDiagram
    class ServerSpec {
        transport: Stdio | Remote
        enabled: bool
        tools: ToolPolicy
        timeouts: Timeouts
        oauth: OAuth | None
        extensions: HostId → bag
    }
    class Value {
        parts: Lit | EnvRef | DirRef | HostRef
    }
    class Codec {
        host, kind
        scopes()
        locate(address) Location | Refusal
        native_name(name) str | Refusal
        decode(name, native, layout) S | Undecodable
        encode(name, spec, layout) Encoded | Inexpressible
    }
    class Address {
        host, scope, project_dir
    }
    class Location {
        path, format, layouts, default_layout, notes
    }
    class Plan {
        verb, argv, project_dir, source
        places: PlacePlan*
        refusals
    }
    class PlacePlan {
        place, location, exists
        entries: EntryPlan*
    }
    class EntryPlan {
        name, left, right
        relation: + ~ = · !
        losses, action, note
    }
    ServerSpec --> Value : fields hold
    Codec --> ServerSpec : decodes / encodes
    Codec --> Location : locate
    Address --> Location
    Plan --> PlacePlan
    PlacePlan --> EntryPlan
    EntryPlan --> ServerSpec : left / right
```

```mermaid
sequenceDiagram
    participant CLI
    participant P as Planner
    participant CA as Codec (source)
    participant CB as Codec (target)
    participant F as File layer
    CLI->>P: verb, places, -C DIR
    P->>CB: locate(address), native_name(name)
    P->>F: read target file (entries, layouts, rest)
    P->>CA: decode source entries
    P->>CB: decode target entries
    P->>CB: encode(source spec): Encoded(native, losses) or Inexpressible
    P-->>CLI: Plan (relations, actions, losses, notes)
    CLI->>CLI: render diff / dry-run / prompt
    CLI->>F: backup, merge batch, atomic write
    F-->>CLI: Applied (outcomes, batch id)
```

## The types

Frozen Pydantic models with `extra="forbid"`, validated only at the edges (decode, profile load, CLI parse). JSON, JSONC and TOML handling is shared by composition. Codecs sit in a lazily imported registry, with no abstract factory.

### The spec

```
HostId        StrEnum: claude-code, claude-desktop, vscode, copilot, cursor, kiro, gemini, codex,
              mistral-vibe, opencode, augment, lmstudio   (I10 adds copilot; renamed from MCPHostType)
Kind          Literal["mcp-server"]                      # later "skill", "plugin"
ConceptPath   field path of the kind's spec type, computed from the types

Value         tuple[Part, ...] in normal form (adjacent Lit merged, no empty Lit)
Part          Lit(text) | EnvRef(var, default: str | None) | DirRef(project | home) | HostRef(host, expr)

Transport     Stdio | Remote                             # discriminator "kind"
  Stdio       command: Value, args: tuple[Value, ...], env: Mapping[str, Value],
              cwd: Value | None, env_file: Value | None
  Remote      protocol: auto | http | sse | ws, url: Value, headers: Mapping[str, Value],
              headers_helper: Value | None
ToolPolicy    allow: tuple[str, ...] | None (None = all), deny: tuple[str, ...],
              auto_approve: AllTools | tuple[str, ...]   # sorted, de-duplicated (I3)
Timeouts      startup_ms: int | None, tool_ms: int | None     # None = host default (T10, I2)
OAuth         client_id: Value | None, client_secret: Value | None, scopes: tuple[str, ...],
              callback_port: int | None, redirect_uri: Value | None, issuer: Value | None,
              auth_server_metadata_url: Value | None, client_metadata_url: Value | None,
              enterprise_managed: bool = False                           # D22
ServerSpec    transport, enabled: bool = True, tools: ToolPolicy, timeouts: Timeouts,
              oauth: OAuth | None, extensions: Mapping[HostId, Mapping[str, JsonValue]]
```

A concept at its default is stored as absent (assumption A1): `enabled = True`, timeouts `None`, empty tool lists. A host without a concept and a host holding its default then read back alike.

Each field traces to a row of the companion's concept table (Table 1), which D10 computes the list from. The host count is the number of hosts holding the concept.

| IR field or part | Hosts | IR field or part | Hosts |
|---|---|---|---|
| `Stdio.command`, `Stdio.args` | 12 | `OAuth.client_id` | 10 |
| `Stdio.env` | 12 | `OAuth.client_secret` | 6 |
| `Stdio.cwd` | 8 | `OAuth.scopes` | 8 |
| `Stdio.env_file` | 2 (VS, CU) | `OAuth.callback_port` | 5 |
| `Remote.url`, `Remote.headers` | 11 | `OAuth.redirect_uri` | 4 |
| `Remote.headers_helper` | 2 (CC, CX) | `OAuth.issuer` | 3 |
| `Transport` kind, `Remote.protocol` | 11 (CD stdio only) | `OAuth.auth_server_metadata_url` | 2 (CC, OC) |
| `enabled` | 5 | `OAuth.client_metadata_url` | 2 (KI, MV) |
| `ToolPolicy.allow` | 3 | `OAuth.enterprise_managed` | 3 (VS, KI, CX; D22) |
| `ToolPolicy.deny` | 4 | Part `EnvRef` | 8 |
| `ToolPolicy.auto_approve` | 3 | Part `DirRef(project)` | 3 |
| `Timeouts.startup_ms` | 4 (+LM unsettled) | Part `DirRef(home)` | 2 (+AU unsettled) |
| `Timeouts.tool_ms` | 7 (+LM unsettled) | Part `HostRef` | 3 |

No IR field rests on fewer than two hosts. Every one-host concept is a bag key (companion Table 2). Four candidates for a shared concept remain bag keys until a codec leaf settles their meaning (open items).

### Places, codecs and plans

```
Address       host, scope: ScopeName (user | project | local, I1), project_dir: Path (absolute)
ProfileRef    name (never a HostId)
Place         Address | ProfileRef
HostPattern   host | ALL, scope | ANY | None      # CLI HOST, HOST:*, all:*; expands to Addresses
ScopeDecl     name, needs_project, description    (as the host defines it)
Location      path, format: json | jsonc | toml, layouts: tuple[Layout, ...], default_layout,
              notes: tuple[str, ...]              # untrusted folder, shadowing, layered merge (T6)
Layout        MapAt(pointer, dialect) | ArrayAt(pointer, key_field, dialect)

Codec[S]      host, kind                          # built for the running platform (T5)
              scopes()                      -> tuple[ScopeDecl, ...]
              locate(address)               -> Location | Refusal   # the file the host's own CLI writes
              native_name(name)             -> str | Refusal        # I9
              decode(name, native, layout)  -> S | Undecodable
              encode(name, spec, layout)    -> Encoded(native, losses) | Inexpressible(losses)
Undecodable   name, raw, reason                   # only what the host itself would reject
ConceptLoss   concept: ConceptPath, reason        # bag keys too: "extensions.codex.required"

EntryPlan     name, left, right (S | Undecodable | None), relation: + ~ = · !, changed, losses,
              action: none | put | remove | skip, note
              # changed: concepts whose value on the right changes, target values the merge
              # removes included (P25b); losses: the source's concepts the target cannot hold
PlacePlan     place, location, exists, entries
Plan          verb, argv, project_dir, source, places, refusals
Applied       plan, outcomes (Written(backup) | Unchanged | Failed | Refused per place), batch
Batch         id, argv, started_at
```

`relation` compares what the target would hold after the verb with right: π_target(left) in exact mode (`--replace`), left merged into right in merge mode (every other verb, D18, M6). `diff` is a plan whose actions are all `none`, and its exit code is computed from the relations (D17); verbs only map relations to actions. A source name the target cannot hold at all is an entry with relation `!`, never dropped. An Address names exactly one file, `<project_dir>/<rel>`: no walk-up and no merged view (I8). How the host layers or shadows that file shows in `Location.notes`.

## Decisions

### Taken with the PI

| Id | Decision |
|---|---|
| D1 | Transport is `Stdio | Remote(protocol)`. SSE and ws decode and round-trip; ws exists only in CC (T9). `add --url` defaults to http (R02). |
| D2 | A value is a template of parts, so references translate between syntaxes. |
| D3 | Best effort: a server is written whenever the target can hold it; every concept the target cannot hold is skipped **and stated**. Hatch is not responsible for how a host behaves without a concept (a disabled server on a host without `enabled` runs). No safe/unsafe split. |
| D4 | Codecs read and write the entry only. Out-of-entry state (CC per-project enable lists, OC `mcp.timeout`, GE `mcp.allowed`, VS `inputs`) is not modelled; revisit after use. |
| D5 | OAuth core: `client_id`, `client_secret`, `scopes`, `callback_port`, widened by D10. |
| D6 | Every key a host defines decodes. Shared concepts translate whatever the spelling; host-only keys and keys unknown to Hatch ride in `extensions[host]`, written back only there. The bag serves same-host fidelity, not A → B → A. One exception (Q-021, PI 2027-01-02): a key literally spelled with a dot whose first part is a table the host has, such as `"oauth.foo"`, cannot be told from `foo` inside `oauth`. When Hatch rewrites an entry without that table, the key is dropped and stated (D3). No known host uses such a key; reopen if one is found. |
| D7 | The law is a projection: `decode_B(encode_B(s)) = π_B(s)`. |
| D8 | Lean in this sitting, for the four host-independent cornerstones; per-host facts stay out. |
| D9 | `Remote.protocol` gains `auto` (GE bare `url`, Cursor, LM Studio, VS fallback). Encoding `auto` to a host that needs a label writes `http` and states it. |
| D10 | Shared-concept rule: two or more hosts with one meaning make an IR field; one host makes a bag key. The field list is computed from the companion's concept table. |
| D11 | OpenCode favours V2: layouts follow the file; an empty file gets native `mcp.servers`; a flat entry stays flat. The plan notes that OpenCode V1 cannot read `mcp.servers`. |
| D12 | A read-only pass over installed bundles (CC, Claude Desktop, LM Studio, auggie) and raw docs (Kiro, Cursor) before the report; what it does not settle is an open item for that host's codec leaf. |
| D13 | An EnvRef default the target cannot write: keep the reference, drop the default, state the loss. |
| D14 | `DirRef(home)` becomes `EnvRef(HOME)` where the field has env references, else it is dropped; `DirRef(project)` is dropped where the field has no directory variable; both stated. |
| D15 | `args` is required like `command` and `url`: an unprintable argument makes the server Inexpressible. |
| D16 | A same-name target entry that does not decode is overwritten (`~`, noted; the backup keeps it). Only a source entry that does not decode, or that Hatch cannot express on the target, is skipped (`!`). |
| D17 | `diff` exits with the set relation of its two sides: 0 equal, 1 left strictly inside right, 3 right strictly inside left, 4 overlap, 5 disjoint; 2 stays the error code. Under merge an entry is `=` when the right already holds what applying the left would write, so diff is directional: exit 0 means the verb in that direction has nothing to write, and two diffs exiting 0 mean nothing to write either way, not identical content (X1c). |
| D18 | `save` is a lens: the host entry is merged into the profile entry and what the host cannot hold is kept. `save --replace` copies the host exactly, at the server level (other profile entries removed) and at the concept level. |
| D19 | A new entry takes the layout of the entries that remain after the batch's own removals; when none remain, or they are mixed, the codec's default. |
| D20 | Profiles and outputs are sorted by name. In host files, new entries are appended in name order and existing entries never move. |
| M5 | Every move of an entry onto another follows one rule, with no fallback and no exception: the source wins where source and target conflict, and both are kept where they are compatible. A concept the source leaves unset is compatible with any target value (merge, as `{**existing, **new}`); `--replace` is the strict application of the source (PI, restated after the third review). A transport change drops the concepts the new transport does not have, and the target's transport stays only when keeping it costs the source no value. The PI: the user runs the command willingly, dry runs and backups mitigate mistakes, and "that's what merging is". `hatch mcp configure` already does this today (`cli_mcp.py`: new fields over existing ones, the old transport's fields dropped on a switch). |
| M6 | `apply` between hosts merges like `save` (the target keeps what the source leaves unset or its host cannot express); `--replace` copies. |
| D21 | For diff's exit code, one name on both sides is overlap, alike or not: `~` counts as common and on both sides (exit 4, not 5), and so does `!` when the right holds that name. Exit 0 needs identical content. |
| D22 | Enterprise-managed auth is an IR field, `OAuth.enterprise_managed: bool` (VS `oauth.enterpriseManaged`, KI `oauth.mode = enterprise`, CX `auth = "ema_auth"`). Other `mode` and `auth` values stay in the bag; on encode the IR field wins over a conflicting bag value, stated. The three meanings are to be confirmed in each codec leaf. |

### Inferred in the plan, approved with it

| Id | Decision |
|---|---|
| I1 | `ScopeName` is closed: `user | project | local`. |
| I2 | Timeouts are integer milliseconds; a host value that is not a whole number of ms stays in the bag. |
| I3 | Tool name lists are sorted and de-duplicated (set semantics; no diff noise from order). |
| I4 | A replaced entry keeps its position, a new one is appended (in name order, D20), a removed one disappears; nothing else moves. |
| I5 | A literal the target would expand and cannot escape is a stated loss, never written silently (refined by T7). |
| I6 | Two addresses collide when they resolve to the same file and table pointer. |
| I7 | Codex `approve` ⇔ `auto_approve`; `prompt` and `writes` ride in the bag (T8). |
| I8 | An Address names exactly one file, with no walk-up and no merged view. |
| I9 | Names go through `native_name`. A rename is a stated loss on `name`; two names mapping to one are refused. |
| I10 | HostId gains `copilot`; `vscode` keeps the legacy `servers` format until VS Code removes it. |

### Type changes from the host facts

| Id | Change |
|---|---|
| T1 | `protocol: auto` (D9). |
| T2 | D10 adds `OAuth.redirect_uri`, `issuer`, `auth_server_metadata_url`, `client_metadata_url`, `Remote.headers_helper`, and the part `DirRef(project | home)`. |
| T3 | Layouts follow the file; `Layout` carries a dialect; entry membership is a codec test. |
| T4 | `Codec.native_name(name) -> str | Refusal` (Vibe rewrites names, Codex rejects some). |
| T5 | Codecs are built per platform (Vibe lexes `command` per OS; paths are per OS). |
| T6 | An Address names one file; `locate` returns the file the host's own CLI writes, with notes. |
| T7 | A value a field cannot print is dropped from that field and stated; when the field is required, the server is Inexpressible. |
| T8 | CX `approve` ⇔ `auto_approve`; GE `trust: true` ⇔ `auto_approve = AllTools`. |
| T9 | D1 rationale corrected: `ws` is CC's alone; GE `tcp` is inert (a bag key). |
| T10 | GE `timeout` ⇔ `tool_ms`; OC `timeout.catalog` to the bag; defaults never materialised. |
| T11 | CC project and Copilot project both resolve to `<dir>/.mcp.json` `mcpServers` (I6 applies). |
| T12 | `copilot` covers `~/.copilot/mcp-config.json` (or `$COPILOT_HOME`) and `.mcp.json`. |

### OpenCode probe (D11), 2026-12-17

Run on scratch XDG directories and HOME, with OpenCode V2 2.5.1 installed beside V1 (`~/.local/bin/opencode-v2`; V1 1.18.23 and the 1.18.14 app untouched):

| Fact | Consequence |
|---|---|
| V2 `debug config` loads a flat and a native entry from one file and normalises flat into `servers` (`enabled: true` → `disabled: false`) | The codec reads both layouts in one file (T3) |
| V1 refuses the **whole** config when `mcp.servers` exists ("Configuration is invalid … mcp.servers"); it reads flat-only files | A Location note on every OpenCode plan that writes native |
| V2's own `mcp add` always writes `mcp.servers`, also into a flat file, which leaves it mixed | Mixed files exist in the wild; a new entry in one gets the default (decision M2) |

## Error model

| Value | Raised by | Meaning | What the user sees |
|---|---|---|---|
| `Undecodable(name, raw, reason)` | `decode` | The host itself would reject the entry (not a table, no transport) | On the source side: `!`, skipped. On the target side: `~`, overwritten by a same-name write, kept otherwise |
| `Inexpressible(losses)` | `encode` | A required concept (transport kind or protocol, command, args, url) cannot be carried | `!`, skipped, losses listed |
| `Refusal` | `locate`, `native_name`, the planner | No file for this address on this host (scope unknown, or a collision, I6); a name the host cannot hold; two names mapping to one | Listed in `Plan.refusals`; nothing is written there |
| `Failed` | the file layer | The file does not parse, or the write failed | Per place in `Applied.outcomes`; other places proceed; the file is never overwritten |

Values, not exceptions. One host failing never aborts the others. An unknown host, scope or profile fails before any file is touched.

## The four cornerstones

Each is a formalizing-specs project under [`__design__/ir_spec/`](../../__design__/ir_spec/). Each holds an intent form (one line per requirement, marked stated, inferred, open or gate), a decision log for the choices the request did not make, a Lean predicate over candidate implementations, an executable model, and proofs of existence and uniqueness. Each also has wrong implementations shown excluded and the PI's examples as corollaries. Lean v4.36.0, core only.

| Cornerstone | What it fixes | Excluded wrong implementations | Gates |
|---|---|---|---|
| [projection](../../__design__/ir_spec/projection/) | `decode(encode s) = π s` for every s; losses are exactly the concepts where s ≠ π s; a server is Inexpressible exactly when π drops a required concept it has; π idempotent; same-host round trip lossless; A → B → A = π_A(π_B s) and not s. The move of one entry onto another (`transfer`, and `put` for save) is the unique lens satisfying M5's rule (`lens_unique`): saving right after an apply writes nothing, every value of the host entry lands in the profile, moving twice is moving once, nothing is written outside the result's transport, and every value a move does not write is a stated loss of the source (so `blocked` and `losses` can be computed on the source alone) | a codec that writes what the host carries but states no loss; one that refuses every lossy server (the split D3 rejected); one that writes only required concepts; a move that keeps the target's values across a transport change, one where the target wins, copying in merge mode, one where an unset source value overwrites the target, and keeping the target's transport when it costs the source a value | PASS (40 lines, 7 decisions) |
| [template](../../__design__/ir_spec/template/) | Values have a unique normal form, so a diff never reports a mere split of literals; a value is carried into a field part by part (D13, D14), only if every part is (T7), and only if its merged literals survive the field (I5); carrying is a projection; a field's parser returns only values the field carries | pinning `${userHome}` to an absolute path; writing literals the field would expand; checking literals before merging (`$` + `{X}` slips through); not merging adjacent literals; a parser that reads `${X:-d}` as a variable named `X:-d` | PASS (41 lines, 3 decisions) |
| [write_merge](../../__design__/ir_spec/write_merge/) | Untargeted entries unchanged in value, layout and order; a replaced entry keeps its position and layout; removals close their gap; new entries appended in the file's layout (D11); the rest of the file passes through; an unparseable file is never written; writing a batch twice changes nothing; under a linear order on names, the batch's order never changes the file | replace-by-remove-and-append; rewriting in the default layout; treating an unparseable file as empty; dropping non-entry keys; layout taken before removals; new entries in batch order; a case-insensitive order without a tie-break | PASS (40 lines, 2 decisions) |
| [plan](../../__design__/ir_spec/plan/) | Relations from what the target would hold vs right, with D16's two cases; each verb's action table (unapply by content, remove by name, save and apply merge, `--replace` copies); every name of either side listed once; diff's exit code (D17, D21); re-running any verb writes nothing; after apply, with or without `--replace`, every entry is `=`, `·` or `!`. The move is cornerstone 1's lens (`Target.ofHosts`, through a Lean dependency on the projection project), not an assumption | comparing the raw left side (shows `~` forever on a lossy host); skipping a broken target entry; unapply by name; save that copies; diff exiting 1 on any difference; a shared name counted as disjoint; dropping a name the target cannot hold; a target whose merge ignores the source | PASS (46 lines, 8 decisions) |

Review by witness. A separate reviewer (Fable, the formalizing-specs review-by-witness method, its own witnesses written before it read the proofs) attacked the four projects in five passes, the last three on the move rule alone. Each finding became a line or a decision, and the gates were re-run.

| Round | Findings | Disposition |
|---|---|---|
| 1 | Statements weaker than their lines and choices with no decision behind them across the four projects, among them Windows home, a name twice in a batch, a name collision, and `unapply --force` | fixed in Lean; the open choices became M1, M3, M4 and R-5, acked by the PI |
| 2 | Projection: the first move model kept a url on a stdio bridge and had a disagreeing pair (P2-1 to P2-4). Template: a parser could return values the field does not carry (T2-1); `ccArgs` has no syntax instance (T2-2). Write merge: the batch order leaked into the file (M2-1). Plan: the exit code missed a shared name (R2-1), names could repeat (R2-2), the target was assumed, not built (R2-3) | lens rebuilt on M5 with `wf` and uniqueness; `parse_carried` and `checked`; T18 recorded; `batch_order_free` under a linear order; D21 with the PI; `names_once`, `stray_once`; `Target.ofHosts` from the lens. R2-4 accepted (V3c); args all-or-nothing recorded as a limit |
| 3 | F1: merge from a profile overwrote values the source leaves unset, unlike the cited code. F2: keeping the target's transport could drop a source value silently. F3: Codex and Vibe oauth dependencies are not per-transport. F4: apply statements covered `apply false` only. F5: V2d is inferred | F1: the PI restated merge vs `--replace`; `compat` keeps the target where the source is unset; `overwriteUnset_excluded`. F2: `keepTr`, `transfer_carries`, `move_loss_stated`, `move_drop_stated`. F3: P23b, applied by the codec's encode. F4: the six statements take the flag. F5: left for the ack |
| 4 | Narrow, on the reworked lens: no silent loss of a source value, no disagreeing pair, idempotence holds. W4-1: a target value is dropped, unstated, when the transport changes. W4-2: exit 0 is containment under merge. W4-3: diff after `apply --replace` was stated in exact mode. W4-4: on a host that collapses values, merge cannot carry an edit inside the collapsed range | W4-1: `targetDrops`; an entry with a drop is never `=` (`drop_means_changed`, P25b); the plan shows drops in `changed` (P25c). W4-2: X1 reworded, X1c. W4-3: `apply_clean_diff`, diff's merge mode for both flags. W4-4: by D18's rule, recorded (P24e) |
| 5 | On round 4's three additions only: P25b and X1c claimed more than was proved | narrowed to the proved statements; nothing else found. The loop stopped here |


Decisions the Lean recorded, for the PI's ack:

| Id | Kind | Decision |
|---|---|---|
| F1 | freedom | How a codec spells a native entry (`$X` or `${X}`, key order) is free and observed only through decode. The same freedom leaves the decoding of hand-written entries to the host facts. |
| A1 | assumption | A concept at its default is stored as absent. |
| A2 | assumption | A host carries what it carries unchanged (what it writes reads back as itself). D6's exception, a literal key such as `"oauth.foo"`, is outside it. |
| A3 | assumption | Each codec has, per value field, a printer and parser that read back every value the field carries, and whose parser returns only values the field carries. This is where each host's reference syntax lives; it is tested per host (G1), not proved. |
| A4 | assumption | What a field carries is judged part by part: it depends on the host and the field, not on where a part sits in the value. One host breaks this: Augment reads `\${` as a literal `${`, so a literal ending in `\` is safe alone and not before a reference. Its codec refuses every such literal, with or without a reference after it, as a known limit (Q-018, PI 2027-01-01); the model is unchanged. |
| A5 | assumption | What a host keeps of a concept depends only on the concept's value and the server's transport (CC drops `oauth` on ws). The move rule needs it to be well defined. The companion's other dependencies (Codex: `oauth.client_secret` requires `client_id`; Vibe: `client_id` excludes `client_metadata_url`) are applied by the target codec's encode after the move, and stated as its losses (P23b). |
| M1 | ambiguity | D14's `${HOME}` on Windows: the codec built for the platform picks the variable that holds the home directory there. |
| M2 | ambiguity | A new entry gets the codec's default when the entries that remain use two layouts (native for OpenCode, as V2's own CLI does). Acked, with D19. |
| M3 | ambiguity | A batch naming one entry twice, or naming an entry the file holds twice (flat and native OpenCode entries of one name), is refused for that file. Acked. |
| M4 | ambiguity | A name collision (I9) skips the colliding entries and lets the rest of the place proceed. Acked. |
| M5, M6 | ambiguity | Taken by the PI (see Decisions). In Lean: `LensLaw`'s four clauses (transport, dropped, kept, source wins), with existence and uniqueness. PutPut (saving t then t′ equals saving t′) does not hold and is not wanted: once the host's value has moved away, the profile's original is lost (`put_put_fails`). Full PutGet does not hold either: a value removed on the host stays in the profile until `save --replace` (the price of merge keeping unset values). GetPut, a weak PutGet (every value of the host entry lands, `put_get_some`) and saving twice hold. |

## R01's guards, mapped

| Guard | Law or type it exercises | Wrong implementation it rejects |
|---|---|---|
| G1 Round-trip | Projection: `decode(encode s) = π s`, and same-host fidelity `decode_carried`. **Observational**: compared after decode, not as text (F1) | A codec that renames, drops or reshapes a field, or loses a bag key on its own host |
| G2 Concept preservation | Projection: losses are exactly the concepts where s ≠ π s | A codec that drops a shared concept silently (F1-class) |
| G3 Host-to-host copy | Projection `round_trip` and the plan's apply table, end to end | A regression in `apply HOST --to HOSTS` |
| G4 Write safety | Write merge: untargeted entries, rest pass-through, no write over an unparseable file; backup before the merge | A merge that moves, rewrites or drops what it was not asked to touch |
| G5 Apply idempotence | Write merge `merge_idem` and `second_write_unchanged`; plan `replan_writes_nothing`, `apply_converges` and `diff_after_apply` (restated by D17: after an apply with no `!`, diff exits 0 or 1) | A merge or plan that rewrites on every run (for example one that compares the raw source to a lossy host); a diff that reports a difference right after apply |

## Future kinds

A new kind adds a spec type, its codecs and possibly a `Layout` case (a skill is a directory, not a table). `Address`, `Place`, `Location`, `Plan` and the four cornerstones are reused unchanged, since none of them mentions servers. `ServerSpec` is untouched.

## Alternatives considered

| Question | Options | Chosen, and why |
|---|---|---|
| The round-trip law | inverse (`decode∘encode = id` on expressible specs) vs projection | Projection (D7): it holds for every spec, makes losses computable, and states what A → B → A gives. The inverse form left inexpressible specs outside the law. |
| Unsafe losses | refuse servers that lose something "unsafe" (a disabled flag) vs best effort | Best effort (D3). Refusing hides servers the user asked for; the loss is stated and the host's behaviour without the concept is the host's. |
| Host-only keys | "undecodable keys" vs a per-host bag | Bag (D6). Every key a host defines decodes, and same-host fidelity holds. |
| Values | strings with host syntax vs templates of parts | Templates (D2). Translating `${X}` to `{env:X}` needs the reference as data. |
| OpenCode layout for new files | flat (V1 reads it) vs native (V2's own choice) | Native (D11): users migrate to V2; V1 users get a note. |
| A broken target entry | skip vs overwrite | Overwrite (D16): applying may be exactly the fix; the backup keeps the old entry. |
| diff's exit code | 1 on any difference (R02) vs the set relation | Set relation (D17): "is the profile fully applied?" is a subset question, and the answer is in the code |
| save back from a host | copy the host's view vs merge it into the profile | Merge by default, copy with `--replace` (D18): a copy erases what the host cannot see, so apply then save would lose data |
| Order of new entries | batch order vs name order | Name order (D20): outputs read the same whatever order the command line gave |
| Conflicts when moving an entry | the target wins; a fallback to the source host's view; the source wins and compatible values are kept | Source wins, unset keeps the target (M5): one rule for every move with no exception; dry runs and backups cover mistakes; the current code already does it; `--replace` gives the strict copy |
| Formal specs | prose only vs Lean for the cornerstones | Lean for the four host-independent cornerstones (D8); host facts stay in prose with citations, because a proof about a host's syntax would only restate the companion. |

## Risks and mitigations

| Risk | Mitigation |
|---|---|
| A host's reference syntax or escape is misread, so a value reads back differently (A3 fails for that host) | Each codec ships a printer and parser per field, tested against real-shaped files (G1); the companion cites each syntax |
| Docs-only hosts (Cursor, Kiro, Copilot CLI) behave differently from their docs (unknown-key handling, one bad entry failing the file) | Open items per codec leaf; codecs never emit an invalid entry; G4 backups |
| OpenCode V1 users lose their config when a native entry is written | The plan's Location note; the backup; `restore --batch` |
| The concept list drifts from the types | Computed from the types (no hand-kept list); D10's field list reproduced from the companion's table |
| A spec in Lean proves something weaker than intended | Adversarial review by witness; every formal line traced to its statement; excluded wrong implementations per cornerstone |
| A host keeps or drops a concept for a reason other than its value and the transport (A5 fails), so a save does not read back as the host entry | Every dependency in the companion is on the transport; the codec's G1 round trip after a save catches a new one |
| Implementation drifts from the specs | Differential random testing of each codec layer against the Lean models (formalizing-specs ladder), planned in the roadmap |

## Open items

No question is open for the PI. The last inferred choice was acked with the report: `apply --replace` copies each entry exactly but removes no other entry of the target, unlike `save --replace` on a profile (V2d, M7). What remains belongs to later work.

**Phase 3, the profile-format sitting**

- How a `Value` is serialized in a profile file (parts, or a canonical string syntax with an escape).
- How the bag is serialized, and whether profiles store defaults as absent (A1) or explicitly.
- Whether a profile records which host an entry was saved from (useful for losses, not needed by the lens).

**Codec leaves (phase 4), from the companion's open items**

- Unknown-key handling on Cursor, the Copilot CLI and Kiro, and Gemini's value coercion.
- LM Studio's `timeout` unit; Claude Code's `timeout` minimum and JSON comments; Cursor's remote `type` values and comments.
- Kiro: interpolation outside `env` and `headers`, defaults and escapes, and the `type` value set.
- Codex: whether one bad entry aborts the whole config, and its default timeouts. OpenCode V2: the scope of an invalid entry.
- The meaning of `OAuth.enterprise_managed` on each of VS, KI and CX (D22), checked first in each of those leaves.
- The four candidate shared concepts (OAuth off switch, OAuth grant or mode, CC remote `tools`, display text) stay bag keys until a leaf shows two hosts mean the same.

**Limits of the formal specs, recorded**

- `args` is carried all or nothing (D15, `carryList`). The projection model treats a server as concepts, not as each argument, so the per-argument rule is checked by the template project and by each codec's tests, not by the projection law.
- No instance of the syntax law (A3) is proved for a field whose references take defaults and whose literals may hold `$` (Claude Code `args`). The second review checked the printer's injectivity on 5114 carried values; the instance is a codec-leaf test.
- The plan's relation is proved for any target with the three merge laws and for the targets built from hosts; the per-host `THost` values (what each host keeps under each transport) come from the companion and are not proved.

## Roadmap handoff

This report and the frozen Lean specs are the input of the phase 4 roadmap (managing-roadmaps), after the profile-format sitting. Each host codec becomes a leaf that starts by re-reading its host section of the companion, and each cornerstone's model becomes the oracle of its differential tests.
