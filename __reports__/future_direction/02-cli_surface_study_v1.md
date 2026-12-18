# CLI surface study v1: verbs over places (design E″)

Status: agreed with the PI on 2026-12-17, including the three questions the probe raised (below). Feeds the IR sitting (the location type, `locate(address, project_dir)`) and the roadmap's cutover leaf. Type: findings.

## Delta from v0

v0 compared five surfaces and recommended E (`host` and `profile` nouns, with `copy`, `diff` and `loss` over locations). The PI's review reshaped E in three rounds:

| v0 (E) | v1 (E″) | Why |
|---|---|---|
| `copy` both saves and applies | **`save`** writes profiles, **`apply`** writes hosts | One verb for both directions was confusing; the verb now carries the direction |
| `loss` verb | dropped: `apply --dry-run` and `diff` show losses | "loss" means little on its own; a preview of the write is what the user wants |
| `host remove`, `host backup restore` | top-level **`remove`**, **`restore`** | Shorter; the `host` noun added nothing |
| `profile:NAME` prefix | a bare name: host ids are a closed set, any other name is a profile | No prefix to forget; a profile named after a host is refused |
| no rule between one-off and set operations | **2×2 rule** (below), plus `unapply` | The boundary between `add` and applying was unclear |
| `--project DIR` on some commands | **`-C, --directory DIR`** on every command, printed in every output | Project and local scopes only mean something relative to a directory |
| no aliases | `ls`, `cat`, `rm`, `undo`, `del`, `mv` | Unix habits |
| output unspecified | quieter rendering of today's reporter, one mock per verb | The rework rewrites every output anyway |

## The surface

```
hatch [-C DIR] [--profiles-dir DIR] <command>

Inspect        list (ls)   show (cat)   diff
Change hosts   apply   unapply   add   remove (rm)   restore (undo)
Profiles       save   profile {list (ls), show (cat), delete (del, rm), rename (mv)}
Maintenance    hosts   backups {list (ls), clean}
```

A **place** is a host address `HOST[:SCOPE]` (`all` = every installed host, `:*` = every scope) or a profile name. The verbs that relate or write places (`diff`, `apply`, `unapply`, `add`, `remove`) take both kinds; `list` and `show` read hosts, and `profile list` / `profile show` read profiles. The full help text, as probed, is in the appendix; it predates the settled questions and the `profile show` decision.

### The 2×2 rule

| | to hosts | off hosts |
|---|---|---|
| **one server you define** | `add fs --to claude-code,vscode --command npx --args @mcp/fs /tmp` | `remove old-api --from all` |
| **a set from a source** (profile or host) | `apply dev --to kiro,opencode` | `unapply dev --from gemini` |

`add` takes a definition, never a source. Copying one existing server is `apply claude-code --to cursor --servers github`. `add` and `remove` can also target one profile (`add search --to dev --url …`), never hosts and a profile in the same command.

### Decisions

