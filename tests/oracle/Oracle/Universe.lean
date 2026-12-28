import Oracle.Json
import Redaction
import Std.Data.HashMap

/-!
# A concept universe, its hosts and its secrets, built from one case

A case lists its concepts (names) and its values (any JSON but `null`, which means "no value"), so
the universe is `Fin n` and `Fin m` and every obligation of the models can be decided on it. Hosts
and secrets are tables over those lists. A table that breaks an obligation is an error, never an
answer about a host the models exclude.
-/

namespace Oracle

open Lean (Json)
open Projection (Universe Spec THost)

/-! ## The universe -/

structure Dom (n m : Nat) where
  concepts : Vector String n
  values : Vector Json m
  conceptIx : Std.HashMap String (Fin n)
  /-- By compact text, so the order of an object's keys does not matter. -/
  valueIx : Std.HashMap String (Fin m)
  tr : Fin n
  required : Vector Bool n
  /-- The transport values a concept exists under, or `none` when it exists under all. -/
  scope : Vector (Option (Vector Bool m)) n

variable {n m : Nat}

def index (what : String) (keys : Vector String n) : Result (Std.HashMap String (Fin n)) :=
  (List.finRange n).foldlM (init := ∅) fun ix i =>
    if ix.contains keys[i] then throw s!"{what} {keys[i]} is listed twice"
    else pure (ix.insert keys[i] i)

def Dom.concept (d : Dom n m) (j : Json) : Result (Fin n) := do
  let c ← j.getStr?
  match d.conceptIx[c]? with
  | some i => pure i
  | none => throw s!"unknown concept {c}"

def Dom.value (d : Dom n m) (j : Json) : Result (Fin m) :=
  match d.valueIx[j.compress]? with
  | some i => pure i
  | none => throw s!"value {j.compress} is not in the case's values"

/-- The members of a list, as a table. -/
def members {k : Nat} (l : List (Fin k)) : Vector Bool k :=
  l.foldl (fun t (i : Fin k) => t.set i true) (Vector.replicate k false)

abbrev Dom.universe (d : Dom n m) : Universe where
  C := Fin n
  V := Fin m
  decC := inferInstance
  decV := inferInstance
  all := List.finRange n
  complete := List.mem_finRange
  nodup := List.nodup_finRange n
  required c := d.required[c]
  tr := d.tr
  scope T c := c == d.tr || d.scope[c].all fun under => T.any fun t => under[t]
  scope_tr := by simp

/-- A decoded universe, its sizes packed with it. -/
structure SomeDom where
  n : Nat
  m : Nat
  dom : Dom n m

def someDom (j : Json) : Result SomeDom := do
  let concepts := (← field j "concepts" (elements Json.getStr?)).toArray
  let values := (← field j "values" (elements pure)).toArray
  if values.any Json.isNull then throw "values: null is not a value"
  let conceptIx ← index "concept" concepts.toVector
  let valueIx ← index "value" (values.toVector.map Json.compress)
  let bare : Dom concepts.size values.size := {
    concepts := concepts.toVector, values := values.toVector, conceptIx, valueIx
    tr := ← field j "tr" fun c => match c.getStr? with
      | .ok c => (conceptIx[c]?).elim (throw s!"unknown concept {c}") pure
      | .error e => throw e
    required := Vector.replicate _ false
    scope := Vector.replicate _ none }
  let required ← field j "required" (elements bare.concept)
  let scope ← field j "scope" fun s => do
    (← s.getObj?).toList.foldlM (init := bare.scope) fun t (c, under) => do
      let c ← bare.concept c
      if c == bare.tr then throw "the transport exists under every transport"
      return t.set c (some (members (← elements bare.value under)))
  return ⟨_, _, { bare with required := members required, scope }⟩

/-! ## Servers -/

def Dom.spec (d : Dom n m) (j : Json) : Result (Spec d.universe) := do
  let table ← (← j.getObj?).toList.foldlM (init := Vector.replicate n none) fun t (c, v) => do
    return t.set (← d.concept c) (some (← d.value v))
  return fun c => table[c]

def Dom.ofConcepts (d : Dom n m) (cs : List (Fin n)) : Json := array (fun (c : Fin n) => .str d.concepts[c]) cs

def Dom.ofSpec (d : Dom n m) (s : Spec d.universe) : Json :=
  .mkObj <| (List.finRange n).filterMap fun c => (s c).map fun v => (d.concepts[c], d.values[v])

/-! ## Tables

Dense, because the models look a cell up many times per case. Only the cells that a case lists are
set; what an unlisted cell means is the reader's business. -/

abbrev Table (α : Type) (size : Nat) := Vector (Option α) size

def Table.insert {α : Type} {size : Nat} (t : Table α size) (row : Json) (i : Fin size) (a : α) :
    Result (Table α size) :=
  if t[i].isSome then throw s!"row {row.compress} is listed twice" else pure (t.set i (some a))

