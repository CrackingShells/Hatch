# Agent Resources Expansion — Notice (v0)

Date: 2026-08-02

---
type: notice
title: Expand Hatch to manage skills and plugins across hosts
tag: improvement
effort: L
reversibility: additive layer — high (nothing in the foundation rework depends on it)
evidence: verified
spotted-during: strategic relevance assessment of Hatch's env system vs. the 2026 MCP/skills ecosystem
date: 2026-08-02
status: accepted
---

## TL;DR

- Extend profiles/adapters beyond MCP servers to skills and plugin bundles across hosts.
- SKILL.md just converged (40+ hosts) while plugin packaging fragmented — the MCP-config story repeating.
- Large sustained scope growth, entering space where Microsoft (APM) and GitHub already ship.

## Context

Suggested by a colleague and confirmed by the PI (2026-08-01), contingent on the foundation rework landing first. The rework makes this cheap at the core: profiles, host-files-as-truth, and snapshot history are resource-type-agnostic. Differentiation stance is settled — Hatch imposes no authored manifest; it operates between host-native formats (contrast APM/ruler's manifest-first model), and profiles can be bootstrapped from an already-configured machine.

## Scope Delta

- Profile rosters gain `skills` (and later `plugins`) sections alongside `servers`.
- New sibling strategy family: file-tree operations (copy/link directories into per-host discovery paths) next to the existing JSON field adapters.
- Skills first: converged SKILL.md format + shared path conventions make install ≈ placing a directory in N locations.
- Plugin-manifest adapters second: Claude Code, VS Code Agent Plugins, Gemini extensions, agent-plugins.org (`.plugin/plugin.json`) — the last as *one adapter among several*, never the core IR (early spec, churning, Anthropic absent from TSC).
- Conformance validation on install/write (Hatch-Validator schema-resolution lineage); security scanning explicitly out — future integration/partnership at most.

## Accept / Decline

| | Accept | Decline |
|---|---|---|
| **Benefit** | One `profile apply` provisions a full toolchain (servers + skills) across hosts — daily-driver utility and fast sandboxed-agent provisioning; rides the fragmented plugin layer the way Hatch rode MCP config. | Hatch stays a sharp, finished single-purpose tool (MCP config translation) — small surface, low maintenance, no competition with Microsoft/GitHub on their turf. |
| **Cost** | Sustained maintenance of per-host resource strategies in a fast-moving layer; APM/`gh skill` may absorb the space before Hatch differentiates. | The colleague-validated demand goes unserved; profiles remain servers-only while users manage skills by hand across the same 12 hosts Hatch already knows. |

## If Accepted — Next Step

After foundation-rework milestones 1–3 land, commission a dedicated architecture analysis for the skills resource type (discovery-path matrix per host, file-tree strategy contract, profile-schema extension).

## If Declined — Next Step

Revisit after the foundation rework ships and once agent-plugins.org / APM trajectories clarify (watch items in `00-ecosystem_findings_v0.md`); the ecosystem intel in this batch stays valid for that re-evaluation.
