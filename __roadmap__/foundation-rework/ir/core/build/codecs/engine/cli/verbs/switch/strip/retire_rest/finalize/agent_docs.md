# Agent and developer docs

**Goal**: The skill that adds a host and the developer pages describe codecs, the IR, the engine and the test roles, so the next host is added as a codec with fixture rows.
**Pre-conditions**:
- [ ] `retire_host_layer` and `retire_registry` done
**Success Gates**:
- ⬜ `.claude/skills/adding-mcp-hosts/` teaches a codec module, its R05-style facts and its G1 fixture rows, and names no deleted module
- ⬜ `docs/articles/devs/` names no deleted module, and `testing_standards.md` describes guards, confirms, probes and the `confirm` and `oracle` markers
**References**: [R03 §The types, §Places, codecs and plans](../../../../../../../../../../../../../__reports__/future_direction/03-ir_spec_v0.md); [R05](../../../../../../../../../../../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md) — the facts format a new host follows; [R06 §Test design, §Module and data layout](../../../../../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md); `ir/core/build/codecs/kiro.md` — the exemplar leaf

## Step 1: Rewrite the adding-hosts skill
**Goal**: An agent asked to add a host writes a codec, not an adapter and a strategy.
**Implementation Logic**:
`.claude/skills/adding-mcp-hosts/SKILL.md` and its references: discovery produces an R05-style section (locations, entry keys, transport rule, reference syntax, codec facts, open items, each cited); the codec contract (`scopes`, `locate`, `native_name`, `decode`, `encode`, `is_available`, `build(platform)`) replaces `adapter-contract.md` and `strategy-contract.md`; `testing-fixtures.md` describes `tests/test_data/codecs/<module>.py` rows and G1. `.kiro/steering/project-specific.md` is updated if it describes the old layer.
**Deliverables**: `.claude/skills/adding-mcp-hosts/SKILL.md`; `references/codec-contract.md`, `references/discovery-guide.md`, `references/testing-fixtures.md`
**Consistency Checks**: no file of the skill names `mcp_host_config`, `MCPServerConfig`, an adapter or a strategy (expected: PASS)
**Commit**: `docs(skills): teach adding a host as a codec`

## Step 2: Rewrite the developer pages
**Goal**: A contributor learns the new architecture and the test roles from the docs.
**Implementation Logic**:
In place, keeping paths (`mkdocs.yml` belongs to `user_docs`): `docs/articles/devs/architecture/*` (the IR, codecs, engine, file layer and batches instead of models, adapters, strategies and the 0.8 backup system), `implementation_guides/mcp_host_configuration_extension.md` (adding a codec), `adding_cli_commands.md` (registering a verb), `development_processes/testing_standards.md` (guards, confirms, probes; the `confirm` and `oracle` markers; `tests/oracle/` and when it is skipped; Hypothesis; Wobble gone).
**Deliverables**: the rewritten pages under `docs/articles/devs/`
**Consistency Checks**: `uv run --extra docs mkdocs build` (expected: PASS)
**Commit**: `docs(devs): describe the IR, codecs and engine`
