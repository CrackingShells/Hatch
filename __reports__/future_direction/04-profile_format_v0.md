# Profile format v0: the file Hatch owns

Status: accepted by the PI on 2026-12-18, after the profile format sitting and three review passes. Type: architecture. Builds on [`03-ir_spec_v0.md`](03-ir_spec_v0.md) (accepted) and [`02-cli_surface_study_v1.md`](02-cli_surface_study_v1.md). Feeds the phase 4 roadmap. Formal specs: [`__design__/profile_format/`](../../__design__/profile_format/).

## Executive summary

- **Problem.** Profiles are the only file format Hatch owns, and the IR spec left four questions about it open: how a `Value` is written, how the bag is written, whether defaults are stored, and whether a profile records its source host. R01 adds a fifth (risk 1, a schema version) and an invariant (8, secrets are references by default). A wrong shape here is expensive later, since profiles go to git and dotfiles repositories.
- **Result.** One TOML file per profile, `<name>.toml`, holding `schema = 1` and one `[servers.<name>]` table per server in the IR's field names. A value is one string in the template syntax the CLI already uses (`Bearer ${TOKEN}`, `${dir:project}`, `$$` for a literal `$`). A bare name is looked up in the profiles directory; a path is itself a place, which is how a repository carries a team profile. Defaults are absent. Nothing records where an entry came from. Hatch writes canonical bytes, so a save that changes nothing does not touch the file.
- **Secrets.** `save` refuses a new literal secret, names it (never its value) and writes nothing. `--redact` turns it into a reference, and `--keep-secrets` stores it. A reference the profile already holds sticks, in every mode. Formally `save = put ∘ redact`, and `save --replace` copies the redacted entry, so `--replace` cannot slip a secret past the refusal (this qualifies D18's "copies exactly" at secret places, RD5). The merge's laws survive: saving twice is saving once, and saving right after an apply writes nothing.
- **Formalized.** Two new Lean projects beside the frozen IR specs. The value syntax proves the round trip both ways and rejects a lone `$`, a stray `$` inside a reference and an empty name. Redaction proves the lens laws above and that no new literal secret reaches a profile without `--keep-secrets`, with or without `--replace`. Both pass the formalizing-specs gates and are frozen, after three adversarial review passes; the last raised only two wording nits, and all twenty-one findings are closed (see Review). The TOML layer is tested, not proved.
- **Non-goals.** No code and no roadmap. Also out: resolving references at apply time (`--resolve-env`, an open item), profile scopes (profiles have none, R02), a search path, and kinds other than MCP servers. Their table is reserved by the schema rule.
- **Biggest risks.** Secret detection works by name, so it misses a secret under an innocent key (it warns on `args` and `url`, and never blocks). A hand-written comment is lost at the next Hatch write (stated, not prevented). A host's GUI launch may not see the shell's environment, so a redacted reference resolves to nothing there.

## Vocabulary

| Term | Meaning |
|---|---|
| **profile** | A named set of servers in the IR, stored in one file. It has no scope. |
| **profile file** | `<name>.toml`, in the profiles directory or anywhere a path points. |
| **profiles directory** | `--profiles-dir`, else `$HATCH_PROFILES_DIR`, else `~/.hatch/profiles` (R02). |
| **template string** | A value written in the template syntax: literal text with `${…}` references. |
| **reference** | An `EnvRef`, `DirRef` or `HostRef` part of a value. Hatch never resolves one. |
| **literal secret** | Literal text in a secret place: an env key or header named like a credential, or an OAuth client secret. The default of a reference counts (`${TOKEN:-sk-123}` holds one). A `Bearer `/`Basic ` scheme alone is not one. |
| **new secret** | A literal secret in the host entry that the profile entry neither holds as a reference (sticky) nor holds as the same literal (kept). |
| **canonical bytes** | What Hatch writes for a profile: one string per value, fixed key order, defaults absent. |
| **stated loss** | A change the user is told about with its reason (IR spec D7). |

## Where profiles sit

```mermaid
graph LR
    subgraph places
        H1[host file<br/>claude-code:user]
        H2[host file<br/>cursor:project]
        P1["profile<br/>~/.hatch/profiles/dev.toml"]
        P2["profile by path<br/>./.hatch/team.toml"]
    end
    C1[host codec] --- H1
    C2[host codec] --- H2
    PC["profile codec<br/>TOML + template syntax"] --- P1
    PC --- P2
    C1 --> IR[(IR: ServerSpec)]
    C2 --> IR
    PC --> IR
    IR --> L["move rule<br/>put / transfer (M5)"]
    L --> R[redaction<br/>save only]
```

A profile is a place like a host. Its codec carries every concept (`THost.id` in the projection spec), so a profile causes no loss of its own, with two exceptions, both stated: a bag key whose value holds a null is dropped (N6), and comments go (N8). With the first, the profile codec is not `THost.id` but a host that drops those keys, and the projection's laws hold for it as for any host.

## The file

### Worked example: `dev.toml`

```toml
schema = 1

[servers.filesystem]
command = "npx"
args = [
    "-y",
    "@modelcontextprotocol/server-filesystem",
    "${dir:project}",
]
enabled = false

[servers.github]
protocol = "http"
url = "https://api.githubcopilot.com/mcp/"

[servers.github.headers]
Authorization = "Bearer ${GITHUB_TOKEN}"

[servers.github.tools]
deny = [
    "delete_repository",
]

[servers."io.github.acme/search"]
command = "uvx"
args = [
    "acme-search",
    "--budget=$$5",
]

[servers."io.github.acme/search".env]
ACME_TOKEN = "${ACME_TOKEN}"
LOG_LEVEL = "${LOG_LEVEL:-info}"

[servers."io.github.acme/search".timeouts]
startup_ms = 20000

[servers."io.github.acme/search".extensions.codex]
required = true
```

This is exactly what `tomli-w` 1.2.0 writes from the IR in field order. `tomllib` reads it back, and writing it again gives the same bytes (checked once for this report). It shows the following:

- the transport is chosen by key: `command` for stdio, and `url` with `protocol` for remote;
- `enabled = false` is present because it is not the default, and `enabled = true` is absent;
- a reference to the project directory, an env reference with a default, and a literal `$` written `$$`;
- a registry-style server name, quoted by TOML;
- a bag key for one host.

### Entry shape (N3)

| IR | In the file | Notes |
|---|---|---|
| `Stdio` | `command`, `args`, `env`, `cwd`, `env_file` | `command` present means stdio; `args = ()`, an empty `env` and an absent `cwd` are not written |
| `Remote` | `protocol`, `url`, `headers`, `headers_helper` | `url` present means remote; `protocol` (`auto`, `http`, `sse`, `ws`) is required; empty `headers` are not written |
| `enabled` | `enabled` | written only when `false` |
| `ToolPolicy` | `[….tools]` `allow`, `deny`, `auto_approve` | `allow` absent is `None` (all tools); `allow = []` is `Some(())` (no tool), not a default, and is written; empty `deny` and `auto_approve` are defaults and absent; `auto_approve = "*"` is AllTools |
| `Timeouts` | `[….timeouts]` `startup_ms`, `tool_ms` | integers; absent means host default |
| `OAuth` | `[….oauth]` with the IR's nine field names | `oauth = None` writes nothing; `OAuth()` with every field at its default writes an empty `[….oauth]` table, which reads back as `OAuth()`; `enterprise_managed` written only when `true` |
| `extensions[host]` | `[….extensions.<host-id>]` | native keys and values verbatim; an empty bag for a host is not written |

Every `Value` field (command, each arg, each env and header value, cwd, env_file, url, headers_helper, and the OAuth value fields) is a template string. Names and keys are plain strings: tool names, scopes, env keys and header names. Bag values are JSON values written as TOML (string, integer, finite float, boolean, array, table), never read as templates, so a `$` there is just a `$`. A TOML date or time, `nan` or `inf` in a bag is not a JSON value and is a load error.

Rules a loader checks: exactly one of `command` and `url`; `protocol` with `url` only; no `stdio` field under `url` and no remote field under `command` (the IR's `wf`); no key outside this table and the bag (N5); every template string parses; every host id in `extensions` and in a `${<host>:…}` reference is a known `HostId`; every bag value is a JSON value.

### Value grammar (P2)

```
value    := ( lit | "$$" | ref )*
lit      := any character but "$"
ref      := "${" name ( ":-" text | ":" expr )? "}"     name never empty
name     := ( any character but "$" "}" ":" | "$" ( "$" | "}" | ":" ) )+
text     := ( any character but "$" "}"     | "$" ( "$" | "}" ) )*
expr     := ( any character but "$" "}"     | "$" ( "$" | "}" | "-" ) )*
            a leading "-" is written "$-"
```

| Written | Reads as |
|---|---|
| `${NAME}` | `EnvRef(NAME)` |
| `${NAME:-text}` | `EnvRef(NAME, default text)` |
| `${dir:project}`, `${dir:home}` | `DirRef(project)`, `DirRef(home)`; any other `${dir:…}` is an error |
| `${<host>:<expr>}` | `HostRef(host, expr)`, for example `${vscode:input:api-key}` |
| `$$` | a literal `$` |
| `$` followed by anything but `$` or `{`, or at the end | **load error**, so `$VAR` is never guessed |
| inside a reference, `$` before any other character; `${}`, `${:x}`, `${:-}` | **load error**, so `${X:-${Y}}` and `${X:-pa$ss}` are never read silently (VD4) |

The printer is canonical (decision VD2). It doubles every literal `$`. Inside a reference it escapes `$` and `}`, and in a name also `:` (decision VD1: OpenCode accepts `{env:a:b}`). In an expression it escapes a leading `-`. Nothing else is escaped. The reader accepts only these escapes. The one redundant spelling it accepts is `$-` later in an expression, and Hatch rewrites it canonically at its next write.

### Canonical output (N4)

The servers are sorted by name (D20). Each entry's keys follow the IR order above, and `tomli-w` puts sub-tables after scalars. The keys of every mapping inside an entry (`env`, `headers`, each bag and each table inside a bag) are sorted by code point before `dump`, so two equal profiles read from hosts that order keys differently write the same bytes; within a table `tomli-w` then writes the scalar keys, in that order, before the sub-tables. Defaults are absent. Lists keep their IR order, which is sorted for tool lists (I3) and authored for `args`. The same profile always gives the same bytes. `save` compares bytes and leaves the file untouched when they are equal, so git sees no change and no backup is taken.

## Decisions

### Taken with the PI (2026-12-18)

| Id | Decision |
|---|---|
| P1 | **TOML**, one file per profile, `<name>.toml`. Read with `tomllib`, written with `tomli-w`, so there is no new dependency. |
| P2 | **A value is one string** in the template syntax above. It is the same syntax the CLI accepts (`--env K=${V}`) and `show`/`diff` print. |
| P3 | **Locations.** A bare name resolves in the profiles directory. A place that contains `/` or ends in `.toml` is a profile file path: `apply ./.hatch/team.toml --to cursor:project`, `save claude-code --as ./.hatch/team.toml`. There is no search path and no shadowing, and profiles still have no scope. N11 says which verbs take a path. |
| P4 | **Secrets.** A plain `save` refuses a new literal secret. It names each one by server, concept and key, never by value, writes nothing, and asks for `--redact` or `--keep-secrets`. The two flags are exclusive. |
| P5 | **Sticky references.** Where the profile entry holds a reference, a plain `save` keeps it, notes it, and refuses only on new secrets. `save = put ∘ redact`. The reference sticks under `--keep-secrets` too (RD4). |
| P6 | **Defaults (A1).** Hatch writes defaults as absent. A hand-written default (`enabled = true`) is accepted and dropped on load. The plan notes that merge then keeps the host's value there, so a forced default needs `--replace`. The next Hatch write removes the key. |
| P7 | **No provenance.** A profile does not record which host an entry came from. No verb or law needs it, and it would churn the file in git. |
| P8 | **Lean for the value syntax and redaction**, in two new projects. The frozen IR projects stay unedited. The TOML layer is tested. |

### Inferred in the plan, for ack with this report

| Id | Decision |
|---|---|
| N1 | **Names.** The file stem is the profile's name, and the name is not stored in the file. Allowed: `[a-z0-9][a-z0-9_-]{0,63}`. Lowercase only, so no two names collide on a case-insensitive file system; no dot, so the `.toml` rule is unambiguous. A host id and `all` are refused. |
| N2 | **Schema version.** `schema = 1`, an integer, required. A reader refuses a higher version and names it. An older version is upgraded on read and rewritten at the next Hatch write. A new kind (skills) adds a top-level table beside `servers` and bumps the version. |
| N3 | **Entry shape**, as in the table above: flattened, transport chosen by key, IR field names in snake_case, the bag verbatim under `extensions.<host-id>`. |
| N4 | **Canonical output**, as above. |
| N5 | **Unknown keys** outside a bag are a load error that names the file and the key (`extra="forbid"`, validated at the edge). |
| N6 | **A null in a bag value** cannot be written in TOML. The innermost table key whose value holds the null is dropped (`x = null` and `x = [1, null]` drop `x`; `x = {a = null, b = 1}` drops `x.a` and keeps `x.b`), as a stated loss naming the full key path in dotted TOML form. The rule descends through tables only: a null anywhere inside an array, a table inside it included (`x = [{a = null}]`), drops the array's own key. Dropping only an array element would change what the array means; dropping more than the nearest key would lose sibling settings (a host's per-tool table). None of the PI's nine host files holds one. |
| N7 | **Profile writes** get a backup and an atomic write in the same batch as host writes, so `restore --batch` restores profiles too. New files are created with mode 0600. |
| N8 | **Comments** in a hand-edited file are lost when Hatch rewrites it. `save` states this when the old file has a line starting with `#`. |
| N9 | **Secret detection.** Places: env keys and header names matching `TOKEN`, `SECRET`, `KEY`, `PASSWORD`, `PASS`, `AUTH` or `CREDENTIAL` (case-insensitive), plus `Authorization`, `Proxy-Authorization` and `Cookie`, and every `oauth.client_secret`. A value there holds a literal secret when it has literal text beyond a `Bearer `/`Basic ` scheme, or a reference with a non-empty default. The literal part is redacted, a default is dropped, and the scheme stays. Names: env key `K` becomes `${K}`; header `H` on server `S` becomes `${S_H}`; the client secret becomes `${S_OAUTH_CLIENT_SECRET}`, all in upper snake case. Two derived names that collide refuse the save when the values they stand for differ, whether the two places are in one server or in two of the same profile; equal values share the name (Q-019, PI 2027-01-02). The refusal names the places, never the values, and nothing is saved. Matching literals in `args` or `url` only warn. `add --to PROFILE` with a literal counts as explicitly given (R01 invariant 8), so it is stored. |
| N10 | **Hatch never resolves references.** A value reaches each host in that host's syntax. A host without reference syntax (Claude Desktop, LM Studio) drops the value, as a stated loss (T7). |
| N11 | **Path places.** A path is accepted wherever a verb takes a profile place: `diff`, `apply`, `unapply`, `add`, `remove`, `save --as` and `profile show`. `show` reads hosts only, so `show ./x.toml` is answered as `show dev` is (R02 decision 11): it points to `profile show`. A relative path resolves against `-C DIR` when given, else the working directory, as project scopes do, so a command means the same with the `-C` it prints; the accepted cost is that under `-C` a relative path is not the shell's. `profile list`, `profile delete` and `profile rename` manage the profiles directory only; a file at a path belongs to its repository and is managed with git. A path is never checked against N1: it cannot be read as a host id, since it holds `/` or ends in `.toml` (`claude-code.toml` is a file in the working directory). |

### Recorded by the Lean, for ack with this report

| Id | Kind | Decision |
|---|---|---|
| VD1 | ambiguity | A name escapes `:` (`${a$:b}`), and an expression escapes a leading `-` (`${vscode:$-x}`), so every name a host accepts can be written and no host reference reads as a default. Neither case arises in practice today. |
| VD2 | ambiguity | The printer escapes exactly what the grammar needs. This makes N4 hold across implementations and makes "read then write gives the same string" true. |
| VD3 | assumption | No host id is `dir`, which is reserved for directory references. True of all twelve host ids. So a `${dir:…}`-named host reference never reaches the printer: the loader checks host names against `HostId`, and so do the host codecs. |
| VD4 | ambiguity | Inside a reference, only the escapes the printer writes are read; any other `$` is a load error, and so is an empty name. Found by review (F9, F10). |
| RD1 | assumption | Secret places, literal-ness and derived names are per-key facts (N9). Lean takes them as given, as the projection takes host syntaxes. Default text counts as literal (F4). |
| RD2 | assumption | A host never makes literal secret text out of a value that holds none. It keeps, drops a default, or drops the value (D13, T7, N10); Hatch never resolves a reference, and a codec reads back what it writes (A3: Claude Code's `${CLAUDE_PROJECT_DIR:-.}` reads back as `DirRef(project)`). Needed only for apply-then-save. |
| RD3 | ambiguity | A literal the profile already holds (from `--keep-secrets`) is not new, in every mode: neither refused nor redacted. A rotated one is new. `--redact` acts only on what a plain save would refuse, so it never rewrites a value the name heuristic matched and the user chose to keep (F13). The way back from `--keep-secrets` is one edit of the profile, the literal replaced by `${NAME}`, which then sticks (F3). The other way is symmetric: a value a first `--redact` turned into a reference by mistake (`TOKENIZERS_PARALLELISM`) is edited back to its literal, which is then held and passes in every mode (F21). |
| RD4 | ambiguity | The profile's reference sticks in every mode, `--keep-secrets` included. `--keep-secrets` lets a new literal in; it does not overwrite a reference the user chose (F2). |
| RD5 | ambiguity | `save --replace` redacts the host entry against the profile entry and refuses as a merge does, then copies the redacted entry. The profile's references stick; everything else at that entry is replaced (F1). This qualifies D18 and R02's `save --help` ("exactly the source's") at secret places that hold a reference: even `--replace --keep-secrets` keeps the reference, and `diff HOST PROFILE` afterwards still shows `~` there. To store the literal, remove the reference from the profile first (F14). |

### The brief's checklist, mapped

| Open point (IR spec, R01, brief) | Settled by |
|---|---|
| Location of profiles; path vs name | P3, N1, N11 |
| File format; one file per profile | P1 |
| Schema version field | N2 |
| How a `Value` is written | P2, VD1–VD4 |
| How the bag is written | N3, N4, N6 |
| Defaults absent or explicit | P6, N4 |
| Whether a profile records its source host | P7 |
| Secrets by reference; redaction | P4, P5, N9, N10, RD1–RD5 |

## Key flows

### Save, with redaction

```mermaid
sequenceDiagram
    participant U as User
    participant CLI
    participant HC as Host codec
    participant PC as Profile codec
    participant R as Redact
    participant L as Merge (put)
    participant F as File layer
    U->>CLI: hatch save claude-code --as dev [--redact | --keep-secrets] [--replace]
    CLI->>HC: decode host entries (h)
    CLI->>PC: load dev.toml (p): parse, schema check, normalize defaults
    PC-->>CLI: profile, or a load error (nothing written)
    loop each server
        CLI->>R: redact(mode, h, p)
        R-->>CLI: findings, or r with notes (stuck, redacted)
    end
    alt plain and any finding
        CLI-->>U: refuse: server · concept · key for each; nothing written (exit 2)
    else
        CLI->>L: put(p, r) per server, D18; r itself with --replace
        L-->>CLI: new profile entries
        CLI->>PC: print canonical bytes
        alt bytes equal the file
            CLI-->>U: dev: nothing to save
        else
            CLI->>F: backup, atomic write (0600 if new)
            CLI-->>U: plan with notes and stated losses
        end
    end
```

What the user sees:

```
$ hatch save claude-code --as dev
error: 2 literal secrets in claude-code:user; nothing was written
  github                 headers.Authorization
  io.github.acme/search  env.ACME_TOKEN
Run again with --redact to store references (Bearer ${GITHUB_AUTHORIZATION}, ${ACME_TOKEN}),
or with --keep-secrets to store the values in dev.toml.                         exit 2

$ hatch save claude-code --as dev --redact
save claude-code:user → dev   ~/.hatch/profiles/dev.toml
  ~ github                 headers.Authorization  redacted → Bearer ${GITHUB_AUTHORIZATION}
  ~ io.github.acme/search  env.ACME_TOKEN         redacted → ${ACME_TOKEN}
note: set GITHUB_AUTHORIZATION and ACME_TOKEN where the hosts run.
dev: 2 changed, 1 kept.
```

### Load

Reading a profile is: read the bytes, parse the TOML, check `schema`, check keys and shapes (N5, `wf`), parse every template string, then drop explicit defaults (P6). The first failure stops the load with the file and the TOML key path. It never falls back to a partial profile.

## Contracts and invariants

```
load(place)                     → Profile | LoadError(path, key_path, reason)
dump(profile)                   → bytes            # canonical, N4
resolve(place, profiles_dir)    → Path | Refusal   # P3, N1
save(mode, replace, a, p, h)    → Refused(findings) | Saved(entry, notes, losses)   # per server
```

Invariants:

1. `load(dump(p)) = p` for every profile without a null in a bag (P8: proved for values, tested for TOML).
2. `dump(load(b)) = b` for every file Hatch wrote (canonical bytes).
3. A profile file never holds a key at its default once Hatch has written it.
4. Without `--keep-secrets`, every literal secret in a saved profile is the profile's own: the same value under merge (`no_new_literal`), and under `--replace` the profile's value or the host's rendering of it (`no_new_literal_replace`).
5. `save` twice with the same host is `save` once, in every mode and with or without `--replace` (`save_twice`). `save` by merge right after `apply` writes nothing, in every mode (`apply_then_save`); `save --replace` after `apply` drops what the host could not hold, as D18 says.
6. Hatch never reads a secret's value into its output: refusals and notes name places, never values.

### Error model

| Kind | When | What the user sees |
|---|---|---|
| Load error | TOML syntax; `schema` missing or newer; unknown key (N5); both or neither of `command`/`url`; `protocol` missing; a field outside its transport; a template string with a lone `$`, a stray `$` inside a reference, an empty name, an unclosed `${` or an unknown `${dir:…}`; an unknown host id in `extensions` or in a host reference; a date, time, `nan` or `inf` in a bag | file, TOML key path, reason; nothing written; exit 2 |
| Refusal | a new literal secret under plain `save`, with or without `--replace` (P4, RD5); two derived names that collide under `--redact` (N9, tested in the codec, not in Lean); a profile name that is a host id, `all`, or not in N1's set; `--redact` with `--keep-secrets` | the places, never the values; nothing written; exit 2 |
| Stated loss | a bag key whose value holds a null (N6); comments in the old file (N8) | listed in the plan, with the reason |
| Note | a sticky reference kept over a host literal (P5); an explicit default dropped on load (P6); a secret-like literal in `args` or `url` (N9) | listed in the plan; the write proceeds |

## Formal cornerstones

Two formalizing-specs projects under [`__design__/profile_format/`](../../__design__/profile_format/), in Lean v4.36.0, core only. Each depends on a frozen IR project by path, and neither edits it.

| Cornerstone | What it fixes | Excluded wrong implementations | Gates |
|---|---|---|---|
| [value_syntax](../../__design__/profile_format/value_syntax/) | The grammar as a one-character-at-a-time reader. The parser returns a value exactly when that value is in normal form and the grammar reads the string as its meaning. The printer writes a canonical string the grammar reads back. Consequences: write-then-read gives the value, for every value in scope (normal, no empty name, no host `dir`) (`round_trip`); read-then-write gives the string, for canonical strings (`print_parse`); any two implementations agree (`syntax_unique`); a lone `$`, `$VAR`, a stray `$` inside a reference and an empty name are errors (`stray_escape_rejected`, `parse_wf`) | escaping `$` only before `{` (a literal `a$` before `${X}` breaks); a parser reading `$VAR`; an unescaped `}` in a default; an unescaped `:` in a name; escaping more than needed (not canonical); a reader taking `$` before any character as that character | PASS (22 lines, 4 decisions) |
| [redaction](../../__design__/profile_format/redaction/) | `save = put ∘ redact`, and `save --replace = redact`, with the three modes, place by place: clean values pass, profile references stick and held literals pass in every mode, new literals are refused, redacted or stored. The outcome is unique (`redaction_unique`). Consequences: saving twice is saving once (`save_twice`, no assumption on literals), saving by merge after an apply writes and notes nothing, in every mode (`apply_then_save`), no new literal without `--keep-secrets` (`no_new_literal`, `no_new_literal_replace`), and a refusal names exactly the new secrets (`refusal_names`; the codec's refusal on colliding names is tested, not proved) | references that do not stick; refusing a literal the profile already holds; `--redact` dropping the secret; a plain save writing the literal; `--redact` rewriting held literals; `--replace` copying the host entry unredacted | PASS (23 lines, 5 decisions) |

The redaction project reuses the projection project's `put`, `put_idem` and `get_put` unchanged. Redaction keeps the lens laws because it only changes the host entry at secret places, to values that a second save classifies the same way (`resave_at`).

## Review

Two adversarial passes, each by a reviewer in a separate thread using review by witness (witnesses written before the proofs were read). The first found nothing blocking, eight should-fix and four nits (F1–F12). The second checked the fixes, confirmed all twelve closed, and found two should-fix and four nits in what they introduced (F13–F19, F14 and F13 the substantive ones). A third pass checked those fixes, confirmed all seven closed, and found two wording nits (F20, F21) and no new line or decision, which ends the loop. Each finding is closed by a line, a decision or report text; both projects pass the gates and are frozen (`spec.lock`).

| Id | Finding | Closed by |
|---|---|---|
| F1 | `--replace` was not modelled; a raw copy would let a literal past the refusal | RD5, R23; `write`, `replaceCopies_excluded`, `no_new_literal_replace` |
| F2 | Whether a reference sticks under `--keep-secrets` was unsaid | RD4, R3; `example_keep_sticky` |
| F3 | No way back from `--keep-secrets` but a hand edit | RD3: the hand edit is the way back, stated; the first fix (`--redact` redacts held literals) was withdrawn by F13 |
| F4 | A secret in a reference's default (`${T:-sk-…}`) was not a literal, and counting it broke the host assumption | RD1, N9: default text is literal; RD2 weakened to `NoNewLit`; `save_twice` no longer needs it |
| F5 | Key order of `env`, `headers` and bags was not canonical | N4: every mapping inside an entry is sorted |
| F6 | `allow = []`, `OAuth()`, empty `args`/`env`/`headers`/bag unstated | N3 table rows |
| F7 | TOML dates and `nan` in bags; what a null in an array drops | N3 bag value rule; N6 drops the whole key; the profile codec as a host |
| F8 | Path places: which verbs, relative to what, and N1 | N11 |
| F9 | `${X:-${Y}}` and `${X:-pa$ss}` read silently | VD4, V21; strict escapes, `stray_escape_rejected`, `lenient_excluded` |
| F10 | Empty names and unknown hosts in references | VD4: empty names are errors; the loader checks host names against `HostId` |
| F11 | `refusal_names` covers only plain-mode refusals | Stated in the cornerstone table and the error model; R15 |
| F12 | `round_trip` holds for values in scope only; a host `dir` is unprintable | V7 states the scope; VD3 says why no such value arises |
| F13 | The F3 fix let `--redact` rewrite held literals with no per-key way out (`TOKENIZERS_PARALLELISM=false`) | RD3: held literals pass in every mode; `redactsHeld_excluded`; R10 holds in every mode again |
| F14 | RD5 changes D18 and R02's `--replace` text; invariant 4 overstated | RD5 owns the qualification and the `diff` consequence; invariant 4 and R11 worded as the theorem |
| F15 | VD2 cited a spelling VD4 now rejects | VD2 rewritten |
| F16 | R3's origin, R10's merge-only scope, V21's and R4's traces | R3 inferred with RD4; R10 and invariant 5 say merge; traces added |
| F17 | No excluded witness for the RD3 change | `redactsHeld_excluded` |
| F18 | Sort order vs `tomli-w` layout; N6 too coarse; `${CLAUDE_PROJECT_DIR:-.}` against RD2 | N4 states both; N6 drops the innermost key; RD2 rests on A3 read-back |
| F19 | `show PATH` and `-C` for paths | N11 |
| F20 | N6 unclear for a null inside an array of tables | N6: the rule descends through tables only |
| F21 | The way back from a mistaken `--redact` was unstated | RD3: edit the reference back to the literal |

## Alternatives considered

| Question | Options | Chosen, and why |
|---|---|---|
| File format | TOML; JSON; YAML | **TOML.** Comments and readable diffs for git; `tomllib` is in the standard library and `tomli-w` is already a dependency. JSON has no comments, and YAML needs a new dependency and has implicit typing (`no` read as false). Accepted cost: TOML has no null (N6). |
| Values | one template string; a table of parts (`[{lit=…},{env=…}]`); each host's native spelling | **One string.** It reads as people write configs, is the CLI's own syntax, and diffs cleanly. A table of parts is unambiguous but unreadable. Native spelling would tie a profile to one host. Accepted cost: an escape (`$$`), which the printer always writes. |
| Where profiles live | a search path (project, then user); a path is a place; only the profiles directory | **A path is a place.** A repository carries its team profile without any lookup rules, and a bare name keeps R02's behaviour. A search path would bring shadowing, the question "which `dev` did I apply?", and a profile scope that R02 removed. |
| Literal secrets | refuse without a flag; redact by default; warn and store | **Refuse.** Nothing is written that the user did not choose. Redacting by default writes a reference to a variable that may not exist yet, silently. Warning and storing puts the secret in git. |
| A profile reference over a host literal | the profile's reference sticks; the host's value wins; always refuse | **Sticks.** After `apply`, a host without reference syntax holds the resolved value. A later save must not turn the profile's reference back into a secret, or refuse every time. |
| Defaults | refuse a written default; accept, normalize and note; store defaults explicitly | **Accept, normalize, note.** Hand-written files are forgiven. One representation keeps A1 and the merge simple. The note tells the user that a default does not force a value under merge. |
| Provenance | record the source host per entry; do not | **Do not.** No verb or law reads it, and it changes on every save from another host. |
| Lean scope | none; value syntax only; value syntax and redaction; also the TOML layer | **Value syntax and redaction.** These are the two parts where a plausible implementation is subtly wrong. The TOML layer is a library call checked by a round-trip test. |

## Risks and mitigations

| Risk | Mitigation |
|---|---|
| A secret under an innocent key name is not detected and reaches git | Name list from N9, plus a warning on secret-like literals in `args` and `url`; profiles created 0600; documented as a heuristic, not a guarantee |
| A non-secret value under a credential-like name (`TOKENIZERS_PARALLELISM`) is refused or redacted | `--keep-secrets` stores it, or one edit of the profile restores it after `--redact`; either way it is then held and passes every later save (RD3) |
| A redacted reference resolves to nothing because a GUI-launched host does not see the shell's environment | `save --redact` notes which variables to set; `apply` states which references reach hosts without reference syntax; `--resolve-env` is an open item |
| A hand-edited profile loses its comments | Stated on save (N8); the backup keeps the old file |
| Two implementations write different bytes for one profile, and git churns | Canonical printer proved unique (VD2); `dump` tested on fixtures; the same `tomli-w` version pinned |
| A host's reference syntax contains `${dir:…}`-like text that clashes | HostRef expressions are escaped; VD3 records the reserved word |
| The schema needs to change | `schema` field from day one (N2); upgrades on read |
| A spec in Lean proves less than intended | Adversarial review by witness before freeze; excluded wrong implementations per cornerstone |

## Open items

- **`apply --resolve-env`.** Writing resolved values to hosts that cannot hold references, on request only. Outside this spec, and it would bring secrets back into host files.
- **GUI-launched hosts and the environment.** Whether a codec leaf should warn when a host started from the dock will not see shell variables (macOS), per host.
- **Secret name list.** N9's patterns are a first set; a codec leaf may extend them from a host's own list (Gemini redacts env names by a similar list).
- **Literal-ness of `headers_helper` and `env_file`.** These hold commands and paths, not secrets, and are not secret places in N9.

## Roadmap handoff

The phase 4 tree (`dirtree-rdm`, umbod topic `foundation-rework`) keeps its shape. This report feeds two leaves:

- `ir/build/profile_store.md`: the TOML codec for profiles, path-as-place resolution, the name rules, load errors, canonical `dump`, and the redaction and refusal logic. Plus a differential test of the value printer and parser against `value_syntax`'s model, and of redaction against `redaction`'s model.
- `finalize/profile_commands.md`: the `save` flags `--redact` and `--keep-secrets`, the refusal and note rendering, and the plan note for spelled-out defaults.

Nothing else moves.
