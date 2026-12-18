/-!
# Template: values as parts, their normal form, and what a host field can carry

A value in the IR is a template of parts (decision D2), so `Bearer ${TOKEN}` translates between
reference syntaxes. This file fixes two things:

* the **normal form**: adjacent literals merged, no empty literal. Two values that mean the same
  are then equal, so `diff` never reports a difference that is only in how parts were split;
* **carrying** a value into one host field: each part is carried as itself, carried changed
  (D13: a reference without its default; D14: `${userHome}` as `${HOME}`), or not at all, and a
  literal the field would expand and cannot escape is not carried (I5). A value is carried only
  if all its parts are (T7).

How each host spells references (`${X}`, `{env:X}`, `${env:X}`, escapes) is a per-host fact held
in the host-facts companion (decision D8). It enters here only as the abstract `Syntax` and as a
printer and parser pair that each codec must provide and test (`SyntaxLaw`).

Literal text is `List Char` here; the Python type is `str`.
-/

namespace Template

/-! ## Parts and values -/

abbrev Text := List Char

/-- The directories a reference can name (decision D10). -/
inductive Dir where
  | project | home
  deriving DecidableEq, Repr

/-- One part of a template (D2, D10). -/
inductive Part where
  | lit (text : Text)
  | env (var : Text) (default : Option Text)
  | dir (d : Dir)
  | host (host : Text) (expr : Text)
  deriving DecidableEq, Repr

abbrev Value := List Part

/-! ## Meaning and normal form -/

/-- What a value means: its literal characters one by one, and its references. -/
inductive Atom where
  | ch (c : Char)
  | env (var : Text) (default : Option Text)
  | dir (d : Dir)
  | host (host : Text) (expr : Text)
  deriving DecidableEq, Repr

def Part.atoms : Part → List Atom
  | .lit t => t.map Atom.ch
  | .env v d => [.env v d]
  | .dir d => [.dir d]
  | .host h e => [.host h e]

/-- Two values mean the same when their atoms are equal (line T1). -/
def sem (v : Value) : List Atom := v.flatMap Part.atoms

def Part.isLit : Part → Bool
  | .lit _ => true
  | _ => false

/-- Normal form (line T2): no empty literal, no two adjacent literals. -/
def normal : Value → Bool
  | [] => true
  | [p] => p != .lit []
  | p :: q :: rest => p != .lit [] && !(p.isLit && q.isLit) && normal (q :: rest)

/-! ## What a host field can carry -/

/-- What one field of one host can carry (a per-host fact, abstract here). -/
structure Syntax where
  /-- The field expands environment references. -/
  env : Bool
  /-- ... with a default value. -/
  envDefault : Bool
  /-- The field has a variable for this directory. -/
  dirVar : Dir → Bool
  /-- The field carries this reference of the host's own kind (`${input:id}`, `{file:path}`),
  given the kind and its expression text. -/
  hostRefs : Text → Text → Bool
  /-- The field can print this variable name inside a reference (I5, T7). -/
  varOK : Text → Bool
  /-- The field can print this text as a reference's default (D13, I5). -/
  defaultOK : Text → Bool
  /-- Literal text survives the field unchanged: it contains nothing the field would expand,
  or the field can escape it (I5). -/
  litOK : Text → Bool

/-- The variable `${userHome}` becomes on a host without a directory variable (D14). -/
def homeVar : Text := ['H', 'O', 'M', 'E']

/-- How each part is carried (decisions D13, D14), over the part case type (lines T5, T6). -/
def carryPart (σ : Syntax) : Part → Option Part
  | .lit t => some (.lit t)
  | .env v d =>
    if σ.env && σ.varOK v then some (.env v (if σ.envDefault then d.filter σ.defaultOK else none))
    else none
  | .dir d =>
    if σ.dirVar d then some (.dir d)
    else match d with
      | .home => if σ.env && σ.varOK homeVar then some (.env homeVar none) else none
      | .project => none
  | .host h e => if σ.hostRefs h e then some (.host h e) else none

/-- Carry every part, or nothing (line T7). -/
def carryAll (σ : Syntax) : Value → Option Value
  | [] => some []
  | p :: v =>
    match carryPart σ p, carryAll σ v with
    | some q, some qs => some (q :: qs)
    | _, _ => none

/-- Every literal of the value survives the field (I5, line T4). -/
def litsOK (σ : Syntax) (v : Value) : Bool :=
  v.all fun p => match p with
    | .lit t => σ.litOK t
    | _ => true

/-! ## The spec -/

/-- A candidate: a normaliser and a carrier. -/
structure Impl where
  norm : Value → Value
  carry : Syntax → Value → Option Value

/-- What is required of a candidate. -/
structure TemplateSpec (i : Impl) : Prop where
  /-- The result of normalising is normal (line T2). -/
  norm_normal : ∀ v, normal (i.norm v) = true
  /-- Normalising keeps the meaning (line T1). -/
  norm_sem : ∀ v, sem (i.norm v) = sem v
  /-- A value is not carried exactly when a part is not, or a literal would not survive (lines
  T4, T7). -/
  carry_none : ∀ σ v, i.carry σ v = none ↔
    carryAll σ v = none ∨ ∃ ps, carryAll σ v = some ps ∧ litsOK σ (i.norm ps) = false
  /-- A carried value is the normal form of its carried parts (line T3). -/
  carry_some : ∀ σ v w, i.carry σ v = some w →
    ∃ ps, carryAll σ v = some ps ∧ w = i.norm ps

/-! ## The model -/

/-- Put a part in front of a normal value, keeping it normal. -/
def push : Part → Value → Value
  | .lit [], v => v
  | .lit t, .lit u :: rest => .lit (t ++ u) :: rest
  | p, v => p :: v

