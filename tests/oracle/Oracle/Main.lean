import Oracle.Universe
import Plan
import ValueSyntax
import WriteMerge

/-!
# The oracle: the frozen models of `__design__/`, asked by name

Every answer is computed by a function of a frozen model; this file only decodes the case and
encodes the result.

## Wire format

One JSON object per line, the model's name under `"model"`. This table is the reference: change it
with the code. (Origin: `__reports__/foundation_rework/02-oracle_probe_findings_v0.md`.) A case that
does not decode, or breaks an obligation of the model, answers `{"error": reason}`.

| Model | Request, besides `"model"` | Answer |
|---|---|---|
| Template | `{"op":"norm","value":V}` | `{"value":V}` |
| Template | `{"op":"carry","syntax":Σ,"value":V}` | `{"value":V\|null}` |
| Template | `{"op":"litsOK","syntax":Σ,"value":V}` | `{"ok":bool}` |
| ValueSyntax | `{"op":"print","value":V}` | `{"text":string}` |
| ValueSyntax | `{"op":"parse","text":string}` | `{"value":V\|null}` |
| Projection | `{"op":"proj","universe":U,"host":H,"spec":s}` | `{"spec":s}` |
| Projection | `{"op":"losses","universe":U,"host":H,"spec":s}` | `{"losses":[c…]}` |
| Projection | `{"op":"blocked","universe":U,"host":H,"spec":s}` | `{"blocked":bool}` |
| Projection | `{"op":"encode","universe":U,"host":H,"spec":s}` | `{"written":s\|null,"losses":[c…]}` |
| Projection | `{"op":"decode","universe":U,"host":H,"native":s}` | `{"spec":s\|null}` |
| Projection | `{"op":"put","universe":U,"a":H,"r":s,"l":s}` | `{"spec":s}` |
| Projection | `{"op":"transfer","universe":U,"a":H,"b":H,"r":s,"l":s}` | `{"spec":s}` |
| Plan | `{"op":"relation","universe":U,"a":H,"b":H,"mode":M,"l":side,"r":side}` | `{"rel":rel\|null}` |
| Plan | `{"op":"action","universe":U,"a":H,"b":H,"verb":verb,"l":side,"r":side}` | `{"action":A}` |
| Plan | `{"op":"names","native":{name:name\|null},"src":[name…],"right":[name…]}` | `{"names":[name…],"keys":{name:key},"stray":[name…]}` |
| Plan | `{"op":"exitCode","entries":[[rel\|null,present]…]}` | `{"code":n}` |
| WriteMerge | `{"ctx":{"default":layout,"emptyRest":R},"source":S,"batch":[[name,change]…]}` | `{"outcome":"failed"\|"refused"\|"unchanged"}` or `{"outcome":"write","file":F}` |
| Redaction | `{"universe":U,"secrets":Z,"mode":"plain"\|"redact"\|"keep","replace":bool,"host":H,"profile":s,"entry":s}` | `{"refused":[c…]}` or `{"saved":s,"notes":[c…]}` |

- `V`, a value: an array of `{"lit":t}`, `{"env":v,"default":t|null}`, `{"dir":"project"|"home"}` and
  `{"host":h,"expr":t}`.
- `Σ`, a field syntax: `{"env":bool,"envDefault":bool,"dirVar":[dir…],"hostRefs":[h…],"varOK":P,
  "defaultOK":P,"litOK":P}`, where `P` is `"all"`, `"none"`, `"ident"`, `"noBrace"`, `"noOpener"`,
  `"noDollar"` or `{"in":[text…]}`.
- `U`, a universe: `{"concepts":[c…],"values":[v…],"required":[c…],"tr":c,"scope":{c:[v…]}}`. A
  value is any JSON but `null`; a concept that `scope` does not list exists under every transport.
- `H`, a host: `"id"` (a profile, which keeps everything) or `{"ctr":[[v,v|null]…],
  "carry":[[v|null,c,v,v|null]…]}`, rows `[value, kept]` and `[transport, concept, value, kept]`. A
  value that no row lists is kept.
- `Z`, the secrets: `{"secret":[c…],"lit":[v…],"derive":[[c,v,v]…],"deriveDefault":v}`.
- `s`, a server: an object from concept to value, without the unset concepts.
- `side`: `null` (no entry), `"bad"` (one that does not decode) or `{"ok":s}`. `M` is `"merge"` or
  `"exact"`; `rel` is `"onlyLeft"`, `"differs"`, `"same"`, `"onlyRight"` or `"inexpressible"`.
- `verb`: `{"verb":"diff"}`, `{"verb":"remove"}`, `{"verb":"apply"|"save","replace":bool}` or
  `{"verb":"unapply","force":bool}`. `A` is `"none"`, `"remove"`, `"skip"` or `{"put":s}`.
- `present`: a bool, whether the target has the entry. `key`: `{"src":name}`, `"bad"` (several
  sources map to the name) or `null` (none does).
