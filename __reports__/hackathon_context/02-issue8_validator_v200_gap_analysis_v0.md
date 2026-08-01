# Issue #8 — Hatch-Validator v2.0.0 Gap Analysis (v0)

Date: 2026-04-15
Supersedes: `01-alignment_strategy_v2.md` §Issue #8 and §Decision 7

## Executive Summary

- **Problem**: The alignment strategy classifies Issue #8 ("Smoke-test `hatch package validate` against v2.0.0 schema") as a pure verification task requiring zero new code. Read-only exploration of the Hatch-Validator and Hatch CLI codebases proves this is incorrect: at least five concrete defects prevent the smoke test from working at all. Hatch-Validator has no v2.0.0 support and the CLI dispatches to the wrong validator version even before it could reach one.
- **Scope of gap**: The missing work is not cosmetic. It requires a new versioned validator module in Hatch-Validator, a key-name fix in the version-dispatch logic, and a new CLI subcommand variant. The roadmap already plans most of this work — but in separate nodes that are not listed as prerequisites of Issue #8.
- **Non-goals**: This report does not redesign the v2.0.0 schema or propose changes to Hatch-Schemas. The schema as released is correct. The gap is entirely in the consuming library and CLI.
- **Biggest risk**: Issue #8 is listed on the hackathon Day 1 status as "unconfirmed". If it is retried as-is (without the prerequisite implementation), it will produce misleading results — either a hard crash from an unsupported-version error, or a false-pass where the v1.1.0 validator silently ignores `citations[]` and `provenance{}`.
- **Validation approach**: After the prerequisite build tasks are complete, the smoke test defined in the alignment strategy is sound and sufficient.

---

## Current State

```mermaid
graph TD
    CLI["hatch validate &lt;dir&gt;\ncli_system.py:handle_validate()"]
    PV["HatchPackageValidator\npackage_validator.py"]
    DSV["_determine_schema_version()\nreads 'package_schema_version' key\nfallback → hardcoded '1.1.0'"]
    VF["ValidatorFactory\nregistered: 1.1.0 · 1.2.0 · 1.2.1 · 1.2.2\nNO 2.0.0"]
    V122["v1_2_2/ Validator\n(latest registered)"]
    SF["SchemaFetcher\nlooks for hatch_pkg_metadata_schema.json\ntag prefix: schemas-package-"]
    HS200["Hatch-Schemas v2.0.0\nkey: hatch_schema_version\nfields: citations[], provenance{}"]

    CLI -->|"version='latest'"| PV
    PV --> DSV
    DSV -->|"'package_schema_version' → None\nfallback"| VF
    VF -->|"dispatches to"| V122
    SF -.->|"CAN fetch v2.0.0 schema\nbut validator chain ignores it"| HS200

    style HS200 fill:#854d0e,color:#fef08a
    style DSV fill:#7f1d1d,color:#fecaca
    style VF fill:#7f1d1d,color:#fecaca
```

---

## Defect Inventory

### Defect 1 — Wrong command name in alignment strategy

| Item | Alignment strategy claim | Actual |
|---|---|---|
| Command | `hatch package validate` | `hatch validate <package_dir>` |
| Location | — | `hatch/cli/__main__.py:95` |
| Severity | Cosmetic | — |

### Defect 2 — No v2.0.0 validator registered in ValidatorFactory

```
hatch_validator/package/
  v1_1_0/   ← registered
  v1_2_0/   ← registered
  v1_2_1/   ← registered
  v1_2_2/   ← registered
  v2_0_0/   ← MISSING
```

`ValidatorFactory.create_validator_chain("2.0.0")` raises `ValueError: Unsupported schema version: 2.0.0`. Source: `validator_factory.py:108–110`.

### Defect 3 — Schema version key renamed; version-dispatch logic not updated

| Schema version | Key in schema JSON | Key read by `_determine_schema_version()` |
|---|---|---|
| ≤ v1.2.2 | `package_schema_version` | `package_schema_version` ✅ |
| v2.0.0 | `hatch_schema_version` | `package_schema_version` ❌ → `None` |