def norm : Value → Value := List.foldr push []

def carry (σ : Syntax) (v : Value) : Option Value :=
  match carryAll σ v with
  | none => none
  | some ps => if litsOK σ (norm ps) then some (norm ps) else none

def model : Impl := ⟨norm, carry⟩

/-! ## Lemmas on normal form -/

theorem normal_cons_cons (p q : Part) (rest : Value) :
    normal (p :: q :: rest) = (p != .lit [] && !(p.isLit && q.isLit) && normal (q :: rest)) := rfl

theorem normal_tail {p : Part} {v : Value} (h : normal (p :: v) = true) : normal v = true := by
  cases v with
  | nil => rfl
  | cons q rest =>
    simp only [normal_cons_cons, Bool.and_eq_true] at h
    exact h.2

theorem normal_head {p : Part} {v : Value} (h : normal (p :: v) = true) : p ≠ .lit [] := by
  cases v with
  | nil => simpa [normal] using h
  | cons q rest =>
    simp only [normal_cons_cons, Bool.and_eq_true, bne_iff_ne] at h
    exact h.1.1

theorem push_normal (p : Part) (v : Value) (hv : normal v = true) : normal (push p v) = true := by
  cases p with
  | lit t =>
    cases t with
    | nil => simpa [push] using hv
    | cons c t =>
      cases v with
      | nil => simp [push, normal]
      | cons q rest =>
        cases q with
        | lit u =>
          have hu := normal_head hv
          cases rest with
          | nil => simp [push, normal]
          | cons r rest =>
            simp only [push]
            simp only [normal_cons_cons, Bool.and_eq_true] at hv ⊢
            refine ⟨⟨by simp, ?_⟩, hv.2⟩
            simpa [Part.isLit] using hv.1.2
        | env _ _ => simp_all [push, normal_cons_cons, Part.isLit]
        | dir _ => simp_all [push, normal_cons_cons, Part.isLit]
        | host _ _ => simp_all [push, normal_cons_cons, Part.isLit]
  | env _ _ =>
    cases v with
    | nil => simp [push, normal]
    | cons q rest => simp_all [push, normal_cons_cons, Part.isLit]
  | dir _ =>
    cases v with
    | nil => simp [push, normal]
    | cons q rest => simp_all [push, normal_cons_cons, Part.isLit]
  | host _ _ =>
    cases v with
    | nil => simp [push, normal]
    | cons q rest => simp_all [push, normal_cons_cons, Part.isLit]

theorem push_sem (p : Part) (v : Value) : sem (push p v) = p.atoms ++ sem v := by
  unfold push
  split <;> simp_all [sem, Part.atoms]

theorem norm_cons (p : Part) (v : Value) : norm (p :: v) = push p (norm v) := rfl

theorem norm_normal (v : Value) : normal (norm v) = true := by
  induction v with
  | nil => rfl
  | cons p v ih => rw [norm_cons]; exact push_normal p (norm v) ih

theorem norm_sem (v : Value) : sem (norm v) = sem v := by
  induction v with
  | nil => rfl
  | cons p v ih =>
    rw [norm_cons, push_sem, ih]
    simp [sem]

/-! ## Uniqueness of the normal form -/

/-- A list of atoms does not start with a character. -/
def noLeadCh : List Atom → Prop
  | .ch _ :: _ => False
  | _ => True

theorem chars_split {xs ys : Text} {A B : List Atom} (hA : noLeadCh A) (hB : noLeadCh B)
    (h : xs.map Atom.ch ++ A = ys.map Atom.ch ++ B) : xs = ys ∧ A = B := by
  induction xs generalizing ys with
  | nil =>
    cases ys with
    | nil => simpa using h
    | cons y ys =>
      simp only [List.map_nil, List.nil_append, List.map_cons, List.cons_append] at h
      subst h
      exact absurd hA (by simp [noLeadCh])
  | cons x xs ih =>
    cases ys with
    | nil =>
      simp only [List.map_cons, List.cons_append, List.map_nil, List.nil_append] at h
      subst h
      exact absurd hB (by simp [noLeadCh])
    | cons y ys =>
      simp only [List.map_cons, List.cons_append, List.cons.injEq, Atom.ch.injEq] at h
      obtain ⟨rfl, h⟩ := h
      obtain ⟨h1, h2⟩ := ih h
      exact ⟨by rw [h1], h2⟩

/-- The tail of a normal value whose head is a literal does not start with a character. -/
theorem noLeadCh_after_lit {t : Text} {v : Value} (h : normal (.lit t :: v) = true) :
    noLeadCh (sem v) := by
  cases v with
  | nil => simp [sem, noLeadCh]
  | cons q rest =>
    cases q with
    | lit u => simp [normal_cons_cons, Part.isLit] at h
    | env _ _ => simp [sem, Part.atoms, noLeadCh]
    | dir _ => simp [sem, Part.atoms, noLeadCh]
    | host _ _ => simp [sem, Part.atoms, noLeadCh]

theorem sem_nil_iff {v : Value} (hv : normal v = true) : sem v = [] ↔ v = [] := by
  constructor
  · intro h
    cases v with
    | nil => rfl
    | cons p rest =>
      have hp := normal_head hv
      cases p with
      | lit t =>
        cases t with
        | nil => exact absurd rfl hp
        | cons c t => simp [sem, Part.atoms] at h
      | env _ _ => simp [sem, Part.atoms] at h
      | dir _ => simp [sem, Part.atoms] at h
      | host _ _ => simp [sem, Part.atoms] at h
  · intro h; subst h; rfl