1. **Direction by verb.** `apply` writes only hosts and `save` only profiles. `apply HOST --to HOSTS` is today's `mcp sync --from-host --to-host`.
2. **Names.** Host ids are a closed set and any other name is a profile. `save … --as cursor` is refused. A mistyped host reads as an unknown profile and fails before any write.
3. **Directory and scopes.** `-C, --directory DIR` (make's spelling; default: the current directory) on every command. Reads show user scope plus that directory's project and local scopes, labelled. Writes without a scope go to user scope. A host given as a source (`apply`, `unapply`, `save`) means its user scope. Hatch never merges scopes, because merging would mean modelling the hosts' precedence. Every output prints `project: <dir>`. Each codec's `locate(address, project_dir)` applies its own host's project-root rule (Mistral Vibe walks up the tree; Claude Code keys local scope by path in `~/.claude.json`).
4. **Absence is neutral, collisions are refused.** A scope with no file is a gray row where you are already looking, not a warning. Writing `:project` in an ordinary directory creates the file and reports it. Two cases are refused before touching a file: the host has no such scope (LM Studio, Claude Desktop have no project scope), and the address resolves to the same file as another scope. For Cursor, Gemini, Kiro, Codex, Augment and Vibe, project scope run from `~` *is* the user file.
5. **`unapply` is by content.** It removes the entries that still match the source; a same-name entry that differs is reported and kept unless `--force`. `remove` is by name, whatever the definition.
6. **`restore` is by time.** It puts a file back as it was before Hatch last wrote it. All files written by one command share a batch id, and `restore --batch ID` undoes that command everywhere. If something else changed the file since Hatch wrote it, restore shows the difference and stops unless `--force`. Restore infers nothing: a bare host means its user scope, like any write, `:scope` names another, and `--batch` excludes a host list. Before asking, it prints each file, the time of its backup and the command that wrote it.
7. **`save` merges** into an existing profile by name; `--replace` makes the profile mirror the source. A missing profile is created (v0's `--create` is dropped: `save` already states the direction, and the new profile is printed).
8. **`diff` takes any two places** and compares concepts, not field names. With one place, `diff dev` compares against every installed host: where the profile is applied and where it drifted. Markers `+` only left, `~` differs, `=` same, `·` only right, `!` not expressible on the right. Exit 0 no difference, 1 differences, 2 error.
9. **Profiles are plain files** in `--profiles-dir` (or `$HATCH_PROFILES_DIR`), so a dotfiles repository carries them. Their format is the profile-format sitting's.
10. **`--kind` is absent** until a second resource kind exists.
11. **Profiles are read through `profile`.** `profile show dev` shows a profile; `show` and `list` read hosts only, and given a profile name they point to `profile show`. One way to read each kind, so `show dev` and `profile show dev` are never synonyms.

The six gaps v0 found in every design are settled by these: default source scope (3), profile portability (9), removing from `all` (help: hosts without the server are skipped and listed; `all` is user scope, `all:project` the project scopes, `all:*` every scope), undo versus restore (6), project versus local (each scope as its host defines it; see question 3), the `--kind` default (10).

## Output

The model stays the one in `__design__/CLI/02-implementation_manual_v0.md`: plan, then confirm, then result. What changes is the rendering:

1. The mode (dry run) is stated once, in the header, not on every line.
2. One marker column (`+ ~ - = · !`) replaces bracketed tags. Color sits on the marker only (green `+`, yellow `~` and `!`, red `-`, gray `=` and `·`), and the text stays in the default color.
3. Values are shown as the user would write them, not as Python reprs (`None → 'npx'`, `['pkg']`).
4. Output is grouped by location, then server, then concept. Unchanged entries are hidden in writes and counted in `diff`.
5. The change tree is shown once: in the confirmation prompt, or in the result when there was no prompt (`--yes`, piped). The result then summarizes per location and prints the undo command.
6. A summary line ends every command and matches the exit code. `NO_COLOR` and piped output keep the layout without color.
7. Three weights: gray for expected states (absent file, unchanged entry), yellow when the outcome differs from what was asked (a loss, an entry kept), red when the command is refused and nothing is written.

The mocks below are illustrative. Server names and paths are examples, and which concept each host lacks is settled per codec.

**`list`**, with absence shown in place:
```
$ hatch ls
project: ~/src/webapp

claude-code:user      ~/.claude.json
  arxiv        stdio  uvx arxiv-mcp-server
  context7     stdio  npx -y @upstash/context7-mcp@latest
claude-code:project   .mcp.json
  search       http   https://search.example/mcp
claude-code:local     ~/.claude.json, projects[~/src/webapp]
  (none)
cursor:user           ~/.cursor/mcp.json
  context7     stdio  npx -y @upstash/context7-mcp
cursor:project        (no .cursor/mcp.json)
```

**`show`**:
```
$ hatch show claude-code --servers context7
project: ~/src/webapp

claude-code:user  ~/.claude.json
  context7
    transport  stdio
    command    npx -y @upstash/context7-mcp@latest
    env        CONTEXT7_API_KEY=${CONTEXT7_API_KEY}
    enabled    yes
```

**`profile show`**:
```
$ hatch profile show dev
dev   ~/dotfiles/hatch/dev.*
  context7     stdio  npx -y @upstash/context7-mcp@latest
  github       stdio  npx -y @modelcontextprotocol/server-github
  search       http   https://search.example/mcp
3 servers.
```

**`diff`** with one place:
```
$ hatch diff dev
diff dev with every installed host
project: ~/src/webapp

claude-code:user   = applied
cursor:user        ~ drifted
  ~ context7   args  -y @upstash/context7-mcp@latest  →  -y @upstash/context7-mcp
  + search     missing
kiro:user          + not applied (3 servers missing)
codex:user         ! applied with a loss
  ! legacy-api transport sse: codex has no SSE

1 applied, 1 drifted, 1 not applied, 1 with a loss.            exit 1
```

**`diff`** between two places:
```
$ hatch diff claude-code cursor
diff claude-code:user with cursor:user
  + arxiv      stdio  uvx arxiv-mcp-server
  ~ context7   args   -y @upstash/context7-mcp@latest  →  -y @upstash/context7-mcp
  · old-api    only on cursor:user

1 only left, 1 differs, 1 same, 1 only right.                  exit 1
```

**`apply`**, preview then prompt (prompt text dim):
```
$ hatch apply dev --to kiro,opencode
apply dev → kiro:user, opencode:user
project: ~/src/webapp

kiro:user       ~/.kiro/settings/mcp.json
  + github      stdio  npx -y @modelcontextprotocol/server-github
  + search      http   https://search.example/mcp
opencode:user   ~/.config/opencode/opencode.json
  + github      stdio  npx -y @modelcontextprotocol/server-github
  ~ search      url    https://old.example/mcp  →  https://search.example/mcp

3 to add, 1 to change in 2 files. Each file is backed up first. Proceed? [y/N] y
kiro:user 2 added · opencode:user 1 added, 1 changed
Undo with: hatch restore --batch 20261217-104205
```

**`apply --dry-run`** with a loss:
```
$ hatch apply claude-code --to cursor,codex --dry-run
apply claude-code:user → cursor:user, codex:user             dry run
project: ~/src/webapp

cursor:user   ~/.cursor/mcp.json
  + arxiv       stdio  uvx arxiv-mcp-server
  ~ context7    args   -y @upstash/context7-mcp  →  -y @upstash/context7-mcp@latest
codex:user    ~/.codex/config.toml
  + arxiv       stdio  uvx arxiv-mcp-server
  ! legacy-api  transport sse: codex has no SSE, skipped

2 to add, 1 to change, 1 skipped. Nothing written.
```

**`add`**:
```
$ hatch add fs --to claude-code,vscode --command npx --args @mcp/fs /tmp --yes
add fs → claude-code:user, vscode:user
claude-code:user  ~/.claude.json            + fs  stdio  npx @mcp/fs /tmp
vscode:user       ~/.copilot/mcp-config.json  + fs  stdio  npx @mcp/fs /tmp
2 added. Undo with: hatch restore --batch 20261217-104311
```

**`remove`**, with skipped places:
```
$ hatch rm old-api --from all --dry-run
remove old-api from all (user scope)                         dry run
  - cursor:user     ~/.cursor/mcp.json
  - gemini:user     ~/.gemini/settings.json
  = 7 other hosts do not have old-api
2 to remove. Nothing written.
```

**`unapply`**, keeping an edited entry:
```
$ hatch unapply dev --from gemini --dry-run
unapply dev from gemini:user                                 dry run
gemini:user   ~/.gemini/settings.json
  - github      matches dev
  - context7    matches dev
  ! search      kept: url differs from dev (--force removes it)
2 to remove, 1 kept. Nothing written.
```

**`restore`**, stopping on an outside change:
```
$ hatch undo --batch 20261217-104205
restore batch 20261217-104205 (apply dev → kiro, opencode)
  kiro:user       back to the copy taken before 10:42:05
  ! opencode:user changed since hatch wrote it: stopped (--force restores anyway)
1 restored, 1 stopped.                                         exit 1
```

**`save`**, merging:
```
$ hatch save claude-code --as dev
save claude-code:user → dev   ~/dotfiles/hatch/dev.*
  + arxiv
  ~ context7   args  -y @upstash/context7-mcp  →  -y @upstash/context7-mcp@latest
dev: 1 added, 1 changed, 4 kept.
```

**A refused write**:
```
$ hatch -C ~ add fs --to cursor:project --command npx --args @mcp/fs
project: ~
error: cursor:project in ~ is ~/.cursor/mcp.json, the same file as cursor:user.
       Use cursor:user, or -C a project directory. Nothing was written.  exit 2
```

**`hosts`** and **`backups list`**:
```
$ hatch hosts
project: ~/src/webapp
claude-code   user ~/.claude.json · project .mcp.json · local ~/.claude.json
cursor        user ~/.cursor/mcp.json · project .cursor/mcp.json (no file)
lmstudio      user ~/.lmstudio/mcp.json
not installed: claude-desktop, augment

$ hatch backups ls
20261217-104205  apply dev --to kiro,opencode
  kiro:user       ~/.kiro/settings/mcp.json
  opencode:user   ~/.config/opencode/opencode.json
20261216-181133  remove old-api --from all
  ...
```
Each batch records the command that made it, so `backups list` reads as a history of Hatch's writes.

## Cold probe on E″

**Method.** Two fresh agents on the weakest model (haiku) got 16 tasks phrased in a user's words, without the design's verbs ("Cursor and Codex should get every MCP server Claude Code has", "take them back off, but keep any I have edited since"). They learned the tool only from a help-only stand-in, which printed one help page per call and logged every call. Seven of the tasks test what is new in E″:
- 3: one server from a host is `apply --servers`, not `add`;
- 5–6: the profiles directory for dotfiles;
- 7: `diff` with one place;
- 10: `-C` plus local versus project, run from another directory;
- 12: `unapply` without `--force`;
- 14: the host-name rule.

The answer key was written before either probe ran.

**Result: 16/16 correct for both.**

| Task | r1 | r2 | Notes |
|---|---|---|---|
| 1–4, 6–7, 11, 13, 15–16 | correct | correct | r2 noticed unprompted that a bare host as source is its user scope only |
| 5 | correct | correct | both placed `--profiles-dir` before the verb |
| 8 | correct, low confidence | correct, low confidence | both wrote `--from all,all:project` and worried that local scopes are not covered (question 1) |
| 9 | correct | correct | both hesitated over `restore HOSTS` versus `--batch`, and what scope `restore cursor` picks (question 2) |
| 10 | correct | correct | `-C ~/src/webapp … --to claude-code:local`; r2 asked whether local is really outside the repository (question 3) |
| 12 | correct | correct | both said explicitly not to use `--force` |
| 14 | correct | correct | both cited the host-name rule and proposed another name |

**What the probe could not show.** The help-only stand-in did not hold the models back:
- r1 opened every command's help page (13 calls) before answering.
- r2 made one help call, yet quotes details that appear only in subcommand pages ("transport defaults to http"). It most likely read the help file behind the stand-in directly, so its run is not a valid step-by-step reading.

The ceiling effect from v0 therefore remains. The probe shows that the help text is sufficient and unambiguous for E″'s rules, which v0 could not test because those rules did not exist yet. It does not show how fast a person finds things. That check is the PI's reading of this report.

## Questions the probe raised, settled with the PI

1. **Removing "everywhere".** `all` means user scope and `all:project` the project scopes, so local scopes had to be named one by one. **Settled:** a scope wildcard, `HOST:*` and `all:*`, meaning every scope the host has for the directory (`remove old-api --from all:*`).
2. **Which file `restore cursor` restores.** Inferring "the files Hatch last wrote for this host" would need a history of Hatch's writes, an undo built on mementos, which the rework deliberately does not have (no snapshot store). **Settled:** restore infers nothing. A bare host means user scope, like every write; `:scope` names another file; `--batch ID` undoes one command's files and excludes a host list. The output prints each file with its backup time and the command that wrote it before asking, so a wrong address shows before anything changes. A batch is the closest thing to a memento Hatch keeps: the copies taken before one command, grouped.
3. **Whether local scope stays private.** Augment's local file lives inside the project (`.augment/settings.local.json`). **Settled:** keeping it out of a repository is the job of the host, the model or the user (a git-ignore), not Hatch's. The help describes each scope as its host defines it and promises nothing about privacy.

## Effect on the IR sitting

- **Place** (a host address or a profile name) is a type, and `Address` is one case of it.
- `Address` carries the project directory, and `locate(address, project_dir)` belongs to each codec.
- The apply engine produces one plan type that `diff`, `--dry-run`, the prompt and the result all render.
- Backup batches record the command line.

## Evidence

The v0 evidence and the v1 probe material (stand-in script, tasks, answer key, both answer files, call logs) were deleted after this report was written. The help text as probed is reproduced below.

## Appendix: help text as probed

<details><summary>Full help text of E″ (18 pages)</summary>

`hatch --help`

```
usage: hatch [-h] [--version] [-C DIR] [--profiles-dir DIR] [--log-level LEVEL]
             <command> ...

Cross agent-system configuration tool. Reads and writes the MCP server
configuration of AI agent hosts, and keeps named profiles of servers as files.

Inspect:
  list (ls)        List the servers at hosts or in profiles
  show (cat)       Show the full definition of servers
  diff             Compare the servers at two places, or a profile against
                   every host

Change hosts:
  apply            Write the servers of a profile or a host onto hosts
  unapply          Take off hosts the servers that a profile or a host defines
  add              Define one server by hand, on hosts or in a profile
  remove (rm)      Remove servers by name, from hosts or from a profile
  restore (undo)   Put host files back as they were before hatch wrote them

Profiles:
  save             Record the servers of a host into a profile
  profile          List, delete and rename profiles

Maintenance:
  hosts            Show the installed hosts, their scopes and their files
  backups          List and clean the backups hatch takes before each write

options:
  -h, --help            show this help message and exit
  --version             show program's version number and exit
  -C, --directory DIR   Project directory for project and local scopes
                        (default: the current directory). Every command
                        prints the directory it used.
  --profiles-dir DIR    Directory holding profile files (default:
                        ~/.hatch/profiles, or $HATCH_PROFILES_DIR). Profiles
                        are plain files: point this at a dotfiles repository
                        to carry them to other machines.
  --log-level LEVEL     DEBUG, INFO, WARNING or ERROR (default: WARNING)

Places:
  A place is a host or a profile.
  HOST[:SCOPE]  A host: claude-desktop, claude-code, cursor, vscode, gemini,
                kiro, codex, lmstudio, opencode, augment, mistral-vibe.
                'all' means every installed host.
  SCOPE         user (all your projects), project (a file in the project
                directory, shared with the repository), or local (claude-code
                and augment only: the project directory, private to you).
                Each host accepts only the scopes it has.
  NAME          Any other name is a profile. Profiles have no scope. A
                profile cannot be named after a host.

Reading shows the user scope and the project directory's scopes, labelled.
Writing without a scope writes the user scope. A host given as a source
(apply, unapply, save) means its user scope unless a scope is given. Hatch
never merges scopes and never decides which scope a host uses.

Run 'hatch <command> --help' for the options of a command.
```

`hatch list --help`

```
usage: hatch list [-h] [--servers NAMES] [--json] [PLACE ...]

List servers, one line per server and scope, grouped by place. Places with
no servers are listed too, so you can see what was looked at.

positional arguments:
  PLACE            Hosts (HOST[:SCOPE]) or profiles (default: every
                   installed host)

options:
  -h, --help       show this help message and exit
  --servers NAMES  Only these servers (comma-separated; shell-style
                   wildcards allowed)
  --json           Output in JSON format

Places, scopes and the project directory: see 'hatch --help'.
```

`hatch show --help`

```
usage: hatch show [-h] [--servers NAMES] [--json] [PLACE ...]

Show the full definition of servers (command, arguments, environment, URL,
headers, enabled state, tool filters, timeouts), grouped by place and scope.

positional arguments:
  PLACE            Hosts (HOST[:SCOPE]) or profiles (default: every
                   installed host)

options:
  -h, --help       show this help message and exit
  --servers NAMES  Only these servers (comma-separated; shell-style
                   wildcards allowed)
  --json           Output in JSON format

Places, scopes and the project directory: see 'hatch --help'.
```

`hatch diff --help`

```
usage: hatch diff [-h] [--servers NAMES] [--json] LEFT [RIGHT]

Compare servers concept by concept (command, arguments, environment, URL,
enabled state, tool filters...), not by the hosts' field names. Nothing is
written.

positional arguments:
  LEFT             A host (HOST[:SCOPE]) or a profile
  RIGHT            A host or a profile. If omitted, LEFT is compared with
                   every installed host: this shows where a profile is
                   applied and where it has drifted.

options:
  -h, --help       show this help message and exit
  --servers NAMES  Only these servers (comma-separated)
  --json           Output in JSON format

markers:
  +  only in LEFT        ~  differs           =  same
  ·  only in RIGHT       !  LEFT has something RIGHT cannot express

exit status: 0 no differences, 1 differences, 2 error.
```

`hatch apply --help`

```
usage: hatch apply [-h] --to HOSTS [--servers NAMES] [--dry-run] [--yes]
                   [--no-backup]
                   SOURCE

Write the servers of SOURCE onto the target hosts. A server that already
exists on a target under the same name is replaced; every other server on the
targets is left alone. Nothing is removed.

positional arguments:
  SOURCE           A profile, or a host (HOST[:SCOPE]; its user scope if no
                   scope is given)

options:
  -h, --help       show this help message and exit
  --to HOSTS       Target hosts, comma-separated (HOST[:SCOPE]), or 'all'.
                   Profiles are not accepted here: to write a profile, use
                   'hatch save'.
  --servers NAMES  Only these servers of SOURCE (comma-separated)
  --dry-run        Show what would change on each target, including what a
                   target cannot express; write nothing
  --yes            Do not ask for confirmation
  --no-backup      Skip the backup normally taken before writing

Concepts a target cannot express are reported, never dropped silently.
To define a new server by hand, use 'hatch add'.
```

`hatch unapply --help`

```
usage: hatch unapply [-h] --from HOSTS [--servers NAMES] [--force]
                     [--dry-run] [--yes] [--no-backup]
                     SOURCE

Take off the target hosts the servers that SOURCE defines, where they still
match SOURCE's definition. A server with the same name but a different
definition (changed since) is reported and kept, unless --force. Every other
server on the targets is left alone.

positional arguments:
  SOURCE           A profile, or a host (HOST[:SCOPE]; its user scope if no
                   scope is given)

options:
  -h, --help       show this help message and exit
  --from HOSTS     Target hosts, comma-separated (HOST[:SCOPE]), or 'all'
  --servers NAMES  Only these servers of SOURCE (comma-separated)
  --force          Also remove same-name servers whose definition differs
  --dry-run        Show what would be removed and kept; write nothing
  --yes            Do not ask for confirmation
  --no-backup      Skip the backup normally taken before writing

To remove servers by name, whatever their definition, use 'hatch remove'.
```

`hatch add --help`

```
usage: hatch add [-h] --to PLACES (--command COMMAND | --url URL)
                 [--args ARG ...] [--transport {http,sse}]
                 [--env KEY=VALUE] [--env-file PATH] [--header KEY=VALUE]
                 [--header-env KEY=VAR] [--bearer-token-env VAR] [--cwd DIR]
                 [--startup-timeout SECONDS] [--tool-timeout SECONDS]
                 [--allow-tools TOOL ...] [--deny-tools TOOL ...]
                 [--auto-approve-tools TOOL ...] [--disabled]
                 [--set KEY=VALUE] [--dry-run] [--yes] [--no-backup]
                 NAME

Define one server by hand and write it to hosts, or to one profile. A server
with the same name at a target is replaced.

To copy servers that already exist on a host or in a profile, use
'hatch apply' (onto hosts) or 'hatch save' (into a profile).

positional arguments:
  NAME                  Server name

options:
  -h, --help            show this help message and exit
  --to PLACES           Hosts (HOST[:SCOPE], comma-separated, or 'all'), or
                        one profile. Hosts and a profile cannot be mixed in
                        one command.
  --dry-run             Show what would change, including what a target
                        cannot express; write nothing
  --yes                 Do not ask for confirmation
  --no-backup           Skip the backup normally taken before writing

server definition:
  --command COMMAND     Command that starts a local (stdio) server
  --url URL             URL of a remote server
  --args ARG ...        Arguments for --command
  --transport {http,sse}
                        Remote transport (default: http)
  --env KEY=VALUE       Environment variable (repeatable; KEY=${VAR} stores a
                        reference to VAR, not its value)
  --env-file PATH       Environment file read by the host
  --header KEY=VALUE    HTTP header for a remote server (repeatable)
  --header-env KEY=VAR  HTTP header whose value is read from variable VAR
  --bearer-token-env VAR
                        Variable holding a bearer token
  --cwd DIR             Working directory of a local server
  --startup-timeout SECONDS
  --tool-timeout SECONDS
  --allow-tools TOOL ...
                        Enable only these tools
  --deny-tools TOOL ...
                        Disable these tools
  --auto-approve-tools TOOL ...
                        Run these tools without asking
  --disabled            Define the server but leave it disabled
  --set KEY=VALUE       Host-native field written unchanged (repeatable; one
                        target host only)
```

`hatch remove --help`

```
usage: hatch remove [-h] --from PLACES [--dry-run] [--yes] [--no-backup]
                    NAME [NAME ...]

Remove servers by name, whatever their definition. Places that do not have a
server are skipped and listed.

positional arguments:
  NAME           Server names

options:
  -h, --help     show this help message and exit
  --from PLACES  Hosts (HOST[:SCOPE], comma-separated, or 'all'), or one
                 profile. 'all' means the user scope of every installed host;
                 'all:project' the project scope of every host that has one.
  --dry-run      Show what would be removed; write nothing
  --yes          Do not ask for confirmation
  --no-backup    Skip the backup normally taken before writing

To take off only the servers a profile put there, use 'hatch unapply'.
```

`hatch restore --help`

```
usage: hatch restore [-h] [--batch ID] [--force] [--dry-run] [--yes]
                     [HOSTS]

Put host files back as they were before hatch last wrote them. Every file
written by one hatch command shares a batch id (see 'hatch backups list'):
--batch ID undoes that one command on every host it touched.

If a file was changed by something other than hatch after hatch wrote it,
restore shows the difference and stops, unless --force.

positional arguments:
  HOSTS        Hosts to restore, comma-separated (HOST[:SCOPE])

options:
  -h, --help   show this help message and exit
  --batch ID   Undo every file written by this batch
  --force      Restore even files changed since hatch wrote them
  --dry-run    Show what would be restored; write nothing
  --yes        Do not ask for confirmation
```

`hatch save --help`

```
usage: hatch save [-h] --as NAME [--servers NAMES] [--replace] [--dry-run]
                  SOURCE

Record the servers of a host into a profile. The profile is created if it
does not exist. In an existing profile, servers are added or replaced by name
and its other servers are kept; --replace makes the profile hold exactly
SOURCE's servers.

positional arguments:
  SOURCE           A host (HOST[:SCOPE]; its user scope if no scope is
                   given)

options:
  -h, --help       show this help message and exit
  --as NAME        Profile name. A profile cannot be named after a host.
  --servers NAMES  Only these servers of SOURCE (comma-separated)
  --replace        Make the profile hold exactly SOURCE's servers
  --dry-run        Show what would be recorded; write nothing

Profiles live in --profiles-dir (see 'hatch --help').
```

`hatch profile --help`

```
usage: hatch profile [-h] {list,ls,delete,del,rm,rename,mv} ...

Manage profile files. To see a profile's servers, use 'hatch list NAME' or
'hatch show NAME'; to change one server in a profile, use 'hatch add ...
--to NAME' or 'hatch remove ... --from NAME'.

commands:
  list (ls)          List profiles and their files
  delete (del, rm)   Delete a profile file (hosts are not touched)
  rename (mv)        Rename a profile

options:
  -h, --help         show this help message and exit
```

`hatch profile list --help`

```
usage: hatch profile list [-h] [--json]

List profiles, the number of servers in each, and their files in
--profiles-dir.

options:
  -h, --help  show this help message and exit
  --json      Output in JSON format
```

`hatch profile delete --help`

```
usage: hatch profile delete [-h] [--yes] NAME

Delete a profile file. Host files are not touched.

positional arguments:
  NAME        Profile name

options:
  -h, --help  show this help message and exit
  --yes       Do not ask for confirmation
```

`hatch profile rename --help`

```
usage: hatch profile rename [-h] OLD NEW

positional arguments:
  OLD         Current profile name
  NEW         New profile name (cannot be a host name)

options:
  -h, --help  show this help message and exit
```

`hatch hosts --help`

```
usage: hatch hosts [-h] [--json]

Show which hosts are installed, the scopes each one has, and the file behind
each scope for the project directory.

options:
  -h, --help  show this help message and exit
  --json      Output in JSON format
```

`hatch backups --help`

```
usage: hatch backups [-h] {list,ls,clean} ...

commands:
  list (ls)   List backups, grouped by batch (one batch per hatch command)
  clean       Delete old backups

options:
  -h, --help  show this help message and exit
```

`hatch backups list --help`

```
usage: hatch backups list [-h] [--json] [HOSTS]

List backups, newest first, grouped by batch id. Every file written by one
hatch command shares a batch id; pass it to 'hatch restore --batch'.

positional arguments:
  HOSTS       Hosts, comma-separated (default: every host)

options:
  -h, --help  show this help message and exit
  --json      Output in JSON format
```

`hatch backups clean --help`

```
usage: hatch backups clean [-h] [--older-than DAYS] [--keep N] [--dry-run]
                           [--yes]
                           [HOSTS]

positional arguments:
  HOSTS              Hosts, comma-separated (default: every host)

options:
  -h, --help         show this help message and exit
  --older-than DAYS  Delete backups older than DAYS days
  --keep N           Keep only the N newest backups per file
  --dry-run          Show what would be deleted; delete nothing
  --yes              Do not ask for confirmation
```

</details>