Source: `package_validator.py:217`, `Hatch-Schemas/package/v2.0.0/hatch_pkg_metadata_schema.json:17`.

### Defect 4 — "latest" fallback is hardcoded to 1.1.0, not the latest registered version

```python
# package_validator.py:222–223
if self.version == "latest":
    return "1.1.0"  # Current latest version  ← stale hardcode
```

The consequence of Defect 3 is that a v2.0.0 package is silently validated by the v1.1.0 chain. Since v1.1.0 schema has `additionalProperties: false`, `citations[]`, `provenance{}`, and `hatch_schema_version` are all treated as illegal extra properties and the validation **fails with schema errors unrelated to the actual content**.

### Defect 5 — `--strict` flag does not exist

Issue #8 says: *"confirm `--strict` flag behavior"*. No such flag is registered anywhere in `hatch/cli/__main__.py`.

### Defect 6 — Validation target mismatch

The alignment strategy's Issue #8 asks to validate *"the sample `server.json` from Issue #4"* (official MCP registry format, extension in `_meta["io.crackingshells.hatch"]`).

`hatch validate` accepts a **package directory** and reads `hatch_metadata.json` — it does not accept a `server.json` file and cannot extract `_meta` blocks.

The correct command for that use case is the one `validator_gate.md` (Day 2) plans to build from scratch.

---

## Validation Target Comparison

```mermaid
graph LR
    subgraph "Existing — hatch validate &lt;dir&gt;"
        D["local package dir/\n  hatch_metadata.json"]
        V["HatchPackageValidator\n.validate_package(dir)"]
        D --> V
    end

    subgraph "Planned (Day 2 validator_gate) — hatch validate &lt;server.json&gt;"
        SJ["server.json\n(official MCP format)"]
        EXT["extract _meta\n['io.crackingshells.hatch']"]
        VE["validate_extension(block)\nnew function in Hatch-Validator"]
        SJ --> EXT --> VE
    end

    style VE fill:#1e3a5f,color:#bfdbfe
    style EXT fill:#1e3a5f,color:#bfdbfe
```

Issue #8 conflates these two paths. They share Hatch-Validator as a library but are otherwise independent.

---

## Contracts & Invariants — What Must Be True After Fix

### Version dispatch invariant (broken today)

```
given metadata with key "hatch_schema_version" == "2.0.0"
_determine_schema_version(metadata) MUST return "2.0.0"
ValidatorFactory.create_validator_chain("2.0.0") MUST return a v2.0.0 chain head
```

### v2.0.0 validator error model (not yet implemented)

| Input | Expected exit | Expected stderr content |
|---|---|---|
| Well-formed v2.0.0 `hatch_metadata.json` | 0 | — |
| v2.0.0 with malformed DOI in `citations[]` | 1 | `citations[N].value: does not match DOI pattern` |
| v2.0.0 with empty `provenance{}` (no `git_sha` or `build_env`) | 1 | `provenance: at least one of git_sha or build_env required` |
| v2.0.0 with circular hatch peer dep A→B→A | 1 | `circular dependency detected` |
| No `_meta` block in server.json (validator_gate path) | 0 | `No Hatch extension block — skipping` |

---

## Roadmap Node Mapping

The roadmap *does* plan all required prerequisite work. The gap is that these nodes are not marked as blockers of Issue #8.

| Required work | Roadmap node | Day | Status |
|---|---|---|---|
| Update Hatch-Validator schema reference to v2.0.0 | `day_one/parallel_impl/meta_schema_lock.md` Step 3 | Day 1 | Unconfirmed |
| Add v2.0.0 validator module (`v2_0_0/`) | Not explicitly named (underscoped in Step 3) | Day 1 | **Missing** |
| Fix `_determine_schema_version()` key name | Not explicitly named | Day 1 | **Missing** |
| Fix `"latest"` fallback hardcode | Not explicitly named | Day 1 | **Missing** |
| Build `hatch validate <server.json>` subcommand | `day_two/infra_core_alignment/validator_prepublish/validator_gate.md` Steps 1–4 | Day 2 | Planned |
| Smoke test Issue #8 | `01-alignment_strategy_v2.md` Issue #8 | Day 1 | **Cannot run until above are done** |

