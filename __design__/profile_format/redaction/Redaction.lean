import Projection

/-!
# Redaction: what `save` does with a literal secret (profile format v0, P4, P5)

`save` writes a host entry into a profile entry with the IR's merge (`Projection.put`, D18), or
with `--replace` copies it exactly. A profile is meant to hold references, not secrets (R01
invariant 8). The PI's decisions:

* P4: by default `save` refuses a literal secret it finds in the host entry. It names each one and
  writes nothing. `--redact` turns it into a reference; `--keep-secrets` stores the literal.
* P5: where the profile entry already holds a reference at that place, a plain `save` keeps the
  profile's reference and notes it; it refuses only on new secrets.

So save redacts the host entry against the profile entry, then writes it: `save = put ∘ redact`,
and `save --replace = redact` (lines R6, R23). This file states that rule as a spec over candidate
`save` functions, proves the model satisfies it and leaves nothing free, and proves that the lens
laws of the merge survive: saving twice is saving once, and saving right after an apply writes
nothing.

Which places hold secrets, what counts as a literal, and how a reference is named are per-key
facts (decision N9 of the report): they enter here as the abstract `Secrets`, as host syntaxes
enter the projection as the abstract `THost` (D8).
-/

namespace Redaction

open Projection

/-! ## Foundations -/

/-- What a save knows about secrets, for one server (line R1, decision RD1).
`secret c`: concept `c` is a place that holds secrets (an env key or header named like a
credential, an OAuth client secret). `lit v`: value `v` holds literal secret text, including the
default text of a reference (`${TOKEN:-sk-123}`), but not a `Bearer `/`Basic ` scheme alone.
`derive c v`: the value with its literal part replaced by a reference and any default dropped
(`Bearer abc` becomes `Bearer ${S_AUTHORIZATION}`). -/
structure Secrets (U : Universe) where
  secret : U.C → Bool
  lit : U.V → Bool
  derive : U.C → U.V → U.V
  /-- A derived value holds no literal secret. -/
  derive_ref : ∀ c v, lit (derive c v) = false
  /-- The transport is not a secret place. -/
  secret_tr : secret U.tr = false

/-- A host never makes a literal out of a value that holds none: it may keep a value, drop it,
or drop a reference's default, but it never resolves a reference (assumption RD2). -/
def NoNewLit {U : Universe} (S : Secrets U) (a : THost U) : Prop :=
  ∀ T c v w, a.carry T c v = some w → S.lit w = true → S.lit v = true

/-- The three ways to run `save`: plain, `--redact`, `--keep-secrets` (P4). The two flags are
exclusive, so a mode is one of three. `--replace` is a separate switch. -/
inductive Mode where
  | plain
  | redact
  | keep
  deriving DecidableEq, Repr

section Defs

variable {U : Universe} (S : Secrets U)

/-- The host entry holds a literal secret at `c` (line R2). -/
def hit (h : Spec U) (c : U.C) : Bool := S.secret c && (h c).any S.lit

/-- The profile entry holds a reference at `c`, so it sticks (P5, line R3). -/
def sticky (p : Spec U) (c : U.C) : Bool := (p c).any (fun w => !S.lit w)

/-- The host shows the profile's own value at `c`: the literal is already in the profile, put
there by an earlier `--keep-secrets` (line R4). Compared as the merge compares (`compat`). -/
def kept (a : THost U) (p h : Spec U) (c : U.C) : Bool :=
  decide ((p c).bind (a.carry (h U.tr) c) = h c)

/-- A new literal secret: in the host entry, neither stuck nor already in the profile (P4). -/
def finding (a : THost U) (p h : Spec U) (c : U.C) : Bool :=
  hit S h c && !sticky S p c && !kept a p h c

/-- The findings, in the universe's concept order, which is IR order (projection line P9).
Computed, never listed by hand. -/
def findings (a : THost U) (p h : Spec U) : List U.C := U.all.filter (finding S a p h)

/-- Plain save refuses when there is a finding (P4, line R5). -/
def refuses (m : Mode) (a : THost U) (p h : Spec U) : Bool :=
  decide (m = .plain) && !(findings S a p h).isEmpty

/-- The places where redaction changed the host entry: what the save notes (P5). -/
def changed (h r : Spec U) : List U.C := U.all.filter (fun c => decide (r c ≠ h c))

end Defs

/-- What save writes from the redacted host entry `r`: the merge into the profile entry, or with
`--replace` the entry itself (D18, decision RD5). -/
def write {U : Universe} (rep : Bool) (a : THost U) (p r : Spec U) : Spec U :=
  if rep then r else put a p r

/-- What `save` returns: a refusal naming the findings, or the new profile entry and the
places redaction changed. -/
inductive Outcome (U : Universe) where
  | refused (findings : List U.C)
  | saved (entry : Spec U) (notes : List U.C)

/-- A candidate `save`: for every universe and set of secret facts, a mode, the `--replace`
switch, the host, the profile entry and the host entry. -/
abbrev Cand := (U : Universe) → Secrets U → Mode → Bool → THost U → Spec U → Spec U → Outcome U

/-! ## The spec -/

