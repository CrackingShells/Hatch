# Future Direction Reports

Documents the near-future path for Hatch settled on 2026-08-01/02: strip the package/environment-isolation system, pivot environments to server profiles (intent / truth / time architecture), then expand to agent resources (skills, plugins). Batch 01 (2026-12-16) revises the architecture after a PI design session and verifies Hatch's host knowledge against the hosts' own sources. Batch 03 (2026-12-17) settles the IR types with the PI and formalizes their host-independent cornerstones in Lean. Batch 04 (2026-12-18) settles the profile file format with the PI. Batch 05 (2026-12-18) maps every decision to the roadmap's leaves and designs its tests.

## Status

- Latest findings: `00-ecosystem_findings_v0.md`
- Latest architecture analysis: `01-foundation_rework_architecture_v1.md` (supersedes v0)
- Latest CLI study: `02-cli_surface_study_v1.md` (supersedes v0)
- Latest IR spec: `03-ir_spec_v0.md`, with `03-ir_spec_v0_host_facts.md` (status: accepted 2026-12-17); Lean specs, frozen, in `__design__/ir_spec/`
- Latest profile format: `04-profile_format_v0.md` (status: accepted 2026-12-18, three review passes closed); Lean specs frozen in `__design__/profile_format/`
- Latest roadmap design: `05-roadmap_design_v1.md` (status: accepted 2026-12-18 with the roadmap `__roadmap__/foundation-rework/`, after one review pass)
- Latest notice: `00-agent_resources_expansion_notice_v0.md` (status: accepted, sequenced after the rework)
- Current assessment: architecture v1 drafted for PI review, CLI direction (E″) agreed, IR types settled (v0, accepted); profile format settled (v0, accepted); roadmap design v1 and the roadmap `__roadmap__/foundation-rework/` acked (39 leaves, 12 levels, five release units); next is the umbod topic `foundation-rework` that runs it

## Documents

### Batch 00 (2026-08-02)

1. `00-ecosystem_findings_v0.md` — evidence base: MCP ecosystem shifts, SKILL.md convergence vs. plugin-layer fragmentation, agent-plugins.org state, competitive landscape (APM, skills.sh, gh skill, ruler)
2. `00-foundation_rework_architecture_v0.md` — strip envs/packages, ProfileManager replaces the env ledger, host-files-as-truth, snapshot-history (SnapshotStore) design; contracts, alternatives, risks, milestone sketch
3. `00-agent_resources_expansion_notice_v0.md` — accepted post-rework expansion to skills/plugins; differentiation stance (operate between host formats, no authored manifest); next step is a dedicated architecture analysis after rework milestones 1–3

### Batch 01 (2026-12-16)

1. `01-foundation_rework_architecture_v1.md` — IR-first rework: canonical IR + one codec per host, addresses (host, scope), no snapshot store, no migrate, strip boundary incl. registry and docs, uv toolchain; concept matrix verified against 11 hosts' sources with 14 discrepancies in v0.8.3; test plan; roadmap order
2. `02-cli_surface_study_v0.md` — five candidate CLI surfaces probed cold by agents (all 14/14; ceiling effect); six spec gaps shared by every design; recommends E (`host` + `profile` nouns, `copy`/`diff`/`loss` verbs over locations) with five corrections (superseded by v1)
3. `02-cli_surface_study_v1.md` — design E″ after PI review: verbs over places (`apply`/`save`/`diff`, `add`/`remove`, `unapply`/`restore`), the 2×2 rule, `-C DIR` and scope rules, a quieter output rendering with one mock per verb; second cold probe (haiku, user wording, help one page at a time) 16/16; its three questions settled with the PI

### Batch 03 (2026-12-17)

1. `03-ir_spec_v0.md` — the IR types: `ServerSpec`, values as templates of parts, codecs per (host, kind) under the projection law `decode(encode s) = π s`, places, plans; one rule for every move of an entry (a merge: source values win, the target keeps what the source leaves unset; `--replace` copies); decisions D1–D22, M1–M7, I1–I10, T1–T12; four cornerstones formalized in Lean (`__design__/ir_spec/`): projection with its move lens, template, write merge, plan
2. `03-ir_spec_v0_host_facts.md` — companion: per-host locations, layouts, entry keys mapped to IR fields or bag keys, reference syntaxes, validation, open items, each fact cited; the concept table the D10 field list is computed from

### Batch 04 (2026-12-18)

1. `04-profile_format_v0.md` — the profile file: one TOML file per profile with `schema = 1` and `[servers.<name>]` tables in IR field names; values as one template string (`${VAR}`, `${VAR:-d}`, `${dir:project}`, `${host:expr}`, `$$`); a bare name in the profiles directory, a path as a place; defaults absent, canonical bytes, no provenance; `save` refuses new literal secrets (`--redact`, `--keep-secrets`), profile references stick; decisions P1–P8, N1–N10, VD1–VD3, RD1–RD3; two cornerstones in Lean (`__design__/profile_format/`): value syntax round trip and redaction keeping the merge's lens laws

### Batch 05 (2026-12-18)

1. `05-roadmap_design_v0.md` — the roadmap before any node exists: revised tree (11 levels, one leaf per Lean cornerstone, 12 codec leaves, build beside then switch, strip last); a ledger mapping every decision of R01–R04 to a leaf or non-goal; test design with 18 guards (G1–G12, O1–O6 differential against the frozen models), probes, trust boundaries, cull lists; seven questions for the PI
2. `05-roadmap_design_v1.md` — after the PI's answers: 14 guards (four of v0's merged as supersets), five release units landed by Reviewed PR from umbod's cycle merges, host detection ported from today's strategies, shared-concept findings pooled under one reminder; restore checks a per-file hash recorded in the batch