/-- The cell of row `a` and column `b`. -/
def cell {A B : Nat} (a : Fin A) (b : Fin B) : Fin (A * B) :=
  ⟨a * B + b, calc
    a * B + b < a * B + B := Nat.add_lt_add_left b.isLt _
    _ = (a + 1) * B := (Nat.succ_mul a B).symm
    _ ≤ A * B := Nat.mul_le_mul_right B a.isLt⟩

/-- The row of a transport: none, or one of the values. -/
def under : Option (Fin m) → Fin (m + 1)
  | none => 0
  | some t => t.succ

instance {α : Type} {p : Option α → Prop} [Decidable (p none)] [Decidable (∀ a, p (some a))] :
    Decidable (∀ o, p o) := decidable_of_iff _ Option.forall.symm

/-- The proof that a case meets an obligation of the models, or the error it answers. Not inlined:
the compiler would move the decision of one obligation into the loop that decides another. -/
@[noinline] def obligation (broken : String) (p : Prop) [Decidable p] : Result (PLift p) :=
  if h : p then pure ⟨h⟩ else throw broken

/-! ## Hosts -/

/-- `"id"` is a profile, which keeps everything. Otherwise `ctr` lists `[value, kept]` and `carry`
lists `[transport, concept, value, kept]`, with `null` for "no transport" and "dropped"; a value
no row lists is kept. -/
def Dom.host (d : Dom n m) : Json → Result (THost d.universe)
  | "id" => pure (THost.id d.universe)
  | j => do
    let ctrs ← field j "ctr" fun rows => do
      (← rows.getArr?).foldlM (init := (Vector.replicate _ none : Table (Option (Fin m)) m))
        fun t row => do
          let #[v, w] ← row.getArr? | throw s!"row {row.compress} is not [value, kept]"
          Table.insert t row (← d.value v) (← optional d.value w)
    let carries ← field j "carry" fun rows => do
      (← rows.getArr?).foldlM
        (init := (Vector.replicate _ none : Table (Option (Fin m)) ((m + 1) * n * m)))
        fun t row => do
          let #[T, c, v, w] ← row.getArr?
            | throw s!"row {row.compress} is not [transport, concept, value, kept]"
          let under := under (← optional d.value T)
          let c ← d.concept c
          if c == d.tr then throw s!"row {row.compress} is on the transport, which ctr carries"
          Table.insert t row (cell (cell under c) (← d.value v))
            (← optional d.value w)
    let ctr (v : Fin m) : Option (Fin m) := ctrs[v].getD (some v)
    let carry (T : Option (Fin m)) (c : Fin n) (v : Fin m) : Option (Fin m) :=
      carries[cell (cell (under T) c) v].getD (some v)
    -- `Option.all`, not `∀ w ∈ …`, which is decided by trying every value as `w`.
    let ⟨ctr_stable⟩ ← obligation "ctr is not stable (ctr_stable)"
      (∀ v, (ctr v).all fun w => ctr w == some w)
    let ⟨carry_stable⟩ ← obligation "carry is not stable (carry_stable)"
      (∀ T c v, (carry T c v).all fun w => carry T c w == some w)
    let ⟨ctr_scope⟩ ← obligation "ctr changes the kind of a transport (ctr_scope)"
      (∀ v, (ctr v).all fun w =>
        decide (∀ c, d.universe.scope (some w) c = d.universe.scope (some v) c))
    return {
      ctr, carry
      ctr_stable := fun v w h => by simpa [h] using ctr_stable v
      carry_stable := fun T c v w h => by simpa [h] using carry_stable T c v
      ctr_scope := fun v w h => funext (by simpa [h] using ctr_scope v) }

/-! ## Secrets -/

/-- `secret` lists concepts, `lit` values, `derive` rows `[concept, value, derived]`; a pair no
row lists derives `deriveDefault`. -/
def Dom.secrets (d : Dom n m) (j : Json) : Result (Redaction.Secrets d.universe) := do
  let secrets := members (← field j "secret" (elements d.concept))
  let lits := members (← field j "lit" (elements d.value))
  let default ← field j "deriveDefault" d.value
  let derived ← field j "derive" fun rows => do
    (← rows.getArr?).foldlM (init := (Vector.replicate _ none : Table (Fin m) (n * m)))
      fun t row => do
        let #[c, v, w] ← row.getArr?
          | throw s!"row {row.compress} is not [concept, value, derived]"
        Table.insert t row (cell (← d.concept c) (← d.value v)) (← d.value w)
  let secret (c : Fin n) : Bool := secrets[c]
  let lit (v : Fin m) : Bool := lits[v]
  let derive (c : Fin n) (v : Fin m) : Fin m := derived[cell c v].getD default
  let ⟨derive_ref⟩ ← obligation "derive yields a literal secret (derive_ref)"
    (∀ c v, lit (derive c v) = false)
  let ⟨secret_tr⟩ ← obligation "the transport is a secret place (secret_tr)"
    (secret d.tr = false)
  return ⟨secret, lit, derive, derive_ref, secret_tr⟩

end Oracle