/-- What is required of the redacted host entry `r`, place by place (lines R2–R4, R13). -/
structure Redacted {U : Universe} (S : Secrets U) (m : Mode) (a : THost U) (p h r : Spec U) :
    Prop where
  /-- No literal secret: the host's value is used. -/
  clean : ∀ c, hit S h c = false → r c = h c
  /-- The profile's reference sticks, in every mode (P5, decision RD4). -/
  stuck : ∀ c, hit S h c = true → sticky S p c = true → r c = p c
  /-- The literal is already in the profile: the host's value is used in every mode, and the
  merge keeps the profile's (decision RD3). -/
  known : ∀ c, hit S h c = true → sticky S p c = false → kept a p h c = true → r c = h c
  /-- `--redact`: a new literal becomes a reference (P4). -/
  redacted : ∀ c, finding S a p h c = true → m = .redact → r c = (h c).map (S.derive c)
  /-- `--keep-secrets`: a new literal is stored (P4). -/
  stored : ∀ c, finding S a p h c = true → m = .keep → r c = h c

/-- What is required of a candidate `save` for one universe and one set of secret facts. -/
structure SaveLaw (U : Universe) (S : Secrets U)
    (save : Mode → Bool → THost U → Spec U → Spec U → Outcome U) : Prop where
  /-- A plain save with a finding writes nothing and names every finding (P4, line R5). -/
  refused : ∀ m rep a p h, refuses S m a p h = true →
    save m rep a p h = .refused (findings S a p h)
  /-- Otherwise save writes the redacted host entry, merged or copied, and notes what
  redaction changed (P5, lines R6, R7, R23). -/
  saved : ∀ m rep a p h, refuses S m a p h = false →
    ∃ r, Redacted S m a p h r ∧ save m rep a p h = .saved (write rep a p r) (changed h r)

/-- The whole spec. -/
def RedactionSpec (cand : Cand) : Prop := ∀ U S, SaveLaw U S (cand U S)

/-! ## The model -/

section Model

variable {U : Universe} (S : Secrets U)

/-- Redact the host entry `h` against the profile entry `p`. -/
def redactModel (m : Mode) (a : THost U) (p h : Spec U) : Spec U := fun c =>
  if hit S h c then
    if sticky S p c then p c
    else if kept a p h c then h c
    else if m = .redact then (h c).map (S.derive c)
    else h c
  else h c

def modelSave (m : Mode) (rep : Bool) (a : THost U) (p h : Spec U) : Outcome U :=
  if refuses S m a p h then .refused (findings S a p h)
  else .saved (write rep a p (redactModel S m a p h)) (changed h (redactModel S m a p h))

end Model

def model : Cand := fun _ S => modelSave S

/-! ## Lemmas -/

section Lemmas

variable {U : Universe} (S : Secrets U)

theorem mem_findings {a : THost U} {p h : Spec U} {c : U.C} :
    c ∈ findings S a p h ↔ finding S a p h c = true := by
  simp [findings, List.mem_filter, U.complete c]

theorem refuses_of_finding {a : THost U} {p h : Spec U} {c : U.C}
    (hf : finding S a p h c = true) : refuses S .plain a p h = true := by
  have hm : c ∈ findings S a p h := (mem_findings S).mpr hf
  cases hl : findings S a p h with
  | nil => rw [hl] at hm; cases hm
  | cons _ _ => simp [refuses, hl]

theorem no_finding {m : Mode} {a : THost U} {p h : Spec U} (hnr : refuses S m a p h = false)
    (hm : m = .plain) (c : U.C) : finding S a p h c = false := by
  cases hf : finding S a p h c with
  | false => rfl
  | true => subst hm; rw [refuses_of_finding S hf] at hnr; cases hnr

theorem findings_nil {a : THost U} {p h : Spec U} (hf : ∀ c, finding S a p h c = false) :
    findings S a p h = [] := by
  unfold findings
  rw [List.filter_eq_nil_iff]
  intro c _
  simp [hf c]

theorem refuses_false {m : Mode} {a : THost U} {p h : Spec U}
    (hf : m = .plain → ∀ c, finding S a p h c = false) : refuses S m a p h = false := by
  by_cases hm : m = .plain
  · simp [refuses, findings_nil S (hf hm)]
  · simp [refuses, hm]

theorem hit_ne_tr {h : Spec U} {c : U.C} (hh : hit S h c = true) : c ≠ U.tr := by
  intro e; subst e; simp [hit, S.secret_tr] at hh

theorem hit_some {h : Spec U} {c : U.C} (hh : hit S h c = true) :
    ∃ v, h c = some v ∧ S.lit v = true := by
  simp only [hit, Bool.and_eq_true] at hh
  cases hc : h c with
  | none => rw [hc] at hh; simp at hh
  | some v => rw [hc] at hh; exact ⟨v, rfl, by simpa using hh.2⟩

theorem sticky_some {p : Spec U} {c : U.C} (hs : sticky S p c = true) : (p c).isSome := by
  simp only [sticky] at hs
  cases hp : p c with
  | none => rw [hp] at hs; simp at hs
  | some _ => rfl

theorem rm_tr (m : Mode) (a : THost U) (p h : Spec U) : redactModel S m a p h U.tr = h U.tr := by
  simp [redactModel, hit, S.secret_tr]

theorem rm_isSome (m : Mode) (a : THost U) (p h : Spec U) (c : U.C) :
    (redactModel S m a p h c).isSome = (h c).isSome := by
  unfold redactModel
  cases hh : hit S h c with
  | false => rfl
  | true =>
    obtain ⟨v, hv, _⟩ := hit_some S hh
    simp only [ite_true, hv]
    split
    · next hs => exact sticky_some S hs
    · split
      · rfl
      · split <;> rfl

theorem rm_wf (m : Mode) (a : THost U) (p h : Spec U) (hw : wf h) :
    wf (redactModel S m a p h) := by
  intro c hc
  rw [rm_tr]
  rw [rm_isSome] at hc
  exact hw c hc