/-- In a normal value, a leading literal is not empty, so it starts with a character. -/
theorem lead_lit_ne {t : Text} {v : Value} (h : normal (.lit t :: v) = true) : t ≠ [] := by
  intro e; subst e; exact normal_head h rfl

/-- Two normal values that mean the same are equal (line T1b). -/
theorem normal_unique : ∀ (a b : Value), normal a = true → normal b = true → sem a = sem b → a = b
  | [], b, _, hb, h => ((sem_nil_iff hb).mp h.symm).symm
  | p :: ra, [], ha, _, h => (sem_nil_iff ha).mp h
  | p :: ra, q :: rb, ha, hb, h => by
    have ihra := normal_tail ha
    have ihrb := normal_tail hb
    have hsem : p.atoms ++ sem ra = q.atoms ++ sem rb := by simpa [sem] using h
    cases p with
    | lit t =>
      have ht := lead_lit_ne ha
      cases q with
      | lit u =>
        have hs' : t.map Atom.ch ++ sem ra = u.map Atom.ch ++ sem rb := by
          simpa [Part.atoms] using hsem
        have ⟨h1, h2⟩ := chars_split (xs := t) (ys := u) (noLeadCh_after_lit ha)
          (noLeadCh_after_lit hb) hs'
        rw [h1, normal_unique ra rb ihra ihrb h2]
      | env _ _ =>
        cases t with
        | nil => exact absurd rfl ht
        | cons c t => simp [Part.atoms] at hsem
      | dir _ =>
        cases t with
        | nil => exact absurd rfl ht
        | cons c t => simp [Part.atoms] at hsem
      | host _ _ =>
        cases t with
        | nil => exact absurd rfl ht
        | cons c t => simp [Part.atoms] at hsem
    | env v d =>
      cases q with
      | lit u =>
        have hu := lead_lit_ne hb
        cases u with
        | nil => exact absurd rfl hu
        | cons c u => simp [Part.atoms] at hsem
      | env v' d' =>
        simp only [Part.atoms, List.cons_append, List.nil_append, List.cons.injEq,
          Atom.env.injEq] at hsem
        obtain ⟨⟨rfl, rfl⟩, h2⟩ := hsem
        rw [normal_unique ra rb ihra ihrb h2]
      | dir _ => simp [Part.atoms] at hsem
      | host _ _ => simp [Part.atoms] at hsem
    | dir d =>
      cases q with
      | lit u =>
        have hu := lead_lit_ne hb
        cases u with
        | nil => exact absurd rfl hu
        | cons c u => simp [Part.atoms] at hsem
      | env _ _ => simp [Part.atoms] at hsem
      | dir d' =>
        simp only [Part.atoms, List.cons_append, List.nil_append, List.cons.injEq,
          Atom.dir.injEq] at hsem
        obtain ⟨rfl, h2⟩ := hsem
        rw [normal_unique ra rb ihra ihrb h2]
      | host _ _ => simp [Part.atoms] at hsem
    | host x e =>
      cases q with
      | lit u =>
        have hu := lead_lit_ne hb
        cases u with
        | nil => exact absurd rfl hu
        | cons c u => simp [Part.atoms] at hsem
      | env _ _ => simp [Part.atoms] at hsem
      | dir _ => simp [Part.atoms] at hsem
      | host x' e' =>
        simp only [Part.atoms, List.cons_append, List.nil_append, List.cons.injEq,
          Atom.host.injEq] at hsem
        obtain ⟨⟨rfl, rfl⟩, h2⟩ := hsem
        rw [normal_unique ra rb ihra ihrb h2]

/-- A normal value is its own normal form. -/
theorem norm_of_normal {v : Value} (hv : normal v = true) : norm v = v :=
  normal_unique _ _ (norm_normal v) hv (norm_sem v)

/-! ## Lemmas on carrying -/

theorem carryAll_none_iff (σ : Syntax) :
    ∀ v, carryAll σ v = none ↔ ∃ p ∈ v, carryPart σ p = none
  | [] => by simp [carryAll]
  | p :: v => by
    have ih := carryAll_none_iff σ v
    simp only [carryAll, List.mem_cons, exists_eq_or_imp]
    cases hp : carryPart σ p <;> cases hv : carryAll σ v <;> simp_all

/-- What a carried part becomes is carried as itself. -/
theorem carryPart_stable (σ : Syntax) (p q : Part) (h : carryPart σ p = some q) :
    carryPart σ q = some q := by
  cases p with
  | lit t => simp only [carryPart, Option.some.injEq] at h; subst h; rfl
  | env v d =>
    simp only [carryPart] at h
    split at h
    · rename_i he
      simp only [Option.some.injEq] at h; subst h
      simp only [carryPart, he, ite_true]
      cases hd : σ.envDefault
      · simp
      · cases d with
        | none => simp
        | some x => cases hx : σ.defaultOK x <;> simp [Option.filter, hx]
    · simp at h
  | dir d =>
    simp only [carryPart] at h
    split at h
    · rename_i hd; simp only [Option.some.injEq] at h; subst h; simp [carryPart, hd]
    · cases d with
      | home =>
        simp only at h
        split at h
        · rename_i he; simp only [Option.some.injEq] at h; subst h; simp [carryPart, he]
        · simp at h
      | project => simp at h
  | host x e =>
    simp only [carryPart] at h
    split at h
    · rename_i hh; simp only [Option.some.injEq] at h; subst h; simp [carryPart, hh]
    · simp at h

