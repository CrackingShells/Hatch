# IR

## Context

Checkpoint unit U2 core, level L2. Runs after `uv_toolchain` and `oracle_probe`. Produces the IR types and codec protocol (`hatch/ir/`), the Lean oracle harness (`tests/oracle/`), and G3's copy rows on today's `mcp sync --from-host --to-host`, so host-to-host copy is guarded before anything changes.

## Goal

Put the types, the oracle and the host-copy guard in place before any logic is written.

## Pre-conditions

- [x] `uv_toolchain` and `oracle_probe` done; PR1's answer recorded

## Success Gates

- ✅ `hatch.ir.types` and `hatch.ir.codec` import, and the old suite still passes
- ✅ Each of the six models answered a case from Python through the one `oracle` executable (Progress notes of `oracle_harness`)
- ✅ G3's copy rows pass on today's command

## Status
```mermaid
graph TD
    core[Host-independent core]:::inprogress
    canonical_ir[Canonical IR types]:::done
    host_copy_guard[Host copy guard]:::done
    oracle_harness[Oracle harness]:::done
    classDef done       fill:#166534,color:#bbf7d0
    classDef inprogress fill:#854d0e,color:#fef08a
    classDef planned    fill:#374151,color:#e5e7eb
    classDef amendment  fill:#1e3a5f,color:#bfdbfe
    classDef blocked    fill:#7f1d1d,color:#fecaca
```

## Nodes
| Node | Type | Status |
|:-----|:-----|:-------|
| `core/` | 📁 Directory | 🔄 In Progress |
| `canonical_ir.md` | 📄 Leaf Task | ✅ Done |
| `host_copy_guard.md` | 📄 Leaf Task | ✅ Done |
| `oracle_harness.md` | 📄 Leaf Task | ✅ Done |

## Amendment Log
| ID | Date | Source | Nodes Added | Rationale |
|:---|:-----|:-------|:------------|:----------|
| A2 | 2026-12-23 | `__threads__/foundation-rework/QUESTIONS.md` Q-003; `__reports__/foundation_rework/02-oracle_probe_findings_v0.md` | [] | `oracle_harness` rewritten to PR1's decision and the L1 lens findings: one `oracle` exe and one process per session (~102 MiB vs ~610 MiB), string layouts in code-point order (D20), 8×8 strategies and dense tables, lazy build fixture, one marker registry, the skip hook as the only exclusion (CI drops `-m "not oracle"`); `__design__/*/*/.lake` kept as build cache; `core/write_merge` follows (O3 no longer generates a name order, row A2 in `core/README.md`) |
| A10 | 2026-12-28 | lens and scalability reviews of level L2 (cycle-004) | [] | Part of A10 (logged in the campaign `README.md`): `canonical_ir` step 4's check imports `tests.strategies` |

## Progress
| Node | Branch | Commits | Notes |
|:-----|:-------|:--------|:------|
| `host_copy_guard.md` | `task/host_copy_guard` | 2 | cycle 004; 3 rows pass on today's `mcp sync`; seen red: wrong target host (all rows), target entries dropped (`keeps_unrelated`), `env` lost (`stdio_env`), `headers` lost and `type` not written (`remote_headers`); the review fixes moved `home` and `run_cli` to shared modules |
| `canonical_ir.md` | `task/canonical_ir` | 5 | cycle 004; confirms over 3000 generated specs, then culled; the types add about 9 ms to today's `import hatch`; the review fixes added `equal_as_json` (checked against the model, confirms culled; O3 guards it from `write_merge` on) and made `Frozen`, `FrozenDict` public |
| `oracle_harness.md` | `task/oracle_harness` | 6 | cycle 004; the 22 cases of report 02 answered through the one process (confirms, culled); build 4–5 s cold, 0.2 s warm, about 105 MB in `tests/oracle/.lake`; 0.05–0.1 ms a case, 8×8 `transfer` 0.5 ms; `__design__` unchanged; no O guard yet, so `pytest -m oracle tests/oracle` collects nothing until L3; the review fixes added the start-up call, the pinned-toolchain check and `tests/oracle/wire.py` |
| level review | `task/l2-review-fixes`, `task/a9-amendment`, `task/amendment-a10` | 11, 2, 3 | cycle 004; harmonization, sustainability, and scalability with efficiency reviews of the merged level; every must-fix fixed in code or by A9 and A10 (report 17) |