/-- The redaction the model computes is the one the spec requires (line R7). -/
theorem rm_redacted {m : Mode} {a : THost U} {p h : Spec U} :
    Redacted S m a p h (redactModel S m a p h) where
  clean := by intro c hh; simp [redactModel, hh]
  stuck := by intro c hh hs; simp [redactModel, hh, hs]
  known := by intro c hh hs hk; simp [redactModel, hh, hs, hk]
  redacted := by
    intro c hf hm
    simp only [finding, Bool.and_eq_true, Bool.not_eq_true'] at hf
    simp [redactModel, hf.1.1, hf.1.2, hf.2, hm]
  stored := by
    intro c hf hm
    simp only [finding, Bool.and_eq_true, Bool.not_eq_true'] at hf
    simp [redactModel, hf.1.1, hf.1.2, hf.2, hm]

/-- Two redactions that satisfy the spec are equal (line R7). -/
theorem redacted_unique {m : Mode} {a : THost U} {p h r₁ r₂ : Spec U}
    (hnr : refuses S m a p h = false) (h₁ : Redacted S m a p h r₁)
    (h₂ : Redacted S m a p h r₂) : r₁ = r₂ := by
  funext c
  cases hh : hit S h c with
  | false => rw [h₁.clean c hh, h₂.clean c hh]
  | true =>
    cases hs : sticky S p c with
    | true => rw [h₁.stuck c hh hs, h₂.stuck c hh hs]
    | false =>
      cases hk : kept a p h c with
      | true => rw [h₁.known c hh hs hk, h₂.known c hh hs hk]
      | false =>
        have hf : finding S a p h c = true := by simp [finding, hh, hs, hk]
        cases m with
        | plain => rw [no_finding S hnr rfl c] at hf; cases hf
        | redact => rw [h₁.redacted c hf rfl, h₂.redacted c hf rfl]
        | keep => rw [h₁.stored c hf rfl, h₂.stored c hf rfl]

end Lemmas

/-! ## Existence and uniqueness -/

theorem redaction_exists : RedactionSpec model := by
  intro U S
  constructor
  · intro m rep a p h hr
    simp [model, modelSave, hr]
  · intro m rep a p h hr
    exact ⟨redactModel S m a p h, rm_redacted S, by simp [model, modelSave, hr]⟩

/-- Any two candidates return the same outcome for every save: nothing is free (line R8). -/
theorem redaction_unique {f g : Cand} (hf : RedactionSpec f) (hg : RedactionSpec g) :
    ∀ U S m rep a p h, f U S m rep a p h = g U S m rep a p h := by
  intro U S m rep a p h
  cases hr : refuses S m a p h with
  | true => rw [(hf U S).refused m rep a p h hr, (hg U S).refused m rep a p h hr]
  | false =>
    obtain ⟨r₁, hr₁, e₁⟩ := (hf U S).saved m rep a p h hr
    obtain ⟨r₂, hr₂, e₂⟩ := (hg U S).saved m rep a p h hr
    rw [e₁, e₂, redacted_unique S hr hr₁ hr₂]

theorem save_is_model {cand : Cand} (hc : RedactionSpec cand) (U : Universe) (S : Secrets U) :
    cand U S = modelSave S := by
  funext m rep a p h
  exact redaction_unique hc redaction_exists U S m rep a p h

/-! ## The merge, at one place -/

section Merge

variable {U : Universe}

theorem bind_id_carry (T : Option U.V) (c : U.C) (o : Option U.V) :
    o.bind ((THost.id U).carry T c) = o := by
  cases o <;> rfl

/-- Where the source has a value, save writes the profile's value if the host shows it as the
source's, and the source's value otherwise. -/
theorem put_at (a : THost U) (p l : Spec U) (hw : wf l) {c : U.C} (hct : c ≠ U.tr)
    (hc : (l c).isSome) :
    put a p l c = if (p c).bind (a.carry (l U.tr) c) = l c then p c else l c := by
  have hs : U.scope (resTr a (THost.id U) p l) c = true := by
    unfold resTr
    split
    · next k =>
      have hu := keepTr_under k c hct
      obtain ⟨v, hv⟩ := Option.isSome_iff_exists.mp hc
      have e : (l U.tr).bind (THost.id U).ctr = l U.tr := by cases l U.tr <;> rfl
      simp only [under, e, hw c hc, ite_true, hv, bind_id_carry] at hu
      cases hsc : U.scope (p U.tr) c with
      | true => rfl
      | false => rw [hsc] at hu; simp at hu
    · exact hw c hc
  have hcomp : compat a (THost.id U) p l c ↔ (p c).bind (a.carry (l U.tr) c) = l c := by
    unfold compat
    obtain ⟨v, hv⟩ := Option.isSome_iff_exists.mp hc
    constructor
    · rintro ⟨h1 | h1, _⟩
      · rw [hv] at h1; cases h1
      · exact h1
    · intro h1
      exact ⟨Or.inr h1, bind_id_carry _ _ _⟩
  simp only [put, mergeAB, hct, ite_false, hs, ite_true]
  by_cases hk : (p c).bind (a.carry (l U.tr) c) = l c
  · simp [hk, hcomp.mpr hk]
  · simp [hk, mt hcomp.mp hk]

/-- What save writes at a place other than the transport: nothing, the profile's value, or the
source's value where the host does not show the profile's value as the source's. -/
theorem put_cases (a : THost U) (p l : Spec U) {c : U.C} (hct : c ≠ U.tr) :
    put a p l c = none ∨ put a p l c = p c ∨
      (put a p l c = l c ∧ ¬ (p c).bind (a.carry (l U.tr) c) = l c) := by
  simp only [put, mergeAB, hct, ite_false]
  split
  · split
    · right; left; rfl
    · next hn =>
      right; right
      exact ⟨rfl, fun h1 => hn ⟨Or.inr h1, bind_id_carry _ _ _⟩⟩
  · left; rfl

/-- Where the source has a value, a write gives the source's value, or the profile's value when
the host shows it as the source's (merge only). -/
theorem write_cases (rep : Bool) (a : THost U) (p r : Spec U) (hwr : wf r) {c : U.C}
    (hct : c ≠ U.tr) (hrs : (r c).isSome) :
    write rep a p r c = r c ∨
      ((p c).bind (a.carry (r U.tr) c) = r c ∧ write rep a p r c = p c) := by
  cases rep with
  | true => left; rfl
  | false =>
    have e : write false a p r c = put a p r c := rfl
    rw [e, put_at a p r hwr hct hrs]
    by_cases hk : (p c).bind (a.carry (r U.tr) c) = r c
    · right; simp [hk]
    · left; simp [hk]

/-- A host entry read from host `a` reads back as itself through `a`, place by place. -/
theorem carried_at (a : THost U) (h : Spec U) (hl : proj a.toHost h = h) {c : U.C}
    (hct : c ≠ U.tr) : (h c).bind (a.carry (h U.tr) c) = h c := by
  have hc := congrFun hl c
  have ht := congrFun hl U.tr
  rw [proj_t_tr] at ht
  rw [proj_t_ne a h hct, ht] at hc
  exact hc

end Merge

/-! ## Consequences -/

section Consequences

variable {U : Universe} (S : Secrets U)

/-- Saving the same host entry onto the result of a save redacts it the same way, and a plain
save finds nothing new (line R9). `q c` is what the first save wrote at a secret place. -/
theorem resave_at {m : Mode} {a : THost U} {p h q : Spec U} (hl : proj a.toHost h = h)
    (c : U.C)
    (hqc : hit S h c = true → q c = redactModel S m a p h c ∨
      ((p c).bind (a.carry (h U.tr) c) = redactModel S m a p h c ∧ q c = p c)) :
    redactModel S m a q h c = redactModel S m a p h c ∧
      (m = .plain → finding S a q h c = false) := by
  cases hhit : hit S h c with
  | false => exact ⟨by simp [redactModel, hhit], fun _ => by simp [finding, hhit]⟩
  | true =>
    have hct := hit_ne_tr S hhit
    obtain ⟨v, hv, hlv⟩ := hit_some S hhit
    have hq := hqc hhit
    have hkh : (h c).bind (a.carry (h U.tr) c) = h c := carried_at a h hl hct
    cases hsp : sticky S p c with
    | true =>
      have hrc : redactModel S m a p h c = p c := by simp [redactModel, hhit, hsp]
      have hqp : q c = p c := by rcases hq with e | ⟨_, e⟩ <;> rw [e]; exact hrc
      have hs' : sticky S q c = true := by simp only [sticky, hqp]; exact hsp
      exact ⟨by simp [redactModel, hhit, hs', hsp, hqp], fun _ => by simp [finding, hs']⟩
    | false =>
      cases hkp : kept a p h c with
      | true =>
        have hrc : redactModel S m a p h c = h c := by simp [redactModel, hhit, hsp, hkp]
        rcases hq with e | ⟨_, e⟩
        · have hqh : q c = h c := e.trans hrc
          have hs' : sticky S q c = false := by
            simp only [sticky, hqh, hv, Option.any_some, hlv]; rfl
          have hk' : kept a q h c = true := by simp only [kept, hqh]; simp [hkh]
          exact ⟨by simp [redactModel, hhit, hs', hk', hsp, hkp],
            fun _ => by simp [finding, hs', hk']⟩
        · have hs' : sticky S q c = false := by simp only [sticky, e]; exact hsp
          have hk' : kept a q h c = true := by simp only [kept, e]; exact hkp
          exact ⟨by simp [redactModel, hhit, hs', hk', hsp, hkp],
            fun _ => by simp [finding, hs', hk']⟩
      | false =>
        have hkn : ¬ (p c).bind (a.carry (h U.tr) c) = h c := by simpa [kept] using hkp
        cases m with
        | plain =>
          have hrc : redactModel S .plain a p h c = h c := by simp [redactModel, hhit, hsp, hkp]
          rcases hq with e | ⟨hk, _⟩
          · have hqh : q c = h c := e.trans hrc
            have hs' : sticky S q c = false := by
              simp only [sticky, hqh, hv, Option.any_some, hlv]; rfl
            have hk' : kept a q h c = true := by simp only [kept, hqh]; simp [hkh]
            exact ⟨by simp [redactModel, hhit, hs', hk', hsp, hkp],
              fun _ => by simp [finding, hs', hk']⟩
          · rw [hrc] at hk; exact absurd hk hkn
        | keep =>
          have hrc : redactModel S .keep a p h c = h c := by simp [redactModel, hhit, hsp, hkp]
          rcases hq with e | ⟨hk, _⟩
          · have hqh : q c = h c := e.trans hrc
            have hs' : sticky S q c = false := by
              simp only [sticky, hqh, hv, Option.any_some, hlv]; rfl
            have hk' : kept a q h c = true := by simp only [kept, hqh]; simp [hkh]
            exact ⟨by simp [redactModel, hhit, hs', hk', hsp, hkp],
              fun hp => by cases hp⟩
          · rw [hrc] at hk; exact absurd hk hkn
        | redact =>
          have hrc : redactModel S .redact a p h c = some (S.derive c v) := by
            simp [redactModel, hhit, hsp, hkp, hv]
          refine ⟨?_, fun hp => by cases hp⟩
          rcases hq with e | ⟨_, e⟩
          · have hs' : sticky S q c = true := by
              simp only [sticky, e, hrc, Option.any_some, S.derive_ref]; rfl
            simp [redactModel, hhit, hs', e]
          · have hs' : sticky S q c = false := by simp only [sticky, e]; exact hsp
            have hk' : kept a q h c = false := by simp only [kept, e]; exact hkp
            simp [redactModel, hhit, hs', hk', hsp, hkp]

/-- Saving the same host entry twice is saving it once, in every mode, with or without
`--replace` (line R9): redaction keeps the merge's `put_idem`. `h` is a decoded entry: carried by
its host, well formed, with a transport (line P6 of the projection). No assumption on how the
host treats literals is needed. -/
theorem model_save_twice {m : Mode} {rep : Bool} {a : THost U} {p h q : Spec U} {n : List U.C}
    (hl : proj a.toHost h = h) (hw : wf h) (ht : h U.tr ≠ none)
    (hs : modelSave S m rep a p h = .saved q n) : modelSave S m rep a q h = .saved q n := by
  unfold modelSave at hs
  cases hnr : refuses S m a p h with
  | true => rw [hnr] at hs; cases hs
  | false =>
    rw [hnr] at hs
    simp only [Bool.false_eq_true, ite_false, Outcome.saved.injEq] at hs
    obtain ⟨hq, hn⟩ := hs
    subst hq hn
    have hqc : ∀ c, hit S h c = true →
        write rep a p (redactModel S m a p h) c = redactModel S m a p h c ∨
        ((p c).bind (a.carry (h U.tr) c) = redactModel S m a p h c ∧
          write rep a p (redactModel S m a p h) c = p c) := by
      intro c hh
      have hrs : (redactModel S m a p h c).isSome := by
        rw [rm_isSome]; obtain ⟨v, hv, _⟩ := hit_some S hh; simp [hv]
      have e := write_cases rep a p _ (rm_wf S m a p h hw) (hit_ne_tr S hh) hrs
      rwa [rm_tr] at e
    have key := fun c => resave_at S (m := m) (a := a) (p := p) hl c (hqc c)
    have hA : redactModel S m a (write rep a p (redactModel S m a p h)) h = redactModel S m a p h :=
      funext fun c => (key c).1
    have hB : refuses S m a (write rep a p (redactModel S m a p h)) h = false :=
      refuses_false S fun hp c => (key c).2 hp
    have hrt : redactModel S m a p h U.tr ≠ none := by rw [rm_tr]; exact ht
    unfold modelSave
    rw [hB, hA]
    simp only [Bool.false_eq_true, ite_false, Outcome.saved.injEq, and_true]
    cases rep with
    | true => rfl
    | false => exact put_idem a p _ hrt

/-- Saving right after an apply writes nothing and notes nothing, in every mode (line R10):
redaction keeps the merge's `get_put`. A literal secret the profile holds (from an earlier
`--keep-secrets`) is shown back by the host and is neither new nor redacted. -/
theorem model_apply_then_save {m : Mode} {a : THost U} {p : Spec U}
    (hst : NoNewLit S a) (hw : wf p) (hrt : (p U.tr).bind a.ctr ≠ none) :
    modelSave S m false a p (proj a.toHost p) = .saved p [] := by
  have hpt : (proj a.toHost p) U.tr = (p U.tr).bind a.ctr := proj_t_tr a p
  have each : ∀ c, redactModel S m a p (proj a.toHost p) c = proj a.toHost p c ∧
      finding S a p (proj a.toHost p) c = false := by
    intro c
    cases hhit : hit S (proj a.toHost p) c with
    | false => exact ⟨by simp [redactModel, hhit], by simp [finding, hhit]⟩
    | true =>
      have hct := hit_ne_tr S hhit
      have hpc : proj a.toHost p c = (p c).bind (a.carry ((p U.tr).bind a.ctr) c) :=
        proj_t_ne a p hct
      have hk : kept a p (proj a.toHost p) c = true := by
        simp only [kept, hpt, hpc, decide_true]
      obtain ⟨v, hv, hlv⟩ := hit_some S hhit
      have hs : sticky S p c = false := by
        rw [hpc] at hv
        cases hp : p c with
        | none => rw [hp] at hv; cases hv
        | some w =>
          rw [hp] at hv
          have hlw := hst _ _ _ _ hv hlv
          simp [sticky, hp, hlw]
      exact ⟨by simp [redactModel, hhit, hs, hk], by simp [finding, hs, hk]⟩
  have hA : redactModel S m a p (proj a.toHost p) = proj a.toHost p := funext fun c => (each c).1
  have hB : refuses S m a p (proj a.toHost p) = false :=
    refuses_false S fun _ c => (each c).2
  have hC : changed (proj a.toHost p) (proj a.toHost p) = [] := by
    simp [changed]
  unfold modelSave
  rw [hB, hA, hC]
  show Outcome.saved (put a p (proj a.toHost p)) [] = _
  rw [get_put a p hw hrt]

/-- A literal secret the redacted entry holds came from the profile: it is the profile's value,
or the host shows the profile's value as it, unless the user passed `--keep-secrets`. -/
theorem rm_lit {m : Mode} {a : THost U} {p h : Spec U} (hm : m ≠ .keep)
    (hnr : refuses S m a p h = false) {c : U.C} (hsec : S.secret c = true)
    (hq : (redactModel S m a p h c).any S.lit = true) :
    redactModel S m a p h c = p c ∨
      (p c).bind (a.carry (h U.tr) c) = redactModel S m a p h c := by
  have R := rm_redacted S (m := m) (a := a) (p := p) (h := h)
  cases hhit : hit S h c with
  | false =>
    rw [R.clean c hhit] at hq
    simp [hit, hsec, hq] at hhit
  | true =>
    cases hsp : sticky S p c with
    | true => exact Or.inl (R.stuck c hhit hsp)
    | false =>
      cases hkp : kept a p h c with
      | true =>
        right
        rw [R.known c hhit hsp hkp]
        simpa [kept] using hkp
      | false =>
        have hf : finding S a p h c = true := by simp [finding, hhit, hsp, hkp]
        cases m with
        | plain => rw [no_finding S hnr rfl c] at hf; cases hf
        | keep => exact absurd rfl hm
        | redact =>
          rw [R.redacted c hf rfl] at hq
          obtain ⟨v, hv, _⟩ := hit_some S hhit
          simp [hv, S.derive_ref] at hq

/-- Unless the user passed `--keep-secrets`, every literal secret in a profile entry saved by
merge was already in the profile entry, as it is (line R11, R01 invariant 8). -/
theorem model_no_new_literal {m : Mode} {a : THost U} {p h q : Spec U} {n : List U.C}
    (hm : m ≠ .keep) (hs : modelSave S m false a p h = .saved q n) {c : U.C}
    (hsec : S.secret c = true) (hq : (q c).any S.lit = true) : q c = p c := by
  unfold modelSave at hs
  cases hnr : refuses S m a p h with
  | true => rw [hnr] at hs; cases hs
  | false =>
    rw [hnr] at hs
    simp only [Bool.false_eq_true, ite_false, Outcome.saved.injEq] at hs
    obtain ⟨hq', _⟩ := hs
    subst hq'
    have hct : c ≠ U.tr := by intro e; subst e; rw [S.secret_tr] at hsec; cases hsec
    have e0 : write false a p (redactModel S m a p h) c = put a p (redactModel S m a p h) c := rfl
    rw [e0] at hq ⊢
    rcases put_cases a p (redactModel S m a p h) hct with e | e | ⟨e, hnc⟩
    · rw [e] at hq; cases hq
    · exact e
    · rw [e] at hq ⊢
      rw [rm_tr] at hnc
      rcases rm_lit S hm hnr hsec hq with h1 | h1
      · exact h1
      · exact absurd h1 hnc

/-- Under `--replace`, every literal secret in the saved entry came from the profile: it is the
profile's value, or the host shows the profile's value as it (line R11). -/
theorem model_no_new_literal_replace {m : Mode} {a : THost U} {p h q : Spec U} {n : List U.C}
    (hm : m ≠ .keep) (hs : modelSave S m true a p h = .saved q n) {c : U.C}
    (hsec : S.secret c = true) (hq : (q c).any S.lit = true) :
    q c = p c ∨ (p c).bind (a.carry (h U.tr) c) = q c := by
  unfold modelSave at hs
  cases hnr : refuses S m a p h with
  | true => rw [hnr] at hs; cases hs
  | false =>
    rw [hnr] at hs
    simp only [Bool.false_eq_true, ite_false, Outcome.saved.injEq] at hs
    obtain ⟨hq', _⟩ := hs
    subst hq'
    exact rm_lit S hm hnr hsec hq

/-- A plain save refuses exactly when there is a new literal secret, and names each one: the
places where the host entry holds a literal secret that is neither stuck nor already in the
profile (line R5). -/
theorem model_refusal {m : Mode} {rep : Bool} {a : THost U} {p h : Spec U} {cs : List U.C}
    (hs : modelSave S m rep a p h = .refused cs) :
    m = .plain ∧ ∀ c, c ∈ cs ↔
      (hit S h c = true ∧ sticky S p c = false ∧ kept a p h c = false) := by
  unfold modelSave at hs
  cases hnr : refuses S m a p h with
  | false => rw [hnr] at hs; cases hs
  | true =>
    rw [hnr] at hs
    simp only [ite_true, Outcome.refused.injEq] at hs
    subst hs
    refine ⟨by simp only [refuses, Bool.and_eq_true, decide_eq_true_eq] at hnr; exact hnr.1,
      fun c => ?_⟩
    rw [mem_findings]
    simp [finding, and_assoc]

end Consequences

/-! ## Consequences for any candidate -/

section Candidates

variable {cand : Cand}

/-- Saving the same host entry twice is saving it once (line R9). -/
theorem save_twice (hc : RedactionSpec cand) {U : Universe} (S : Secrets U) {m : Mode}
    {rep : Bool} {a : THost U} {p h q : Spec U} {n : List U.C}
    (hl : proj a.toHost h = h) (hw : wf h) (ht : h U.tr ≠ none)
    (hs : cand U S m rep a p h = .saved q n) : cand U S m rep a q h = .saved q n := by
  rw [save_is_model hc] at hs ⊢
  exact model_save_twice S hl hw ht hs

/-- Saving right after an apply writes nothing, in every mode (line R10). -/
theorem apply_then_save (hc : RedactionSpec cand) {U : Universe} (S : Secrets U) {m : Mode}
    {a : THost U} {p : Spec U} (hst : NoNewLit S a) (hw : wf p)
    (hrt : (p U.tr).bind a.ctr ≠ none) :
    cand U S m false a p (proj a.toHost p) = .saved p [] := by
  rw [save_is_model hc]
  exact model_apply_then_save S hst hw hrt

/-- No new literal secret reaches the profile by merge without `--keep-secrets` (line R11). -/
theorem no_new_literal (hc : RedactionSpec cand) {U : Universe} (S : Secrets U) {m : Mode}
    {a : THost U} {p h q : Spec U} {n : List U.C} (hm : m ≠ .keep)
    (hs : cand U S m false a p h = .saved q n) {c : U.C} (hsec : S.secret c = true)
    (hq : (q c).any S.lit = true) : q c = p c := by
  rw [save_is_model hc] at hs
  exact model_no_new_literal S hm hs hsec hq

/-- Nor by `--replace` (line R11). -/
theorem no_new_literal_replace (hc : RedactionSpec cand) {U : Universe} (S : Secrets U)
    {m : Mode} {a : THost U} {p h q : Spec U} {n : List U.C} (hm : m ≠ .keep)
    (hs : cand U S m true a p h = .saved q n) {c : U.C} (hsec : S.secret c = true)
    (hq : (q c).any S.lit = true) : q c = p c ∨ (p c).bind (a.carry (h U.tr) c) = q c := by
  rw [save_is_model hc] at hs
  exact model_no_new_literal_replace S hm hs hsec hq

/-- A refusal names exactly the new literal secrets (line R5). -/
theorem refusal_names (hc : RedactionSpec cand) {U : Universe} (S : Secrets U) {m : Mode}
    {rep : Bool} {a : THost U} {p h : Spec U} {cs : List U.C}
    (hs : cand U S m rep a p h = .refused cs) :
    m = .plain ∧ ∀ c, c ∈ cs ↔
      (hit S h c = true ∧ sticky S p c = false ∧ kept a p h c = false) := by
  rw [save_is_model hc] at hs
  exact model_refusal S hs

end Candidates

/-! ## Examples (consequences, not the requirement)

On the projection's small universe `U0` (transport, enabled, headers) and its host `TH0`, which
carries headers as they are: `headers` is the secret place, a value of 100 or more is a literal
secret, and every derived reference is `1`. -/

def S0 : Secrets U0 where
  secret := fun c => c == C0.headers
  lit := fun v => decide (100 ≤ v)
  derive := fun _ _ => 1
  derive_ref := by intro _ _; decide
  secret_tr := rfl

/-- The assumption RD2 holds of the example host. -/
theorem TH0_noNewLit : NoNewLit S0 TH0 := by
  intro T c v w h hw
  cases c <;> simp only [TH0, THost.ofCarry, carry0] at h
  · split at h <;> simp_all
  · cases h
  · cases h; exact hw

/-- A server with a transport, `enabled`, and a header. -/
def e3 (t en hd : Option Nat) : Spec U0 := fun c =>
  match c with
  | .transport => t
  | .enabled => en
  | .headers => hd

def isRefused {U : Universe} : Outcome U → List U.C → Bool
  | .refused cs, cs' => decide (cs = cs')
  | _, _ => false

def isSaved {U : Universe} : Outcome U → Spec U → List U.C → Bool
  | .saved q n, q', n' => specEq q q' && decide (n = n')
  | _, _, _ => false

