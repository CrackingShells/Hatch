# Hatch Strategic Direction — Ecosystem Findings (v0)

Date: 2026-08-02

---
type: findings
topic: future_direction
date: 2026-08-02
version: v0
prior-version: none
key-metric: SKILL.md host adoption: 40+ hosts (prior: N/A, delta: N/A)
decision-required: none
---

Research conducted 2026-08-01 via three parallel research agents (ecosystem formats, per-host plugin systems, competitive landscape) to ground two strategic decisions already confirmed by the PI: (1) strip the package/environment-isolation system, and (2) expand toward cross-host agent-resource management after the foundation rework. `decision-required: none` because both decisions were confirmed in-session; this report records the evidence.

## Headline Result

metric: SKILL.md host adoption
value: 40+
unit: hosts (agentskills.io client showcase, March 2026)
prior: N/A (first run)
direction: new

## Results Tables

### MCP ecosystem shifts that obsolete Hatch's isolation/package system

| Development | State (Aug 2026) | Consequence for Hatch |
|---|---|---|
| Official MCP Registry + `server.json` | ~2,000 servers; canonical discovery layer | Hatch-specific package format + own registry swims against the current |
| `.mcpb` bundles | Adopted upstream Nov 2025; vendors shipping (e.g. Azure) | One-click local install standardized outside Hatch |
| Docker MCP Catalog/Toolkit/Gateway | Per-server container isolation, mainstream | Strong-isolation niche owned by Docker |
| `uvx`/`npx` ephemeral execution | Default launch model for most servers | Persistent conda/mamba envs redundant for the majority case |
| Host config schema standardization (MCP RFCs #2219/#292 lineage) | Repeatedly proposed since 2025, still not landed | Multi-host config translation remains an unsolved, live pain — Hatch's core value prop holds |

### The two-layer split in agent resources

| Layer | State | Evidence |
|---|---|---|
| Capability layer (SKILL.md) | **Converged** | Anthropic open standard (Dec 2025); Microsoft + OpenAI adopted within ~48h; 40+ hosts by Mar 2026; shared discovery-path convention (`.agents/skills/` neutral + host aliases); hosts read each other's directories |
| Packaging/distribution layer (plugins) | **Fragmented per vendor** | Claude Code `.claude-plugin/plugin.json` + git marketplaces; VS Code "Agent Plugins" (preview, near-clone); Gemini `gemini-extension.json` extensions; OpenAI ChatGPT/Codex plugin directory; OpenCode/Cursor file-drop |

### agent-plugins.org (Agent Plugins Specification) state

| Aspect | Finding |
|---|---|
| Version / scope | v1.0.0; packages only Skills + MCP servers; hooks/subagents/commands punted to reverse-domain extension namespaces |
| Governance | TSC: Amazon, Cursor, Microsoft, OpenAI, Vercel (grew from Vercel `open-plugin-spec`); **Anthropic absent**; not under Linux Foundation/AAIF |
| Adoption | ~58 GitHub stars; no named production implementers; VS Code preview auto-detects Claude / `.plugin` (OpenPlugin) / Copilot manifest shapes |
| Stability | Fundamentals still renegotiated in open issues (canonical manifest location, invocation syntax, remote MCP) |
| Distribution | **Explicitly out of scope** — the layer Hatch occupies is deliberately left to tools |

### Competitive landscape (cross-host agent-resource managers)

| Tool | Scope | Hosts | Traction | Model |
|---|---|---|---|---|
| Microsoft APM (`microsoft/apm`) | Skills, prompts, agents, hooks, commands **+ MCP servers** | ~11 | 3.4k stars, active | Manifest-first (`apm.yml` authored source of truth) |
| Vercel skills.sh | Skills only | 16–18 | Large (top skill ~2M installs) | GitHub-repos-as-registry |
| GitHub `gh skill` | Skills | 6+ | Bundled in `gh` (Apr 2026) | Repo-sourced install |
| ruler | Rules + skills + MCP config | 30+ | 2.8k stars, beta | Manifest-first (single source → generated configs) |
| mcpm.sh / install-mcp / etc. | MCP config only | varies | niche | Config writers, no skills |
| Skilldex / Agensi | Skills + conformance/security scoring | spec-based | pre-adoption / small | Curation-first |

## Observations

| Signal | Baseline / Expected | Observed [source] | Interpretation |
|---|---|---|---|
| Dependency isolation demand | Assumed core Hatch value (2024–2025 design) | uvx/npx + Docker + .mcpb own the space [modelcontextprotocol.io blog, docker.com] | Strip the env/package system; keep zero isolation infrastructure |
| Config fragmentation | Expected to be solved by an upstream standard by now | Still unsolved; RFCs stall; new hosts keep appearing [MCP repo issues #2219/#292] | Multi-host adapter layer is durable value; standardization would even create a migration-tooling role |
| Skill portability | Expected per-host skill formats | Single SKILL.md format + shared path conventions [agentskills.io] | Cross-host skill install ≈ copy dir to N discovery paths — cheapest possible second resource type |
| Plugin packaging | Hoped agent-plugins.org would be the standard | Early, unstable, Anthropic absent; VS Code preview only [agentplugins/agent-plugins-spec] | Treat as one adapter format, never as Hatch's core IR; pin schema versions |
| Combined-scope competition | Assumed Hatch's combined vision was unique | APM is the same bet, Microsoft-backed [github.com/microsoft/apm] | Differentiate on posture, not scope: operate *between* host formats vs. imposing an authored manifest |
| Trust/quality of registry skills | Expected marketplaces to gate quality | 26–47% of scanned registry skills vulnerable/malicious across 2026 studies [HiddenLayer, Unit42, arXiv 2604.16911] | Conformance validation on install is an open niche; security scanning is net-new work, not Hatch lineage |

## Charts & Visualizations

The two-layer market map — where standards converged (safe to build on) vs. where fragmentation persists (where a between-formats tool earns its keep):

```mermaid
graph TB
    subgraph CONVERGED["Converged standards (build ON these)"]
        SKILL["SKILL.md<br/>(agentskills.io, 40+ hosts)"]
        SJSON["server.json<br/>(official MCP Registry)"]
        MCPB[".mcpb bundles"]
    end

    subgraph FRAGMENTED["Fragmented layer (operate BETWEEN these)"]
        CC["Claude Code<br/>.claude-plugin/plugin.json"]
        VSC["VS Code Agent Plugins<br/>plugin.json (preview)"]
        GEM["Gemini CLI<br/>gemini-extension.json"]
        OAI["OpenAI plugin directory<br/>agents/openai.yaml"]
        HOSTCFG["12+ host MCP config schemas"]
        APS["agent-plugins.org<br/>.plugin/plugin.json (early)"]
    end

    HATCH(("Hatch<br/>IR + adapters<br/>profiles / truth / history"))

    SKILL -.consumed as-is.-> HATCH
    SJSON -.consumed as-is.-> HATCH
    HATCH ==reads/writes==> CC
    HATCH ==reads/writes==> VSC
    HATCH ==reads/writes==> GEM
    HATCH ==reads/writes==> HOSTCFG
    HATCH ==one adapter among several==> APS
```

Caption: Hatch's position — consume the converged capability formats untouched; translate bidirectionally across the fragmented packaging/config layer. (Qualitative map; adoption counts in Results Tables.)

## Contradictions & Surprises

- Anthropic, originator of Agent Skills and maker of the most-referenced host, sits outside the agent-plugins.org TSC — a real divergence risk for that spec.
- Platform vendors are internalizing cross-host distribution (`gh skill`, APM, skills.sh) rather than ceding it to independents — the window for independents narrows at the *distribution* layer while staying open at the *translation* layer.
- The volume registries carry startling contamination rates (26–47% flagged skills), yet no major cross-host CLI ships any validation on install.

## Steering Questions

- [now] Confirmed in-session: proceed with the foundation rework (strip envs → profiles/truth/history) before any expansion.
- [next run] When the rework lands, commission the agent-resources architecture analysis (skills first — cheapest converged target).
- [next run] Decide how existing `hatch env` users are migrated (breaking release vs. migration command) — see risk register in `00-foundation_rework_architecture_v0.md`.
- [later] Re-check agent-plugins.org (production implementers? AAIF absorption?) and APM trajectory before committing plugin-adapter effort.
- [later] Revisit whether conformance validation should extend toward security scanning via integration/partnership (not in-house).

## Pointers

- Foundation rework analysis: `00-foundation_rework_architecture_v0.md`
- Expansion capture: `00-agent_resources_expansion_notice_v0.md`
- agent-plugins.org: https://agent-plugins.org/specification · https://github.com/agentplugins/agent-plugins-spec
- Agent Skills: https://agentskills.io/specification
- Competitors: https://github.com/microsoft/apm · https://github.com/intellectronica/ruler · https://github.blog/changelog/2026-04-16-manage-agent-skills-with-github-cli/
- MCP ecosystem: https://modelcontextprotocol.io/registry/about · https://blog.modelcontextprotocol.io/posts/2025-11-20-adopting-mcpb/ · https://github.com/modelcontextprotocol/modelcontextprotocol/issues/2219
- Skill-security studies: https://www.hiddenlayer.com/research/the-next-ai-supply-chain-risk-malicious-skills-in-agentic-ai · https://unit42.paloaltonetworks.com/ai-agent-supply-chain-risks/ · https://arxiv.org/html/2604.16911v1
