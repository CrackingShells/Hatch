# Oracle probe (PR1) — Findings (v0)

Date: 2026-12-22

---
type: findings
topic: foundation_rework
date: 2026-12-22
version: v0
prior-version: none
key-metric: oracle round trip (persistent process, median): 16 µs (prior: N/A, delta: N/A)
decision-required: none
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
| Toolchain | `leanprover/lean4:v4.36.0` pinned in the scratch `lean-toolchain`, the frozen projects' own; Lake 5.0.0-src+611c117 (Lean version 4.36.0), the same when `lake --version` runs inside a frozen project `[source: __design__/ir_spec/template/lean-toolchain; lake --version in __design__/ir_spec/template, 2026-12-22]` |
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

## Step 2: the parametric models

**Answer (step 2): yes, with one instance for all four, in core Lean only.** `Projection.model`,
`Plan.model`, `WriteMerge.model` and `Redaction.model` answer cases unchanged from one executable,
once each case's types are built at run time from its JSON. The four models' example theorems,
replayed as JSON cases, all come back as the theorems state (22 of 22 cases agree)
`[source: measured, scratch replay 2026-12-22, deleted; theorems in __design__/ir_spec/projection/Projection.lean (losses_s0 with blocked_s0, blocked_s1, example_save_bridge, example_source_wins, example_apply_keeps_unset, example_transport_change), __design__/ir_spec/plan/Plan.lean (example_hosts_save, example_hosts_apply), __design__/ir_spec/write_merge/WriteMerge.lean (example_flat_file, example_missing_file, example_mixed_file, example_layout_after_removal), __design__/profile_format/redaction/Redaction.lean (example_refuse, example_redact, example_keep, example_sticky)]`
(the six other cases: a Plan `relation`, `exitCode`, `names`/`stray`, the unparseable source,
and the two obligation refusals below).

### The instance

```mermaid
graph LR
  J[case JSON] --> D["Dom: concepts : Array String, values : Array Json"]
  D --> U["Universe: C := Fin |concepts|, V := Fin |values|"]
  U --> H["THost from tables (obligations decided at run time)"]
  U --> S["Secrets from tables (obligations decided at run time)"]
  H --> M["Projection / Plan / Redaction .model"]
  S --> M
  J --> W["WriteMerge: N = L = String, E = R = compact JSON"]
```

| Field of the model | Instance | How the obligation holds |
|---|---|---|
| `Universe.C`, `all`, `complete`, `nodup` `[source: __design__/ir_spec/projection/Projection.lean, structure Universe]` | `Fin n` over the case's `concepts` (strings); `all := List.finRange n` | core lemmas `List.mem_finRange`, `List.nodup_finRange`; repeated names refused |
| `Universe.V`, `decV` | `Fin m` over the case's `values` (any JSON, compared by compact form, so key order does not matter) | `DecidableEq (Fin m)`; a value outside the list is an error, never a new value |
| `required`, `tr`, `scope`, `scope_tr` | `required: [c…]`, `tr: c`, `scope: {c: [transport values]}` (absent concept: every transport) | `scope T c := c == tr ‖ table`, so `scope_tr` is `by simp` |
| `THost.ctr`, `carry` `[source: Projection.lean, structure THost]` | `{"ctr": [[v, w\|null]…], "carry": [[T\|null, c, v, w\|null]…]}`, unlisted = kept; `"id"` = `THost.id` | `ctr_stable`, `carry_stable`, `ctr_scope` are decided over the finite domain (`Fin m`, `Option (Fin m)`, `Fin n`) when the case is read; a table that breaks one answers `{"error": "carry is not stable (carry_stable)"}` (seen) |
| `Secrets` `[source: __design__/profile_format/redaction/Redaction.lean, structure Secrets]` | `{"secret": [c…], "lit": [v…], "derive": [[c, v, w]…], "deriveDefault": w}` | `derive_ref` decided over `Fin n × Fin m`, `secret_tr` checked; a derive that yields a literal answers an error (seen) |
| `Plan.Target S` | `Target.ofHosts a b` on `Spec U`, as R06 requires `[source: __reports__/future_direction/05-roadmap_design_v1.md, §Test files]` | Plan's own `specDecEq` gives `DecidableEq (Spec U)` |
| `Plan` `Src`, `N`, `native` | `String`, `String`, a JSON object name → native name or `null` | none needed |
| `WriteMerge.File N L E R`, `Ctx` `[source: __design__/ir_spec/write_merge/WriteMerge.lean]` | `N = L = String` (the layout is a string, e.g. `"flat"`, `"native"`); `E`, `R` = the compact JSON of an entry and of the rest, opaque; `le := decide (a ≤ b)` on `String` | none: `MergeSpec` is stated for every type with `DecidableEq`; `String ≤` is code-point order, as Python's `str` `[assumption: both compare by code point; not tested on non-BMP names]` |