/-- A new literal secret: a plain save refuses and names it. -/
theorem example_refuse :
    isRefused (modelSave S0 .plain false TH0 (e3 (some 0) none none)
      (e3 (some 0) none (some 500))) [.headers] = true := by decide +kernel

/-- `--redact` writes the reference and notes the place. -/
theorem example_redact :
    isSaved (modelSave S0 .redact false TH0 (e3 (some 0) none none)
      (e3 (some 0) none (some 500))) (e3 (some 0) none (some 1)) [.headers] = true := by
  decide +kernel

/-- `--keep-secrets` stores the literal. -/
theorem example_keep :
    isSaved (modelSave S0 .keep false TH0 (e3 (some 0) none none)
      (e3 (some 0) none (some 500))) (e3 (some 0) none (some 500)) [] = true := by
  decide +kernel

/-- The profile's reference sticks: a plain save keeps it, writes the rest, and notes it (P5). -/
theorem example_sticky :
    isSaved (modelSave S0 .plain false TH0 (e3 (some 0) none (some 2))
      (e3 (some 0) none (some 500))) (e3 (some 0) none (some 2)) [.headers] = true := by
  decide +kernel

/-- It sticks under `--keep-secrets` too (RD4). -/
theorem example_keep_sticky :
    isSaved (modelSave S0 .keep false TH0 (e3 (some 0) none (some 2))
      (e3 (some 0) none (some 500))) (e3 (some 0) none (some 2)) [.headers] = true := by
  decide +kernel

