import Projection

/-!
# Plan: how two places are compared, and what each verb does with the comparison

Every command that relates two places (diff, apply, unapply, add, remove, save) builds one plan
(R02): for each entry name, the relation between the two sides and the action the verb takes.
`diff` renders the relations, the write verbs carry out the actions, and `--dry-run` and the
prompt render the same plan.

* The relation compares what the target would hold after the verb, the left side written into
  it (cornerstone 1), with what the target holds now (D7). In merge mode (every verb but
  `save --replace` and `apply --replace`) the target keeps what the left side cannot hold (D18:
  save is the lens `put`; M6: apply between hosts is the lens `transfer`); in exact mode
  (`--replace`) the target gets the left side as it is.
* Markers: `+` only left, `~` differs, `=` same, `·` only right, `!` not expressible on the
  right (R02).
* A target entry Hatch cannot decode is overwritten (`~`, D16). A source entry Hatch cannot
  decode, or cannot express on the target, is skipped (`!`, D15, D16).
* Each verb maps relations to actions; nothing else in a verb decides what is written.
* `diff` exits with the set relation of its two sides: 0 equal, 1 left strictly inside right,
  3 right strictly inside left, 4 overlap, 5 disjoint (2 is an error) (D17). Two entries of one
  name that differ overlap (D21).
* The plan lists every name of either side once (line R18).
* What the target holds after a merge is cornerstone 1's move (`Target.ofHosts`, assumption A9
  discharged).
* A source name the target cannot hold at all is planned as `!`, never dropped silently.

Entries, names and the target's carrying are abstract: they are per-host facts.
-/

namespace Plan

-- The case-split proofs below share one simp set; not every branch uses every lemma.
set_option linter.unusedSimpArgs false

/-! ## Sides, relations, actions, verbs -/

/-- One side of an entry: decoded, or not decodable (or its name not usable on the target). -/
inductive Side (S : Type) where
  | ok (s : S)
  | bad
  deriving DecidableEq, Repr

/-- The relation markers of R02. -/
inductive Rel where
  | onlyLeft       -- `+`
  | differs        -- `~`
  | same           -- `=`
  | onlyRight      -- `·`
  | inexpressible  -- `!`
  deriving DecidableEq, Repr

/-- What a verb does to one entry of the target. -/
inductive Action (S : Type) where
  | none
  | put (s : S)
  | remove
  | skip
  deriving DecidableEq, Repr

/-- The verbs that build a plan (R02). `add` is `apply` with an inline source. -/
inductive Verb where
  | diff
  | apply (replace : Bool)
  | unapply (force : Bool)
  | remove
  | save (replace : Bool)
  deriving DecidableEq, Repr

/-- How the left side is written into the target: exactly, or merged into the entry it holds. -/
inductive Mode where
  | merge
  | exact
  deriving DecidableEq, Repr

