# Engine

**Goal**: Places and verbs become plans, and plans become one written batch per command, with every refusal made before any file is touched and one host's failure never aborting the others.
**Pre-conditions**:
- [ ] Every codec leaf done (U3 landed)
**Success Gates**:
- ⬜ G12 passes, and was seen red before `resolve_places` existed and under an injected resolution of relative paths against the shell's directory (Progress notes)
- ⬜ `hatch/engine.py` imports nothing from `hatch.mcp_host_config`, `hatch.environment_manager` or `hatch.cli`
- ⬜ G3's old copy rows and every O guard still pass
**References**: [R02 §Decisions](../../../../../../../__reports__/future_direction/02-cli_surface_study_v1.md) — 2, 3, 4, Q1, Detection; [R03 §Places, codecs and plans, §Error model](../../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — I6, I8, T6, D11, D16; [R04 §Decisions](../../../../../../../__reports__/future_direction/04-profile_format_v0.md) — P3, N1, N7, N11; [R01 §Invariants](../../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — Inv 1, Inv 2; [R06 §Guards](../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — G12

## Step 1: Write G12 before the code
**Goal**: Resolving places is guarded through the engine's interface before it exists.
**Implementation Logic**:
`tests/guards/test_g12_places.py`, `xfail(strict=True, reason="G12 before hatch.engine")`, one test parameterized over place classes, each run in the `home` fixture of `tests/guards/conftest.py` (a temporary `HOME` and project directory) with stub installed hosts: a host id (user scope for a write, user plus project plus local for a read); `HOST:SCOPE`; `HOST:*`; `all`, `all:project`, `all:*` (installed hosts only, hosts without the scope skipped and listed); a profile name; a profile path relative to `-C` (N11); a host id that is not installed. Refusal rows, each asserting that no file was created or changed: a scope the host lacks (`lmstudio:project`); `cursor:project` with `-C ~`, which is the user file (I6); Claude Code's and Copilot's project scopes targeted together, one file (I6, T11); `save --as cursor` (a profile named after a host, N1); an unknown name that reads as a missing profile. Expected resolutions are written by hand from R02 and R05.
**Deliverables**: `tests/guards/test_g12_places.py`: `PLACE_ROWS`, `REFUSAL_ROWS`, `test_g12_resolve`, `test_g12_refuse`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g12_places.py` (expected: FAIL)
**Commit**: `test(engine): guard place resolution and refusals`

## Step 2: Resolve places
**Goal**: Every verb gets the same resolution of its places, refusals included.
**Implementation Logic**:
`hatch/engine.py`: `resolve_places(texts, *, directory, profiles_dir, installed, role)` returning `Place`s or a `Refusal` (`directory` is `project_dir`, A14), with `role` one of read, write and source. Host ids are closed (R02 decision 2); any other name goes to `profile_store.resolve` (P3, N11, relative to `directory`). Default scopes by role: read gives user, project and local; write and source give user (R02 decision 3). `HostPattern`s expand over `codec_registry.detect_installed()` (R02 Q1, Detection). Each address, carrying the project directory, goes through its codec's `scopes` and `locate(address)` (I8, T6); a scope the host lacks is refused; an address whose file and table pointer are also another scope's of the same host is refused, even alone (`cursor:project` from `~`, R02 decision 4, I6); and two addresses in one command that resolve to one file are refused (I6, T11). Location notes from codecs (walk-up shadows, trust, the OpenCode V1 note, D11) ride along for the renderer. Remove G12's marker.
**Deliverables**: `hatch/engine.py`: `resolve_places`, `Role`, `ResolvedPlace`
**Consistency Checks**: `uv run pytest tests/guards/test_g12_places.py` (expected: PASS)
**Commit**: `feat(engine): resolve places for every verb`

## Step 3: Read places and plan
**Goal**: Any verb over any places gives one `Plan`, built from host files and profiles only.
**Implementation Logic**:
In `hatch/engine.py`: `read_place(place)` reads a host location with `file_layer.read_file(location, is_entry)`, given the codec's `is_entry`, and the codec's `decode`, or a profile with `profile_store.load`; a file that several places share (`~/.claude.json` holds Claude Code's user and local scopes) is read once per command: the engine keeps the bytes per resolved path, as `hatch.files.reading.read_bytes` gives them, and passes them to `file_layer.parse_file(location, data, is_entry)`, which is `read_file` after its read (A12); an unreadable file or profile is a `Failed` or load error for that place only (errors are values; one host failing never aborts the others). `plan(verb, sources, targets, options)` builds each target's `Target` from `universe_of` the specs of both sides (reached through one place per kind, so a second kind adds its own, A12) and the `carriage` of the source's and the target's codecs (a profile is the identity), and calls `planner.plan_place` per place, with its place, location and whether the file exists, the `replace` and `force` of its `PlanOptions` and two functions per target: the name function (a profile's is the identity) and `hold`, which runs the target codec's `encode` then `decode`, in the layout of the entry it would replace or of a new one, and returns the spec read back with `encode`'s losses, or its `Inexpressible` (a profile's is the identity, with no losses). `move`'s adapter splits env and headers by key for every target, as `save` does (Q-017, A11), so `diff HOST PROFILE` shows no `~` where `save` has nothing to write (Plan intent X1c).

For `add`, the source is the one server typed, with the identity carriage, and `Plan.source` is `None`. For `remove`, the left side of each named server is the target's own entry under that native name, `Undecodable` included (Plan intent V4), already keyed, with the identity carriage and `hold` and no losses; a name the place lacks gets no entry, and the verb lists it.

A host target's name function is the codec's `native_name`, then a `Refusal` when the file holds another name whose own `native_name` is the same (a hand-written `my.server` in Vibe beside a new `my_server`, which Vibe reads as one name twice, A12), or when the resulting name is not yet an entry of the file and is in `FileView.non_entries` of the layout a new entry would take (A9). That layout is `write_merge.layout_for` over the file's entries: no verb both removes entries from a host file and adds new ones (M7), so none are taken away first. Such a name is an entry with relation `!`, skipped while the others proceed (I9, M4): `timeout` in a flat OpenCode file with a global `mcp.timeout` is refused, `mcp.servers.timeout` beside it is not. The refusals `plan_place` returns, two names mapping to one included, go to `Plan.refusals` and never stop the command.

For a target that could not be read it builds the `PlacePlan` itself, with `failed` set and no entries, and does not call `plan_place` (A9); a profile's load error becomes a `Failed` with the file, and the key and reason in its reason. The other places are planned as usual. When the source (`diff`'s left side) could not be read, nothing can be planned: the plan has `places=()` and one `Refusal(reason, place=source)`, the reason naming the file. The engine sets the exit code of `diff` and `--dry-run` to 2 when the source or any place could not be read, without asking `planner.exit_code`, which would call no places equal; otherwise `diff`'s is `planner.exit_code`.

What the planner and the profile store ask of this leaf (A14):
- For `save`, redaction comes before planning. The left side of each entry is `redaction.save(...).spec`, with the identity as source carriage; the raw host entry would put its literal secrets in the plan. `Saved.losses` and `notes` are carried to the output apart from the plan, and a `SaveRefused` becomes a `Refusal`. Never log a `Saved`: it holds the kept literals.
- Derived names are checked over all servers of the command, not one by one (A15, Q-019, N9). `redaction.save` loses its own `_collision`; a function of `hatch/profiles/redaction.py` replaces it, which the engine calls once with every `Saved` and its host entry, before planning. It refuses when one derived name stands for two different values, in one server or in two; equal values share the name. A value is what the reference replaces, the text after a `Bearer ` or `Basic ` scheme, compared and never shown: the `Refusal` names each place by server and concept, and then nothing of the command is saved. Only a name of which at least one place is newly redacted can refuse. A server that is only in the profile, and holds `${API_KEY}` already, has no value to compare, so it does not refuse; the note about the redacted place says that the variable is shared with it.
- `plan_place` gets the target codec's `give_way` (A15); a profile has none.
- A profile's `hold` is `store.drop_nulls`, not the identity (this replaces the two mentions above): a profile drops null bag keys (N6), and with the identity such an entry stays `~` after every `save`.
- `read_place` gives `store.loads` the bytes it keeps for the writer, rather than calling `load`. `dump` drops nulls without a word, so other writers of profiles call `drop_nulls` first and state the losses.
- A name that one side holds twice is settled before `plan_place`, which keys by name: when the command touches it, it is a `Refusal` and the others proceed (M3).
- A refused source name that the target also holds gives two entries, `!` and `·`, so nothing keys a place's entries by name. A collision has no `left`; its sources are in its `note`. `EntryPlan.changed` is filled for `~` over a readable entry only.
- `hold` receives the target's native name, and may be called on the source as it was before the move.
- A codec module that raises on import raises through `get_codec`; the engine turns it into a failure of that host alone. `detect_installed` already does, and returns its notes beside the hosts.
- Losses are not matched to `changed` by comparing text: a bag key with a dot is quoted in the first (N6) and not in the second.
- The project directory is called `project_dir` here, as in `Address` and `Plan`.

Nothing reads Hatch state besides profiles (Inv 1, Inv 2); `environments.json` is never read.
**Deliverables**: `hatch/engine.py`: `read_place`, `plan`, `PlanOptions`
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `feat(engine): read places and build plans`

## Step 4: Execute plans in one batch
**Goal**: A confirmed plan writes every changed file of the command in one batch, and a plan that changes nothing writes nothing.
**Implementation Logic**:
In `hatch/engine.py`: `execute(plan, *, argv, backup=True)` opens one `BatchWriter` for the command, whose `argv` the CLI passes with the literal values of `--env`, `--header` and `--set` replaced by `***`, since `batch.json` keeps it and `restore` prints it (A12); for each host file, builds the `write_merge` batch from the plan's actions, merges it (`FileEntries(entries=view.entries, rest=None)`, or `"missing"` when the file does not exist, with `MergeContext(default_layout=location.default_layout, empty_rest=None)`: the rest stays in the `FileView`, the model's `rest` serves O3 only, and no codec has a `MergeContext`, A12), renders the merged entries with `file_layer.render` and writes, passing `FileView.data` as the bytes the edit was made from (A12). Nothing is rendered when `merge` says `unchanged`, and the writer's `Unchanged` counts the same; a `Refusal` of `merge`, which knows no path, becomes the place's `Refused`, and `render`'s `Refused` is passed on; for each profile, dumps with `profile_store` into the same batch (N7). `unchanged` outcomes write nothing and take no backup; a refused or failed file is reported and the others proceed; a place whose plan has `failed` is not read again nor written, and that `Failed` is its outcome. It returns the `Applied` of `hatch/ir/types.py`, one per command: the plan, one outcome per place and the batch. The exit code, read from it, follows R02 and D17: 0 on success, 2 when any file failed or a refusal stopped the command (an unreadable source included, a refused name not).
**Deliverables**: `hatch/engine.py`: `execute`
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `feat(engine): write a command's plan in one batch`