/-- A literal already in the profile is not new: a plain save goes through. -/
theorem example_known :
    isSaved (modelSave S0 .plain false TH0 (e3 (some 0) none (some 500))
      (e3 (some 0) none (some 500))) (e3 (some 0) none (some 500)) [] = true := by
  decide +kernel

/-- `--redact` leaves a literal already in the profile alone (RD3). -/
theorem example_redact_known :
    isSaved (modelSave S0 .redact false TH0 (e3 (some 0) none (some 500))
      (e3 (some 0) none (some 500))) (e3 (some 0) none (some 500)) [] = true := by
  decide +kernel

/-- A rotated literal is new: a plain save refuses. -/
theorem example_rotated :
    isRefused (modelSave S0 .plain false TH0 (e3 (some 0) none (some 500))
      (e3 (some 0) none (some 600))) [.headers] = true := by decide +kernel

/-- `--replace` copies the redacted host entry: the profile's `enabled` goes, its reference
sticks (RD5). -/
theorem example_replace :
    isSaved (modelSave S0 .plain true TH0 (e3 (some 0) (some 0) (some 2))
      (e3 (some 0) none (some 500))) (e3 (some 0) none (some 2)) [.headers] = true := by
  decide +kernel

/-- `--replace` refuses a new literal like a merge does. -/
theorem example_replace_refuse :
    isRefused (modelSave S0 .plain true TH0 (e3 (some 0) none none)
      (e3 (some 0) none (some 500))) [.headers] = true := by decide +kernel

