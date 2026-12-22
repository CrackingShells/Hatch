# Oracle probe (PR1) — Findings (v0)

Date: 2026-12-22

---
type: findings
topic: foundation_rework
date: 2026-12-22
version: v0
prior-version: none
key-metric: oracle round trip (persistent process, median): 16 µs (prior: N/A, delta: N/A)
decision-required: confirm
---

Probe PR1 of R06 `[source: __reports__/future_direction/05-roadmap_design_v1.md]`, leaf
`oracle_probe` `[source: __roadmap__/foundation-rework/oracle_probe.md]`. It asks whether each
frozen Lean model can be built into an executable that reads one case per JSON line and prints
one answer per line, and what that costs. This section answers the two concrete models (step 1);
the four parametric ones follow (step 2).

## Headline Result

metric: oracle round trip, persistent process, median over 500 generated cases
value: 16 (Template), 12 (ValueSyntax)
unit: µs per case
prior: N/A (first run)
direction: new

**Answer (step 1): yes.** A scratch Lake project outside the repository, requiring
`__design__/ir_spec/template` and `__design__/profile_format/value_syntax` by path, builds one
`lean_exe` per model with core `Lean.Data.Json` only (no Mathlib), calls `Template.model.norm`,
`Template.model.carry`, `ValueSyntax.model.print` and `ValueSyntax.model.parse` unchanged, and
answers JSON lines. No frozen file changed `[source: git status --porcelain __design__, empty
before and after]`.

## Method

| Item | Value |
|---|---|
| Scratch project | `oracle_concrete`, under the session scratchpad (outside the repository), deleted after this report |
| Toolchain | `leanprover/lean4:v4.36.0` pinned in the scratch `lean-toolchain`, the frozen projects' own; Lake 5.0.0-src+611c117 `[source: __design__/ir_spec/template/lean-toolchain; lake --version]` |
| Requires | `template` and `value_syntax` by absolute `path` (`value_syntax` itself requires `template` by its relative path; Lake resolves both to one package) |
| Targets | one `lean_lib` (`OracleJson`: JSON ⇄ `Template.Value`, and the line loop) and two `lean_exe`: `oracle_template`, `oracle_value_syntax` |
| Driver | a throwaway Python script (not committed): 500 seeded random cases over the alphabet `a b $ } { : - _ X space`, one persistent process, timed per round trip with `perf_counter`; then 10 runs of one process per case |
| Machine | the campaign Mac (Darwin 25.6.0), other sessions running `[assumption: background load not controlled; figures are one run each]` |

### Wire format (what `oracle_harness` would write)

One JSON object per line on stdin, one per line on stdout; a line that does not decode answers
`{"error": "<reason>"}` and the loop goes on (seen: an unknown `op`, a non-JSON line).

| Lean type `[source: __design__/ir_spec/template/Template.lean]` | JSON |
|---|---|
| `Part.lit t` | `{"lit": "<t>"}` |
| `Part.env v d` | `{"env": "<v>", "default": "<d>" \| null}` |
| `Part.dir d` | `{"dir": "project" \| "home"}` |
| `Part.host h e` | `{"host": "<h>", "expr": "<e>"}` |
| `Value` | array of parts |
| `Text` (`List Char`) | JSON string (`String.toList` / `String.ofList`) |

| Model | Request | Answer |
|---|---|---|
| `Template.model` | `{"op":"norm","value":V}` | `{"value":V}` |
| `Template.model` | `{"op":"carry","syntax":Σ,"value":V}` | `{"value":V \| null}` |
| `ValueSyntax.model` | `{"op":"print","value":V}` | `{"text":"…"}` |
| `ValueSyntax.model` | `{"op":"parse","text":"…"}` | `{"value":V \| null}` |

**The one instance `carry` needs: a `Syntax` from JSON.** `Template.model` takes no type
parameter, but `carry` takes a `Syntax`, whose five predicates are functions
`[source: __design__/ir_spec/template/Template.lean, structure Syntax]`. The probe decodes Σ as

```
Σ = {"env": bool, "envDefault": bool, "dirVar": ["home"|"project", …], "hostRefs": [kind, …],
     "varOK": P, "defaultOK": P, "litOK": P}
P = "all" | "none" | "ident" | "noBrace" | "noOpener" | "noDollar" | {"in": [text, …]}
```

`ident` and `noOpener` are the model's own `isIdent` and `noOpener`; `noBrace` and `noDollar`
are the predicates of its examples `ccArgs` and `refArgs`
`[source: __design__/ir_spec/template/Template.lean, §Examples]`. A table of the predicate's
values is not an option for `litOK`: it is asked of the literals of the *normalised* carried
value, which the Python side would have to compute with the code under test. A closed vocabulary
of named predicates, each written once in Lean and once in Python, avoids that; the harness
extends it as R05's per-field facts require `[source: __reports__/future_direction/03-ir_spec_v0_host_facts.md]`.
`hostRefs` is decoded per kind (any expression), which is enough for the probe; whether a host
restricts the expression is for the harness to decide.

