# Host-writing verbs

**Goal**: `apply`, `unapply`, `add` and `remove` write hosts (and, for `add` and `remove`, one profile) through the engine, so host-to-host copy works on the new CLI.
**Pre-conditions**:
- [ ] `cli_frame` done
**Success Gates**:
- ⬜ G3's new-CLI `copy` and `noop` rows pass (the `chain` rows also need `inspect`, checked at the level's merge)
- ⬜ Each verb's `--help` matches R02's appendix with the settled questions applied
**References**: [R02 §The 2×2 rule, §Decisions, §Appendix](../../../../../../../../../__reports__/future_direction/02-cli_surface_study_v1.md) — decisions 1, 3, 5, the `add` flags; [R03 §Decisions](../../../../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — D1, T9, M6, M7, D18; [R04 N9](../../../../../../../../../__reports__/future_direction/04-profile_format_v0.md) — `add --to PROFILE`; [R06 §Guards](../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — G3

## Step 1: Apply and unapply sets of servers
**Goal**: A profile or a host's servers go onto hosts and come off them by content.
**Implementation Logic**:
`hatch/cli/verbs/host_writes.py` implements `apply SOURCE --to HOSTS [--servers NAMES] [--replace] [--dry-run] [--yes] [--no-backup]` and `unapply SOURCE --from HOSTS [--servers NAMES] [--force] [--dry-run] [--yes] [--no-backup]`. A host source means its user scope (decision 3). `apply` merges by the move rule and `--replace` copies, removing no other entry (M6, M7, D18). Its help text says so in place of R02's "is replaced": what only the target has is kept, environment variables and headers included, so one deleted from a profile stays on hosts until `apply --replace` (PI, Q-017). `unapply` removes entries that still match the source and keeps a differing same-name entry unless `--force` (decision 5). An entry matches when `apply` would change nothing, so one that only adds to the source, a variable or header included, is removed with what it adds (Plan intent V3c, A11); the plan shown before the prompt lists those additions. Both plan, render, confirm and execute through the engine.
**Deliverables**: `hatch/cli/verbs/host_writes.py`: `run_apply`, `run_unapply`
**Consistency Checks**: `uv run pytest tests/guards/test_g3_cli_workflow.py -k "new_cli and (copy or noop)"` (expected: PASS)
**Commit**: `feat(cli): apply and unapply servers on hosts`

## Step 2: Add and remove one server
**Goal**: One server defined by hand goes to hosts or one profile, and servers come off by name.
**Implementation Logic**:
In `hatch/cli/verbs/host_writes.py`, `add NAME --to PLACES (--command C | --url U)` with R02's canonical flags, each mapped to an IR concept: `--env KEY=VALUE` and `--header` values parsed by `value_syntax.parse` (so `${VAR}` stores a reference), `--transport` defaulting to `http` (D1, T9), timeouts in seconds turned into whole ms, `--set KEY=VALUE` into the one target host's bag (refused with several targets). The `argv` given to `execute` has the literal values of `--env`, `--header` and `--set` replaced by `***` (A12). Hosts and a profile cannot be mixed in one command; `add --to PROFILE` stores what was typed (N9). On a name the target already has, `add` merges like `apply`: what was not typed is kept (M5, `Plan.lean`). Its help text says so, in place of R02's "is replaced", which predates the settled questions. `remove NAME... --from PLACES` removes by name whatever the definition, and lists places that lack the server (decision 5). Confirms for the flag mapping are culled before the leaf closes.
**Deliverables**: `hatch/cli/verbs/host_writes.py`: `run_add`, `run_remove`, `spec_from_flags`
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `feat(cli): add and remove single servers`