/-! ## Excluded wrong implementations -/

section Wrong

variable {U : Universe} (S : Secrets U)

/-- A save that may ignore the profile's reference (`st = false`) or the profile's own literal
(`kp = false`). -/
def findWith (st kp : Bool) (a : THost U) (p h : Spec U) (c : U.C) : Bool :=
  hit S h c && !(st && sticky S p c) && !(kp && kept a p h c)

def redactWith (st kp : Bool) (m : Mode) (a : THost U) (p h : Spec U) : Spec U := fun c =>
  if hit S h c then
    if st && sticky S p c then p c
    else if kp && kept a p h c then h c
    else if m = .redact then (h c).map (S.derive c)
    else h c
  else h c

end Wrong

def saveWith (st kp : Bool) : Cand := fun U S m rep a p h =>
  if decide (m = .plain) && !(U.all.filter (findWith S st kp a p h)).isEmpty then
    .refused (U.all.filter (findWith S st kp a p h))
  else .saved (write rep a p (redactWith S st kp m a p h))
    (changed h (redactWith S st kp m a p h))

/-- Wrong: the profile's reference does not stick, so a plain save after the user replaced a
reference by its value on the host refuses, and `--redact` overwrites the user's own variable
name. -/
def noSticky : Cand := saveWith false true

