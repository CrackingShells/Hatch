/-!
# Projection: what a codec may do to a server

The law the PI set (D7 in `__reports__/future_direction/03-ir_spec_v0.md`): a codec for host `H`
satisfies `decode_H (encode_H s) = π_H s`, where `π_H` keeps what `H` can carry and drops or
changes the rest. Losses are the concepts on which `s` and `π_H s` differ. The law is a
projection, not an inverse: `A → B → A` gives `π_A (π_B s)`, which is lossy and is expected to be.

Everything here is host-independent. Which concepts a given host carries, and how it spells them,
are per-host facts held in the report's host-facts companion; they enter this file only as the
abstract `Host`.

Form lines are in `intent.toml`; decisions in `decisions.toml`.
-/

namespace Projection

/-! ## Foundations -/

/-- The concepts of one resource kind (for MCP servers: the field paths of `ServerSpec`, bag keys
included, line P2) and the values they take. `all` enumerates the concepts in IR order, so loss
lists are computed from it (line P9). `required` marks the concepts without which a server is not
written at all: transport kind, command, args, url (lines P7, P8). -/
structure Universe where
  C : Type
  V : Type
  decC : DecidableEq C
  decV : DecidableEq V
  all : List C
  complete : ∀ c, c ∈ all
  nodup : all.Nodup
  required : C → Bool
  /-- The transport concept (line P28). -/
  tr : C
  /-- Which concepts exist under a transport value (`url` only on remote, `command` only on
  stdio), from the IR types (line P28). -/
  scope : Option V → C → Bool
  scope_tr : ∀ T, scope T tr = true

instance (U : Universe) : DecidableEq U.C := U.decC
instance (U : Universe) : DecidableEq U.V := U.decV

/-- A server in the IR: for each concept, its value, or `none` when it is absent or at its
default (line P16, assumption A1: the IR stores defaults as absent, so absence and default are
one value). -/
abbrev Spec (U : Universe) := U.C → Option U.V

/-- What one host keeps of a server: an idempotent map on specs that drops or changes values and
never invents one (lines P17, P23, assumption A2). Carrying one concept may depend on the server's
other concepts: Claude Code's `ws` transport carries no `oauth` (line P23), so a host is a map on
whole specs, not one function per concept. -/
structure Host (U : Universe) where
  map : Spec U → Spec U
  absent : ∀ s c, s c = none → map s c = none
  idem : ∀ s, map (map s) = map s

/-- The projection `π_H` (line P1). -/
def proj {U : Universe} (h : Host U) (s : Spec U) : Spec U := h.map s

theorem proj_idem {U : Universe} (h : Host U) (s : Spec U) : proj h (proj h s) = proj h s :=
  h.idem s

theorem stable_bind {α : Type} (f : α → Option α) (hf : ∀ v w, f v = some w → f w = some w)
    (o : Option α) : (o.bind f).bind f = o.bind f := by
  cases o with
  | none => rfl
  | some v =>
    cases hv : f v with
    | none => simp [hv]
    | some w => simp [hv, hf v w hv]

/-- The common case: a host that carries each concept on its own (keep the value, change it, or
drop it), built from one function per concept. `stable` says a value it carries reads back as
itself (assumption A2). -/
def Host.ofCarry {U : Universe} (carry : U.C → U.V → Option U.V)
    (stable : ∀ c v w, carry c v = some w → carry c w = some w) : Host U where
  map s c := (s c).bind (carry c)
  absent := by intro s c h; simp [h]
  idem := by intro s; funext c; exact stable_bind (carry c) (stable c) (s c)

@[simp] theorem proj_ofCarry {U : Universe} (carry : U.C → U.V → Option U.V) (stable)
    (s : Spec U) (c : U.C) : proj (Host.ofCarry carry stable) s c = (s c).bind (carry c) := rfl

/-- A profile: it carries everything. -/
def Host.id (U : Universe) : Host U :=
  Host.ofCarry (fun _ v => some v) (by intro _ _ _ h; simp_all)

@[simp] theorem proj_id {U : Universe} (s : Spec U) : proj (Host.id U) s = s := by
  funext c; simp [Host.id]

/-- Equality of two specs, decided over the finite list of concepts. -/
def specEq {U : Universe} (f g : Spec U) : Bool := U.all.all (fun c => decide (f c = g c))

theorem specEq_iff {U : Universe} (f g : Spec U) : specEq f g = true ↔ f = g := by
  unfold specEq
  rw [List.all_eq_true]
  constructor
  · intro h; funext c; exact of_decide_eq_true (h c (U.complete c))
  · intro h c _; simp [h]

/-- The losses of `s` on `h`: every concept where `s` and `π_H s` differ, in IR order (lines P3,
P9). Computed, never listed by hand. -/
def losses {U : Universe} (h : Host U) (s : Spec U) : List U.C :=
  U.all.filter (fun c => decide (s c ≠ proj h s c))

/-- A server is blocked on `h` when a required concept it has would be dropped (lines P7, P8). -/
def blocked {U : Universe} (h : Host U) (s : Spec U) : Bool :=
  U.all.any (fun c => U.required c && (s c).isSome && (proj h s c).isNone)

/-! ## Candidates and the spec -/

/-- What `encode` returns: a native entry with its losses, or `Inexpressible` with its losses. -/
inductive Encoded (N C : Type) where
  | written (native : N) (losses : List C)
  | inexpressible (losses : List C)

/-- A codec for one host: its native entry type, `encode`, and `decode`, which returns `none` for
an entry the host itself would reject (`Undecodable`). The native type is the codec's choice. -/
structure Codec (U : Universe) where
  N : Type
  encode : Spec U → Encoded N U.C
  decode : N → Option (Spec U)

/-- What is required of a codec for host `h`. -/
structure CodecLaw (U : Universe) (h : Host U) (k : Codec U) : Prop where
  /-- A server that is not blocked is written with exactly its losses, and reads back as
  `π_H s` (lines P1, P3, P5). -/
  written : ∀ s, blocked h s = false →
    ∃ n, k.encode s = .written n (losses h s) ∧ k.decode n = some (proj h s)
  /-- A blocked server is not written; its losses are stated (lines P3, P7). -/
  refused : ∀ s, blocked h s = true → k.encode s = .inexpressible (losses h s)
  /-- Decoding yields only what the host carries (line P6). -/
  decode_carried : ∀ n s, k.decode n = some s → proj h s = s

/-- The whole spec, as one predicate over the candidate: a way of building, for every concept
universe and every host, a codec that satisfies the law. -/
def ProjectionSpec (cand : (U : Universe) → Host U → Codec U) : Prop :=
  ∀ U h, CodecLaw U h (cand U h)

/-! ## The model -/

/-- The model: the native entry is the projected spec itself. -/
def model (U : Universe) (h : Host U) : Codec U where
  N := Spec U
  encode s := if blocked h s then .inexpressible (losses h s) else .written (proj h s) (losses h s)
  decode n := some (proj h n)

/-- Existence (line P10). -/
theorem projection_exists : ProjectionSpec model := by
  intro U h
  refine ⟨?_, ?_, ?_⟩
  · intro s hb
    refine ⟨proj h s, ?_, ?_⟩
    · simp [model, hb]
    · simp [model, proj_idem]
  · intro s hb
    simp [model, hb]
  · intro n s hd
    simp only [model, Option.some.injEq] at hd
    subst hd
    exact proj_idem h n

/-! ## Uniqueness up to native spelling