`Universe.all` is finite only because the case lists its concepts; a `Fin`-indexed universe is
what makes every `∀` in the obligations decidable without Mathlib. Making a frozen model accept
the instance needed no change to it.

### Wire format per model

| Model | Request (besides `"model"`) | Answer |
|---|---|---|
| Projection | `{"op":"encode","universe":U,"host":H,"spec":s}` | `{"written": s' \| null, "losses": [c…]}` (`null` = Inexpressible) |
| Projection | `{"op":"transfer","universe":U,"a":H,"b":H,"r":s,"l":s}`, `{"op":"put","universe":U,"a":H,"r":s,"l":s}` | `{"spec": s}` |
| Plan | `{"op":"relation","universe":U,"a":H,"b":H,"mode":"merge"\|"exact","l":side,"r":side}` | `{"rel": "onlyLeft"\|"differs"\|"same"\|"onlyRight"\|"inexpressible"\|null}` |
| Plan | `{"op":"action",…,"verb":{"verb":"apply","replace":bool}…}` | `{"action": "none"\|"remove"\|"skip"\|{"put": s}}` |
| Plan | `{"op":"exitCode","entries":[[rel\|null, present]…]}`; `{"op":"names","native":{…},"src":[…],"right":[…]}` | `{"code": n}`; `{"names":[…],"stray":[…]}` |
| WriteMerge | `{"ctx":{"default":L,"emptyRest":R},"source":"missing"\|"unparseable"\|{"parsed":{"entries":[[n,l,e]…],"rest":R}},"batch":[[n,{"put":e}\|"remove"]…]}` | `{"outcome":"failed"\|"refused"\|"unchanged"}` or `{"outcome":"write","file":{…}}` |
| Redaction | `{"universe":U,"secrets":Σ,"mode":"plain"\|"redact"\|"keep","replace":bool,"host":H,"profile":s,"entry":s}` | `{"refused":[c…]}` or `{"saved": s, "notes":[c…]}` |

A spec `s` is a JSON object concept → value (absent = `none`, line P16); a side is `null`,
`"bad"` or `{"ok": s}`. Template and ValueSyntax keep step 1's requests, with `"model"` added.

The probe did not wire every op that `oracle_harness` names
`[source: __roadmap__/foundation-rework/ir/oracle_harness.md, steps 1–2]`; each is one more
branch on the same pattern (decode the case's types, call the model's function, encode the
result), with these shapes:

