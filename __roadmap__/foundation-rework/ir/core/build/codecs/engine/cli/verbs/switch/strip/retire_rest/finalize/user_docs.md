# User docs

**Goal**: The README and the user pages describe Hatch 0.9: verbs over places, profiles, scopes, backups, the breaking change, and what 0.8 left on disk.
**Pre-conditions**:
- [ ] `retire_host_layer` and `retire_registry` done
**Success Gates**:
- ⬜ The README names the breaking change, the replacement of each removed command, and PR4's cleanup note
- ⬜ Every page left under `docs/articles/users/` and `appendices/` matches the new CLI, and the site builds
**References**: [R02 §The surface, §Decisions, §Appendix](../../../../../../../../../../../../../__reports__/future_direction/02-cli_surface_study_v1.md); [R04 §Decisions, §Redaction](../../../../../../../../../../../../../__reports__/future_direction/04-profile_format_v0.md); [R06 §Module and data layout](../../../../../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — profiles and backups on disk; `__reports__/foundation_rework/06-registry_leftovers_findings_v0.md` (PR4)

## Step 1: Rewrite the README
**Goal**: A reader of the README knows what 0.9 does, what it removed and what they may delete.
**Implementation Logic**:
`README.md`: the description "Cross agent-system configuration tool"; the twelve hosts; the verbs with one example each from R02's 2×2 rule; profiles as TOML files that can live in a dotfiles repository; the breaking-change note (environments and packages are gone; `mcp sync --from-host --to-host` is `apply A --to B`; no migration command); PR4's cleanup note, listing what may be deleted by hand, `~/.hatch/mcp_host_config_backups/` included, and saying Hatch deletes nothing.
**Deliverables**: `README.md`
**Consistency Checks**: every command shown in the README runs against a temporary `HOME` (expected: PASS)
**Commit**: `docs(README): describe Hatch 0.9 and what 0.8 left on disk`

## Step 2: Rewrite the user pages
**Goal**: The docs site teaches the new CLI.
**Implementation Logic**:
In place, keeping paths: `docs/articles/users/CLIReference.md` (from the final help texts), `GettingStarted.md`, `MCPHostConfiguration.md` (hosts, scopes, `-C`, Copilot), `SecurityAndTrust.md` (secrets in profiles: refusal, `--redact`, `--keep-secrets`), `Troubleshooting/`, the remaining tutorials, `docs/articles/appendices/glossary.md` and `state_and_data_models.md` (profiles, batches, backups), `docs/index.md`; API pages for `hatch.ir`, `hatch.engine` and `hatch.profiles`, with their `mkdocs.yml` nav entries. `mkdocs.yml` is this leaf's alone.
**Deliverables**: the rewritten pages; `docs/articles/api/` new pages; `mkdocs.yml` nav
**Consistency Checks**: `uv run --extra docs mkdocs build` (expected: PASS)
**Commit**: `docs(users): document the verbs over places`