Two codecs may spell the same server differently (`$X` or `${X}`, key order). That is the one
freedom (line P20, decision F1): it is observed only through `decode`. So candidates are compared by what
they make observable: whether a server is written, its losses, and what it reads back as. -/

/-- What a caller can observe of `encode` on one server. -/
inductive Obs (U : Universe) where
  | written (readBack : Option (Spec U)) (losses : List U.C)
  | inexpressible (losses : List U.C)

def observe {U : Universe} (k : Codec U) (s : Spec U) : Obs U :=
  match k.encode s with
  | .written n l => .written (k.decode n) l
  | .inexpressible l => .inexpressible l

/-- The equivalence of decision F1: two codecs are the same up to native spelling. -/
def SameUpToSpelling {U : Universe} (k₁ k₂ : Codec U) : Prop :=
  ∀ s, observe k₁ s = observe k₂ s

theorem sameUpToSpelling_equivalence (U : Universe) :
    Equivalence (@SameUpToSpelling U) :=
  ⟨fun _ _ => rfl, fun h s => (h s).symm, fun h₁ h₂ s => (h₁ s).trans (h₂ s)⟩

/-- What the law fixes about one codec: its observation is `π_H` and the computed losses. -/
theorem observe_of_law {U : Universe} {h : Host U} {k : Codec U} (hk : CodecLaw U h k)
    (s : Spec U) :
    observe k s = if blocked h s then .inexpressible (losses h s)
                  else .written (some (proj h s)) (losses h s) := by
  cases hb : blocked h s with
  | true => simp [observe, hk.refused s hb]
  | false =>
    obtain ⟨n, he, hd⟩ := hk.written s hb
    simp [observe, he, hd]

/-- Uniqueness (line P11): two candidates that satisfy the spec agree on everything observable,
for every universe, host and server. -/
theorem projection_unique {f g : (U : Universe) → Host U → Codec U}
    (hf : ProjectionSpec f) (hg : ProjectionSpec g) :
    ∀ U h, SameUpToSpelling (f U h) (g U h) := by
  intro U h s
  rw [observe_of_law (hf U h) s, observe_of_law (hg U h) s]

/-! ## A small universe for examples and refutations -/

inductive C0 where
  | transport | enabled | headers
  deriving DecidableEq, Repr

/-- Three concepts; transport is required. Values are small naturals. -/
abbrev U0 : Universe where
  C := C0
  V := Nat
  decC := inferInstance
  decV := inferInstance
  all := [.transport, .enabled, .headers]
  complete := by intro c; cases c <;> simp
  nodup := by decide
  required := fun c => c == .transport
  tr := .transport
  scope := fun _ _ => true
  scope_tr := by intro _; rfl

/-- A host that carries transport `0` (say stdio) and headers, has no `enabled`, and cannot
carry transport `1` (say ws). -/
def carry0 : C0 → Nat → Option Nat
  | .transport, v => if v = 0 then some v else none
  | .enabled, _ => none
  | .headers, v => some v

def H0 : Host U0 := Host.ofCarry carry0 (by
  intro c v w h
  cases c <;> simp_all [carry0] <;> split at h <;> simp_all)

/-- A host that carries everything (a profile). -/
def Hall : Host U0 := Host.id U0

/-- A disabled stdio server with a header. -/
def s0 : Spec U0 := fun c =>
  match c with
  | .transport => some 0
  | .enabled => some 0
  | .headers => some 7

/-- The same server over ws. -/
def s1 : Spec U0 := fun c =>
  match c with
  | .transport => some 1
  | .enabled => none
  | .headers => some 7

theorem losses_s0 : losses H0 s0 = [.enabled] := by decide +kernel
theorem blocked_s0 : blocked H0 s0 = false := by decide +kernel
theorem blocked_s1 : blocked H0 s1 = true := by decide +kernel

/-! ## Non-witnesses -/

