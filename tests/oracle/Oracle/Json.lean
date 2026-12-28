import Lean.Data.Json
import Template

/-!
# The oracle's JSON: template values, field syntaxes and the line loop

One case per line in, one answer per line out. A case that does not decode answers
`{"error": "<reason>"}`, and the loop goes on.
-/

namespace Oracle

open Lean (Json)

abbrev Result := Except String

/-- `null` as `none`. -/
def optional {α : Type} (decode : Json → Result α) : Json → Result (Option α)
  | .null => pure none
  | j => some <$> decode j

def elements {α : Type} (decode : Json → Result α) (j : Json) : Result (List α) := do
  (← j.getArr?).toList.mapM decode

def field {α : Type} (j : Json) (key : String) (decode : Json → Result α) : Result α := do
  match decode (← j.getObjVal? key) with
  | .ok a => pure a
  | .error e => throw s!"{key}: {e}"

def orNull {α : Type} (encode : α → Json) : Option α → Json
  | none => .null
  | some a => encode a

def array {α : Type} (encode : α → Json) (l : List α) : Json := .arr (l.map encode).toArray

/-! ## Template values -/

open Template in
def text (j : Json) : Result Text := String.toList <$> j.getStr?

def ofText (t : Template.Text) : Json := .str (String.ofList t)

def dir (j : Json) : Result Template.Dir := do
  match ← j.getStr? with
  | "project" => pure .project
  | "home" => pure .home
  | d => throw s!"unknown directory {d}"

def part (j : Json) : Result Template.Part := do
  match (← j.getObj?).toList.map (·.1) with
  | ["lit"] => return .lit (← field j "lit" text)
  | ["default", "env"] => return .env (← field j "env" text) (← field j "default" (optional text))
  | ["dir"] => return .dir (← field j "dir" dir)
  | ["expr", "host"] => return .host (← field j "host" text) (← field j "expr" text)
  | keys => throw s!"no part has the keys {keys}"

def value : Json → Result Template.Value := elements part

def ofPart : Template.Part → Json
  | .lit t => .mkObj [("lit", ofText t)]
  | .env v d => .mkObj [("env", ofText v), ("default", orNull ofText d)]
  | .dir .project => .mkObj [("dir", "project")]
  | .dir .home => .mkObj [("dir", "home")]
  | .host h e => .mkObj [("host", ofText h), ("expr", ofText e)]

def ofValue : Template.Value → Json := array ofPart

/-! ## Field syntaxes -/

/-- The closed vocabulary of predicates a field syntax is made of. The names that Template defines
are taken from it: `noBrace` and `noDollar` are those of its examples `ccArgs` and `refArgs`. -/
def predicate : Json → Result (Template.Text → Bool)
  | "all" => pure fun _ => true
  | "none" => pure fun _ => false
  | "ident" => pure Template.isIdent
  | "noBrace" => pure Template.ccArgs.defaultOK
  | "noOpener" => pure Template.noOpener
  | "noDollar" => pure Template.refArgs.litOK
  | .str p => throw s!"unknown predicate {p}"
  | j => do
    let texts ← field j "in" (elements text)
    pure texts.contains

def fieldSyntax (j : Json) : Result Template.Syntax := do
  let dirs ← field j "dirVar" (elements dir)
  let kinds ← field j "hostRefs" (elements text)
  return {
    env := ← field j "env" Json.getBool?
    envDefault := ← field j "envDefault" Json.getBool?
    dirVar := dirs.contains
    hostRefs := fun kind _ => kinds.contains kind
    varOK := ← field j "varOK" predicate
    defaultOK := ← field j "defaultOK" predicate
    litOK := ← field j "litOK" predicate }

/-! ## The line loop -/

/-- Answer every line of standard input until it closes. -/
partial def serve (answer : Json → Result Json) : IO Unit := do
  let line ← (← IO.getStdin).getLine
  if line.isEmpty then return
  let reply := match Json.parse line >>= answer with
    | .ok j => j
    | .error e => .mkObj [("error", .str e)]
  let out ← IO.getStdout
  out.putStrLn reply.compress
  out.flush
  serve answer

end Oracle
