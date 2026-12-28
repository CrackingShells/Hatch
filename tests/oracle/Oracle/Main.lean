import Oracle.Json
import ValueSyntax

/-!
# The oracle: the frozen models of `__design__/`, asked by name

Every answer is computed by a function of a frozen model; this file only decodes the case and
encodes the result. The request and answer shapes are those of
`__reports__/foundation_rework/02-oracle_probe_findings_v0.md`.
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

def answer (j : Json) : Result Json := do
  match ← field j "model" Json.getStr? with
  | "Template" => template j
  | "ValueSyntax" => valueSyntax j
  | model => throw s!"no model {model}"

end Oracle

def main : IO Unit := Oracle.serve Oracle.answer