theorem carryAll_mem (σ : Syntax) :
    ∀ (v ps : Value), carryAll σ v = some ps → ∀ q ∈ ps, carryPart σ q = some q
  | [], ps, h => by simp [carryAll] at h; subst h; simp
  | p :: v, ps, h => by
    simp only [carryAll] at h
    cases hp : carryPart σ p with
    | none => simp [hp] at h
    | some q =>
      cases hv : carryAll σ v with
      | none => simp [hp, hv] at h
      | some qs =>
        simp only [hp, hv, Option.some.injEq] at h
        subst h
        intro r hr
        simp only [List.mem_cons] at hr
        rcases hr with rfl | hr
        · exact carryPart_stable σ p r hp
        · exact carryAll_mem σ v qs hv r hr

theorem carryAll_of_fixed (σ : Syntax) :
    ∀ (v : Value), (∀ q ∈ v, carryPart σ q = some q) → carryAll σ v = some v
  | [], _ => rfl
  | p :: v, h => by
    simp only [carryAll, h p (by simp), carryAll_of_fixed σ v (fun q hq => h q (by simp [hq]))]

theorem push_parts (x : Part) (v : Value) :
    ∀ p ∈ push x v, p.isLit = true ∨ p = x ∨ p ∈ v := by
  intro p hp
  unfold push at hp
  split at hp
  · exact Or.inr (Or.inr hp)
  · simp only [List.mem_cons] at hp
    rcases hp with rfl | hp
    · exact Or.inl rfl
    · exact Or.inr (Or.inr (by simp [hp]))
  · simp only [List.mem_cons] at hp
    rcases hp with rfl | hp
    · exact Or.inr (Or.inl rfl)
    · exact Or.inr (Or.inr hp)