theorem noSticky_excluded : ¬ RedactionSpec noSticky := by
  intro hc
  have e := congrFun (congrFun (congrFun (congrFun (congrFun (save_is_model hc U0 S0) .plain)
    false) TH0) (e3 (some 0) none (some 2))) (e3 (some 0) none (some 500))
  have := congrArg (fun o => isSaved o (e3 (some 0) none (some 2)) [.headers]) e
  revert this; decide +kernel

/-- Wrong: a literal already in the profile counts as new, so every save after
`--keep-secrets` refuses. -/
def noKnown : Cand := saveWith true false

theorem noKnown_excluded : ¬ RedactionSpec noKnown := by
  intro hc
  have e := congrFun (congrFun (congrFun (congrFun (congrFun (save_is_model hc U0 S0) .plain)
    false) TH0) (e3 (some 0) none (some 500))) (e3 (some 0) none (some 500))
  have := congrArg (fun o => isSaved o (e3 (some 0) none (some 500)) []) e
  revert this; decide +kernel

/-- Wrong: `--redact` drops the secret instead of writing a reference. -/
def dropSecret : Cand := fun _ S m rep a p h =>
  if m = .redact then
    .saved (write rep a p (fun c => if hit S h c && !sticky S p c then none
        else redactModel S m a p h c))
      (changed h (fun c => if hit S h c && !sticky S p c then none else redactModel S m a p h c))
  else modelSave S m rep a p h