| Model | Op not wired in the probe | Request | Answer |
|---|---|---|---|
| Template | `litsOK` | `{"op":"litsOK","syntax":Σ,"value":V}` | `{"ok": bool}` |
| Projection | `proj` | `{"op":"proj","universe":U,"host":H,"spec":s}` | `{"spec": s}` (`proj h.toHost s`) |
| Projection | `losses`, `blocked` | `{"op":"losses"\|"blocked","universe":U,"host":H,"spec":s}` | `{"losses":[c…]}`, `{"blocked": bool}` (`encode` already returns both: losses, and `written: null` exactly when blocked) |
| Projection | `decode` | `{"op":"decode","universe":U,"host":H,"native":s}` | `{"spec": s}` (the model's native type is `Spec U`, and `decode n = some (proj h n)`) |

### Build and cost, one executable for all six models

| Measure | Value | Source |
|---|---|---|
| Cold build (`lake build oracle`, every `.lake` deleted first) | 4.4 s wall, 16.1 s CPU (Lake runs its 41 jobs in parallel) | measured |
| No-op rebuild | 0.14 s | measured |
| Slowest module | `Plan` and `ValueSyntax`, 1.7 s each | Lake log |
| Executable | 102 MiB (106 471 888 B): the same as one model alone | `ls -l` |
| Scratch project `.lake` | 104 MiB | `du -sk` |
| `.lake` written inside `__design__` (six folders) | 14.6 MiB in all: plan 3.8, template 2.6, write_merge 2.5, projection 2.2, value_syntax 2.2, redaction 1.3 | `du -sk` |

| Cases (500 per row, persistent process) | Median | p99 | Total |
|---|---|---|---|
| Projection (example cases, U0/U1, ≤ 5 values) | 112 µs | 167 µs | 0.074 s |
| Plan (two hosts, U1) | 113 µs | 161 µs | 0.072 s |
| WriteMerge | 17 µs | 29 µs | 0.034 s |
| Redaction | 98 µs | 129 µs | 0.074 s |
| `transfer`, 8 concepts × 8 values, 189-row table (8 KB case) | 741 µs | 837 µs | 0.40 s |
| `transfer`, 12 × 16, 952 rows (41 KB) | 4.2 ms | 4.4 ms | 2.1 s |
| `transfer`, 16 × 24, 3 000 rows (131 KB) | 14.1 ms | 14.9 ms | 7.1 s |
| one process per case (any model) | 27–46 ms | | ~15 s per 500 |

`[source: measured, scratch driver 2026-12-22, deleted]`

### Observations (step 2)

| Signal | Baseline / Expected | Observed [source] | Interpretation |
|---|---|---|---|
| Core Lean only | Mathlib's `Fintype` for a finite universe | `Fin` + `List.finRange` from core suffice; every obligation is a `Bool` check turned into a proof by four small lemmas [source: scratch `OracleInst.lean`, deleted] | No dependency beyond the toolchain. |
| Obligations | proved once, by construction | decided per case at run time; a broken table is an error line, never a silent answer | The oracle refuses a host the models' laws exclude (unstable carry, kind-changing `ctr`), so a generator bug shows up as an error, not as agreement. |
| First per-case cost | sub-millisecond | 0.77 s for one 12 × 16 host when tables were looked up with `List.find?`; 4 ms after switching to dense arrays [source: measured] | The cost is in the driver's table lookups, not in the models; the harness uses arrays. |
| Cost against size | flat | linear in the JSON size of the case (dense tables of `(m+1)·n·m` cells) | Generator bias: keep universes small (≤ 8 concepts, ≤ 8 values, the U0/U1 scale of the models' examples, where the excluded implementations already show) and send only the rows that differ from "kept". |
| A few hundred cases | under a minute | 500 cases at the models' own scale: 0.03–0.08 s; at 8 × 8: 0.4 s | The Hypothesis budget is set by Python, not by the oracle. |

### The skip rule (sanity-checked in scratch with pytest, not committed)

A `conftest.py` hook registers `oracle` and, at collection, adds
`pytest.mark.skip(reason=…)` to every item marked `@pytest.mark.oracle` when either holds:

| Condition | Reason printed with `-rs` |
|---|---|
| `CI` is set in the environment (any non-empty value; GitHub Actions sets `CI=true`) | scratch: `O guards run locally and at each unit's end, not in CI (CI is set)` |
| `shutil.which("lake")` is `None` | scratch: `O guards need lake (elan) on PATH to build tests/oracle/; not found` |

The harness keeps the leaf's PI-given reason, `needs lake; O guards run locally (PI
2026-12-18)`, for both conditions `[source: __roadmap__/foundation-rework/ir/oracle_harness.md,
step 4]`; the scratch wording only showed that each condition is reported.

Seen: with neither, both tests ran (2 passed); with `CI=true`, the oracle test was skipped with
the first reason; with `PATH=/usr/bin:/bin`, with the second; the unmarked test ran each time
`[source: measured, scratch pytest run 2026-12-22, deleted]`. A `lake build` that fails when
`lake` is present is a failure, not a skip: a broken harness must be red. The skip hook can live
in `tests/oracle/conftest.py`, as the leaf plans: every O guard lives in
`tests/oracle/test_o<n>_*.py` `[source: __reports__/future_direction/05-roadmap_design_v1.md,
§Test files]`, and the hook filters by marker. Only the marker's *registration* belongs next to
the `confirm` marker that `uv_toolchain` registers, so markers are registered in one place
`[source: __roadmap__/foundation-rework/README.md, Gotchas: Tests]`.

## Decision for `oracle_harness`

| Question | Answer |
|---|---|
| Layout | One Lake project `tests/oracle/` requiring the six frozen projects by relative path; no copy step; no frozen file changes |
| Executables | One `lean_exe` (`oracle`) dispatching on `"model"`: 102 MiB once instead of ~6 × 101 MiB |
| Process | Started once per pytest session (session fixture), cases written as JSON lines; 17–113 µs per case at the models' scale |
| Build | `lake build oracle` in the session fixture: 4.4 s cold, 0.14 s warm; may run inside each leaf worktree |
| `.gitignore` | root: `tests/oracle/.lake/` (and `tests/oracle/lake-manifest.json` unless committed); `__design__/*/*/.lake/` is already ignored by each frozen project's `.gitignore` |
| Instance | `Fin`-indexed universe from the case's concept and value lists, hosts and secrets as tables (unlisted = kept), obligations decided per case; WriteMerge on strings and opaque JSON |
| Generators | small universes (≤ 8 × 8); no lone surrogates; values listed in the case; `ValueSyntax.print` compared only on normal, well-formed values (its spec says nothing of the others) `[source: __design__/profile_format/value_syntax/ValueSyntax.lean, structure SyntaxSpec]` |
| Skip | the collection hook above, in `tests/oracle/conftest.py`, with the leaf's reason |

**Where this departs from the planned leaf.** Two points differ from
`__roadmap__/foundation-rework/ir/oracle_harness.md` and need a roadmap amendment the PI approves
before that leaf runs; this report does not edit the leaf.

1. *One executable, one process.* The leaf plans one `lean_exe` per model (`TemplateMain.lean`,
   `ValueSyntaxMain.lean`, …) and one driver process per model. The probe measured each
   executable at ~101 MiB whatever it holds, so six cost ~610 MiB per worktree against 102 MiB
   for one `oracle` exe that dispatches on `"model"`, kept as one process per session.
2. *WriteMerge layouts and name order.* The leaf plans layouts as a small enum and a `Ctx` that
   carries the name order. The probe used `String` layouts and a fixed code-point order. The
   enum would refuse a misspelt layout, which a string accepts silently; either satisfies the
   model (`DecidableEq` is all it asks). A per-case order is not needed by the O guards: D20 fixes
   one order, the name order, for every host `[source: __reports__/future_direction/03-ir_spec_v0.md, D20]`,
   and O3's "batch order" mutant shows under any fixed order. If a codec ever sorts differently
   (case-insensitive, say), the case would carry `"order": "codepoint" | …` from a closed
   vocabulary, on the `Syntax` pattern.

Not departures, on a second look: the skip hook stays in `tests/oracle/conftest.py`, and the skip
reason stays the PI's (both above).

### Cleanup

The probe's builds wrote `.lake/` into all six `__design__/*/*/` folders (14.6 MiB, ignored, never
shown by `git status --porcelain __design__`). They were deleted after the measurements, with
both scratch projects and the throwaway driver and pytest files; `git status --porcelain
--ignored __design__` printed nothing afterwards `[source: measured 2026-12-22]`.

## Contradictions & Surprises

- Lake builds a path dependency inside the dependency's own folder, so the oracle build writes
  into `__design__/…/.lake`. It is harmless only because each frozen project ignores `.lake/`;
  a frozen project without that `.gitignore` line would show build output as changes.
- The executables are ~100× larger than the code they run; the JSON import, not the models,
  sets the footprint.
- The first parametric driver spent 0.77 s per case building one host, all of it in list
  lookups of its own tables; the models themselves cost microseconds.

## Steering Questions

- [next run] Should `.lake` inside `__design__` be cleaned by the harness at session end, or left
  as a cache (14.6 MiB for all six, measured)?

## Pointers

- `__roadmap__/foundation-rework/oracle_probe.md`
- `__reports__/future_direction/05-roadmap_design_v1.md` (§Probes, §Guards)
- `__design__/ir_spec/{projection,template,write_merge,plan}/`, `__design__/profile_format/{value_syntax,redaction}/`

## What I am uncertain about

- The figures are one run each on a shared machine; the round-trip median is robust at this
  scale, the build times may vary by a factor of two under load.
- The tables encode a host's carriage over a finite value domain. A Python host is a function
  over all values; the harness must tabulate it on exactly the case's domain, and a host whose
  carriage of a value outside the domain matters is not covered by the case. I believe the
  models' excluded implementations all show at the U0/U1 scale, as their own refutations do,
  but I did not run the mutants (that is `oracle_harness`'s seen-red work).
- I assume the PI accepts the two departures listed under "Decision for `oracle_harness`" (one
  executable and process; string layouts with a fixed order) and the instance (`Fin`-indexed
  universes, tables decided per case) `[assumption: the coordinator raises them as one
  amendment question; not yet answered]`.
- I assume the `Syntax` vocabulary (`all`, `none`, `ident`, `noBrace`, `noOpener`, `noDollar`,
  `{"in": […]}`) is the right contract shape, extended by the harness per R05 field
  `[assumption: chosen by the probe, not reviewed]`.
- `hostRefs` is decoded per kind only, and `Syntax` predicates from a closed vocabulary; R05 may
  need a predicate the vocabulary lacks.