/-- Every part of a normal form is a literal or a part of the input. -/
theorem norm_parts : ∀ (v : Value), ∀ p ∈ norm v, p.isLit = true ∨ p ∈ v
  | [], p, hp => by simp [norm] at hp
  | x :: v, p, hp => by
    rw [norm_cons] at hp
    rcases push_parts x (norm v) p hp with h | h | h
    · exact Or.inl h
    · exact Or.inr (by simp [h])
    · rcases norm_parts v p h with h' | h'
      · exact Or.inl h'
      · exact Or.inr (by simp [h'])

/-! ## Existence -/

theorem carry_none_iff (σ : Syntax) (v : Value) : carry σ v = none ↔
    carryAll σ v = none ∨ ∃ ps, carryAll σ v = some ps ∧ litsOK σ (norm ps) = false := by
  unfold carry
  cases hm : carryAll σ v with
  | none => simp
  | some ps => cases hl : litsOK σ (norm ps) <;> simp

/-- Existence (line T8). -/
theorem template_exists : TemplateSpec model where
  norm_normal := norm_normal
  norm_sem := norm_sem
  carry_none := carry_none_iff
  carry_some := by
    intro σ v w h
    simp only [model, carry] at h
    split at h
    · simp at h
    · rename_i ps hm
      split at h
      · simp only [Option.some.injEq] at h
        exact ⟨ps, hm, h.symm⟩
      · simp at h

/-! ## Uniqueness -/

/-- A candidate's normaliser is the model's. -/
theorem norm_determined {i : Impl} (hi : TemplateSpec i) (v : Value) : i.norm v = norm v :=
  normal_unique _ _ (hi.norm_normal v) (norm_normal v) (by rw [hi.norm_sem, norm_sem])

/-- A candidate's carrier is the model's. -/
theorem carry_determined {i : Impl} (hi : TemplateSpec i) (σ : Syntax) (v : Value) :
    i.carry σ v = carry σ v := by
  have hn := norm_determined hi
  cases h1 : i.carry σ v with
  | none =>
    have h := (hi.carry_none σ v).mp h1
    simp only [hn] at h
    exact ((carry_none_iff σ v).mpr h).symm
  | some w =>
    obtain ⟨ps, hp, rfl⟩ := hi.carry_some σ v w h1
    have hnn : ¬ (carryAll σ v = none ∨ ∃ qs, carryAll σ v = some qs ∧ litsOK σ (i.norm qs) = false) := by
      rw [← hi.carry_none σ v, h1]; simp
    have hl : litsOK σ (norm ps) = true := by
      cases hl : litsOK σ (norm ps) with
      | true => rfl
      | false => exact absurd (Or.inr ⟨ps, hp, by rw [hn]; exact hl⟩) hnn
    simp [carry, hp, hl, hn]

/-- Uniqueness (line T9): two candidates normalise and carry every value alike. -/
theorem template_unique {i j : Impl} (hi : TemplateSpec i) (hj : TemplateSpec j) :
    (∀ v, i.norm v = j.norm v) ∧ (∀ σ v, i.carry σ v = j.carry σ v) :=
  ⟨fun v => by rw [norm_determined hi, norm_determined hj],
   fun σ v => by rw [carry_determined hi, carry_determined hj]⟩

/-! ## Consequences, proved from the spec for any candidate -/

/-- Values that mean the same are equal after normalising, so a diff never reports a split of
literals as a change (line T1c). -/
theorem same_meaning_same_value {i : Impl} (hi : TemplateSpec i) (a b : Value) :
    sem a = sem b ↔ i.norm a = i.norm b := by
  constructor
  · intro h
    exact normal_unique _ _ (hi.norm_normal a) (hi.norm_normal b)
      (by rw [hi.norm_sem, hi.norm_sem, h])
  · intro h
    rw [← hi.norm_sem a, ← hi.norm_sem b, h]

/-- Carrying is a projection: a carried value is carried as itself (line T10). This is the
stability the projection law assumes of every host (projection line P17), proved here for
value-typed concepts. -/
theorem carry_stable {i : Impl} (hi : TemplateSpec i) (σ : Syntax) (v w : Value)
    (h : i.carry σ v = some w) : i.carry σ w = some w := by
  rw [carry_determined hi] at h ⊢
  obtain ⟨ps, hp, hw⟩ := template_exists.carry_some σ v _ h
  simp only [model] at hw
  subst hw
  have hl : litsOK σ (norm ps) = true := by
    simp only [carry, hp] at h
    split at h
    · assumption
    · simp at h
  have hfix : ∀ q ∈ norm ps, carryPart σ q = some q := by
    intro q hq
    rcases norm_parts ps q hq with hlit | hmem
    · cases q with
      | lit t => rfl
      | _ => simp [Part.isLit] at hlit
    · exact carryAll_mem σ v ps hp q hmem
  simp only [carry, carryAll_of_fixed σ (norm ps) hfix, norm_of_normal (norm_normal ps), hl,
    ite_true]

/-! ## Examples from the request (gate G3) -/

/-- `${` as text. -/
def opener : Text := ['$', '{']

/-- A literal check for a field that expands `${…}` and has no escape. -/
def hasInfix (pat : Text) : Text → Bool
  | [] => pat.isEmpty
  | c :: t => pat.isPrefixOf (c :: t) || hasInfix pat t

def noOpener (t : Text) : Bool := !(hasInfix opener t)

/-- A variable name made of letters, digits and `_`, as the `${VAR}` syntaxes accept. -/
def isIdent (v : Text) : Bool := !v.isEmpty && v.all (fun c => c.isAlphanum || c == '_')

/-- A field like a VS Code header: env references without defaults, `${userHome}` and
`${workspaceFolder}`, no escape. -/
def vsHeader : Syntax where
  env := true
  envDefault := false
  dirVar := fun _ => true
  hostRefs := fun _ _ => false
  varOK := isIdent
  defaultOK := fun _ => false
  litOK := noOpener

/-- A field like Claude Code `args`: `${VAR}` and `${VAR:-default}`, no directory variable, no
escape. A default ends at the first `}`, so a default containing `}` cannot be printed. -/
def ccArgs : Syntax where
  env := true
  envDefault := true
  dirVar := fun _ => false
  hostRefs := fun _ _ => false
  varOK := isIdent
  defaultOK := fun d => !d.contains '}'
  litOK := noOpener

/-- A field like Codex `args`: no references at all; any literal is fine. -/
def codexArgs : Syntax where
  env := false
  envDefault := false
  dirVar := fun _ => false
  hostRefs := fun _ _ => false
  varOK := fun _ => false
  defaultOK := fun _ => false
  litOK := fun _ => true

def tok : Text := ['T']
def dev : Text := ['d']
def bearer : Value := [.lit ['B', ' '], .env tok (some dev)]

/-- D13: on a field without defaults, `B ${T:-d}` is carried as `B ${T}`. -/
theorem example_default_dropped {i : Impl} (hi : TemplateSpec i) :
    i.carry vsHeader bearer = some [.lit ['B', ' '], .env tok none] := by
  rw [carry_determined hi]; decide +kernel

/-- D13: where defaults exist, the default is kept. -/
theorem example_default_kept {i : Impl} (hi : TemplateSpec i) :
    i.carry ccArgs bearer = some bearer := by
  rw [carry_determined hi]; decide +kernel

/-- D14: `${userHome}/d` goes to Claude Code as `${HOME}/d`. -/
theorem example_home {i : Impl} (hi : TemplateSpec i) :
    i.carry ccArgs [.dir .home, .lit ['/', 'd']] = some [.env homeVar none, .lit ['/', 'd']] := by
  rw [carry_determined hi]; decide +kernel

/-- D14: `${userHome}` is not carried where there are no env references. -/
theorem example_home_dropped {i : Impl} (hi : TemplateSpec i) :
    i.carry codexArgs [.dir .home] = none := by
  rw [carry_determined hi]; decide +kernel

/-- D14: `${workspaceFolder}` is not carried to a host without a directory variable. -/
theorem example_project_dropped {i : Impl} (hi : TemplateSpec i) :
    i.carry ccArgs [.dir .project, .lit ['/', 's']] = none := by
  rw [carry_determined hi]; decide +kernel

/-- I5: a literal `${X}` is not carried to a field that would expand it and cannot escape it. -/
theorem example_literal_not_carried {i : Impl} (hi : TemplateSpec i) :
    i.carry ccArgs [.lit ['a', '$', '{', 'X', '}']] = none := by
  rw [carry_determined hi]; decide +kernel

/-- Lits split across parts are merged before the literal check, so a split `$` `{X}` is caught
like `${X}` (line T4b). -/
theorem example_split_literal_not_carried {i : Impl} (hi : TemplateSpec i) :
    i.carry ccArgs [.lit ['$'], .lit ['{', 'X', '}']] = none := by
  rw [carry_determined hi]; decide +kernel

/-! ## Non-witnesses -/

/-- Wrong: pins `${userHome}` to an absolute path (the option D14 rejected). -/
def pinHome (σ : Syntax) (p : Part) : Option Part :=
  match p with
  | .dir .home => if σ.dirVar .home then some (.dir .home) else some (.lit ['/', 'h'])
  | p => carryPart σ p

def pinHomeAll (σ : Syntax) : Value → Option Value
  | [] => some []
  | p :: v =>
    match pinHome σ p, pinHomeAll σ v with
    | some q, some qs => some (q :: qs)
    | _, _ => none

def pinHomeImpl : Impl := ⟨norm, fun σ v => (pinHomeAll σ v).map norm⟩

theorem pinHome_excluded : ¬ TemplateSpec pinHomeImpl := by
  intro h
  have := example_home_dropped h
  revert this
  decide +kernel

/-- Wrong: writes literals as they are, whatever the field would expand (the I5 hole). -/
def noLitCheckImpl : Impl := ⟨norm, fun σ v => (carryAll σ v).map norm⟩

theorem noLitCheck_excluded : ¬ TemplateSpec noLitCheckImpl := by
  intro h
  have := example_literal_not_carried h
  revert this
  decide +kernel

/-- Wrong: checks each literal part before merging, so a split `$` `{X}` slips through. -/
def checkBeforeMergeImpl : Impl :=
  ⟨norm, fun σ v => match carryAll σ v with
    | none => none
    | some ps => if litsOK σ ps then some (norm ps) else none⟩

theorem checkBeforeMerge_excluded : ¬ TemplateSpec checkBeforeMergeImpl := by
  intro h
  have := example_split_literal_not_carried h
  revert this
  decide +kernel

/-- Wrong: does not merge adjacent literals, so `a` `b` and `ab` differ and diff reports noise. -/
def noMergeImpl : Impl := ⟨fun v => v.filter (· != .lit []), carry⟩

theorem noMerge_excluded : ¬ TemplateSpec noMergeImpl := by
  intro h
  have := h.norm_normal [.lit ['a'], .lit ['b']]
  revert this
  decide +kernel

/-! ## The field law, given a per-host printer and parser -/

/-- What each codec provides for one field: a printer and a parser that read back every value
the field carries, and a parser that only ever returns a value the field carries (line T17: a
decoded entry is one the host carries, cornerstone 1's P6). A per-host obligation, tested per host
against real-shaped files, not proved here (decision D8, assumption A3). What the parser reads from
text Hatch never printed is otherwise free (decision F1): how a host reads its own hand-written
text is a per-host fact. Printed text is `Text`, standing for `str`. -/
structure SyntaxLaw (σ : Syntax) (print : Value → Text) (parse : Text → Option Value) :
    Prop where
  read_back : ∀ v w, carry σ v = some w → parse (print w) = some w
  parse_carried : ∀ s v, parse s = some v → carry σ v = some v

/-- A parser restricted to what the field carries: anything else is refused. -/
def checked (σ : Syntax) (parse : Text → Option Value) (s : Text) : Option Value :=
  match parse s with
  | some v => if carry σ v = some v then some v else none
  | none => none

/-- Reading back every carried value is the hard part; restricting the parser then gives the law. -/
theorem law_of_read_back {σ : Syntax} {print : Value → Text} {parse : Text → Option Value}
    (h : ∀ v w, carry σ v = some w → parse (print w) = some w) :
    SyntaxLaw σ print (checked σ parse) where
  read_back := by
    intro v w hv
    have hw : carry σ w = some w := carry_stable template_exists σ v w hv
    simp [checked, h v w hv, hw]
  parse_carried := by
    intro s v hs
    unfold checked at hs
    split at hs
    · split at hs
      · next hc => simp only [Option.some.injEq] at hs; subst hs; exact hc
      · simp at hs
    · simp at hs

/-- With such a pair, writing a value to the field and reading it back gives what the field
carries (line T11): the projection law of cornerstone 1, at the level of one value. -/
theorem field_law {σ : Syntax} {print : Value → Text} {parse : Text → Option Value}
    (hl : SyntaxLaw σ print parse) (v : Value) :
    (carry σ v).bind (fun w => parse (print w)) = carry σ v := by
  cases h : carry σ v with
  | none => rfl
  | some w => exact hl.read_back v w h

/-! ### An instance of the obligation: a field without references (Codex `args`) -/

def litPrint : Value → Text
  | [.lit t] => t
  | _ => []

def litParse (s : Text) : Option Value :=
  match s with
  | [] => some []
  | s => some [.lit s]

theorem normal_all_lit : ∀ (w : Value), normal w = true → (∀ p ∈ w, p.isLit = true) →
    w = [] ∨ ∃ t, t ≠ [] ∧ w = [.lit t]
  | [], _, _ => Or.inl rfl
  | [p], hn, hl => by
    have hp := normal_head hn
    cases p with
    | lit t => exact Or.inr ⟨t, fun e => hp (by rw [e]), rfl⟩
    | _ => simp [Part.isLit] at hl
  | p :: q :: r, hn, hl => by
    simp only [normal_cons_cons, Bool.and_eq_true, Bool.not_eq_true'] at hn
    have h1 := hl p (by simp)
    have h2 := hl q (by simp)
    simp [h1, h2] at hn

theorem codexArgs_lits (v ps : Value) (h : carryAll codexArgs v = some ps) :
    ∀ q ∈ ps, q.isLit = true := by
  intro q hq
  have := carryAll_mem codexArgs v ps h q hq
  cases q with
  | lit t => rfl
  | env _ _ => simp [carryPart, codexArgs] at this
  | dir d => cases d <;> simp [carryPart, codexArgs] at this
  | host _ _ => simp [carryPart, codexArgs] at this

/-- The assumption A3 has an instance: on a field without references, printing the literal and
reading it back as one literal reads back every carried value. -/
theorem codexArgs_law : SyntaxLaw codexArgs litPrint (checked codexArgs litParse) :=
  law_of_read_back (by
    intro v w h
    obtain ⟨ps, hp, hw⟩ := template_exists.carry_some codexArgs v w h
    simp only [model] at hw
    subst hw
    have hl : ∀ p ∈ norm ps, p.isLit = true := by
      intro p hpm
      rcases norm_parts ps p hpm with h' | h'
      · exact h'
      · exact codexArgs_lits v ps hp p h'
    rcases normal_all_lit (norm ps) (norm_normal ps) hl with he | ⟨t, ht, he⟩
    · rw [he]; rfl
    · rw [he]
      cases t with
      | nil => exact absurd rfl ht
      | cons c t => rfl)

/-! ## Text inside a reference (lines T16, T16b) -/

/-- D13 with I5: a default the field cannot print (here one containing `}`) is dropped, and the
reference is kept. -/
theorem example_unprintable_default_dropped {i : Impl} (hi : TemplateSpec i) :
    i.carry ccArgs [.env tok (some ['a', '}', 'b'])] = some [.env tok none] := by
  rw [carry_determined hi]; decide +kernel

/-- T7 with I5: a variable name the field cannot print makes the value not carried. -/
theorem example_unprintable_var_not_carried {i : Impl} (hi : TemplateSpec i) :
    i.carry ccArgs [.env ['a', '}', '$'] none] = none := by
  rw [carry_determined hi]; decide +kernel

/-! ## A list-valued field: all or nothing (line T15, D15) -/

/-- Carry every value of a list field (`args`), or nothing. -/
def carryList (i : Impl) (σ : Syntax) : List Value → Option (List Value)
  | [] => some []
  | v :: vs =>
    match i.carry σ v, carryList i σ vs with
    | some w, some ws => some (w :: ws)
    | _, _ => none

/-- One value the field cannot carry makes the whole list not carried; since `args` is required,
the server is then Inexpressible (D15). -/
theorem carryList_none_iff (i : Impl) (σ : Syntax) :
    ∀ vs, carryList i σ vs = none ↔ ∃ v ∈ vs, i.carry σ v = none
  | [] => by simp [carryList]
  | v :: vs => by
    have ih := carryList_none_iff i σ vs
    simp only [carryList, List.mem_cons, exists_eq_or_imp]
    cases hv : i.carry σ v <;> cases hs : carryList i σ vs <;> simp_all

/-- The PI's case for D15: one argument with a reference, on Codex `args`, which has none. -/
theorem example_args_inexpressible {i : Impl} (hi : TemplateSpec i) :
    carryList i codexArgs [[.lit ['-', 'v']], [.env tok none]] = none := by
  rw [carryList_none_iff]
  refine ⟨[.env tok none], by simp, ?_⟩
  rw [carry_determined hi]; decide +kernel

/-! ### An instance of the obligation on a field with references

A field that expands `${VAR}` (no default, no directory variable), whose literals contain no `$`
and whose variable names are identifiers. Printing writes `${VAR}`; the parser reads literal text
up to `${`, then a name up to `}`. The proof shows assumption A3 can hold where references exist,
not only on a field without them (`codexArgs_law`). -/

def refArgs : Syntax where
  env := true
  envDefault := false
  dirVar := fun _ => false
  hostRefs := fun _ _ => false
  varOK := isIdent
  defaultOK := fun _ => false
  litOK := fun t => !t.contains '$'

def printPart : Part → Text
  | .lit t => t
  | .env v _ => '$' :: '{' :: (v ++ ['}'])
  | _ => []

def refPrint (v : Value) : Text := v.flatMap printPart

def flush (acc : Text) (out : Value) : Value := if acc = [] then out else .lit acc.reverse :: out

/-- `go none acc out s` reads literal text (`acc` reversed); `go (some u) acc out s` reads a
variable name (`u` reversed). `out` holds the parts read so far, reversed. -/
def go : Option Text → Text → Value → Text → Option Value
  | none, acc, out, [] => some (flush acc out).reverse
  | none, acc, out, '$' :: '{' :: rest => go (some []) [] (flush acc out) rest
  | none, acc, out, c :: rest => go none (c :: acc) out rest
  | some _, _, _, [] => none
  | some u, acc, out, '}' :: rest => go none acc (.env u.reverse none :: out) rest
  | some u, acc, out, c :: rest => go (some (c :: u)) acc out rest

def refParse (s : Text) : Option Value := go none [] [] s

theorem go_lit (acc : Text) (out : Value) :
    ∀ (t s : Text), t.contains '$' = false → go none acc out (t ++ s) = go none (t.reverse ++ acc) out s
  | [], _, _ => rfl
  | c :: t, s, h => by
    have hc : c ≠ '$' := by intro e; simp [e] at h
    have ht : t.contains '$' = false := by simp_all
    have step : go none acc out (c :: (t ++ s)) = go none (c :: acc) out (t ++ s) := by
      cases t with
      | nil =>
        cases s with
        | nil => simp [go]
        | cons d s => by_cases hd : d = '{' <;> simp [go, hc, hd]
      | cons d t => by_cases hd : d = '{' <;> simp [go, hc, hd]
    rw [List.cons_append, step, go_lit (c :: acc) out t s ht]
    simp

def isIdent' (v : Text) : Bool := v.all (fun c => c.isAlphanum || c == '_')

theorem isIdent'_of_isIdent {v : Text} (h : isIdent v = true) : isIdent' v = true := by
  simp only [isIdent, Bool.and_eq_true] at h; exact h.2

theorem go_var (acc : Text) (out : Value) :
    ∀ (u v s : Text), isIdent' v = true →
      go (some u) acc out (v ++ '}' :: s) = go none acc (.env (u.reverse ++ v) none :: out) s
  | u, [], s, _ => by simp [go]
  | u, c :: v, s, h => by
    have hc : c ≠ '}' := by
      intro e; simp [isIdent', e] at h
    have hv : isIdent' v = true := by simp_all [isIdent']
    simp only [List.cons_append]
    rw [show go (some u) acc out (c :: (v ++ '}' :: s)) = go (some (c :: u)) acc out (v ++ '}' :: s)
      by simp [go]]
    rw [go_var acc out (c :: u) v s hv]
    simp

/-- What a part of a value carried by `refArgs` looks like. -/
def refOK : Part → Prop
  | .lit t => t ≠ [] ∧ t.contains '$' = false
  | .env v d => isIdent' v = true ∧ d = none
  | _ => False

theorem go_all : ∀ (w : Value), normal w = true → (∀ p ∈ w, refOK p) →
    ∀ out, go none [] out (refPrint w) = some (out.reverse ++ w)
  | [], _, _, out => by simp [refPrint, go, flush]
  | .env v d :: w', hn, hok, out => by
    obtain ⟨hv, hd⟩ : refOK (.env v d) := hok _ (by simp)
    subst hd
    have ih := go_all w' (normal_tail hn) (fun p hp => hok p (by simp [hp])) (.env v none :: out)
    have e : refPrint (.env v none :: w') = '$' :: '{' :: (v ++ '}' :: refPrint w') := by
      simp [refPrint, printPart]
    rw [e]
    simp only [go, flush, ite_true]
    rw [go_var [] out [] v (refPrint w') hv]
    simpa using ih
  | [.lit t], _, hok, out => by
    obtain ⟨ht, hd⟩ : refOK (.lit t) := hok _ (by simp)
    have e : refPrint [.lit t] = t ++ [] := by simp [refPrint, printPart]
    rw [e, go_lit [] out t [] hd]
    have : t.reverse ≠ [] := by simpa using ht
    simp [go, flush, this]
  | .lit t :: .env v d :: w'', hn, hok, out => by
    obtain ⟨ht, hl⟩ : refOK (.lit t) := hok _ (by simp)
    obtain ⟨hv, hd⟩ : refOK (.env v d) := hok _ (by simp)
    subst hd
    have hn'' := normal_tail (normal_tail hn)
    have ih := go_all w'' hn'' (fun p hp => hok p (by simp [hp])) (.env v none :: .lit t :: out)
    have e : refPrint (.lit t :: .env v none :: w'') =
        t ++ ('$' :: '{' :: (v ++ '}' :: refPrint w'')) := by
      simp [refPrint, printPart]
    rw [e, go_lit [] out t _ hl]
    have hr : t.reverse ≠ [] := by simpa using ht
    simp only [List.append_nil, go, flush, hr, ite_false]
    rw [go_var [] _ [] v (refPrint w'') hv]
    simpa using ih
  | .lit _ :: .lit _ :: _, hn, _, _ => by simp [normal, Part.isLit] at hn
  | .lit _ :: .dir d :: _, _, hok, _ => (hok (.dir d) (by simp)).elim
  | .lit _ :: .host x e :: _, _, hok, _ => (hok (.host x e) (by simp)).elim
  | .dir d :: _, _, hok, _ => (hok (.dir d) (by simp)).elim
  | .host x e :: _, _, hok, _ => (hok (.host x e) (by simp)).elim

theorem normal_no_empty : ∀ (w : Value), normal w = true → ∀ p ∈ w, p ≠ .lit []
  | [], _, _, hp => by simp at hp
  | q :: v, hn, p, hp => by
    simp only [List.mem_cons] at hp
    rcases hp with rfl | hp
    · exact normal_head hn
    · exact normal_no_empty v (normal_tail hn) p hp

/-- Assumption A3 holds on a field with references: every value `refArgs` carries reads back. -/
theorem refArgs_law : SyntaxLaw refArgs refPrint (checked refArgs refParse) :=
  law_of_read_back (by
    intro v w h
    have hc := h
    obtain ⟨ps, hp, hw⟩ := template_exists.carry_some refArgs v w h
    simp only [model] at hw
    have hlits : litsOK refArgs w = true := by
      simp only [carry, hp] at hc
      split at hc
      · rename_i hl; simp only [Option.some.injEq] at hc; rw [← hc]; exact hl
      · simp at hc
    subst hw
    have hn := norm_normal ps
    have hok : ∀ q ∈ norm ps, refOK q := by
      intro q hq
      have hne := normal_no_empty _ hn q hq
      have hlq : ∀ t, q = .lit t → t.contains '$' = false := by
        intro t e
        subst e
        simp only [litsOK, List.all_eq_true] at hlits
        have := hlits _ hq
        simpa [refArgs] using this
      cases q with
      | lit t => exact ⟨fun e => hne (by rw [e]), hlq t rfl⟩
      | env x d =>
        rcases norm_parts ps _ hq with hi | hi
        · simp [Part.isLit] at hi
        · have hf := carryAll_mem refArgs v ps hp _ hi
          simp only [carryPart, refArgs, Bool.true_and] at hf
          by_cases hx : isIdent x = true
          · simp only [hx, ite_true, Option.some.injEq, Part.env.injEq] at hf
            exact ⟨isIdent'_of_isIdent hx, by simp at hf; exact hf.symm⟩
          · simp [hx] at hf
      | dir d =>
        rcases norm_parts ps _ hq with hi | hi
        · simp [Part.isLit] at hi
        · have hf := carryAll_mem refArgs v ps hp _ hi
          cases d <;> simp [carryPart, refArgs] at hf <;> split at hf <;> simp at hf
      | host x e =>
        rcases norm_parts ps _ hq with hi | hi
        · simp [Part.isLit] at hi
        · have hf := carryAll_mem refArgs v ps hp _ hi
          simp [carryPart, refArgs] at hf
    have := go_all (norm ps) hn hok []
    simpa [refParse] using this)

/-- The raw parser alone reads text the field does not carry (second review, T2-1): `${X:-d}` gives
a variable named `X:-d`. `checked` refuses it. -/
theorem refParse_raw_leaves_image :
    refParse ['$', '{', 'X', ':', '-', 'd', '}'] = some [.env ['X', ':', '-', 'd'] none] ∧
    checked refArgs refParse ['$', '{', 'X', ':', '-', 'd', '}'] = none := by
  constructor <;> decide +kernel

end Template