- `S`: `"missing"`, `"unparseable"` or `{"parsed":F}`, with `F` a file
  `{"entries":[[name,layout,entry]…],"rest":R}`; entries and rests are any JSON. `change` is
  `"remove"` or `{"put":entry}`.
-/

namespace Oracle

open Lean (Json)

def template (j : Json) : Result Json := do
  let v ← field j "value" value
  match ← field j "op" Json.getStr? with
  | "norm" => return .mkObj [("value", ofValue (Template.model.norm v))]
  | "carry" =>
    let σ ← field j "syntax" fieldSyntax
    return .mkObj [("value", orNull ofValue (Template.model.carry σ v))]
  | "litsOK" =>
    let σ ← field j "syntax" fieldSyntax
    return .mkObj [("ok", Template.litsOK σ v)]
  | op => throw s!"Template has no op {op}"

def valueSyntax (j : Json) : Result Json := do
  match ← field j "op" Json.getStr? with
  | "print" => return .mkObj [("text", ofText (ValueSyntax.model.print (← field j "value" value)))]
  | "parse" =>
    return .mkObj [("value", orNull ofValue (ValueSyntax.model.parse (← field j "text" text)))]
  | op => throw s!"ValueSyntax has no op {op}"

def projection (j : Json) : Result Json := do
  let ⟨_, _, d⟩ ← field j "universe" someDom
  let host key := field j key d.host
  let spec key := field j key d.spec
  match ← field j "op" Json.getStr? with
  | "proj" =>
    return .mkObj [("spec", d.ofSpec (Projection.proj (← host "host").toHost (← spec "spec")))]
  | "losses" =>
    let losses := Projection.losses (← host "host").toHost (← spec "spec")
    return .mkObj [("losses", d.ofConcepts losses)]
  | "blocked" =>
    return .mkObj [("blocked", Projection.blocked (← host "host").toHost (← spec "spec"))]
  | "encode" =>
    match (Projection.model d.universe (← host "host").toHost).encode (← spec "spec") with
    | .written native losses =>
      return .mkObj [("written", d.ofSpec native), ("losses", d.ofConcepts losses)]
    | .inexpressible losses =>
      return .mkObj [("written", .null), ("losses", d.ofConcepts losses)]
  | "decode" =>
    let read := (Projection.model d.universe (← host "host").toHost).decode (← spec "native")
    return .mkObj [("spec", orNull d.ofSpec read)]
  | "put" =>
    return .mkObj [("spec", d.ofSpec (Projection.put (← host "a") (← spec "r") (← spec "l")))]
  | "transfer" =>
    let moved := Projection.transfer (← host "a") (← host "b") (← spec "r") (← spec "l")
    return .mkObj [("spec", d.ofSpec moved)]
  | op => throw s!"Projection has no op {op}"

/-! ## Plan -/

def rel (j : Json) : Result Plan.Rel := do
  match ← j.getStr? with
  | "onlyLeft" => pure .onlyLeft
  | "differs" => pure .differs
  | "same" => pure .same
  | "onlyRight" => pure .onlyRight
  | "inexpressible" => pure .inexpressible
  | r => throw s!"unknown relation {r}"

def ofRel : Plan.Rel → Json
  | .onlyLeft => "onlyLeft"
  | .differs => "differs"
  | .same => "same"
  | .onlyRight => "onlyRight"
  | .inexpressible => "inexpressible"

def side {S : Type} (spec : Json → Result S) : Json → Result (Plan.Side S)
  | "bad" => pure .bad
  | j => .ok <$> field j "ok" spec

def verb (j : Json) : Result Plan.Verb := do
  match ← field j "verb" Json.getStr? with
  | "diff" => pure .diff
  | "apply" => .apply <$> field j "replace" Json.getBool?
  | "unapply" => .unapply <$> field j "force" Json.getBool?
  | "remove" => pure .remove
  | "save" => .save <$> field j "replace" Json.getBool?
  | v => throw s!"unknown verb {v}"

def mode (j : Json) : Result Plan.Mode := do
  match ← j.getStr? with
  | "merge" => pure .merge
  | "exact" => pure .exact
  | m => throw s!"unknown mode {m}"

def entryRel (j : Json) : Result (Option Plan.Rel × Bool) := do
  let #[r, present] ← j.getArr? | throw s!"entry {j.compress} is not [relation, present]"
  return (← optional rel r, ← present.getBool?)

/-- What a plan lists for a source's names, and which entry each listed name is keyed to. Each
source's side is its own name, so a key says whose entry it is: `null` for a name of the target only,
`"bad"` when several sources map to it. -/
def planNames (j : Json) : Result Json := do
  let table ← field j "native" Json.getObj?
  let src ← field j "src" <| elements fun n => do
    let name ← n.getStr?
    let some native := table.get? name | throw s!"{name} is not in native"
    return (name, ← optional Json.getStr? native)
  let right ← field j "right" (elements Json.getStr?)
  let native name := (src.lookup name).join
  let sides : List (String × Plan.Side String) := src.map fun p => (p.1, .ok p.1)
  let names := Plan.model.names native sides right
  let key : Plan.Side String → Json
    | .ok name => .mkObj [("src", name)]
    | .bad => "bad"
  return .mkObj [
    ("names", array .str names),
    ("keys", .mkObj (names.map fun n => (n, orNull key (Plan.model.key native sides n)))),
    ("stray", array .str (Plan.model.stray native sides))]

