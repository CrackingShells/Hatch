# Agent and developer docs

**Goal**: The skill that adds a host and the developer pages describe codecs, the IR and the engine, and how to run the suite, so the next host is added as a codec with fixture rows.
**Pre-conditions**:
- [ ] `retire_host_layer` and `retire_registry` done
**Success Gates**:
- ⬜ `.claude/skills/adding-mcp-hosts/` teaches a codec module, its R05-style facts and its G1 fixture rows, and names no deleted module
- ⬜ `docs/articles/devs/` names no deleted module, does not link `testing_standards.md` and teaches no testing method: "Running Tests" in `developer_onboarding.md` gives the commands, the markers and what the oracle tests need, and points to the designing-tests skill and pytest
**References**: Q-010 (PI 2026-12-27, `__threads__/foundation-rework/QUESTIONS.md`) — no per-repo testing instructions; [R03 §The types, §Places, codecs and plans](../../../../../../../../../../../../../__reports__/future_direction/03-ir_spec_v0.md); [R05](../../../../../../../../../../../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md) — the facts format a new host follows; [R06 §Test design, §Module and data layout](../../../../../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md); `ir/core/build/codecs/kiro.md` — the exemplar leaf

## Step 1: Rewrite the adding-hosts skill
**Goal**: An agent asked to add a host writes a codec, not an adapter and a strategy.
**Implementation Logic**:
`.claude/skills/adding-mcp-hosts/SKILL.md` and its references: discovery produces an R05-style section (locations, entry keys, transport rule, reference syntax, codec facts, open items, each cited); the codec contract (`scopes`, `locate`, `native_name`, `decode`, `encode`, `is_available`, `carriage`, `is_entry`, `build(platform)`) replaces `adapter-contract.md` and `strategy-contract.md`; `testing-fixtures.md` describes `tests/test_data/codecs/<module>.py` rows and G1. The skill also says that a release that adds a host must say so in its notes, which list commit subjects, so the `feat` subject names the host: a user's profile of that name stops resolving (R04 N1). `.kiro/steering/project-specific.md` is updated if it describes the old layer.
**Deliverables**: `.claude/skills/adding-mcp-hosts/SKILL.md`; `references/codec-contract.md`, `references/discovery-guide.md`, `references/testing-fixtures.md`
**Consistency Checks**: no file of the skill names `mcp_host_config`, `MCPServerConfig`, an adapter or a strategy (expected: PASS)
**Commit**: `docs(skills): teach adding a host as a codec`

## Step 2: Rewrite the developer pages
**Goal**: A contributor learns the new architecture from the docs, and how to run this repository's tests.
**Implementation Logic**:
In place, keeping paths: `docs/articles/devs/architecture/*` (the IR, codecs, engine, file layer and batches instead of models, adapters, strategies and the 0.8 backup system), `implementation_guides/mcp_host_configuration_extension.md` (adding a codec), `adding_cli_commands.md` (registering a verb).

The repository holds no testing method of its own: the designing-tests skill is the method and pytest the library. In `development_processes/developer_onboarding.md`, "Testing Strategy" (the three tiers) goes, and "Running Tests" holds only what the skill cannot know: `uv run pytest`, the `confirm` and `oracle` markers `pyproject.toml` registers, and that `oracle` tests need `lake` and skip themselves without it; it names the skill and pytest for the rest. The other pages here drop their test tiers, and their links to `testing_standards.md` go to "Running Tests": `index.md`, `contribution_guides/index.md`, `contribution_guides/how_to_contribute.md`, `development_processes/index.md`, `implementation_guides/adding_cli_commands.md`. `development_processes/index.md` also stops sending readers to the organization's `instructions/testing.instructions.md`, which the skill replaces (Q-010). `user_docs` deletes the page itself with its nav entry, so this leaf edits neither that page nor `mkdocs.yml`.
**Deliverables**: the rewritten pages under `docs/articles/devs/`, `developer_onboarding.md` "Running Tests" included
**Consistency Checks**: `uv run --group docs mkdocs build --strict`; `git grep -n testing_standards -- docs/articles/devs` prints nothing (expected: PASS)
**Commit**: `docs(devs): describe the IR, codecs and engine`