---

## Alternatives for Replanning

### Option A — Promote Issue #8 to an implementation issue and add sub-issues

Split Issue #8 into three sub-issues:
- **#8a** (Day 1): Add v2.0.0 validator module to Hatch-Validator; fix key-name and fallback in `_determine_schema_version()`
- **#8b** (Day 2): Wire v2.0.0 into `hatch validate` and add `--strict` flag for hash enforcement
- **#8c** (Day 2, after `validator_gate` Step 4): Run smoke test against well-formed and broken v2.0.0 `hatch_metadata.json`

**Tradeoff accepted**: Day 1 has more implementation work than originally planned. However, Hatch-Validator is a library dep of multiple Day 2 and Day 3 tasks (dep closure expansion, circular dep detection) — fixing it early removes downstream risk.

### Option B — Defer Issue #8 entirely to Day 2

Block Issue #8 on `validator_gate.md` completing. Treat it as the integration test that proves the whole validator pipeline (schema dispatch + extension extraction + dep graph) works end-to-end.

**Tradeoff accepted**: Day 1 delivers no smoke-test evidence that the v2.0.0 schema is consumable. The Day 2 timeline gets tighter.

### Option C — Minimal patch: fix key name and fallback only (no new v2.0.0 module)

Patch `_determine_schema_version()` to read `hatch_schema_version`, and fix the `"1.1.0"` fallback to use the highest registered version (`"1.2.2"`). Then run the smoke test against v1.2.2 validation rules applied to a v2.0.0 metadata block.

**Tradeoff accepted**: `citations[]` and `provenance{}` would be treated as `additionalProperties` violations by the v1.2.2 schema — the test still fails. This option does not solve the core problem but confirms the dispatch logic works once the v2.0.0 module exists.

**Recommended**: **Option A**. The v2.0.0 validator module is the natural extension of the existing Chain of Responsibility pattern — `v2_0_0/` follows the same structure as `v1_2_2/`. The work is estimated at ~120 LOC across `schema_validation.py`, `dependency_validation.py`, and `accessor.py` for that module, plus ~10 LOC in `validator_factory.py` and `package_validator.py` for registration and key-name fix.

---

## Risk Register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Issue #8 retried as-is → crashes on `ValueError: Unsupported schema version` | High | Medium | Add v2.0.0 registration to `ValidatorFactory` before retrying |
| Issue #8 retried after partial fix → v1.1.0 validator applied → false schema failures | High | Medium | Fix `_determine_schema_version` key name before retry |
| `meta_schema_lock` Step 3 implemented as 3-LOC URL change only → v2.0.0 module still missing | Medium | High | Explicitly expand Step 3 scope to include new validator module |
| `validator_gate.md` Day 2 assumes Hatch-Validator is already updated → integration test fails if Day 1 work incomplete | Medium | High | Gate `validator_gate` on confirmed completion of `#8a` |
| False-pass on v2.0.0 smoke test (validation silently ignores `citations[]`) propagates to CI gate | Low (after fix) | High | Add an intentional-break test case per Issue #8 spec |

---

## Replanning Recommendation

The alignment strategy requires two corrections:

1. **Issue #8** must be reclassified from "Validation task, not a build task" to a **mixed implementation + verification task**, split into sub-issues #8a, #8b, #8c as described in Option A above.

2. **Decision 7** must be corrected: `hatch package validate` does not exist. The existing command is `hatch validate <package_dir>`. The `hatch validate <server.json>` variant (for the MCP extension block) is the new command described in `validator_gate.md` and is not yet built.

If the roadmap `meta_schema_lock.md` Step 3 is amended to explicitly include the v2.0.0 module and key-name fix, no new roadmap nodes are needed. The existing roadmap coverage is sufficient — only the scope description and the Issue #8 classification need updating in the alignment strategy.