/-- One entry, planned on the target the models run on (`Target.ofHosts`). -/
def planEntry (op : String) (j : Json) : Result Json := do
  let ⟨_, _, d⟩ ← field j "universe" someDom
  -- Named: `Spec d.universe` unfolds to a function type, which hides the instance.
  let _ : DecidableEq (Projection.Spec d.universe) := Plan.specDecEq
  let target := Plan.Target.ofHosts (← field j "a" d.host) (← field j "b" d.host)
  let l ← field j "l" (optional (side d.spec))
  let r ← field j "r" (optional (side d.spec))
  match op with
  | "relation" =>
    return .mkObj [("rel", orNull ofRel (Plan.model.rel target (← field j "mode" mode) l r))]
  | "action" =>
    return .mkObj [("action", match Plan.model.act target (← field j "verb" verb) l r with
      | .none => "none"
      | .put s => .mkObj [("put", d.ofSpec s)]
      | .remove => "remove"
      | .skip => "skip")]
  | op => throw s!"Plan has no op {op}"

def plan (j : Json) : Result Json := do
  match ← field j "op" Json.getStr? with
  | "exitCode" =>
    return .mkObj [("code", Plan.model.code (← field j "entries" (elements entryRel)))]
  | "names" => planNames j
  | op => planEntry op j

/-! ## WriteMerge, on strings

Layouts are strings, entries and the rest of the file compact JSON that the model never looks
into, and names are in code-point order, the order of Python's `str` (D20). -/

abbrev File := WriteMerge.File String String String String

def compact (j : Json) : Result String := pure j.compress

def file (j : Json) : Result File := do
  let entries ← field j "entries" <| elements fun e => do
    let #[name, layout, entry] ← e.getArr?
      | throw s!"entry {e.compress} is not [name, layout, entry]"
    return (← name.getStr?, ← layout.getStr?, ← compact entry)
  return ⟨entries, ← field j "rest" compact⟩

def ofFile (f : File) : Result Json := do
  let entries ← f.entries.mapM fun (name, layout, entry) => do
    return Json.arr #[name, layout, ← Json.parse entry]
  return .mkObj [("entries", .arr entries.toArray), ("rest", ← Json.parse f.rest)]

def source : Json → Result (WriteMerge.Source String String String String)
  | "missing" => pure .missing
  | "unparseable" => pure .unparseable
  | j => .parsed <$> field j "parsed" file

def change (j : Json) : Result (String × WriteMerge.Op String) := do
  let #[name, op] ← j.getArr? | throw s!"change {j.compress} is not [name, change]"
  match op with
  | "remove" => return (← name.getStr?, .remove)
  | op => return (← name.getStr?, .put (← field op "put" compact))

def writeMerge (j : Json) : Result Json := do
  let ctx : WriteMerge.Ctx String String String ← field j "ctx" fun c => do
    return {
      default := ← field c "default" Json.getStr?
      emptyRest := ← field c "emptyRest" compact
      le := fun a b => decide (a ≤ b) }
  match WriteMerge.model.run ctx (← field j "source" source) (← field j "batch" (elements change)) with
  | .failed => return .mkObj [("outcome", "failed")]
  | .refused => return .mkObj [("outcome", "refused")]
  | .unchanged => return .mkObj [("outcome", "unchanged")]
  | .write f => return .mkObj [("outcome", "write"), ("file", ← ofFile f)]

/-! ## Redaction -/

def saveMode (j : Json) : Result Redaction.Mode := do
  match ← j.getStr? with
  | "plain" => pure .plain
  | "redact" => pure .redact
  | "keep" => pure .keep
  | m => throw s!"unknown mode {m}"

def redaction (j : Json) : Result Json := do
  let ⟨_, _, d⟩ ← field j "universe" someDom
  match Redaction.model d.universe (← field j "secrets" d.secrets) (← field j "mode" saveMode)
      (← field j "replace" Json.getBool?) (← field j "host" d.host) (← field j "profile" d.spec)
      (← field j "entry" d.spec) with
  | .refused findings => return .mkObj [("refused", d.ofConcepts findings)]
  | .saved entry notes => return .mkObj [("saved", d.ofSpec entry), ("notes", d.ofConcepts notes)]

/-! ## Dispatch -/

def answer (j : Json) : Result Json := do
  match ← field j "model" Json.getStr? with
  | "Template" => template j
  | "ValueSyntax" => valueSyntax j
  | "Projection" => projection j
  | "Plan" => plan j
  | "WriteMerge" => writeMerge j
  | "Redaction" => redaction j
  | model => throw s!"no model {model}"

end Oracle

def main : IO Unit := Oracle.serve Oracle.answer