theorem dropSecret_excluded : ¬ RedactionSpec dropSecret := by
  intro hc
  have e := congrFun (congrFun (congrFun (congrFun (congrFun (save_is_model hc U0 S0) .redact)
    false) TH0) (e3 (some 0) none none)) (e3 (some 0) none (some 500))
  have := congrArg (fun o => isSaved o (e3 (some 0) none (some 1)) [.headers]) e
  revert this; decide +kernel

/-- Wrong: a plain save writes the literal, as `--keep-secrets` would. -/
def plainWrites : Cand := fun _ S m rep a p h =>
  if m = .plain then modelSave S .keep rep a p h else modelSave S m rep a p h

theorem plainWrites_excluded : ¬ RedactionSpec plainWrites := by
  intro hc
  have e := congrFun (congrFun (congrFun (congrFun (congrFun (save_is_model hc U0 S0) .plain)
    false) TH0) (e3 (some 0) none none)) (e3 (some 0) none (some 500))
  have := congrArg (fun o => isRefused o [C0.headers]) e
  revert this; decide +kernel

/-- Wrong: `--redact` also turns a literal the profile already holds into a reference, so a value
the name heuristic matched and the user chose to keep is rewritten (review F13). -/
def redactsHeld : Cand := fun _ S m rep a p h =>
  if m = .redact then
    .saved (write rep a p (redactWith S true false .redact a p h))
      (changed h (redactWith S true false .redact a p h))
  else modelSave S m rep a p h

theorem redactsHeld_excluded : ¬ RedactionSpec redactsHeld := by
  intro hc
  have e := congrFun (congrFun (congrFun (congrFun (congrFun (save_is_model hc U0 S0) .redact)
    false) TH0) (e3 (some 0) none (some 500))) (e3 (some 0) none (some 500))
  have := congrArg (fun o => isSaved o (e3 (some 0) none (some 500)) []) e
  revert this; decide +kernel

/-- Wrong: `--replace` copies the host entry as it is, without redaction or refusal. -/
def replaceCopies : Cand := fun _ S m rep a p h =>
  if rep then .saved h [] else modelSave S m rep a p h

theorem replaceCopies_excluded : ¬ RedactionSpec replaceCopies := by
  intro hc
  have e := congrFun (congrFun (congrFun (congrFun (congrFun (save_is_model hc U0 S0) .plain)
    true) TH0) (e3 (some 0) none none)) (e3 (some 0) none (some 500))
  have := congrArg (fun o => isRefused o [C0.headers]) e
  revert this; decide +kernel

end Redaction