Sanity cases, answered as the model's comments say: `norm` merges `a`, empty, `b` into `ab`;
`carry` on a VS-Code-like Σ drops a default and writes `${userHome}` as `${HOME}`; two literals
`$` and `{x` are refused once merged (the "checking literals before merging" mutant would accept
them); `print` escapes `$`, `}` and the name's `:`; `parse` refuses `$VAR` and `${X:-${Y}}`
`[source: measured, scratch run 2026-12-22, deleted]`.

## Results Tables

### Build (step 1 project, two executables)

| Measure | Value | Source |
|---|---|---|
| Cold build, both exes, empty `.lake` everywhere | 2.9 s wall (5.7 s user) | measured, second cold run |
| First build of the session (manifest creation included) | 5.0 s wall | measured, first run |
| No-op rebuild | 0.15 s | measured |
| Scratch project `.lake` | 203 MiB (208 284 KiB) | `du -sk` |
| of which each executable | 101 MiB (106 216 368 B), 73 MiB stripped | `ls -l`; `strip` on a copy |
| `__design__/ir_spec/template/.lake` | 2.6 MiB | `du -sk` |
| `__design__/profile_format/value_syntax/.lake` | 2.2 MiB | `du -sk` |

### Round trip (500 seeded cases, one run)

| Executable | Errors | Total, persistent process | Median | p99 | One process per case (median of 10) |
|---|---|---|---|---|---|
| `oracle_template` | 0 | 0.037 s | 16 µs | 36 µs | 27.2 ms |
| `oracle_value_syntax` | 0 | 0.035 s | 12 µs | 33 µs | 28.7 ms |

`[source: measured, scratch driver 2026-12-22, deleted]`

## Observations

| Signal | Baseline / Expected | Observed [source] | Interpretation |
|---|---|---|---|
| Where a path dependency builds | the requiring project's `.lake/packages`, as for git dependencies | **inside the dependency**: `__design__/ir_spec/template/.lake/build/{lib,ir}` and `__design__/profile_format/value_syntax/.lake/build/…`; only the root's own modules and exes go to the scratch `.lake` [source: `ls`, `lake env` `LEAN_PATH`] | The harness writes build output into the frozen folders. Each frozen project's own `.gitignore` already lists `.lake/` [source: `__design__/*/*/.gitignore`], so `git status --porcelain __design__` stays empty [source: `git status --porcelain --ignored __design__` shows them as `!!`]. The root `.gitignore` needs only `tests/oracle/.lake/` (and `tests/oracle/lake-manifest.json` if the harness does not commit it). |
| Manifest of a path dependency | Lake might write one into the frozen folder | `template` has no manifest and Lake only warns ("ignoring missing manifest"); nothing was written into `__design__` [source: `ls __design__/ir_spec/template` after build] | No frozen file is touched by building. |
| Cold build time | minutes, given the ~1 700 lines of proofs | 2.9–5.0 s | Cheap enough to build inside every leaf worktree on first `pytest -m oracle`. |
| Executable size | a small native binary | 101 MiB each: importing `Lean.Data.Json` statically links `libLean`, `libLake` and friends [source: `.lake/build/bin/oracle_template.rsp`]; `-Wl,-dead_strip` changed nothing (same byte count) | Size is per executable, not per model. One executable that dispatches on a `model` field costs ~101 MiB once instead of six times. |
| Lone surrogates | an error line | `"\ud800x"` is read as `"\ufffdx"` silently; a surrogate pair reads as its code point [source: measured, scratch run] | Python strings can hold what Lean's `String` cannot. The generators exclude category `Cs` (Hypothesis `characters(exclude_categories=("Cs",))`), or the oracle answers a different case without saying so. |
| Round trip | ms-scale, process start dominating | 12–16 µs persistent; 27–29 ms when a process is started per case | A persistent process per session makes a few hundred cases cost milliseconds; a process per case would cost ~14 s per 500 cases. |

## Contradictions & Surprises

- Lake builds a path dependency inside the dependency's own folder, so the oracle build writes
  into `__design__/…/.lake`. It is harmless only because each frozen project ignores `.lake/`;
  a frozen project without that `.gitignore` line would show build output as changes.
- The executables are ~100× larger than the code they run; the JSON import, not the models,
  sets the footprint.

## Steering Questions

- [now] Confirm the layout: one Lake project `tests/oracle/` requiring the frozen projects by
  path (no copy step), one executable for all six models, started once per pytest session.
- [now] Confirm that the `Syntax` vocabulary (`all`, `none`, `ident`, `noBrace`, `noOpener`,
  `noDollar`, `{"in": […]}`) is the contract shape, extended by the harness per R05 field.
- [next run] Should `.lake` inside `__design__` be cleaned by the harness at session end, or left
  as a cache (≈5 MiB for all six)?

## Pointers

- `__roadmap__/foundation-rework/oracle_probe.md`
- `__reports__/future_direction/05-roadmap_design_v1.md` (§Probes, §Guards)
- `__design__/ir_spec/template/`, `__design__/profile_format/value_syntax/`

## What I am uncertain about

- The figures are one run each on a shared machine; the round-trip median is robust at this
  scale, the build times may vary by a factor of two under load.
