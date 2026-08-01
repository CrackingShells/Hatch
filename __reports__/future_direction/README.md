# Future Direction Reports

Documents the near-future path for Hatch settled on 2026-08-01/02: strip the package/environment-isolation system, pivot environments to server profiles (intent / truth / time architecture), then expand to agent resources (skills, plugins). No roadmap is authored yet — these reports are the reference material for when one is.

## Status

- Latest findings: `00-ecosystem_findings_v0.md`
- Latest architecture analysis: `00-foundation_rework_architecture_v0.md`
- Latest notice: `00-agent_resources_expansion_notice_v0.md` (status: accepted, sequenced after the rework)
- Current assessment: direction confirmed by PI; awaiting roadmap authoring for the foundation rework

## Documents

### Batch 00 (2026-08-02)

1. `00-ecosystem_findings_v0.md` — evidence base: MCP ecosystem shifts, SKILL.md convergence vs. plugin-layer fragmentation, agent-plugins.org state, competitive landscape (APM, skills.sh, gh skill, ruler)
2. `00-foundation_rework_architecture_v0.md` — strip envs/packages, ProfileManager replaces the env ledger, host-files-as-truth, snapshot-history (SnapshotStore) design; contracts, alternatives, risks, milestone sketch
3. `00-agent_resources_expansion_notice_v0.md` — accepted post-rework expansion to skills/plugins; differentiation stance (operate between host formats, no authored manifest); next step is a dedicated architecture analysis after rework milestones 1–3
