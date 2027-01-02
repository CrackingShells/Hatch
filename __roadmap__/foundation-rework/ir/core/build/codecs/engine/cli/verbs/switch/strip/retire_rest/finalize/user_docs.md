# User docs

**Goal**: The README and the user pages describe Hatch 0.9: verbs over places, profiles, scopes, backups, the breaking change, and what 0.8 left on disk.
**Pre-conditions**:
- [ ] `retire_host_layer` and `retire_registry` done
**Success Gates**:
- ⬜ The README names the breaking change, the replacement of each removed command, and PR4's cleanup note
- ⬜ Every page left under `docs/articles/users/` and `appendices/` matches the new CLI, and the site builds
- ⬜ `testing_standards.md` is gone, and neither `mkdocs.yml` nor `docs/index.md` names it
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
In place, keeping paths: `docs/articles/users/CLIReference.md` (from the final help texts), `GettingStarted.md`, `MCPHostConfiguration.md` (hosts, scopes, `-C`, Copilot, and Augment's known limit: a server with a value ending in `\` is listed as unreadable and left alone, and copying such a value to Augment drops it with a warning, A13; and that a key literally spelled `"oauth.foo"` is dropped with a warning when Hatch rewrites an entry without an `oauth` table, A15), `SecurityAndTrust.md` (secrets in profiles: refusal, `--redact`, `--keep-secrets`), `Troubleshooting/`, the remaining tutorials, `docs/articles/appendices/glossary.md` and `state_and_data_models.md` (profiles, batches, backups), `docs/index.md`; API pages for `hatch.ir`, `hatch.engine` and `hatch.profiles`, with their `mkdocs.yml` nav entries. `mkdocs.yml` is this leaf's alone, so the one developer page that goes is deleted here, in the commit that drops its nav entry: `docs/articles/devs/development_processes/testing_standards.md` (Q-010: testing instructions are not per repository). Its link in `docs/index.md` goes too; `agent_docs` removes the links under `docs/articles/devs/` and merges first, so the strict build finds none dangling. In `mkdocs.yml`, `site_url` becomes `https://hatch.readthedocs.io/en/latest/`: `https://crackingshells.github.io/Hatch/` returns 404 (A7).
**Deliverables**: the rewritten pages; `docs/articles/api/` new pages; `testing_standards.md` deleted; `mkdocs.yml`: nav, `site_url`
**Consistency Checks**: `uv run --group docs mkdocs build --strict` on the branch once it contains `agent_docs`; `git grep -n testing_standards -- mkdocs.yml docs/index.md` and `git grep -n 'crackingshells.github.io' -- mkdocs.yml` print nothing (expected: PASS)
**Commit**: `docs(users): document the verbs over places`