/-- What the target can hold (cornerstone 1). `carry s` is the left side as the target holds
it, `none` when the server is Inexpressible there; `update s u` is what the target holds after
merging the left side `s` into its entry `u` (cornerstone 1's `put` when the target is a
profile, its `transfer` between hosts). -/
structure Target (S : Type) where
  carry : S → Option S
  update : S → S → Option S
  /-- Whether a server is expressible depends on the server, not on what it is merged into. -/
  update_none : ∀ s u, update s u = none ↔ carry s = none
  /-- Merging twice changes nothing (cornerstone 1's `put_idem`). -/
  update_idem : ∀ s u t, update s u = some t → update s t = some t
  /-- Merging into the exact copy changes nothing (cornerstone 1's `get_put`). -/
  update_carry : ∀ s t, carry s = some t → update s t = some t

/-- A target with nothing to keep: merging is carrying. No real place is one (apply from a profile
keeps what the profile leaves unset, cornerstone 1's `example_apply_keeps_unset`); the small
examples below use it. -/
def Target.ofCarry {S : Type} (carry : S → Option S) : Target S where
  carry := carry
  update s _ := carry s
  update_none _ _ := Iff.rfl
  update_idem _ _ _ h := h
  update_carry _ _ h := h

section
variable {S : Type} [DecidableEq S]

/-- What the target would hold after writing the left side `s` into its entry `r`: merged
into a decoded entry in merge mode, carried otherwise (an entry Hatch cannot decode has nothing
to keep, D16). -/
def written (T : Target S) : Mode → S → Option (Side S) → Option S
  | .merge, s, some (.ok u) => T.update s u
  | _, s, _ => T.carry s

/-- What the target would hold for the left side. -/
def target (T : Target S) (m : Mode) : Option (Side S) → Option (Side S) → Option S
  | some (.ok s), r => written T m s r
  | _, _ => none

/-- The relation of one entry (lines R1 to R6). -/
def relation (T : Target S) (m : Mode) : Option (Side S) → Option (Side S) → Option Rel
  | none, none => none
  | none, some _ => some .onlyRight
  | some .bad, _ => some .inexpressible
  | some (.ok s), r =>
    match written T m s r, r with
    | none, _ => some .inexpressible
    | some _, none => some .onlyLeft
    | some t, some (.ok u) => if u = t then some .same else some .differs
    | some _, some .bad => some .differs

/-- `--replace` copies exactly; every other verb merges (D18, M6). -/
def verbMode : Verb → Mode
  | .save true => .exact
  | .apply true => .exact
  | _ => .merge

/-- What each verb does with a relation (lines V1 to V5). `t` is what the target would hold,
`present` whether the target holds an entry of that name. -/
def verbAction : Verb → Rel → Option S → Bool → Action S
  | .diff, _, _, _ => .none
  | .apply _, .onlyLeft, some t, _ => .put t
  | .apply _, .differs, some t, _ => .put t
  | .apply _, .inexpressible, _, _ => .skip
  | .apply _, _, _, _ => .none
  | .unapply _, .same, _, _ => .remove
  | .unapply true, .differs, _, _ => .remove
  | .unapply _, .inexpressible, _, _ => .skip
  | .unapply _, _, _, _ => .none
  | .remove, .onlyRight, _, _ => .none
  | .remove, _, _, present => if present then .remove else .none
  | .save _, .onlyLeft, some t, _ => .put t
  | .save _, .differs, some t, _ => .put t
  | .save _, .inexpressible, _, _ => .skip
  | .save true, .onlyRight, _, _ => .remove
  | .save _, _, _, _ => .none

/-- The action of one entry. -/
def action (T : Target S) (v : Verb) (l r : Option (Side S)) : Action S :=
  match relation T (verbMode v) l r with
  | none => .none
  | some rel => verbAction v rel (target T (verbMode v) l r) r.isSome

/-- Source entries keyed by the target's native names (I9): a name the target cannot hold
appears under no native name, and two source names that map to one native name give a side
that is not usable. -/
def keyed {Src N : Type} [DecidableEq N] (native : Src → Option N) (src : List (Src × Side S))
    (n : N) : Option (Side S) :=
  match src.filter (fun p => native p.1 == some n) with
  | [] => none
  | [p] => some p.2
  | _ => some .bad

/-- A list without repeats (the last occurrence of each element is kept). -/
def nub {α : Type} [DecidableEq α] : List α → List α
  | [] => []
  | a :: l => if a ∈ l then nub l else a :: nub l

/-- The names a plan lists: every native name of the source and every name of the target, each
once (line R18). -/
def planNames {Src N : Type} [DecidableEq N] (native : Src → Option N)
    (src : List (Src × Side S)) (right : List N) : List N :=
  nub (src.filterMap (fun p => native p.1) ++ right)

/-- Source names the target cannot hold under any native name, each once. Each is planned as an
unusable left side with no target entry, so it shows as `!` and is skipped (line R17). -/
def stray {Src N : Type} [DecidableEq Src] (native : Src → Option N) (src : List (Src × Side S)) :
    List Src :=
  nub ((src.filter (fun p => (native p.1).isNone)).map (·.1))

/-- What one entry says about the two sides: something of the left the right lacks, something
of the right the left lacks, something both hold. An entry of one name on both sides is held by
both, alike or not (D21): `~` counts on all three, and `!` counts as left missing from the right,
and also as right missing from the left and as common when the right holds that name. -/
def contrib : Option Rel → Bool → Bool × Bool × Bool
  | some .same, _ => (false, false, true)
  | some .onlyLeft, _ => (true, false, false)
  | some .onlyRight, _ => (false, true, false)
  | some .differs, _ => (true, true, true)
  | some .inexpressible, present => (true, present, present)
  | none, _ => (false, false, false)

/-- diff's exit code from its entries' relations and whether the right holds each name
(line X1, D17): 0 equal, 1 left strictly inside right, 3 right strictly inside left,
4 overlap, 5 disjoint. 2 is reserved for an error and never computed here. -/
def exitCode (es : List (Option Rel × Bool)) : Nat :=
  let cs := es.map (fun e => contrib e.1 e.2)
  let a := cs.any (·.1)
  let b := cs.any (·.2.1)
  let s := cs.any (·.2.2)
  if !a && !b then 0 else if !a then 1 else if !b then 3 else if s then 4 else 5

theorem mem_nub {α : Type} [DecidableEq α] (a : α) : ∀ l : List α, a ∈ nub l ↔ a ∈ l
  | [] => by simp [nub]
  | b :: l => by
    have ih := mem_nub a l
    by_cases hb : b ∈ l
    · simp only [nub, hb, ite_true, ih, List.mem_cons]
      constructor
      · exact Or.inr
      · rintro (rfl | h) <;> assumption
    · simp [nub, hb, ih]

theorem nodup_nub {α : Type} [DecidableEq α] : ∀ l : List α, (nub l).Nodup
  | [] => by simp [nub]
  | b :: l => by
    by_cases hb : b ∈ l
    · simp only [nub, hb, ite_true]; exact nodup_nub l
    · simp only [nub, hb, ite_false, List.nodup_cons, mem_nub]; exact ⟨fun h => h, nodup_nub l⟩

end

/-! ## The spec -/

/-- A candidate planner, at every entry type. -/
structure Planner where
  rel : ∀ {S : Type} [DecidableEq S], Target S → Mode → Option (Side S) → Option (Side S) →
    Option Rel
  act : ∀ {S : Type} [DecidableEq S], Target S → Verb → Option (Side S) → Option (Side S) →
    Action S
  key : ∀ {Src N S : Type} [DecidableEq N], (Src → Option N) → List (Src × Side S) → N →
    Option (Side S)
  names : ∀ {Src N S : Type} [DecidableEq N], (Src → Option N) → List (Src × Side S) → List N →
    List N
  stray : ∀ {Src N S : Type} [DecidableEq Src], (Src → Option N) → List (Src × Side S) → List Src
  code : List (Option Rel × Bool) → Nat

/-- What is required of a planner at one entry type. -/
structure PlanLaw (p : Planner) (S : Type) [DecidableEq S] : Prop where
  /-- The relation compares what the target would hold with what it holds (R1 to R6, D18). -/
  rel : ∀ T m l r, p.rel (S := S) T m l r = relation T m l r
  /-- Each verb maps the relation to its action (V1 to V5). -/
  act : ∀ T v l r, p.act (S := S) T v l r = action T v l r
  /-- Source names are keyed by native name (I9). -/
  key : ∀ (Src N : Type) [DecidableEq N] (native : Src → Option N) (src : List (Src × Side S)) n,
    p.key native src n = keyed native src n
  /-- The plan lists each name of either side once (R18). -/
  names : ∀ (Src N : Type) [DecidableEq N] (native : Src → Option N) (src : List (Src × Side S))
    (right : List N), p.names native src right = planNames native src right
  /-- Source names the target cannot hold are listed, to be planned as `!` (R17). -/
  stray : ∀ (Src N : Type) [DecidableEq Src] (native : Src → Option N) (src : List (Src × Side S)),
    p.stray native src = stray native src
  /-- diff exits with the set relation of its sides (X1, D17). -/
  code : ∀ es, p.code es = exitCode es

abbrev PlanSpec (p : Planner) : Prop := ∀ (S : Type) [DecidableEq S], PlanLaw p S

/-! ## The model -/

def model : Planner where
  rel := relation
  act := action
  key := keyed
  names := planNames
  stray := stray
  code := exitCode

/-- Existence (line R7). -/
theorem plan_exists : PlanSpec model := fun _ _ => ⟨fun _ _ _ _ => rfl, fun _ _ _ _ => rfl,
  fun _ _ _ _ _ _ => rfl, fun _ _ _ _ _ _ => rfl, fun _ _ _ _ _ => rfl, fun _ => rfl⟩

/-- Uniqueness (line R8): two planners satisfying the spec relate, act, key, list names and
strays, and exit alike. -/
theorem plan_unique {p q : Planner} (hp : PlanSpec p) (hq : PlanSpec q) (S : Type)
    [DecidableEq S] :
    (∀ (T : Target S) m l r, p.rel T m l r = q.rel T m l r) ∧
    (∀ (T : Target S) v l r, p.act T v l r = q.act T v l r) ∧
    (∀ (Src N : Type) [DecidableEq N] (native : Src → Option N) (src : List (Src × Side S)) n,
      p.key native src n = q.key native src n) ∧
    (∀ (Src N : Type) [DecidableEq N] (native : Src → Option N) (src : List (Src × Side S))
      (right : List N), p.names native src right = q.names native src right) ∧
    (∀ (Src N : Type) [DecidableEq Src] (native : Src → Option N) (src : List (Src × Side S)),
      p.stray native src = q.stray native src) ∧
    (∀ es, p.code es = q.code es) :=
  ⟨fun T m l r => by rw [(hp S).rel, (hq S).rel],
   fun T v l r => by rw [(hp S).act, (hq S).act],
   fun Src N _ native src n => by rw [(hp S).key, (hq S).key],
   fun Src N _ native src right => by rw [(hp S).names, (hq S).names],
   fun Src N _ native src => by rw [(hp S).stray, (hq S).stray],
   fun es => by rw [(hp S).code, (hq S).code]⟩

/-! ## Carrying out a plan -/

section
variable {S : Type} [DecidableEq S]

/-- The target entry after the action: what was put reads back as itself (cornerstone 1's law
with the write merge), what was removed is gone, the rest is unchanged. -/
def after (T : Target S) (v : Verb) (l r : Option (Side S)) : Option (Side S) :=
  match action T v l r with
  | .put t => some (.ok t)
  | .remove => none
  | _ => r

/-- An action that writes. -/
def Action.writes : Action S → Bool
  | .put _ | .remove => true
  | _ => false

/-! ## Consequences, proved from the spec for any planner -/

omit [DecidableEq S] in
/-- What a write leaves reads back the same: writing the left side again into what was written
gives the same entry, in either mode. -/
theorem written_stable (T : Target S) (m : Mode) (s : S) (r : Option (Side S)) (t : S)
    (h : written T m s r = some t) : written T m s (some (.ok t)) = some t := by
  cases m with
  | merge =>
    cases r with
    | none => exact T.update_carry s t h
    | some y =>
      cases y with
      | ok u => exact T.update_idem s u t h
      | bad => exact T.update_carry s t h
  | exact => exact h

omit [DecidableEq S] in
/-- Whether the left side can be written does not depend on the mode or on the target entry. -/
theorem written_none (T : Target S) (m : Mode) (s : S) (r : Option (Side S)) :
    written T m s r = none ↔ T.carry s = none := by
  cases m with
  | merge =>
    cases r with
    | none => exact Iff.rfl
    | some y =>
      cases y with
      | ok u => exact T.update_none s u
      | bad => exact Iff.rfl
  | exact => exact Iff.rfl

macro "plan_simp" : tactic =>
  `(tactic| simp [after, action, relation, written, verbAction, target, verbMode, Action.writes,
    *])

/-- Running a verb a second time writes nothing (line R9, guard G5), for every verb and either
mode. -/
theorem replan_writes_nothing {p : Planner} (hp : PlanSpec p) (T : Target S) (v : Verb)
    (l r : Option (Side S)) : (p.act T v l (after T v l r)).writes = false := by
  rw [(hp S).act]
  clear hp
  cases l with
  | none =>
    cases r <;> rcases v with _ | ap | f | _ | rp <;> (try cases ap) <;> (try cases f) <;> (try cases rp) <;> rfl
  | some x =>
    cases x with
    | bad =>
      cases r <;> rcases v with _ | ap | f | _ | rp <;> (try cases ap) <;> (try cases f) <;> (try cases rp) <;> rfl
    | ok s =>
      cases hc : T.carry s with
      | none =>
        have hu : ∀ u, T.update s u = none := fun u => (T.update_none s u).mpr hc
        cases r with
        | none =>
          rcases v with _ | ap | f | _ | rp <;> (try cases ap) <;> (try cases f) <;> (try cases rp) <;> plan_simp
        | some y =>
          cases y <;> rcases v with _ | ap | f | _ | rp <;> (try cases ap) <;> (try cases f) <;> (try cases rp) <;>
            plan_simp
      | some t =>
        have ht := T.update_carry s t hc
        cases r with
        | none =>
          rcases v with _ | ap | f | _ | rp <;> (try cases ap) <;> (try cases f) <;> (try cases rp) <;> plan_simp
        | some y =>
          cases y with
          | bad =>
            rcases v with _ | ap | f | _ | rp <;> (try cases ap) <;> (try cases f) <;> (try cases rp) <;> plan_simp
          | ok u =>
            cases hu : T.update s u with
            | none => exact absurd ((T.update_none s u).mp hu) (by simp [hc])
            | some t' =>
              have ht' := T.update_idem s u t' hu
              rcases v with _ | ap | f | _ | rp <;> (try cases ap) <;> (try cases f) <;> (try cases rp) <;>
                by_cases h1 : u = t' <;> by_cases h2 : u = t <;> by_cases h3 : t' = t <;>
                first
                  | (exfalso; exact h3 (h1.symm.trans h2))
                  | (exfalso; exact h2 (h1.trans h3))
                  | (exfalso; exact h1 (h2.trans h3.symm))
                  | plan_simp

/-- After apply (merge), an entry that was not `!` is `=`, `·` or gone. -/
theorem apply_clean_merge {p : Planner} (hp : PlanSpec p) (T : Target S) (l r : Option (Side S))
    (hno : relation T .merge l r ≠ some .inexpressible) :
    p.rel T .merge l (after T (.apply false) l r) ∈ [none, some .same, some .onlyRight] := by
  rw [(hp S).rel]
  clear hp
  cases l with
  | none => cases r <;> plan_simp
  | some x =>
    cases x with
    | bad => simp [relation] at hno
    | ok s =>
      cases hc : T.carry s with
      | none =>
        have hu : ∀ u, T.update s u = none := fun u => (T.update_none s u).mpr hc
        cases r with
        | none => simp [relation, written, hc] at hno
        | some y => cases y <;> simp [relation, written, hc, hu] at hno
      | some t =>
        have ht := T.update_carry s t hc
        cases r with
        | none => plan_simp
        | some y =>
          cases y with
          | bad => plan_simp
          | ok u =>
            cases hu : T.update s u with
            | none => exact absurd ((T.update_none s u).mp hu) (by simp [hc])
            | some t' =>
              have ht' := T.update_idem s u t' hu
              by_cases h1 : u = t' <;> plan_simp

/-- After apply (merge, or exact with `--replace`), an entry that was not `!` is `=`, `·` or gone:
nothing of the left is missing from the right (line R10, G5; third review F4: both flags). -/
theorem apply_clean {p : Planner} (hp : PlanSpec p) (T : Target S) (rp : Bool)
    (l r : Option (Side S))
    (hno : relation T (verbMode (.apply rp)) l r ≠ some .inexpressible) :
    p.rel T (verbMode (.apply rp)) l (after T (.apply rp) l r) ∈
      [none, some .same, some .onlyRight] := by
  cases rp
  · exact apply_clean_merge hp T l r hno
  · rw [(hp S).rel]
    clear hp
    cases l with
    | none => cases r <;> plan_simp
    | some x =>
      cases x with
      | bad => simp [relation] at hno
      | ok s =>
        cases hc : T.carry s with
        | none =>
          cases r with
          | none => simp [relation, written, verbMode, hc] at hno
          | some y => cases y <;> simp [relation, written, verbMode, hc] at hno
        | some t =>
          cases r with
          | none => plan_simp
          | some y =>
            cases y with
            | bad => plan_simp
            | ok u => by_cases h1 : u = t <;> plan_simp

/-- After apply, every entry is `=`, `·`, `!` or gone (line R10). -/
theorem apply_converges {p : Planner} (hp : PlanSpec p) (T : Target S) (rp : Bool)
    (l r : Option (Side S)) :
    p.rel T (verbMode (.apply rp)) l (after T (.apply rp) l r) ∈
      [none, some .same, some .onlyRight, some .inexpressible] := by
  by_cases h : relation T (verbMode (.apply rp)) l r = some .inexpressible
  · have hb : after T (.apply rp) l r = r := by
      cases rp <;> simp_all [after, action, verbMode, verbAction]
    rw [hb, (hp S).rel, h]; simp
  · have := apply_clean hp T rp l r h
    simp only [List.mem_cons, List.not_mem_nil, or_false] at this ⊢
    rcases this with h | h | h <;> simp [h]

theorem contrib_clean (x : Option Rel) (present : Bool)
    (h : x ∈ [none, some .same, some .onlyRight]) : (contrib x present).1 = false := by
  simp only [List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with rfl | rfl | rfl <;> rfl

/-- An exit code with nothing of the left missing from the right is 0 or 1 (line X1). -/
theorem exitCode_of_no_left (es : List (Option Rel × Bool))
    (h : ∀ e ∈ es, (contrib e.1 e.2).1 = false) : exitCode es = 0 ∨ exitCode es = 1 := by
  have ha : (es.map (fun e => contrib e.1 e.2)).any (·.1) = false := by
    rw [List.any_eq_false]
    intro c hc
    obtain ⟨e, he, rfl⟩ := List.mem_map.mp hc
    simp [h e he]
  simp only [exitCode, ha]
  split <;> simp

/-- After `apply --replace`, diff (merge mode) finds nothing of the left missing from the right
(fourth review, W4-3: compared as diff compares). -/
theorem apply_replace_clean_merge {p : Planner} (hp : PlanSpec p) (T : Target S)
    (l r : Option (Side S)) (hno : relation T .merge l r ≠ some .inexpressible) :
    p.rel T .merge l (after T (.apply true) l r) ∈ [none, some .same, some .onlyRight] := by
  rw [(hp S).rel]
  clear hp
  cases l with
  | none => cases r <;> plan_simp
  | some x =>
    cases x with
    | bad => simp [relation] at hno
    | ok s =>
      cases hc : T.carry s with
      | none =>
        have hu : ∀ u, T.update s u = none := fun u => (T.update_none s u).mpr hc
        cases r with
        | none => simp [relation, written, hc] at hno
        | some y => cases y <;> simp [relation, written, hc, hu] at hno
      | some t =>
        have ht := T.update_carry s t hc
        cases r with
        | none => plan_simp
        | some y =>
          cases y with
          | bad => plan_simp
          | ok u => by_cases h1 : u = t <;> plan_simp

/-- After apply, with or without `--replace`, diff finds nothing of the left missing. -/
theorem apply_clean_diff {p : Planner} (hp : PlanSpec p) (T : Target S) (rp : Bool)
    (l r : Option (Side S)) (hno : relation T .merge l r ≠ some .inexpressible) :
    p.rel T .merge l (after T (.apply rp) l r) ∈ [none, some .same, some .onlyRight] := by
  cases rp
  · exact apply_clean_merge hp T l r hno
  · exact apply_replace_clean_merge hp T l r hno

/-- G5 restated for R02's diff (line X2, D17): if the apply plan had no `!`, diff right after
apply, with or without `--replace`, exits 0 (the target already holds the left) or 1 (the target
holds other entries too). Diff compares in merge mode (`diffEntries`). -/
theorem diff_after_apply {p : Planner} (hp : PlanSpec p) (T : Target S) (rp : Bool)
    (es : List (Option (Side S) × Option (Side S)))
    (hno : ∀ e ∈ es, relation T .merge e.1 e.2 ≠ some .inexpressible) :
    p.code (es.map fun e => (p.rel T .merge e.1 (after T (.apply rp) e.1 e.2),
      (after T (.apply rp) e.1 e.2).isSome)) ∈ [0, 1] := by
  rw [(hp S).code]
  have h := exitCode_of_no_left (es.map fun e =>
      (p.rel T .merge e.1 (after T (.apply rp) e.1 e.2),
      (after T (.apply rp) e.1 e.2).isSome)) (by
    intro x hx
    obtain ⟨e, he, rfl⟩ := List.mem_map.mp hx
    exact contrib_clean _ _ (apply_clean_diff hp T rp e.1 e.2 (hno e he)))
  rcases h with h | h <;> simp [h]

/-- A target entry Hatch cannot decode is overwritten by apply (line R4, D16). -/
theorem undecodable_target_overwritten {p : Planner} (hp : PlanSpec p) (T : Target S) (s t : S)
    (hc : T.carry s = some t) (m : Mode) (rp : Bool) :
    p.rel T m (some (.ok s)) (some .bad) = some .differs ∧
    p.act T (.apply rp) (some (.ok s)) (some .bad) = .put t := by
  rw [(hp S).rel, (hp S).act]
  cases m <;> cases rp <;> simp [relation, action, written, hc, verbAction, target, verbMode]

/-- A source entry Hatch cannot decode is skipped, and the target entry is left as it is
(line R5, D16). -/
theorem undecodable_source_skipped {p : Planner} (hp : PlanSpec p) (T : Target S) (m : Mode)
    (r : Option (Side S)) (rp : Bool) :
    p.rel T m (some .bad) r = some .inexpressible ∧ p.act T (.apply rp) (some .bad) r = .skip := by
  rw [(hp S).rel, (hp S).act]
  cases r <;> simp [relation, action, verbAction]

/-- A server the target cannot express is skipped, in either mode (line R5, D3, D15). -/
theorem inexpressible_skipped {p : Planner} (hp : PlanSpec p) (T : Target S) (m : Mode) (s : S)
    (hc : T.carry s = none) (r : Option (Side S)) (rp : Bool) :
    p.rel T m (some (.ok s)) r = some .inexpressible ∧
    p.act T (.apply rp) (some (.ok s)) r = .skip := by
  rw [(hp S).rel, (hp S).act]
  have hw : ∀ m r, written T m s r = none := fun m r => (written_none T m s r).mpr hc
  constructor
  · cases r with
    | none => simp [relation, hw]
    | some y => cases y <;> simp [relation, hw]
  · cases r with
    | none => simp [action, relation, hw, verbAction]
    | some y => cases y <;> simp [action, relation, hw, verbAction]

/-- unapply removes an entry equal to what apply would write (line V3, R02 decision 5). -/
theorem unapply_removes_same {p : Planner} (hp : PlanSpec p) (T : Target S) (s t : S)
    (hc : T.carry s = some t) (f : Bool) :
    p.act T (.unapply f) (some (.ok s)) (some (.ok t)) = .remove := by
  rw [(hp S).act]
  have ht := T.update_carry s t hc
  cases f <;> simp [action, relation, written, verbMode, ht, verbAction]

/-- unapply keeps a same-name entry that differs, unless `--force` (line V3, R02 decision 5). -/
theorem unapply_keeps_differing {p : Planner} (hp : PlanSpec p) (T : Target S) (s t u : S)
    (hw : T.update s u = some t) (hu : u ≠ t) :
    p.act T (.unapply false) (some (.ok s)) (some (.ok u)) = .none ∧
    p.act T (.unapply true) (some (.ok s)) (some (.ok u)) = .remove := by
  rw [(hp S).act, (hp S).act]
  simp [action, relation, written, verbMode, hw, verbAction, hu]

/-- remove is by name: it removes a named entry whatever its definition, a name two source
entries collide on included (lines V4, V4b). -/
theorem remove_by_name {p : Planner} (hp : PlanSpec p) (T : Target S) (x y : Side S) :
    p.act T .remove (some x) (some y) = .remove := by
  rw [(hp S).act]
  cases x with
  | bad => simp [action, relation, verbAction]
  | ok s =>
    cases y with
    | bad =>
      cases hc : T.carry s <;> simp [action, relation, written, verbMode, hc, verbAction]
    | ok u =>
      cases hw : T.update s u with
      | none => simp [action, relation, written, verbMode, hw, verbAction]
      | some t =>
        by_cases hu : u = t
        · subst hu; simp [action, relation, written, verbMode, hw, verbAction]
        · simp [action, relation, written, verbMode, hw, verbAction, hu]

/-- save keeps the profile's other entries; `--replace` removes them (line V5, R02 decision 7). -/
theorem save_only_right {p : Planner} (hp : PlanSpec p) (T : Target S) (y : Side S) :
    p.act T (.save false) none (some y) = .none ∧
    p.act T (.save true) none (some y) = .remove := by
  rw [(hp S).act, (hp S).act]
  simp [action, relation, verbAction]

/-- save merges the host entry into the profile entry; `--replace` copies it (line V5c, D18). -/
theorem save_merges {p : Planner} (hp : PlanSpec p) (T : Target S) (s u t t' : S)
    (hw : T.update s u = some t) (hu : u ≠ t) (hc : T.carry s = some t') (hu' : u ≠ t') :
    p.act T (.save false) (some (.ok s)) (some (.ok u)) = .put t ∧
    p.act T (.save true) (some (.ok s)) (some (.ok u)) = .put t' := by
  rw [(hp S).act, (hp S).act]
  simp [action, relation, written, verbMode, hw, hc, verbAction, target, hu, hu']

/-- A host entry Hatch cannot read leaves the profile entry as it is, with or without
`--replace` (line V5b, D16). -/
theorem save_keeps_on_bad {p : Planner} (hp : PlanSpec p) (T : Target S) (rp : Bool)
    (y : Side S) : p.act T (.save rp) (some .bad) (some y) = .skip := by
  rw [(hp S).act]
  cases rp <;> simp [action, relation, verbAction]

/-- diff writes nothing (line V1). -/
theorem diff_writes_nothing {p : Planner} (hp : PlanSpec p) (T : Target S) (l r : Option (Side S)) :
    p.act T .diff l r = .none := by
  rw [(hp S).act]
  unfold action
  split <;> rfl

/-- Two source names mapping to one native name give an unusable side, so the entry is `!`
(line R11, I9). -/
theorem collision_refused {p : Planner} (hp : PlanSpec p) {Src N : Type} [DecidableEq N]
    (native : Src → Option N) (a b : Src) (x y : Side S) (n : N)
    (ha : native a = some n) (hb : native b = some n) :
    p.key native [(a, x), (b, y)] n = some .bad := by
  rw [(hp S).key]
  simp [keyed, List.filter, ha, hb]

/-- A source name that maps alone to a native name keys its side (line R11, I9). -/
theorem keyed_single {p : Planner} (hp : PlanSpec p) {Src N : Type} [DecidableEq N]
    (native : Src → Option N) (a : Src) (x : Side S) (n : N) (ha : native a = some n) :
    p.key native [(a, x)] n = some x := by
  rw [(hp S).key]
  simp [keyed, List.filter, ha]

/-- A source name the target cannot hold is listed, not dropped (line R17). -/
theorem unholdable_name_listed {p : Planner} (hp : PlanSpec p) {Src N : Type} [DecidableEq Src]
    (native : Src → Option N) (src : List (Src × Side S)) (a : Src) (x : Side S)
    (ha : native a = none) (hx : (a, x) ∈ src) : a ∈ p.stray native src := by
  rw [(hp S).stray, stray, mem_nub]
  exact List.mem_map.mpr ⟨(a, x), List.mem_filter.mpr ⟨hx, by simp [ha]⟩, rfl⟩

/-- The plan lists every name of either side, each once (line R18, second review R2-2). -/
theorem names_once {p : Planner} (hp : PlanSpec p) {Src N : Type} [DecidableEq N]
    (native : Src → Option N) (src : List (Src × Side S)) (right : List N) :
    (p.names native src right).Nodup ∧
    ∀ n, n ∈ p.names native src right ↔ (∃ x ∈ src, native x.1 = some n) ∨ n ∈ right := by
  rw [(hp S).names, planNames]
  refine ⟨nodup_nub _, fun n => ?_⟩
  rw [mem_nub, List.mem_append, List.mem_filterMap]

/-- Each stray name is listed once (second review R2-2). -/
theorem stray_once {p : Planner} (hp : PlanSpec p) {Src N : Type} [DecidableEq Src]
    (native : Src → Option N) (src : List (Src × Side S)) : (p.stray native src).Nodup := by
  rw [(hp S).stray, stray]; exact nodup_nub _

/-- The entries diff's exit code is computed from (line X1, second review R2-2): one per listed
name, compared in merge mode, and one `!` with no right side per stray name. -/
def diffEntries {Src N : Type} [DecidableEq N] [DecidableEq Src] (p : Planner) (T : Target S)
    (native : Src → Option N) (src : List (Src × Side S)) (right : N → Option (Side S))
    (rnames : List N) : List (Option Rel × Bool) :=
  (p.names native src rnames).map (fun n =>
      (p.rel T .merge (p.key native src n) (right n), (right n).isSome)) ++
    (p.stray native src).map (fun _ => (some .inexpressible, false))

/-- Any two planners satisfying the spec give diff the same exit code on the same two places. -/
theorem diff_exit_determined {p q : Planner} (hp : PlanSpec p) (hq : PlanSpec q) {Src N : Type}
    [DecidableEq N] [DecidableEq Src] (T : Target S) (native : Src → Option N)
    (src : List (Src × Side S)) (right : N → Option (Side S)) (rnames : List N) :
    p.code (diffEntries p T native src right rnames) =
      q.code (diffEntries q T native src right rnames) := by
  simp only [diffEntries, (hp S).code, (hq S).code, (hp S).names, (hq S).names, (hp S).rel,
    (hq S).rel, (hp S).key, (hq S).key, (hp S).stray, (hq S).stray]

/-- A listed name is planned as an unusable left side with no target entry: `!`, and nothing is
written for it (line R17). -/
theorem unholdable_name_skipped {p : Planner} (hp : PlanSpec p) (T : Target S) (m : Mode)
    (v : Verb) :
    p.rel T m (some .bad) none = some .inexpressible ∧
    (p.act T v (some .bad) none).writes = false := by
  rw [(hp S).rel, (hp S).act]
  refine ⟨rfl, ?_⟩
  rcases v with _ | ap | f | _ | rp <;> (try cases ap) <;> (try cases f) <;> (try cases rp) <;> rfl

end

/-! ## Targets built from hosts (assumption A9 discharged, second review R2-3)

The laws of `Target` are all the theorems above need, and they admit targets no host gives: one
whose merge keeps the target entry and ignores the source satisfies them (`Tlazy`), and with it
apply would never change a differing entry. The plan is run on targets built from cornerstone 1:
`Target.ofHosts a b` moves an entry decoded from host `a` onto an entry of host `b` by the lens
`transfer`, which the PI's rule determines (`Projection.lens_unique`). A profile is the host
`THost.id`: apply from a profile is `ofHosts (THost.id U) b`, save is `ofHosts a (THost.id U)`. -/

section
open Projection (Universe Spec THost wf proj transfer blocked specEq_iff transfer_idem
  transfer_fresh)
variable {U : Universe}

instance specDecEq : DecidableEq (Spec U) := fun f g => decidable_of_iff _ (specEq_iff f g)

/-- `wf`, computed. -/
def wfb (s : Spec U) : Bool := U.all.all (fun c => !(s c).isSome || U.scope (s U.tr) c)

theorem wfb_iff (s : Spec U) : wfb s = true ↔ wf s := by
  unfold wfb wf
  simp only [List.all_eq_true, Bool.or_eq_true, Bool.not_eq_true']
  constructor
  · intro h c hc
    rcases h c (U.complete c) with h' | h'
    · rw [hc] at h'; cases h'
    · exact h'
  · intro h c _
    cases hc : (s c).isSome
    · exact Or.inl rfl
    · exact Or.inr (h c hc)

/-- A source entry the target host can hold: well formed (as every decoded entry is), with a
transport the target keeps, and no required concept the target drops (P7, P8, P28). -/
def expressible (b : THost U) (s : Spec U) : Bool :=
  wfb s && ((s U.tr).bind b.ctr).isSome && !blocked b.toHost s

/-- The target of a move from host `a` to host `b` (decisions D18, M5, M6). -/
def Target.ofHosts (a b : THost U) : Target (Spec U) where
  carry s := if expressible b s then some (proj b.toHost s) else none
  update s u := if expressible b s then some (transfer a b u s) else none
  update_none s u := by
    cases h : expressible b s <;> simp
  update_idem s u t h := by
    cases he : expressible b s
    · simp [he] at h
    · simp only [he, ite_true, Option.some.injEq] at h ⊢
      subst h
      have hl : (s U.tr).bind b.ctr ≠ none := by
        simp only [expressible, Bool.and_eq_true] at he
        intro e; rw [e] at he; simp at he
      exact transfer_idem a b u s hl
  update_carry s t h := by
    cases he : expressible b s
    · simp [he] at h
    · simp only [he, ite_true, Option.some.injEq] at h ⊢
      subst h
      simp only [expressible, Bool.and_eq_true] at he
      have hl : (s U.tr).bind b.ctr ≠ none := by
        intro e; rw [e] at he; simp at he
      exact transfer_fresh a b s ((wfb_iff s).mp he.1.1) hl

theorem ofHosts_update {a b : THost U} {s u t : Spec U}
    (h : (Target.ofHosts a b).update s u = some t) : t = transfer a b u s := by
  simp only [Target.ofHosts] at h
  split at h
  · simp only [Option.some.injEq] at h; exact h.symm
  · cases h

/-- Wrong, and a `Target` all the same: merging keeps the target entry as it is. -/
def Tlazy (b : THost U) : Target (Spec U) where
  carry s := if expressible b s then some (proj b.toHost s) else none
  update s u := if expressible b s then some u else none
  update_none s u := by cases expressible b s <;> simp
  update_idem s u t h := by
    cases he : expressible b s
    · simp [he] at h
    · simp only [he, ite_true] at h ⊢
  update_carry s t h := by
    cases he : expressible b s
    · simp [he] at h
    · simp only [he, ite_true]

end

/-! ## Examples from the request (gate G3) -/

/-- A target that holds servers 0 to 9 only, writing 5 as 0 (a loss), and cannot express 7.
It keeps nothing when merging (a profile as the source). -/
def T0 : Target Nat := Target.ofCarry fun n =>
  if n = 7 then none else if n = 5 then some 0 else if n < 10 then some n else none

/-- D7: applying a server to a host that drops part of it, then diffing, shows `=`. -/
theorem example_lossy_then_same {p : Planner} (hp : PlanSpec p) :
    p.act T0 (.apply false) (some (.ok 5)) none = .put 0 ∧
    p.rel T0 .merge (some (.ok 5)) (some (.ok 0)) = some .same := by
  rw [(hp Nat).act, (hp Nat).rel]; decide

/-- D16: a same-name entry that does not decode is overwritten. -/
theorem example_overwrite_broken {p : Planner} (hp : PlanSpec p) :
    p.act T0 (.apply false) (some (.ok 1)) (some .bad) = .put 1 := by
  rw [(hp Nat).act]; decide

/-- D15, D3: a server the target cannot express is skipped, the target entry kept. -/
theorem example_inexpressible {p : Planner} (hp : PlanSpec p) :
    p.act T0 (.apply false) (some (.ok 7)) (some (.ok 3)) = .skip := by
  rw [(hp Nat).act]; decide

/-- R02 decision 5: unapply keeps an edited entry unless `--force`. -/
theorem example_unapply_edited {p : Planner} (hp : PlanSpec p) :
    p.act T0 (.unapply false) (some (.ok 2)) (some (.ok 3)) = .none ∧
    p.act T0 (.unapply true) (some (.ok 2)) (some (.ok 3)) = .remove := by
  rw [(hp Nat).act, (hp Nat).act]; decide

/-- A profile as the target of save. An entry is a pair: a concept both sides hold, and one
only the profile holds (the host reads it as 0). Merging keeps the profile's second concept
(cornerstone 1's `put`). -/
def Tprof : Target (Nat × Nat) where
  carry s := some s
  update s u := some (s.1, u.2)
  update_none _ _ := by simp
  update_idem _ _ _ h := by cases h; rfl
  update_carry _ _ h := by cases h; rfl

/-- D18: save keeps what the host lacks; `--replace` copies the host's entry as it is. -/
theorem example_save_merge {p : Planner} (hp : PlanSpec p) :
    p.act Tprof (.save false) (some (.ok (5, 0))) (some (.ok (3, 9))) = .put (5, 9) ∧
    p.act Tprof (.save true) (some (.ok (5, 0))) (some (.ok (3, 9))) = .put (5, 0) := by
  rw [(hp (Nat × Nat)).act, (hp (Nat × Nat)).act]; decide

/-- D18 (review finding R-1): apply a profile entry to a host that lacks a concept, then save
the host back: nothing is written, and the profile keeps the concept. -/
theorem example_apply_then_save {p : Planner} (hp : PlanSpec p) :
    p.act Tprof (.save false) (some (.ok (3, 0))) (some (.ok (3, 9))) = .none := by
  rw [(hp (Nat × Nat)).act]; decide

/-- D17, D21: the exit codes of the PI's table; one name on both sides, even differing, overlaps. -/
theorem example_exit_codes {p : Planner} (hp : PlanSpec p) :
    p.code [(some .same, true)] = 0 ∧
    p.code [(some .same, true), (some .onlyRight, true)] = 1 ∧
    p.code [(some .same, true), (some .onlyLeft, false)] = 3 ∧
    p.code [(some .same, true), (some .inexpressible, false)] = 3 ∧
    p.code [(some .same, true), (some .onlyLeft, false), (some .onlyRight, true)] = 4 ∧
    p.code [(some .same, true), (some .differs, true)] = 4 ∧
    p.code [(some .onlyLeft, false), (some .onlyRight, true)] = 5 ∧
    p.code [(some .differs, true)] = 4 ∧
    p.code [(some .inexpressible, true)] = 4 ∧
    p.code [(some .onlyRight, true)] = 1 ∧
    p.code [] = 0 := by
  simp only [(hp Nat).code]; decide

/-- R-2: a name the target cannot hold (here 0) is listed. -/
theorem example_stray {p : Planner} (hp : PlanSpec p) :
    p.stray (S := Nat) (fun n : Nat => if n = 0 then none else some n)
      [(0, .ok 1), (2, .ok 3)] = [0] := by
  rw [(hp Nat).stray]; decide

/-! ## Non-witnesses -/

/-- Wrong: compares the raw left side with the target, not what the target would hold. After
applying to a lossy target the entry shows `~` forever and apply rewrites it every time. -/
def rawRelation {S : Type} [DecidableEq S] (T : Target S) (m : Mode) :
    Option (Side S) → Option (Side S) → Option Rel
  | some (.ok s), some (.ok u) =>
    if T.carry s = none then some .inexpressible
    else if u = s then some .same else some .differs
  | l, r => relation T m l r

def rawPlanner : Planner := { model with rel := rawRelation }

theorem rawPlanner_excluded : ¬ PlanSpec rawPlanner := by
  intro h
  have := (example_lossy_then_same h).2
  revert this
  decide

/-- Wrong: skips a target entry it cannot decode instead of overwriting it (before D16). -/
def skipBroken {S : Type} [DecidableEq S] (T : Target S) (v : Verb) (l r : Option (Side S)) :
    Action S :=
  match r with
  | some .bad => .skip
  | _ => action T v l r

def skipBrokenPlanner : Planner := { model with act := skipBroken }

theorem skipBroken_excluded : ¬ PlanSpec skipBrokenPlanner := by
  intro h
  have := example_overwrite_broken h
  revert this
  decide

/-- Wrong: unapply by name, removing an edited entry without `--force`. -/
def unapplyByName {S : Type} [DecidableEq S] (T : Target S) (v : Verb) (l r : Option (Side S)) :
    Action S :=
  match v with
  | .unapply _ => action T .remove l r
  | v => action T v l r

def unapplyByNamePlanner : Planner := { model with act := unapplyByName }

theorem unapplyByName_excluded : ¬ PlanSpec unapplyByNamePlanner := by
  intro h
  have := (example_unapply_edited h).1
  revert this
  decide

/-- Wrong: save always copies the host's entry, so what the host lacks is lost from the profile
(review finding R-1, before D18). -/
def exactSave {S : Type} [DecidableEq S] (T : Target S) (v : Verb) (l r : Option (Side S)) :
    Action S :=
  match v with
  | .save _ => match action T (.save true) l r with
    | .remove => action T v l r
    | a => a
  | v => action T v l r

def exactSavePlanner : Planner := { model with act := exactSave }

theorem exactSave_excluded : ¬ PlanSpec exactSavePlanner := by
  intro h
  have := (example_save_merge h).1
  revert this
  decide

/-- Wrong: diff exits 1 whenever the sides differ (R02 before D17), which cannot say which side
holds more. -/
def diffOnly (es : List (Option Rel × Bool)) : Nat :=
  if es.all (fun e => e.1 == some .same) then 0 else 1

def diffOnlyPlanner : Planner := { model with code := diffOnly }

theorem diffOnly_excluded : ¬ PlanSpec diffOnlyPlanner := by
  intro h
  have := (example_exit_codes h).2.2.1
  revert this
  decide

/-- Wrong: drops a source name the target cannot hold, so the user is not told (review finding
R-2). -/
def dropStrayPlanner : Planner := { model with stray := fun _ _ => [] }

theorem dropStray_excluded : ¬ PlanSpec dropStrayPlanner := by
  intro h
  have := example_stray h
  revert this
  decide

/-! ### On real-shaped hosts (projection's universe `U1`: transport, enabled, command, url) -/

instance : DecidableEq (Projection.Spec Projection.U1) :=
  fun f g => decidable_of_iff _ (Projection.specEq_iff f g)

open Projection (U1 THost Hstdio sp transfer specEq_iff) in
/-- D18 on hosts (projection's `example_save_bridge`): saving a stdio entry from a host without
`enabled` into a profile entry that is remote and disabled gives a stdio entry, still disabled,
without the url. -/
theorem example_hosts_save {p : Planner} (hp : PlanSpec p) :
    p.act (Target.ofHosts Hstdio (THost.id U1)) (.save false)
      (some (.ok (sp (some 0) none (some 3) none)))
      (some (.ok (sp (some 1) (some 0) none (some 5)))) =
      .put (sp (some 0) (some 0) (some 3) none) := by
  rw [(hp _).act]
  have he : expressible (THost.id U1) (sp (some 0) none (some 3) none) = true := by decide +kernel
  have ht : transfer Hstdio (THost.id U1) (sp (some 1) (some 0) none (some 5))
      (sp (some 0) none (some 3) none) = sp (some 0) (some 0) (some 3) none :=
    (specEq_iff _ _).mp (by decide +kernel)
  have hn : sp (some 1) (some 0) none (some 5) ≠ sp (some 0) (some 0) (some 3) none :=
    fun e => absurd ((specEq_iff _ _).mpr e) (by decide +kernel)
  simp [action, relation, written, verbMode, Target.ofHosts, he, ht, hn, verbAction, target]

open Projection (U1 THost Hstdio sp transfer specEq_iff) in
/-- M5: apply from a profile overwrites a differing command: the source wins. -/
theorem example_hosts_apply {p : Planner} (hp : PlanSpec p) :
    p.act (Target.ofHosts (THost.id U1) Hstdio) (.apply false)
      (some (.ok (sp (some 0) none (some 3) none)))
      (some (.ok (sp (some 0) none (some 4) none))) =
      .put (sp (some 0) none (some 3) none) := by
  rw [(hp _).act]
  have he : expressible Hstdio (sp (some 0) none (some 3) none) = true := by decide +kernel
  have ht : transfer (THost.id U1) Hstdio (sp (some 0) none (some 4) none)
      (sp (some 0) none (some 3) none) = sp (some 0) none (some 3) none :=
    (specEq_iff _ _).mp (by decide +kernel)
  have hn : sp (some 0) none (some 4) none ≠ sp (some 0) none (some 3) none :=
    fun e => absurd ((specEq_iff _ _).mpr e) (by decide +kernel)
  simp [action, relation, written, verbMode, Target.ofHosts, he, ht, hn, verbAction, target]

open Projection (U1 THost Hstdio sp transfer specEq_iff) in
/-- With `Tlazy` the same apply does nothing: the Target laws alone do not exclude it, which is
why the plan runs on `Target.ofHosts` (second review R2-3). -/
theorem lazy_target_differs :
    action (Tlazy Hstdio) (.apply false)
      (some (.ok (sp (some 0) none (some 3) none)))
      (some (.ok (sp (some 0) none (some 4) none))) = .none := by
  decide +kernel

/-- Wrong: counts a name both sides hold but define differently as disjoint (before D21). -/
def contribOld : Option Rel → Bool → Bool × Bool × Bool
  | some .differs, _ => (true, true, false)
  | some .inexpressible, present => (true, present, false)
  | x, present => contrib x present

def exitOld (es : List (Option Rel × Bool)) : Nat :=
  let cs := es.map (fun e => contribOld e.1 e.2)
  let a := cs.any (·.1)
  let b := cs.any (·.2.1)
  let s := cs.any (·.2.2)
  if !a && !b then 0 else if !a then 1 else if !b then 3 else if s then 4 else 5

def exitOldPlanner : Planner := { model with code := exitOld }

theorem exitOld_excluded : ¬ PlanSpec exitOldPlanner := by
  intro h
  have := (example_exit_codes h).2.2.2.2.2.2.2.1
  revert this
  decide

end Plan