/-- Wrong: writes what the host carries but states no loss (line P15a; R01's F1 class). -/
def silentCodec (U : Universe) (h : Host U) : Codec U where
  N := Spec U
  encode s := if blocked h s then .inexpressible [] else .written (proj h s) []
  decode n := some (proj h n)

theorem silentCodec_excluded : ¬ ProjectionSpec silentCodec := by
  intro hs
  obtain ⟨n, he, _⟩ := (hs U0 H0).written s0 blocked_s0
  simp only [silentCodec, blocked_s0, losses_s0, Bool.false_eq_true, ite_false] at he
  injection he with _ h2
  cases h2

/-- Wrong: refuses every server that would lose anything (line P15b; the split D3 rejected). -/
def strictCodec (U : Universe) (h : Host U) : Codec U where
  N := Spec U
  encode s := if losses h s = [] then .written s [] else .inexpressible (losses h s)
  decode n := some (proj h n)

theorem strictCodec_excluded : ¬ ProjectionSpec strictCodec := by
  intro hs
  obtain ⟨n, he, _⟩ := (hs U0 H0).written s0 blocked_s0
  simp [strictCodec, losses_s0] at he

/-- Wrong: writes only what is required and drops what the host could carry (line P15c). -/
def requiredOnlyCodec (U : Universe) (h : Host U) : Codec U where
  N := Spec U
  encode s := if blocked h s then .inexpressible (losses h s)
              else .written (fun c => if U.required c then proj h s c else none) (losses h s)
  decode n := some (proj h n)

theorem requiredOnlyCodec_excluded : ¬ ProjectionSpec requiredOnlyCodec := by
  intro hs
  obtain ⟨n, he, hd⟩ := (hs U0 H0).written s0 blocked_s0
  simp only [requiredOnlyCodec, blocked_s0] at he
  simp only [Bool.false_eq_true, ite_false] at he
  obtain ⟨rfl, _⟩ := he
  simp only [requiredOnlyCodec, Option.some.injEq] at hd
  have := congrFun hd .headers
  revert this
  decide

/-! ## Consequences, proved from the spec for any candidate -/

/-- No loss exactly when the host carries the whole server (line P3). -/
theorem losses_nil_iff {U : Universe} (h : Host U) (s : Spec U) :
    losses h s = [] ↔ proj h s = s := by
  unfold losses
  constructor
  · intro hl
    funext c
    have hc := U.complete c
    rw [List.filter_eq_nil_iff] at hl
    have := hl c hc
    simp only [decide_eq_true_eq, Decidable.not_not] at this
    exact this.symm
  · intro hp
    rw [List.filter_eq_nil_iff]
    intro c _
    simp [hp]

/-- A concept is listed as a loss exactly when the host does not carry its value unchanged
(lines P3, P12): dropped (a bag key of another host, `enabled` where there is none) or changed
(`auto` written as `http`). -/
theorem mem_losses_iff {U : Universe} (h : Host U) (s : Spec U) (c : U.C) :
    c ∈ losses h s ↔ s c ≠ proj h s c := by
  simp [losses, U.complete c]

/-- Same-host fidelity (line P6, guard G1): an entry decoded from a host, written back to the
same host, reads back as itself with no loss. -/
theorem same_host_fidelity {cand : (U : Universe) → Host U → Codec U}
    (hc : ProjectionSpec cand) {U : Universe} (h : Host U) (n : (cand U h).N) (s : Spec U)
    (hd : (cand U h).decode n = some s) :
    observe (cand U h) s = .written (some s) [] := by
  have hp := (hc U h).decode_carried n s hd
  have hl : losses h s = [] := (losses_nil_iff h s).mpr hp
  have hb : blocked h s = false := by
    unfold blocked
    rw [List.any_eq_false]
    intro c _
    rw [hp]
    cases s c <;> simp
  rw [observe_of_law (hc U h) s, hb, hl, hp]
  rfl

/-- `A → B → A` gives `π_A (π_B s)` (line P4b). -/
theorem round_trip {cand : (U : Universe) → Host U → Codec U} (hc : ProjectionSpec cand)
    {U : Universe} (a b : Host U) (s : Spec U)
    (hb : blocked b s = false) (ha : blocked a (proj b s) = false) :
    observe (cand U b) s = .written (some (proj b s)) (losses b s) ∧
    observe (cand U a) (proj b s) = .written (some (proj a (proj b s))) (losses a (proj b s)) := by
  constructor
  · rw [observe_of_law (hc U b) s, hb]; rfl
  · rw [observe_of_law (hc U a) (proj b s), ha]; rfl

/-- Not a theorem (line P13, the PI's own example): `A → B → A` need not give back `s`. -/
theorem round_trip_not_identity :
    ¬ ∀ (a b : Host U0) (s : Spec U0), proj a (proj b s) = s := by
  intro h
  have := congrFun (h Hall H0 s0) .enabled
  revert this
  decide +kernel

/-- Only a dropped required concept blocks a server (line P7, decision D3): a server that loses a
concept the host lacks is still written, with the loss stated (line P14, the PI's example of a
disabled server on a host without `enabled`). -/
theorem disabled_server_written {cand : (U : Universe) → Host U → Codec U}
    (hc : ProjectionSpec cand) :
    observe (cand U0 H0) s0 = .written (some (proj H0 s0)) [.enabled] := by
  rw [observe_of_law (hc U0 H0) s0, blocked_s0, losses_s0]; rfl

/-- A transport the host lacks makes the server inexpressible, with its losses (line P8, an
example from D3). -/
theorem missing_transport_inexpressible {cand : (U : Universe) → Host U → Codec U}
    (hc : ProjectionSpec cand) :
    observe (cand U0 H0) s1 = .inexpressible (losses H0 s1) := by
  rw [observe_of_law (hc U0 H0) s1, blocked_s1]; rfl

/-- The spec is silent on native entries `encode` never produces (decision F1): two codecs that
both satisfy it may read a hand-written entry differently. How a host's own entries decode is a
per-host fact, checked against the host, not here. -/
theorem silent_on_foreign_natives :
    ∃ (e : Spec U0 → Encoded (Option (Spec U0)) C0)
      (d₁ d₂ : Option (Spec U0) → Option (Spec U0)),
      CodecLaw U0 H0 ⟨Option (Spec U0), e, d₁⟩ ∧ CodecLaw U0 H0 ⟨Option (Spec U0), e, d₂⟩ ∧
      d₁ none ≠ d₂ none := by
  refine ⟨fun s => if blocked H0 s then .inexpressible (losses H0 s)
                   else .written (some (proj H0 s)) (losses H0 s),
          fun o => o.map (proj H0),
          fun o => some (proj H0 (o.getD (fun _ => none))), ?_, ?_, by simp⟩
  · refine ⟨?_, ?_, ?_⟩
    · intro s hb
      exact ⟨some (proj H0 s), by simp [hb], by simp [proj_idem]⟩
    · intro s hb
      simp [hb]
    · intro n s hd
      cases n with
      | none => simp at hd
      | some x =>
        simp only [Option.map_some, Option.some.injEq] at hd
        subst hd
        exact proj_idem H0 x
  · refine ⟨?_, ?_, ?_⟩
    · intro s hb
      exact ⟨some (proj H0 s), by simp [hb], by simp [proj_idem]⟩
    · intro s hb
      simp [hb]
    · intro n s hd
      simp only [Option.some.injEq] at hd
      subst hd
      exact proj_idem H0 _

/-- A bag key of another host, or any concept a host drops whatever the server, is stated as lost
whenever the server has it (line P2, D6: host-only keys are not ported elsewhere, and say so). -/
theorem dropped_is_loss {U : Universe} (h : Host U) (s : Spec U) (c : U.C)
    (hs : s c ≠ none) (hd : ∀ t, proj h t c = none) : c ∈ losses h s := by
  rw [mem_losses_iff, hd s]; exact hs

/-! ## Carriage across concepts (line P23) -/

/-- A host whose carriage of `headers` depends on the transport: it drops headers on transport `1`,
as Claude Code drops `oauth` on `ws`. No host built by `Host.ofCarry` behaves like this. -/
def Hws : Host U0 where
  map s c := if c = .headers ∧ s .transport = some 1 then none else s c
  absent := by intro s c h; simp [h]
  idem := by
    intro s; funext c
    by_cases hc : c = .headers <;> by_cases ht : s .transport = some 1 <;> simp [hc, ht]

theorem cross_concept_loss : losses Hws s1 = [.headers] ∧ losses Hws s0 = [] := by
  constructor <;> decide +kernel

/-! ## Moving one entry onto another (lines P23–P28, decisions D18, M5, M6)

Every verb that writes an entry over an existing one (apply, save, apply between hosts) follows one
rule, the PI's (M5): the source is applied to the target; where the two are compatible both are
kept, where they are not the source wins. Concept by concept:

* the result takes the source's transport, unless the target's transport reads the same through
  the source host (a profile's `auto` that Claude Code shows as `http`) and the target host holds
  every value of the source under it as under the source's own: then the target's stays;
* a concept the result's transport does not have (a url under stdio) is dropped;
* the target keeps its value for a concept the source leaves unset (merge: unset means no opinion,
  as in `hatch mcp configure` today; the strict copy is the exact mode, `--replace`), and for one
  whose value the source host shows as the source's own; in both cases the target host must hold
  it as it is;
* everywhere else the source's value is written, as the target host holds it.

The rule needs one assumption about hosts (A5): what a host keeps of a concept depends only on the
concept's value and on the server's transport. Every host in the host-facts companion satisfies it
(Claude Code's `ws` carries no `oauth`, Copilot's remote entries no `cwd`), so the lens is stated on
per-transport hosts, `THost`. The codec law above holds for any host. -/

/-- A server is well formed when every concept it has exists under its transport (line P28): the
IR type has no url on a stdio server. A decoded entry is well formed by construction. -/
def wf {U : Universe} (s : Spec U) : Prop := ∀ c, (s c).isSome → U.scope (s U.tr) c = true

/-- A host whose carriage of a concept depends only on its value and on the transport it keeps
(assumption A5, line P23). `ctr` is what it keeps of the transport; `carry T c` what it keeps of
concept `c` under its transport `T`. A host keeps the kind of a transport it holds (`ctr_scope`): it
may write `auto` as `http`, never stdio as http. -/
structure THost (U : Universe) where
  ctr : U.V → Option U.V
  carry : Option U.V → U.C → U.V → Option U.V
  ctr_stable : ∀ v w, ctr v = some w → ctr w = some w
  carry_stable : ∀ T c v w, carry T c v = some w → carry T c w = some w
  ctr_scope : ∀ v w, ctr v = some w → U.scope (some w) = U.scope (some v)

def THost.toHost {U : Universe} (h : THost U) : Host U where
  map s c := if c = U.tr then (s U.tr).bind h.ctr else (s c).bind (h.carry ((s U.tr).bind h.ctr) c)
  absent := by
    intro s c hs
    by_cases hc : c = U.tr
    · subst hc; simp [hs]
    · simp [hc, hs]
  idem := by
    intro s; funext c
    have hT : ((s U.tr).bind h.ctr).bind h.ctr = (s U.tr).bind h.ctr :=
      stable_bind _ h.ctr_stable _
    by_cases hc : c = U.tr
    · subst hc; simp [hT]
    · simp [hc, hT, stable_bind _ (h.carry_stable _ c)]

theorem proj_t {U : Universe} (h : THost U) (s : Spec U) (c : U.C) :
    proj h.toHost s c =
      if c = U.tr then (s U.tr).bind h.ctr else (s c).bind (h.carry ((s U.tr).bind h.ctr) c) := rfl

theorem proj_t_tr {U : Universe} (h : THost U) (s : Spec U) :
    proj h.toHost s U.tr = (s U.tr).bind h.ctr := by simp [proj_t]

theorem proj_t_ne {U : Universe} (h : THost U) (s : Spec U) {c : U.C} (hc : c ≠ U.tr) :
    proj h.toHost s c = (s c).bind (h.carry ((s U.tr).bind h.ctr) c) := by simp [proj_t, hc]

/-- A profile, as a per-transport host: it keeps everything. -/
def THost.id (U : Universe) : THost U where
  ctr := some
  carry := fun _ _ v => some v
  ctr_stable := by intro v w h; simp_all
  carry_stable := by intro _ _ v w h; simp_all
  ctr_scope := by intro v w h; simp only [Option.some.injEq] at h; rw [h]

@[simp] theorem proj_tid {U : Universe} (s : Spec U) : proj (THost.id U).toHost s = s := by
  funext c
  by_cases hc : c = U.tr
  · subst hc; simp [proj_t, THost.id]
  · simp [proj_t, hc, THost.id]

/-- A per-concept host is a per-transport host. -/
def THost.ofCarry {U : Universe} (carry : U.C → U.V → Option U.V)
    (stable : ∀ c v w, carry c v = some w → carry c w = some w)
    (kind : ∀ v w, carry U.tr v = some w → U.scope (some w) = U.scope (some v)) : THost U :=
  ⟨carry U.tr, fun _ => carry, stable U.tr, fun _ => stable, kind⟩

/-- What host `b` keeps of the source's value of `c` under transport `T` (as `b` holds it). -/
def under {U : Universe} (b : THost U) (T : Option U.V) (l : Spec U) (c : U.C) : Option U.V :=
  if U.scope T c then (l c).bind (b.carry T c) else none

/-- The target's transport `t` may stay: the source host shows it as the source's transport, the
target host holds it, and the target host keeps every value of the source under `t` as under the
source's own transport (third review, F2: keeping it never costs the source a value). -/
def keepTr {U : Universe} (a b : THost U) (t : Option U.V) (l : Spec U) : Bool :=
  decide (t.bind a.ctr = l U.tr) && decide (t.bind b.ctr = t) &&
    U.all.all (fun c => decide (c = U.tr) || decide (under b t l c = under b ((l U.tr).bind b.ctr) l c))

/-- The transport of the result: the target's when it may stay, otherwise the source's. -/
def resTr {U : Universe} (a b : THost U) (r l : Spec U) : Option U.V :=
  if keepTr a b (r U.tr) l then r U.tr else l U.tr

/-- The target's value of `c` is compatible with the source: the source leaves `c` unset or its
host shows the target's value as the source's, and the target host holds it as it is under the
result's transport. -/
def compat {U : Universe} (a b : THost U) (r l : Spec U) (c : U.C) : Prop :=
  (l c = none ∨ (r c).bind (a.carry (l U.tr) c) = l c) ∧
    (r c).bind (b.carry ((resTr a b r l).bind b.ctr) c) = r c

instance {U : Universe} (a b : THost U) (r l : Spec U) (c : U.C) : Decidable (compat a b r l c) :=
  inferInstanceAs (Decidable ((_ ∨ _) ∧ _))

/-- The merge of source `l` (read from host `a`) into target `r` (read from host `b`). -/
def mergeAB {U : Universe} (a b : THost U) (r l : Spec U) : Spec U := fun c =>
  if c = U.tr then resTr a b r l
  else if U.scope (resTr a b r l) c then (if compat a b r l c then r c else l c) else none

/-- What Hatch writes: the merge, as the target host holds it. From a profile it is apply, into a
profile it is save. -/
def transfer {U : Universe} (a b : THost U) (r l : Spec U) : Spec U :=
  proj b.toHost (mergeAB a b r l)

/-- Save: host entry `l` (from host `a`) into profile entry `r` (D18). -/
def put {U : Universe} (a : THost U) (r l : Spec U) : Spec U := mergeAB a (THost.id U) r l

/-- The rule, clause by clause, for any candidate (lines P25, P28, decision M5). -/
structure LensLaw (U : Universe) (cand : THost U → THost U → Spec U → Spec U → Spec U) : Prop where
  transport : ∀ a b r l, cand a b r l U.tr = (resTr a b r l).bind b.ctr
  dropped : ∀ a b r l c, c ≠ U.tr → U.scope (resTr a b r l) c = false → cand a b r l c = none
  kept : ∀ a b r l c, c ≠ U.tr → U.scope (resTr a b r l) c = true → compat a b r l c →
    cand a b r l c = r c
  source_wins : ∀ a b r l c, c ≠ U.tr → U.scope (resTr a b r l) c = true → ¬ compat a b r l c →
    cand a b r l c = (l c).bind (b.carry ((resTr a b r l).bind b.ctr) c)

def LensSpec (cand : (U : Universe) → THost U → THost U → Spec U → Spec U → Spec U) : Prop :=
  ∀ U, LensLaw U (cand U)

theorem transfer_tr {U : Universe} (a b : THost U) (r l : Spec U) :
    transfer a b r l U.tr = (resTr a b r l).bind b.ctr := by
  simp [transfer, proj_t, mergeAB]

theorem transfer_ne {U : Universe} (a b : THost U) (r l : Spec U) {c : U.C} (hc : c ≠ U.tr) :
    transfer a b r l c =
      if U.scope (resTr a b r l) c then
        (if compat a b r l c then r c else (l c).bind (b.carry ((resTr a b r l).bind b.ctr) c))
      else none := by
  simp only [transfer, proj_t, hc, ite_false, mergeAB, ite_true]
  by_cases hs : U.scope (resTr a b r l) c = true
  · simp only [hs, ite_true]
    by_cases hk : compat a b r l c
    · simp only [hk, ite_true]; exact hk.2
    · simp only [hk, ite_false]
  · simp [hs]

theorem lens_exists : LensSpec (fun _ => transfer) := by
  intro U
  refine ⟨transfer_tr, ?_, ?_, ?_⟩
  · intro a b r l c hc hs; show transfer a b r l c = _; rw [transfer_ne a b r l hc]; simp [hs]
  · intro a b r l c hc hs hk; show transfer a b r l c = _; rw [transfer_ne a b r l hc]; simp [hs, hk]
  · intro a b r l c hc hs hk; show transfer a b r l c = _; rw [transfer_ne a b r l hc]; simp [hs, hk]

/-- The rule determines what is written (no freedom). -/
theorem lens_unique {f g : (U : Universe) → THost U → THost U → Spec U → Spec U → Spec U}
    (hf : LensSpec f) (hg : LensSpec g) : ∀ U a b r l, f U a b r l = g U a b r l := by
  intro U a b r l
  funext c
  by_cases hc : c = U.tr
  · subst hc; rw [(hf U).transport, (hg U).transport]
  · by_cases hs : U.scope (resTr a b r l) c = true
    · by_cases hk : compat a b r l c
      · rw [(hf U).kept a b r l c hc hs hk, (hg U).kept a b r l c hc hs hk]
      · rw [(hf U).source_wins a b r l c hc hs hk, (hg U).source_wins a b r l c hc hs hk]
    · have hs' : U.scope (resTr a b r l) c = false := by simpa using hs
      rw [(hf U).dropped a b r l c hc hs', (hg U).dropped a b r l c hc hs']

theorem lens_is_transfer {cand : (U : Universe) → THost U → THost U → Spec U → Spec U → Spec U}
    (hc : LensSpec cand) : ∀ U a b r l, cand U a b r l = transfer a b r l :=
  lens_unique hc lens_exists

/-! ### Consequences -/

theorem keepTr_ctr {U : Universe} {a b : THost U} {t : Option U.V} {l : Spec U}
    (h : keepTr a b t l = true) : t.bind a.ctr = l U.tr ∧ t.bind b.ctr = t := by
  simp only [keepTr, Bool.and_eq_true, decide_eq_true_eq] at h
  exact ⟨h.1.1, h.1.2⟩

theorem keepTr_under {U : Universe} {a b : THost U} {t : Option U.V} {l : Spec U}
    (h : keepTr a b t l = true) (c : U.C) (hc : c ≠ U.tr) :
    under b t l c = under b ((l U.tr).bind b.ctr) l c := by
  simp only [keepTr, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true, Bool.or_eq_true] at h
  rcases h.2 c (U.complete c) with h' | h'
  · exact absurd h' hc
  · exact h'

theorem scope_ctr {U : Universe} (h : THost U) {o : Option U.V} (ho : o.bind h.ctr ≠ none) :
    U.scope (o.bind h.ctr) = U.scope o := by
  cases o with
  | none => simp at ho
  | some v =>
    cases hv : h.ctr v with
    | none => simp [hv] at ho
    | some w => simp only [Option.bind_some, hv]; exact h.ctr_scope v w hv

/-- Running a move twice is running it once (line P26, guard G5), for any source whose transport
the target holds. -/
theorem transfer_idem {U : Universe} (a b : THost U) (r l : Spec U)
    (hl : (l U.tr).bind b.ctr ≠ none) :
    transfer a b (transfer a b r l) l = transfer a b r l := by
  -- the transport, and the target host's view of it, are the same on both runs
  have h1 := transfer_tr a b r l
  have hRS : (resTr a b (transfer a b r l) l).bind b.ctr = (resTr a b r l).bind b.ctr ∧
      U.scope (resTr a b (transfer a b r l) l) = U.scope (resTr a b r l) := by
    by_cases k : keepTr a b (r U.tr) l = true
    · have hR : resTr a b r l = r U.tr := by simp [resTr, k]
      have ht : transfer a b r l U.tr = r U.tr := by rw [h1, hR, (keepTr_ctr k).2]
      have hR' : resTr a b (transfer a b r l) l = r U.tr := by simp only [resTr, ht, k, ite_true]
      rw [hR', hR]; exact ⟨rfl, rfl⟩
    · have hR : resTr a b r l = l U.tr := by simp [resTr, k]
      have ht : transfer a b r l U.tr = (l U.tr).bind b.ctr := by rw [h1, hR]
      have hR' : resTr a b (transfer a b r l) l =
          (if keepTr a b ((l U.tr).bind b.ctr) l then (l U.tr).bind b.ctr else l U.tr) := by
        simp only [resTr, ht]
      rw [hR', hR]
      split
      · exact ⟨stable_bind _ b.ctr_stable _, scope_ctr b hl⟩
      · exact ⟨rfl, rfl⟩
  have hRb := hRS.1
  have hS := hRS.2
  funext c
  by_cases hc : c = U.tr
  · subst hc; rw [transfer_tr, transfer_tr, hRb]
  · have e2 := transfer_ne a b r l hc
    rw [transfer_ne a b (transfer a b r l) l hc, hS, hRb]
    by_cases hs : U.scope (resTr a b r l) c = true
    · simp only [hs, ite_true]
      by_cases hk2 : compat a b (transfer a b r l) l c
      · simp only [hk2, ite_true]
      · simp only [hk2, ite_false]
        rw [e2]; simp only [hs, ite_true]
        by_cases hk : compat a b r l c
        · exfalso; apply hk2
          unfold compat; rw [hRb, e2]; simp only [hs, hk, ite_true]; exact hk
        · simp only [hk, ite_false]
    · rw [e2]; simp [hs]

/-- An entry freshly written from the source is left as it is (line P26). -/
theorem transfer_fresh {U : Universe} (a b : THost U) (l : Spec U) (hw : wf l)
    (hl : (l U.tr).bind b.ctr ≠ none) :
    transfer a b (proj b.toHost l) l = proj b.toHost l := by
  have hRb : (resTr a b (proj b.toHost l) l).bind b.ctr = (l U.tr).bind b.ctr := by
    unfold resTr
    rw [proj_t_tr]
    split
    · exact stable_bind _ b.ctr_stable _
    · rfl
  have hS : U.scope (resTr a b (proj b.toHost l) l) = U.scope (l U.tr) := by
    unfold resTr
    rw [proj_t_tr]
    split
    · exact scope_ctr b hl
    · rfl
  funext c
  by_cases hc : c = U.tr
  · subst hc; rw [transfer_tr, hRb, proj_t_tr]
  · rw [transfer_ne a b _ l hc, hS, hRb, proj_t_ne b l hc]
    by_cases hs : U.scope (l U.tr) c = true
    · simp only [hs, ite_true]
      split <;> rfl
    · have : l c = none := by
        cases h : l c with
        | none => rfl
        | some v => have := hw c (by simp [h]); simp_all
      simp [hs, this]

/-- Nothing of the source is lost beyond what the target host cannot hold (line P27): each value
the source has is written as the target host holds it, or the target's compatible value stays. -/
theorem transfer_carries {U : Universe} (a b : THost U) (r l : Spec U) (hw : wf l)
    (hl : (l U.tr).bind b.ctr ≠ none) {c : U.C} (hc : c ≠ U.tr) (hs : (l c).isSome) :
    transfer a b r l c = proj b.toHost l c ∨
      (transfer a b r l c = r c ∧ (r c).bind (a.carry (l U.tr) c) = l c) := by
  have hsl : U.scope (l U.tr) c = true := hw c hs
  have hln : l c ≠ none := by intro h; simp [h] at hs
  have hp : proj b.toHost l c = (l c).bind (b.carry ((l U.tr).bind b.ctr) c) := proj_t_ne b l hc
  rw [transfer_ne a b r l hc]
  by_cases k : keepTr a b (r U.tr) l = true
  · have hR : resTr a b r l = r U.tr := by simp [resTr, k]
    have hu := keepTr_under k c hc
    simp only [under, scope_ctr b hl, hsl, ite_true] at hu
    rw [← hp] at hu
    rw [hR, (keepTr_ctr k).2]
    by_cases hs2 : U.scope (r U.tr) c = true
    · simp only [hs2, ite_true] at hu ⊢
      by_cases hk : compat a b r l c
      · right; simp only [hk, ite_true, true_and]
        rcases hk.1 with h | h
        · exact absurd h hln
        · exact h
      · left; simp only [hk, ite_false]; exact hu
    · simp only [hs2, ite_false, Bool.false_eq_true] at hu ⊢
      left; exact hu
  · have hR : resTr a b r l = l U.tr := by simp [resTr, k]
    rw [hR]
    simp only [hsl, ite_true]
    by_cases hk : compat a b r l c
    · right; simp only [hk, ite_true, true_and]
      rcases hk.1 with h | h
      · exact absurd h hln
      · exact h
    · left; simp only [hk, ite_false]; exact hp.symm

/-- Into a profile, a move is save (line P25, D18). -/
theorem transfer_to_profile {U : Universe} (a : THost U) (r l : Spec U) :
    transfer a (THost.id U) r l = put a r l := by
  simp [transfer, put]

theorem resTr_bind_of_image {U : Universe} (a : THost U) (r l : Spec U)
    (hlt : (l U.tr).bind a.ctr = l U.tr) :
    (resTr a (THost.id U) r l).bind a.ctr = l U.tr := by
  unfold resTr
  split
  · next h => exact (keepTr_ctr h).1
  · exact hlt

/-- After a save, every value of the host entry is in the profile entry, as the host shows it
(line P24). The full lens law PutGet does not hold under merge: a value removed on the host stays
in the profile, as the PI's merge keeps what the source leaves unset; `save --replace` removes it.
`l` is decoded from the host: carried and well formed (line P6). -/
theorem put_get_some {U : Universe} (a : THost U) (r l : Spec U) (hl : proj a.toHost l = l)
    (hw : wf l) (hlt : l U.tr ≠ none) (c : U.C) (hc : (l c).isSome) :
    proj a.toHost (put a r l) c = l c := by
  have hlt' : (l U.tr).bind a.ctr = l U.tr := by
    have := congrFun hl U.tr; rwa [proj_t_tr] at this
  have hRa := resTr_bind_of_image a r l hlt'
  have hS : U.scope (resTr a (THost.id U) r l) = U.scope (l U.tr) := by
    unfold resTr
    split
    · next h =>
      have h1 := (keepTr_ctr h).1
      obtain ⟨w, hw'⟩ : ∃ w, l U.tr = some w := Option.ne_none_iff_exists'.mp hlt
      cases hr : r U.tr with
      | none => rw [hr] at h1; simp_all
      | some v =>
        rw [hr] at h1
        rw [hw'] at h1
        simp only [Option.bind_some] at h1
        rw [hw', a.ctr_scope v w h1]
    · rfl
  have hm : put a r l U.tr = resTr a (THost.id U) r l := by simp [put, mergeAB]
  by_cases hct : c = U.tr
  · subst hct; rw [proj_t_tr, hm, hRa]
  · rw [proj_t_ne a _ hct, hm, hRa]
    have hlc : (l c).bind (a.carry (l U.tr) c) = l c := by
      have := congrFun hl c; rwa [proj_t_ne a l hct, hlt'] at this
    have hln : l c ≠ none := by intro h; simp [h] at hc
    simp only [put, mergeAB, hct, ite_false, hS, hw c hc, ite_true]
    split
    · next h =>
      rcases h.1 with h' | h'
      · exact absurd h' hln
      · exact h'
    · exact hlc

/-- Saving right after an apply changes nothing (lens law GetPut, line P24), when the host holds
the profile entry's transport (otherwise the apply wrote nothing). -/
theorem get_put {U : Universe} (a : THost U) (r : Spec U) (hw : wf r)
    (hrt : (r U.tr).bind a.ctr ≠ none) :
    put a r (proj a.toHost r) = r := by
  have hk : keepTr a (THost.id U) (r U.tr) (proj a.toHost r) = true := by
    simp only [keepTr, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true, Bool.or_eq_true]
    refine ⟨⟨by rw [proj_t_tr], by simp [THost.id]⟩, fun c _ => ?_⟩
    by_cases hc : c = U.tr
    · left; exact hc
    · right
      have e : ((r U.tr).bind a.ctr).bind some = (r U.tr).bind a.ctr := by
        cases (r U.tr).bind a.ctr <;> rfl
      simp only [under, proj_t_tr, THost.id, e, scope_ctr a hrt]
  have hR : resTr a (THost.id U) r (proj a.toHost r) = r U.tr := by simp [resTr, hk]
  funext c
  by_cases hc : c = U.tr
  · subst hc; simp [put, mergeAB, hR]
  · simp only [put, mergeAB, hc, ite_false, hR]
    by_cases hs : U.scope (r U.tr) c = true
    · simp only [hs, ite_true]
      have hk : compat a (THost.id U) r (proj a.toHost r) c := by
        unfold compat
        rw [proj_t_tr, proj_t_ne a r hc]
        refine ⟨Or.inr rfl, ?_⟩
        simp [THost.id]
      simp [hk]
    · have : r c = none := by
        cases h : r c with
        | none => rfl
        | some v => have := hw c (by simp [h]); simp_all
      simp [hs, this]

/-- A save never writes a concept outside its transport (line P28). -/
theorem put_wf {U : Universe} (a : THost U) (r l : Spec U) : wf (put a r l) := by
  intro c hc
  have hm : put a r l U.tr = resTr a (THost.id U) r l := by simp [put, mergeAB]
  rw [hm]
  by_cases h : c = U.tr
  · subst h
    unfold resTr
    split <;> exact U.scope_tr _
  · by_cases hs : U.scope (resTr a (THost.id U) r l) c = true
    · exact hs
    · simp [put, mergeAB, h, hs] at hc

/-- Saving the same host entry twice is saving it once (line P24b). -/
theorem put_idem {U : Universe} (a : THost U) (r l : Spec U) (hlt : l U.tr ≠ none) :
    put a (put a r l) l = put a r l := by
  have h := transfer_idem a (THost.id U) r l (by
    cases hl : l U.tr with
    | none => exact absurd hl hlt
    | some v => simp [THost.id])
  simpa only [transfer_to_profile] using h

/-- Claude Code's case (line P23) is a per-transport host: `Hws`, which drops headers on transport
`1` as Claude Code drops `oauth` on `ws`, is `THws`. -/
def THws : THost U0 where
  ctr := some
  carry := fun T c v => if c = .headers ∧ T = some 1 then none else some v
  ctr_stable := by intro v w h; simp_all
  carry_stable := by intro T c v w h; split at h <;> simp_all
  ctr_scope := by intro _ _ _; rfl

theorem Hws_is_THws (s : Spec U0) : proj Hws s = proj THws.toHost s := by
  funext c
  cases c <;> cases h : s .transport <;> simp [proj, Hws, THost.toHost, THws, h] <;>
    cases s .headers <;> simp

/-! ### What a move loses (line P27, third review F2)

The plan states the source's losses on the target host, `losses b l`, and blocks a source with
`blocked b l`. Both are computed on the source alone. That is sound because a move loses no value
of the source that the target host could hold: every value lost is in `losses b l`, every required
value dropped makes `blocked b l` true. The target's transport stays only when it costs the source
nothing (`keepTr`), which is what makes this hold. -/

/-- How the source host shows a value of concept `c`. -/
def shown {U : Universe} (a : THost U) (l : Spec U) (c : U.C) (v : Option U.V) : Option U.V :=
  if c = U.tr then v.bind a.ctr else v.bind (a.carry (l U.tr) c)

/-- A value of the source that the move does not write, other than one replaced by the target's
compatible value, is a stated loss of the source on the target host. -/
theorem move_loss_stated {U : Universe} (a b : THost U) (r l : Spec U) (hw : wf l)
    (hl : (l U.tr).bind b.ctr ≠ none) (c : U.C) (hs : (l c).isSome)
    (hne : transfer a b r l c ≠ l c)
    (hnk : ¬ (transfer a b r l c = r c ∧ shown a l c (r c) = l c)) :
    c ∈ losses b.toHost l := by
  rw [mem_losses_iff]
  by_cases hc : c = U.tr
  · subst hc
    rw [transfer_tr] at hne hnk
    by_cases k : keepTr a b (r U.tr) l = true
    · have hR : resTr a b r l = r U.tr := by simp [resTr, k]
      exfalso; apply hnk
      rw [hR, (keepTr_ctr k).2]
      exact ⟨rfl, by simp [shown, (keepTr_ctr k).1]⟩
    · have hR : resTr a b r l = l U.tr := by simp [resTr, k]
      rw [hR] at hne
      rw [proj_t_tr]; exact fun h => hne h.symm
  · rcases transfer_carries a b r l hw hl hc hs with h | h
    · rw [← h]; exact fun h' => hne h'.symm
    · exfalso; apply hnk
      exact ⟨h.1, by simp only [shown, hc, ite_false]; exact h.2⟩

/-- A move drops a value of the source only when the target host cannot hold it: a required one
makes the source blocked on the target host, so the plan never writes it (lines P7, P27). -/
theorem move_drop_stated {U : Universe} (a b : THost U) (r l : Spec U) (hw : wf l)
    (hl : (l U.tr).bind b.ctr ≠ none) (c : U.C) (hs : (l c).isSome)
    (hn : transfer a b r l c = none) :
    proj b.toHost l c = none := by
  have hln : l c ≠ none := by intro h; simp [h] at hs
  by_cases hc : c = U.tr
  · subst hc
    exfalso
    rw [transfer_tr] at hn
    by_cases k : keepTr a b (r U.tr) l = true
    · have hR : resTr a b r l = r U.tr := by simp [resTr, k]
      rw [hR, (keepTr_ctr k).2] at hn
      have h1 := (keepTr_ctr k).1
      rw [hn] at h1
      exact hln (by simpa using h1.symm)
    · have hR : resTr a b r l = l U.tr := by simp [resTr, k]
      rw [hR] at hn; exact hl hn
  · rcases transfer_carries a b r l hw hl hc hs with h | h
    · rw [← h]; exact hn
    · exfalso
      have h2 := h.2
      rw [← h.1, hn] at h2
      exact hln (by simpa using h2.symm)

/-- Three remote protocols (`1` http, `2` auto, `3` sse); `url` and `headers` exist under each. -/
inductive C2 where
  | transport | url | headers
  deriving DecidableEq, Repr

abbrev U2 : Universe where
  C := C2
  V := Nat
  decC := inferInstance
  decV := inferInstance
  all := [.transport, .url, .headers]
  complete := by intro c; cases c <;> simp
  nodup := by decide
  required := fun c => c == .transport || c == .url
  tr := .transport
  scope := fun _ _ => true
  scope_tr := by intro _; rfl

/-- A host with no protocol label: it shows every protocol as auto (Kiro, a bare Gemini `url`). -/
def Hbare : THost U2 where
  ctr := fun _ => some 2
  carry := fun _ _ v => some v
  ctr_stable := by intro v w h; simp_all
  carry_stable := by intro _ _ v w h; simp_all
  ctr_scope := by intro _ _ _; rfl

/-- A host with labels that holds no headers under sse. -/
def Hlabel : THost U2 where
  ctr := some
  carry := fun T c v => if c = .headers ∧ T = some 3 then none else some v
  ctr_stable := by intro v w h; simp_all
  carry_stable := by intro T c v w h; split at h <;> simp_all
  ctr_scope := by intro _ _ _; rfl

def s2 (t u h : Option Nat) : Spec U2 := fun x =>
  match x with
  | .transport => t
  | .url => u
  | .headers => h

/-- The third review's case (F2): a source entry with headers on a host without labels, moved onto
an sse entry of the same url on a host that holds no headers under sse. Keeping sse would cost the
headers, so the result takes the source's transport and keeps them. -/
theorem example_transport_not_kept :
    transfer Hbare Hlabel (s2 (some 3) (some 5) none) (s2 (some 2) (some 5) (some 7)) =
      s2 (some 2) (some 5) (some 7) := by
  apply (specEq_iff _ _).mp; decide +kernel

/-- Onto an http entry, which holds headers, the target's transport stays. -/
theorem example_transport_kept :
    transfer Hbare Hlabel (s2 (some 1) (some 5) none) (s2 (some 2) (some 5) (some 7)) =
      s2 (some 1) (some 5) (some 7) := by
  apply (specEq_iff _ _).mp; decide +kernel

/-- A host with labels that holds no url under sse. -/
def Hlabel2 : THost U2 where
  ctr := some
  carry := fun T c v => if c = .url ∧ T = some 3 then none else some v
  ctr_stable := by intro v w h; simp_all
  carry_stable := by intro T c v w h; split at h <;> simp_all
  ctr_scope := by intro _ _ _; rfl

/-- The same shape with the required url: keeping sse would drop it, so sse does not stay. -/
theorem example_required_kept :
    transfer Hbare Hlabel2 (s2 (some 3) (some 5) none) (s2 (some 2) (some 5) none) =
      s2 (some 2) (some 5) none := by
  apply (specEq_iff _ _).mp; decide +kernel

/-- The target values a move removes: the target has them and the result does not (line P25b,
fourth review W4-1). A concept can be both a target drop and a loss of the source.
A value the source leaves unset is kept only where the target host holds it under the result's
transport. -/
def targetDrops {U : Universe} (a b : THost U) (r l : Spec U) : List U.C :=
  U.all.filter (fun c => (r c).isSome && (transfer a b r l c).isNone)

/-- The fourth review's case: the profile moves an http server with headers to sse, which this host
holds without headers. The source loses nothing; the target's headers are dropped, and listed. -/
theorem example_target_drop :
    losses Hlabel.toHost (s2 (some 3) (some 5) none) = [] ∧
    targetDrops (THost.id U2) Hlabel (s2 (some 1) (some 5) (some 7)) (s2 (some 3) (some 5) none) =
      [.headers] := by
  constructor <;> decide +kernel

/-- A move that removes a target value always changes the entry: it is never `=` (line P25b). -/
theorem drop_means_changed {U : Universe} (a b : THost U) (r l : Spec U)
    (h : targetDrops a b r l ≠ []) : transfer a b r l ≠ r := by
  intro he
  apply h
  unfold targetDrops
  rw [he, List.filter_eq_nil_iff]
  intro c _
  cases r c <;> simp

/-- The earlier rule kept the target's transport whenever the source host showed it as its own. -/
def resTrOld {U : Universe} (a b : THost U) (r l : Spec U) : Option U.V :=
  if (r U.tr).bind a.ctr = l U.tr ∧ (r U.tr).bind b.ctr = r U.tr then r U.tr else l U.tr

/-- It is excluded: the law's transport differs from it on the reviewer's case. -/
theorem resTrOld_excluded :
    resTrOld Hbare Hlabel (s2 (some 3) (some 5) none) (s2 (some 2) (some 5) (some 7)) ≠
      resTr Hbare Hlabel (s2 (some 3) (some 5) none) (s2 (some 2) (some 5) (some 7)) := by
  decide +kernel

/-! ### Examples: one stdio-only host without `enabled` (Claude Desktop's shape) -/

inductive C1 where
  | transport | enabled | command | url
  deriving DecidableEq, Repr

/-- Transport `0` is stdio, `1` http. `command` exists only under stdio, `url` only under http. -/
abbrev U1 : Universe where
  C := C1
  V := Nat
  decC := inferInstance
  decV := inferInstance
  all := [.transport, .enabled, .command, .url]
  complete := by intro c; cases c <;> simp
  nodup := by decide
  required := fun c => c == .transport || c == .command || c == .url
  tr := .transport
  scope := fun T c => match c with
    | .command => T == some 0
    | .url => T == some 1
    | _ => true
  scope_tr := by intro T; rfl

/-- Stdio only, no `enabled` (Claude Desktop's shape: `{command, args?, env?}`). -/
def Hstdio : THost U1 where
  ctr := fun v => if v = 0 then some 0 else none
  carry := fun _ c v => match c with
    | .enabled => none
    | .url => none
    | _ => some v
  ctr_stable := by intro v w h; split at h <;> simp_all
  carry_stable := by intro _ c v w h; cases c <;> simp_all
  ctr_scope := by intro v w h; split at h <;> simp_all

def Hfull : THost U1 := THost.id U1

/-- Build a `U1` server from its four values. -/
def sp (t e c u : Option Nat) : Spec U1 := fun x =>
  match x with
  | .transport => t
  | .enabled => e
  | .command => c
  | .url => u

/-- The reviewer's case (second review, P2-1): the profile holds a disabled http server, the host
a same-name stdio bridge. Save takes the bridge, drops the url (stdio has none) and keeps the
profile's `enabled`, which the host cannot hold. -/
theorem example_save_bridge :
    put Hstdio (sp (some 1) (some 0) none (some 5)) (sp (some 0) none (some 3) none) =
      sp (some 0) (some 0) (some 3) none := by
  apply (specEq_iff _ _).mp; decide +kernel

/-- M6: apply from Claude Desktop (no `enabled`) to a host where the user disabled the server
keeps it disabled: nothing is written. -/
theorem example_apply_keeps_disabled :
    transfer Hstdio Hfull (sp (some 0) (some 0) (some 3) none) (sp (some 0) none (some 3) none) =
      sp (some 0) (some 0) (some 3) none := by
  apply (specEq_iff _ _).mp; decide +kernel

/-- Where they differ, the source wins and the compatible rest stays. -/
theorem example_source_wins :
    transfer Hstdio Hfull (sp (some 0) (some 0) (some 3) none) (sp (some 0) none (some 4) none) =
      sp (some 0) (some 0) (some 4) none := by
  apply (specEq_iff _ _).mp; decide +kernel

/-- The PI's merge (M5, clarified after the third review): apply from a profile whose server leaves
`enabled` unset keeps the server the user disabled on the host, and writes the new command. The
strict copy, which re-enables it, is `apply --replace`. -/
theorem example_apply_keeps_unset :
    transfer (THost.id U1) Hfull (sp (some 0) (some 0) (some 3) none) (sp (some 0) none (some 4) none) =
      sp (some 0) (some 0) (some 4) none := by
  apply (specEq_iff _ _).mp; decide +kernel

/-- A transport change: the target's stdio entry becomes the source's http server; its command,
which http does not have, goes; `enabled`, which the source host cannot hold, stays. -/
theorem example_transport_change :
    transfer Hstdio Hfull (sp (some 0) (some 0) (some 3) none) (sp (some 1) none none (some 5)) =
      sp (some 1) (some 0) none (some 5) := by
  apply (specEq_iff _ _).mp; decide +kernel

/-- The PI's example on `U0` (D18): the profile's server is disabled, the host has no `enabled`.
After an apply and an edit of the header on the host, a save takes the new header and keeps
`enabled`. -/
def TH0 : THost U0 := THost.ofCarry carry0
  (by intro c v w h; cases c <;> simp_all [carry0] <;> split at h <;> simp_all)
  (by intro _ _ _; rfl)

theorem example_save_keeps_enabled :
    put TH0 s0 (fun c => if c = .headers then some 9 else proj TH0.toHost s0 c) =
      (fun c => if c = .headers then some 9 else s0 c) := by
  apply (specEq_iff _ _).mp; decide +kernel

/-- A host that rewrites header `7` as `8` (a dropped default, say). -/
def carryChg : C0 → Nat → Option Nat
  | .headers, v => if v = 7 then some 8 else some v
  | _, v => some v

def THchg : THost U0 := THost.ofCarry carryChg
  (by intro c v w h; cases c <;> simp_all [carryChg] <;> split at h <;> simp_all <;> omega)
  (by intro _ _ _; rfl)

/-- Not a law (line P24c): saving one host entry and then the original does not give back the
profile entry, because the host never held the profile's `7`. Saving twice is saving once only for
the same host entry (`put_idem`). -/
theorem put_put_fails :
    put THchg (put THchg s0 (fun c => if c = .headers then some 9 else proj THchg.toHost s0 c))
        (proj THchg.toHost s0) .headers ≠
      put THchg s0 (proj THchg.toHost s0) .headers := by
  decide +kernel

/-! ### Non-witnesses: rules the PI's answer excludes -/

/-- Keep the target's compatible values whatever the transport (the first model): a url survives
on a stdio server. -/
def keepAcross (U : Universe) (a b : THost U) (r l : Spec U) : Spec U :=
  proj b.toHost (fun c => if c = U.tr then resTr a b r l
    else if (r c).bind (a.carry (l U.tr) c) = l c then r c else l c)

theorem keepAcross_excluded : ¬ LensSpec keepAcross := by
  intro h
  have := (h U1).dropped Hstdio (THost.id U1) (sp (some 1) (some 0) none (some 5))
    (sp (some 0) none (some 3) none) .url (by decide) (by decide +kernel)
  revert this; decide +kernel

/-- The source replaces the target (the alternative to M6): a disabled server is re-enabled. This is
the exact mode (`apply --replace`, `save --replace`), not the default. -/
def replaceAll (U : Universe) (_a b : THost U) (_r l : Spec U) : Spec U := proj b.toHost l

theorem replaceAll_excluded : ¬ LensSpec replaceAll := by
  intro h
  have := (h U1).kept Hstdio Hfull (sp (some 0) (some 0) (some 3) none)
    (sp (some 0) none (some 3) none) .enabled (by decide) (by decide +kernel) (by decide +kernel)
  revert this; decide +kernel

/-- Unset means "the default" (the second model): a value the source leaves unset overwrites the
target's, so apply from a profile is the strict copy and merge and `--replace` coincide. -/
def overwriteUnset (U : Universe) (a b : THost U) (r l : Spec U) : Spec U :=
  proj b.toHost (fun c => if c = U.tr then resTr a b r l
    else if U.scope (resTr a b r l) c then
      (if (r c).bind (a.carry (l U.tr) c) = l c then r c else l c)
    else none)

theorem overwriteUnset_excluded : ¬ LensSpec overwriteUnset := by
  intro h
  have := (h U1).kept (THost.id U1) Hfull (sp (some 0) (some 0) (some 3) none)
    (sp (some 0) none (some 4) none) .enabled (by decide) (by decide +kernel) (by decide +kernel)
  revert this; decide +kernel

/-- The target wins (an existing entry is never touched). -/
def targetWins (U : Universe) (_a b : THost U) (r _l : Spec U) : Spec U := proj b.toHost r

theorem targetWins_excluded : ¬ LensSpec targetWins := by
  intro h
  have := (h U1).source_wins Hstdio Hfull (sp (some 0) (some 0) (some 3) none)
    (sp (some 0) none (some 4) none) .command (by decide) (by decide +kernel) (by decide +kernel)
  revert this; decide +kernel


end Projection
