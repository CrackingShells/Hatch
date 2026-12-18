/-!
# WriteMerge: how a batch of entry changes is written into one host file

Every write verb (apply, unapply, add, remove, restore, save) ends here: one file, a batch of
named changes, and a result file. This file fixes what the result is:

* entries the batch does not name are left alone, in value, layout and order (G4);
* a replaced entry keeps its position and its layout (I4, D11);
* a removed entry disappears, and nothing else moves (I4);
* new entries are appended in name order (D20), in the layout of the entries that remain after
  the batch's removals; when none remain, or they use more than one layout, the codec's default
  layout (D11, D19);
* what is not an entry (other keys, comments the format keeps) passes through unchanged (G4);
* a file that does not parse is never written (G4);
* a batch that changes nothing writes nothing, and creates no file (G4).

Names, layouts, entries and the rest of the file are abstract: they are per-host facts.
-/

namespace WriteMerge

set_option linter.unusedSectionVars false

/-! ## Files and batches -/

/-- A parsed host file: its entries in file order, each with its name and layout, and the rest
of the file, which Hatch does not model. -/
structure File (N L E R : Type) where
  entries : List (N × L × E)
  rest : R
  deriving DecidableEq, Repr

/-- What the codec found at the address. -/
inductive Source (N L E R : Type) where
  | missing
  | unparseable
  | parsed (f : File N L E R)

/-- One change to one named entry. -/
inductive Op (E : Type) where
  | put (e : E)
  | remove
  deriving DecidableEq, Repr

abbrev Batch (N E : Type) := List (N × Op E)

/-- What the codec supplies: its default layout, the rest of a new file, and the order of names
(alphabetical, D20). -/
structure Ctx (N L R : Type) where
  default : L
  emptyRest : R
  le : N → N → Bool

/-- What a write does to one file. -/
inductive Outcome (N L E R : Type) where
  | failed
  | refused
  | unchanged
  | write (f : File N L E R)
  deriving DecidableEq, Repr

/-! ## Sorting by name

An insertion sort by structural recursion, so the examples evaluate by `decide` (core's
`List.mergeSort` is well-founded and does not reduce in the kernel). Any sort gives the same
list for a total order on distinct names; this one is only the reference. -/

section Sorting
variable {α : Type} (le : α → α → Bool)

def insertBy (x : α) : List α → List α
  | [] => [x]
  | y :: ys => if le x y then x :: y :: ys else y :: insertBy x ys

def sortBy : List α → List α
  | [] => []
  | x :: xs => insertBy le x (sortBy xs)

variable {le}

theorem perm_insertBy (x : α) : ∀ l : List α, (insertBy le x l).Perm (x :: l)
  | [] => List.Perm.refl _
  | y :: ys => by
    simp only [insertBy]
    split
    · exact List.Perm.refl _
    · exact ((perm_insertBy x ys).cons y).trans (List.Perm.swap x y ys)

theorem perm_sortBy : ∀ l : List α, (sortBy le l).Perm l
  | [] => List.Perm.refl _
  | x :: xs => (perm_insertBy x _).trans ((perm_sortBy xs).cons x)

theorem sorted_insertBy (trans : ∀ a b c, le a b = true → le b c = true → le a c = true)
    (total : ∀ a b, (le a b || le b a) = true) (x : α) :
    ∀ l : List α, l.Pairwise (fun a b => le a b = true) →
      (insertBy le x l).Pairwise (fun a b => le a b = true)
  | [], _ => by simp [insertBy]
  | y :: ys, h => by
    obtain ⟨h1, h2⟩ := List.pairwise_cons.mp h
    simp only [insertBy]
    split
    · rename_i hxy
      refine List.Pairwise.cons ?_ h
      intro z hz
      rcases List.mem_cons.mp hz with rfl | hz
      · exact hxy
      · exact trans x y z hxy (h1 z hz)
    · rename_i hxy
      have hyx : le y x = true := by
        have := total x y; simp only [hxy, Bool.false_or] at this; exact this
      refine List.Pairwise.cons ?_ (sorted_insertBy trans total x ys h2)
      intro z hz
      rcases List.mem_cons.mp ((perm_insertBy x ys).mem_iff.mp hz) with rfl | hz
      · exact hyx
      · exact h1 z hz

theorem sorted_sortBy (trans : ∀ a b c, le a b = true → le b c = true → le a c = true)
    (total : ∀ a b, (le a b || le b a) = true) :
    ∀ l : List α, (sortBy le l).Pairwise (fun a b => le a b = true)
  | [] => List.Pairwise.nil
  | x :: xs => sorted_insertBy trans total x _ (sorted_sortBy trans total xs)

end Sorting

section
variable {N L E R : Type} [DecidableEq N] [DecidableEq L] [DecidableEq E] [DecidableEq R]

/-- The change a batch makes to a name, if any. -/
def lookup : Batch N E → N → Option (Op E)
  | [], _ => none
  | (m, op) :: b, n => if m = n then some op else lookup b n

/-- What happens to one existing entry (lines W2, W3, W4). -/
def step (b : Batch N E) : N × L × E → Option (N × L × E)
  | (n, l, e) =>
    match lookup b n with
    | none => some (n, l, e)
    | some (.put e') => some (n, l, e')
    | some .remove => none

def names (f : File N L E R) : List N := f.entries.map (·.1)

/-- The layout a new entry takes, given the entries that remain after the batch's removals
(line W6, D11, D19). -/
def layoutFor (c : Ctx N L R) (es : List (N × L × E)) : L :=
  match es with
  | [] => c.default
  | (_, l, _) :: rest => if rest.all (fun x => x.2.1 == l) then l else c.default

/-- The puts whose names are not yet in the file, in batch order (line W5). -/
def newPuts (b : Batch N E) (f : File N L E R) : List (N × E) :=
  b.filterMap fun p =>
    match p.2 with
    | .put e => if p.1 ∈ names f then none else some (p.1, e)
    | .remove => none

/-- A batch is refused on a file when it names one entry twice, or names an entry the file holds
twice (lines W8, W9). -/
def refused (b : Batch N E) (f : File N L E R) : Bool :=
  !decide (b.map (·.1)).Nodup || b.any (fun p => decide (2 ≤ (names f).count p.1))

/-- The file a missing source stands for. -/
def emptyFile (c : Ctx N L R) : File N L E R := ⟨[], c.emptyRest⟩

/-- The new entries in name order (line W5, D20). -/
def sortedPuts (c : Ctx N L R) (b : Batch N E) (f : File N L E R) : List (N × E) :=
  sortBy (fun p q => c.le p.1 q.1) (newPuts b f)

/-- The file the batch should produce. -/
def merged (c : Ctx N L R) (b : Batch N E) (f : File N L E R) : File N L E R :=
  ⟨f.entries.filterMap (step b) ++
     (sortedPuts c b f).map (fun p => (p.1, layoutFor c (f.entries.filterMap (step b)), p.2)),
   f.rest⟩

/-- The outcome of an accepted batch: nothing to write when the file would not change (line W17,
G4). -/
def outcomeOf (c : Ctx N L R) (b : Batch N E) (f : File N L E R) : Outcome N L E R :=
  if merged c b f = f then .unchanged else .write (merged c b f)

/-- What is required of a merge at fixed types. -/
structure MergeLaw (c : Ctx N L R) (m : Source N L E R → Batch N E → Outcome N L E R) :
    Prop where
  /-- A file that does not parse is never written (line W10, G4). -/
  unparseable : ∀ b, m .unparseable b = .failed
  /-- A missing file behaves as an empty one with the codec's rest (line W7); when the batch
  changes nothing, no file is created (line W17). -/
  missing : ∀ b, m .missing b = m (.parsed (emptyFile c)) b
  /-- A refused batch writes nothing (lines W8, W9). -/
  refuse : ∀ f b, refused b f = true → m (.parsed f) b = .refused
  /-- Otherwise: existing entries stepped in place, then new ones appended in name order in the
  surviving entries' layout, the rest unchanged; nothing is written if nothing changes (lines W1
  to W6, W17). -/
  write : ∀ f b, refused b f = false → m (.parsed f) b = outcomeOf c b f

end

/-- A candidate: a merge for every choice of names, layouts, entries and rest. -/
structure Merger where
  run : ∀ {N L E R : Type} [DecidableEq N] [DecidableEq L] [DecidableEq E] [DecidableEq R],
    Ctx N L R → Source N L E R → Batch N E → Outcome N L E R

/-- The spec: the law holds at every type (the types are per-host facts). -/
abbrev MergeSpec (m : Merger) : Prop :=
  ∀ (N L E R : Type) [DecidableEq N] [DecidableEq L] [DecidableEq E] [DecidableEq R]
    (c : Ctx N L R),
    MergeLaw c (fun (s : Source N L E R) (b : Batch N E) => m.run c s b)

/-! ## The model -/

def decideOut {N L E R : Type} [DecidableEq N] [DecidableEq L] [DecidableEq E] [DecidableEq R]
    (c : Ctx N L R) (b : Batch N E) (f : File N L E R) : Outcome N L E R :=
  if refused b f then .refused else outcomeOf c b f

def model : Merger := ⟨fun c s b =>
  match s with
  | .unparseable => .failed
  | .missing => decideOut c b (emptyFile c)
  | .parsed f => decideOut c b f⟩

/-- Existence (line W11). -/
theorem merge_exists : MergeSpec model := by
  intro N L E R _ _ _ _ c
  refine ⟨fun b => rfl, fun b => rfl, ?_, ?_⟩
  · intro f b h; simp [model, decideOut, h]
  · intro f b h; simp [model, decideOut, h]

/-- Uniqueness (line W12): two merges satisfying the spec agree on every input. -/
theorem merge_unique {m₁ m₂ : Merger} (h₁ : MergeSpec m₁) (h₂ : MergeSpec m₂)
    (N L E R : Type) [DecidableEq N] [DecidableEq L] [DecidableEq E] [DecidableEq R]
    (c : Ctx N L R) (s : Source N L E R) (b : Batch N E) : m₁.run c s b = m₂.run c s b := by
  have l₁ := h₁ N L E R c
  have l₂ := h₂ N L E R c
  have hp : ∀ f, m₁.run c (.parsed f) b = m₂.run c (.parsed f) b := by
    intro f
    cases hr : refused b f
    · rw [l₁.write f b hr, l₂.write f b hr]
    · rw [l₁.refuse f b hr, l₂.refuse f b hr]
  cases s with
  | missing => rw [l₁.missing, l₂.missing, hp]
  | unparseable => rw [l₁.unparseable, l₂.unparseable]
  | parsed f => exact hp f

/-! ## Lemmas -/

section
variable {N L E R : Type} [DecidableEq N] [DecidableEq L] [DecidableEq E] [DecidableEq R]

theorem lookup_of_mem {b : Batch N E} (hb : (b.map (·.1)).Nodup) {n : N} {op : Op E}
    (h : (n, op) ∈ b) : lookup b n = some op := by
  induction b with
  | nil => simp at h
  | cons p b ih =>
    obtain ⟨m, op'⟩ := p
    simp only [List.map_cons, List.nodup_cons, List.mem_map] at hb
    simp only [List.mem_cons, Prod.mk.injEq] at h
    simp only [lookup]
    rcases h with ⟨rfl, rfl⟩ | h
    · simp
    · have hne : m ≠ n := by
        intro e; subst e
        exact hb.1 ⟨(m, op), h, rfl⟩
      simp [hne, ih hb.2 h]

theorem lookup_none_iff (b : Batch N E) (n : N) : lookup b n = none ↔ n ∉ b.map (·.1) := by
  induction b with
  | nil => simp [lookup]
  | cons p b ih =>
    obtain ⟨m, op⟩ := p
    simp only [lookup, List.map_cons, List.mem_cons]
    by_cases h : m = n
    · subst h; simp
    · simp [h, ih, Ne.symm h]

theorem mem_newPuts {b : Batch N E} {f : File N L E R} {n : N} {e : E}
    (h : (n, e) ∈ newPuts b f) : (n, Op.put e) ∈ b ∧ n ∉ names f := by
  simp only [newPuts, List.mem_filterMap] at h
  obtain ⟨⟨m, op⟩, hm, hp⟩ := h
  cases op with
  | put e' =>
    simp only at hp
    split at hp
    · simp at hp
    · rename_i hn
      simp only [Option.some.injEq, Prod.mk.injEq] at hp
      obtain ⟨rfl, rfl⟩ := hp
      exact ⟨hm, hn⟩
  | remove => simp at hp

theorem step_name {b : Batch N E} {x y : N × L × E} (h : step b x = some y) : y.1 = x.1 := by
  obtain ⟨n, l, e⟩ := x
  simp only [step] at h
  split at h <;> simp_all <;> (obtain rfl := h; rfl)

theorem step_layout {b : Batch N E} {x y : N × L × E} (h : step b x = some y) :
    y.2.1 = x.2.1 := by
  obtain ⟨n, l, e⟩ := x
  simp only [step] at h
  split at h <;> simp_all <;> (obtain rfl := h; rfl)

theorem step_idem {b : Batch N E} {x y : N × L × E} (h : step b x = some y) :
    step b y = some y := by
  obtain ⟨n, l, e⟩ := x
  simp only [step] at h ⊢
  split at h
  · rename_i hl; simp only [Option.some.injEq] at h; subst h; simp [hl]
  · rename_i e' hl; simp only [Option.some.injEq] at h; subst h; simp [hl]
  · simp at h

theorem filterMap_idem {α : Type} (g : α → Option α) (hg : ∀ x y, g x = some y → g y = some y) :
    ∀ xs : List α, (xs.filterMap g).filterMap g = xs.filterMap g
  | [] => rfl
  | x :: xs => by
    cases hx : g x with
    | none => simp [hx, filterMap_idem g hg xs]
    | some y => simp [hx, hg x y hx, filterMap_idem g hg xs]

theorem filterMap_fixed {α : Type} (g : α → Option α) :
    ∀ xs : List α, (∀ x ∈ xs, g x = some x) → xs.filterMap g = xs
  | [], _ => rfl
  | x :: xs, h => by
    simp [h x (by simp), filterMap_fixed g xs (fun y hy => h y (by simp [hy]))]

theorem names_filterMap_sublist (b : Batch N E) :
    ∀ xs : List (N × L × E), ((xs.filterMap (step b)).map (·.1)).Sublist (xs.map (·.1))
  | [] => by simp
  | x :: xs => by
    have ih := names_filterMap_sublist b xs
    cases hx : step b x with
    | none =>
      simp only [List.filterMap_cons, hx, List.map_cons]
      exact ih.cons _
    | some y =>
      simp only [List.filterMap_cons, hx, List.map_cons, step_name hx]
      exact ih.cons_cons _

theorem newPuts_names_sublist (b : Batch N E) (f : File N L E R) :
    ((newPuts b f).map (·.1)).Sublist (b.map (·.1)) := by
  unfold newPuts
  induction b with
  | nil => simp
  | cons p b ih =>
    obtain ⟨m, op⟩ := p
    cases op with
    | put e =>
      by_cases hm : m ∈ names f
      · simp only [List.filterMap_cons, hm, ite_true, List.map_cons]
        exact ih.cons _
      · simp only [List.filterMap_cons, hm, ite_false, List.map_cons]
        exact ih.cons_cons _
    | remove =>
      simp only [List.filterMap_cons, List.map_cons]
      exact ih.cons _

theorem not_refused {b : Batch N E} {f : File N L E R} (h : refused b f = false) :
    (b.map (·.1)).Nodup ∧ ∀ p ∈ b, (names f).count p.1 < 2 := by
  simp only [refused, Bool.or_eq_false_iff, Bool.not_eq_false', decide_eq_true_eq,
    List.any_eq_false, decide_eq_true_eq, Nat.not_le] at h
  exact h

end

/-! ## Consequences, proved from the spec for any candidate -/

section
variable {N L E R : Type} [DecidableEq N] [DecidableEq L] [DecidableEq E] [DecidableEq R]

/-- The output of an accepted batch. -/
theorem output {m : Merger} (hm : MergeSpec m) (c : Ctx N L R) (f : File N L E R)
    (b : Batch N E) (h : refused b f = false) : m.run c (.parsed f) b = outcomeOf c b f :=
  (hm N L E R c).write f b h

theorem mem_sortedPuts {c : Ctx N L R} {b : Batch N E} {f : File N L E R} {p : N × E} :
    p ∈ sortedPuts c b f ↔ p ∈ newPuts b f := (perm_sortBy _).mem_iff

theorem sortedPuts_perm (c : Ctx N L R) (b : Batch N E) (f : File N L E R) :
    (sortedPuts c b f).Perm (newPuts b f) := perm_sortBy _

/-- New entries come in name order (line W5, D20), for any total, transitive order. -/
theorem new_sorted (c : Ctx N L R) (b : Batch N E) (f : File N L E R)
    (trans : ∀ x y z, c.le x y = true → c.le y z = true → c.le x z = true)
    (total : ∀ x y, (c.le x y || c.le y x) = true) :
    (sortedPuts c b f).Pairwise (fun p q => c.le p.1 q.1 = true) :=
  sorted_sortBy (fun a b d h1 h2 => trans a.1 b.1 d.1 h1 h2) (fun a b => total a.1 b.1) _

/-- Entries the batch does not name are unchanged and keep their relative order (line W1, G4). -/
theorem untargeted_unchanged (c : Ctx N L R) (f : File N L E R) (b : Batch N E) :
    (merged c b f).entries.filter (fun x => !decide (x.1 ∈ b.map (·.1))) =
      f.entries.filter (fun x => !decide (x.1 ∈ b.map (·.1))) := by
  simp only [merged, List.filter_append]
  have hnew : ((sortedPuts c b f).map
      (fun p => (p.1, layoutFor c (f.entries.filterMap (step b)), p.2))).filter
      (fun x => !decide (x.1 ∈ b.map (·.1))) = [] := by
    rw [List.filter_eq_nil_iff]
    intro x hx
    simp only [List.mem_map] at hx
    obtain ⟨⟨n, e⟩, hp, rfl⟩ := hx
    have := (mem_newPuts (mem_sortedPuts.mp hp)).1
    have hm : n ∈ b.map (·.1) := List.mem_map.mpr ⟨_, this, rfl⟩
    simp [hm]
  rw [hnew, List.append_nil]
  clear hnew
  induction f.entries with
  | nil => rfl
  | cons x xs ih =>
    obtain ⟨n, l, e⟩ := x
    by_cases hn : n ∈ b.map (·.1)
    · have hs : step b (n, l, e) = none ∨ ∃ e', step b (n, l, e) = some (n, l, e') := by
        simp only [step]
        split <;> simp_all [lookup_none_iff]
      rcases hs with hs | ⟨e', hs⟩
      · simp [hs, hn, ih]
      · simp [hs, hn, ih]
    · have hs : step b (n, l, e) = some (n, l, e) := by
        have : lookup b n = none := (lookup_none_iff b n).mpr hn
        simp [step, this]
      simp [hs, hn, ih]

/-- A replaced entry keeps its layout (line W2, D11). -/
theorem replaced_keeps_layout (c : Ctx N L R) (f : File N L E R) (b : Batch N E)
    (hb : (b.map (·.1)).Nodup) {n : N} {l : L} {e e' : E}
    (hx : (n, l, e) ∈ f.entries) (hp : (n, Op.put e') ∈ b) :
    (n, l, e') ∈ (merged c b f).entries := by
  simp only [merged, List.mem_append, List.mem_filterMap]
  left
  exact ⟨(n, l, e), hx, by simp [step, lookup_of_mem hb hp]⟩

/-- A batch without removals moves nothing: the first entries of the result have the names of
the file's entries, in order (line W3, I4). -/
theorem no_remove_no_move (c : Ctx N L R) (f : File N L E R) (b : Batch N E)
    (hr : ∀ n, (n, Op.remove) ∉ b) :
    ((merged c b f).entries.map (·.1)).take f.entries.length = names f := by
  have hall : ∀ x ∈ f.entries, ∃ y, step b x = some y := by
    intro x _
    obtain ⟨n, l, e⟩ := x
    simp only [step]
    split
    · exact ⟨_, rfl⟩
    · exact ⟨_, rfl⟩
    · rename_i hl
      exfalso
      have : ∀ (b : Batch N E), (∀ n, (n, Op.remove) ∉ b) → lookup b n ≠ some .remove := by
        intro b
        induction b with
        | nil => simp [lookup]
        | cons p b ih =>
          obtain ⟨m, op⟩ := p
          intro h
          simp only [lookup]
          split
          · rename_i hm; subst hm
            intro e; simp only [Option.some.injEq] at e; subst e
            exact h m (by simp)
          · exact ih (fun k hk => h k (by simp [hk]))
      exact this b hr hl
  have gen : ∀ xs : List (N × L × E), (∀ x ∈ xs, ∃ y, step b x = some y) →
      (xs.filterMap (step b)).map (·.1) = xs.map (·.1) := by
    intro xs
    induction xs with
    | nil => intro _; rfl
    | cons x xs ih =>
      intro h
      obtain ⟨y, hy⟩ := h x (by simp)
      rw [List.filterMap_cons, hy]
      simp only [List.map_cons, step_name hy]
      rw [ih (fun z hz => h z (by simp [hz]))]
  have hlen : ((f.entries.filterMap (step b)).map (·.1)) = names f := gen f.entries hall
  have hl : (f.entries.filterMap (step b)).length = f.entries.length := by
    have := congrArg List.length hlen
    simpa [names] using this
  simp only [merged, List.map_append]
  rw [List.take_append_of_le_length (by simp [hl]), List.take_of_length_le (by simp [hl]), hlen]

/-- A new entry joins the layout of the surviving entries when they share one (line W6, D11,
D19). -/
theorem new_joins_layout (c : Ctx N L R) (es : List (N × L × E)) (l : L)
    (hne : es ≠ []) (hall : ∀ x ∈ es, x.2.1 = l) : layoutFor c es = l := by
  unfold layoutFor
  split
  · contradiction
  · rename_i n l' e rest
    have h1 : l' = l := hall (n, l', e) (by simp)
    subst h1
    have : rest.all (fun x => x.2.1 == l') = true := by
      rw [List.all_eq_true]
      intro x hx
      simpa using hall x (by simp [hx])
    simp [this]

/-- Writing the same batch twice changes nothing the second time (line W13, guard G5). -/
theorem merge_idem (c : Ctx N L R) (f : File N L E R) (b : Batch N E) (h : refused b f = false) :
    refused b (merged c b f) = false ∧ merged c b (merged c b f) = merged c b f := by
  obtain ⟨hb, hc⟩ := not_refused h
  -- every name of the result appears at most once among the batch's names
  have hnames : names (merged c b f) =
      (f.entries.filterMap (step b)).map (·.1) ++ (sortedPuts c b f).map (·.1) := by
    simp [names, merged, Function.comp_def]
  have hperm : ((sortedPuts c b f).map (·.1)).Perm ((newPuts b f).map (·.1)) :=
    (sortedPuts_perm c b f).map _
  have hcount : ∀ p ∈ b, (names (merged c b f)).count p.1 < 2 := by
    intro p hp
    rw [hnames, List.count_append]
    have h1 : ((f.entries.filterMap (step b)).map (·.1)).count p.1 ≤ (names f).count p.1 :=
      (names_filterMap_sublist b f.entries).count_le _
    have h2 : ((sortedPuts c b f).map (·.1)).count p.1 ≤ 1 := by
      rw [hperm.count_eq]
      exact List.nodup_iff_count.mp ((newPuts_names_sublist b f).nodup hb) _
    by_cases hin : p.1 ∈ names f
    · have h3 : ((sortedPuts c b f).map (·.1)).count p.1 = 0 := by
        rw [List.count_eq_zero]
        intro hm
        obtain ⟨⟨n, e⟩, hm, he⟩ := List.mem_map.mp hm
        simp only at he; subst he
        exact (mem_newPuts (mem_sortedPuts.mp hm)).2 hin
      have := hc p hp
      omega
    · have h3 : (names f).count p.1 = 0 := List.count_eq_zero.mpr hin
      omega
  have hr : refused b (merged c b f) = false := by
    simp only [refused, Bool.or_eq_false_iff, Bool.not_eq_false', decide_eq_true_eq,
      List.any_eq_false, Nat.not_le]
    exact ⟨hb, hcount⟩
  refine ⟨hr, ?_⟩
  -- every put is already in the result, so nothing new is appended
  have hputs : newPuts b (merged c b f) = [] := by
    unfold newPuts
    rw [List.filterMap_eq_nil_iff]
    intro ⟨n, op⟩ hp
    cases op with
    | remove => rfl
    | put e =>
      simp only
      have : n ∈ names (merged c b f) := by
        rw [hnames, List.mem_append]
        by_cases hin : n ∈ names f
        · left
          obtain ⟨x, hx, hxn⟩ := List.mem_map.mp hin
          obtain ⟨n', l, e0⟩ := x
          simp only at hxn; subst hxn
          refine List.mem_map.mpr ⟨(n', l, e), List.mem_filterMap.mpr ⟨_, hx, ?_⟩, rfl⟩
          simp [step, lookup_of_mem hb hp]
        · right
          refine List.mem_map.mpr ⟨(n, e), mem_sortedPuts.mpr ?_, rfl⟩
          simp only [newPuts, List.mem_filterMap]
          exact ⟨_, hp, by simp [hin]⟩
      simp [this]
  have hold : (f.entries.filterMap (step b)).filterMap (step b) = f.entries.filterMap (step b) :=
    filterMap_idem (step b) (fun _ _ h => step_idem h) _
  have hnew : ((sortedPuts c b f).map
      (fun p => (p.1, layoutFor c (f.entries.filterMap (step b)), p.2))).filterMap (step b) =
      (sortedPuts c b f).map (fun p => (p.1, layoutFor c (f.entries.filterMap (step b)), p.2)) := by
    apply filterMap_fixed
    intro x hx
    obtain ⟨⟨n, e⟩, hp, rfl⟩ := List.mem_map.mp hx
    simp [step, lookup_of_mem hb (mem_newPuts (mem_sortedPuts.mp hp)).1]
  have hsp : sortedPuts c b (merged c b f) = [] := by
    unfold sortedPuts; rw [hputs]; rfl
  have e1 : merged c b (merged c b f) =
      ⟨(merged c b f).entries.filterMap (step b) ++
        (sortedPuts c b (merged c b f)).map
          (fun p => (p.1, layoutFor c ((merged c b f).entries.filterMap (step b)), p.2)),
       (merged c b f).rest⟩ := rfl
  rw [e1, hsp, List.map_nil, List.append_nil]
  show (⟨(f.entries.filterMap (step b) ++
      (sortedPuts c b f).map
        (fun p => (p.1, layoutFor c (f.entries.filterMap (step b)), p.2))).filterMap (step b),
      f.rest⟩ : File N L E R) = merged c b f
  rw [List.filterMap_append, hold, hnew]
  rfl

/-- Guard G5 for any candidate: writing a batch, then the same batch again, the second write
changes nothing and writes nothing (line W13). -/
theorem second_write_unchanged {m : Merger} (hm : MergeSpec m) (c : Ctx N L R)
    (f : File N L E R) (b : Batch N E) (h : refused b f = false) :
    m.run c (.parsed (merged c b f)) b = .unchanged := by
  obtain ⟨hr, he⟩ := merge_idem c f b h
  rw [output hm c _ b hr]; simp [outcomeOf, he]

/-- Removing a name the file does not hold changes nothing (line W4b). -/
theorem remove_absent (c : Ctx N L R) (f : File N L E R) (n : N) (hn : n ∉ names f) :
    merged c [(n, Op.remove)] f = f := by
  have hfix : ∀ x ∈ f.entries, step [(n, Op.remove)] x = some x := by
    intro ⟨m, l, e⟩ hx
    have hm : n ≠ m := by
      intro e; subst e; exact hn (List.mem_map.mpr ⟨_, hx, rfl⟩)
    simp [step, lookup, hm]
  have hs : sortedPuts c [(n, Op.remove)] f = [] := by
    simp [sortedPuts, newPuts, sortBy]
  simp [merged, hs, filterMap_fixed _ _ hfix]

/-- So removing an absent name writes nothing, and on a missing file creates none (line W17). -/
theorem remove_absent_unchanged {m : Merger} (hm : MergeSpec m) (c : Ctx N L R)
    (f : File N L E R) (n : N) (hn : n ∉ names f) :
    m.run c (.parsed f) [(n, Op.remove)] = .unchanged := by
  have hr : refused [(n, Op.remove)] f = false := by
    have : (names f).count n = 0 := List.count_eq_zero.mpr hn
    simp [refused, this]
  rw [output hm c f _ hr]; simp [outcomeOf, remove_absent c f n hn]

end

/-! ## The batch's order does not matter (line W5c, second review M2-1)

Sorting by name decides the new entries' order only when no two distinct names compare equal.
With such an order (a linear one, as alphabetical order on native names is), two batches holding
the same changes in different orders produce the same outcome. -/

section
variable {N L E R : Type} [DecidableEq N] [DecidableEq L] [DecidableEq E] [DecidableEq R]

theorem eq_of_key_eq {α κ : Type} {key : α → κ} :
    ∀ {l : List α}, (l.map key).Nodup → ∀ {x y : α}, x ∈ l → y ∈ l → key x = key y → x = y
  | [], _, _, _, hx, _, _ => by simp at hx
  | a :: l, hn, x, y, hx, hy, e => by
    simp only [List.map_cons, List.nodup_cons, List.mem_map] at hn
    simp only [List.mem_cons] at hx hy
    rcases hx with rfl | hx <;> rcases hy with rfl | hy
    · rfl
    · exact absurd ⟨y, hy, e.symm⟩ hn.1
    · exact absurd ⟨x, hx, e⟩ hn.1
    · exact eq_of_key_eq hn.2 hx hy e

/-- Two lists sorted by a key under an antisymmetric order, holding the same elements with
distinct keys, are equal: the sorted order is unique. -/
theorem sorted_perm_eq {α κ : Type} {key : α → κ} {le : κ → κ → Bool}
    (antisymm : ∀ x y, le x y = true → le y x = true → x = y) :
    ∀ {l₁ l₂ : List α}, l₁.Perm l₂ → (l₁.map key).Nodup →
      l₁.Pairwise (fun p q => le (key p) (key q) = true) →
      l₂.Pairwise (fun p q => le (key p) (key q) = true) → l₁ = l₂
  | [], l₂, hp, _, _, _ => (List.perm_nil.mp hp.symm).symm
  | a :: l₁, [], hp, _, _, _ => absurd hp.length_eq (by simp)
  | a :: l₁, b :: l₂, hp, hn, h₁, h₂ => by
    have hab : a = b := by
      apply Classical.byContradiction
      intro hne
      have hb : b ∈ l₁ := by
        have := hp.symm.mem_iff.mp (List.mem_cons_self (a := b) (l := l₂))
        simp only [List.mem_cons] at this
        exact this.resolve_left (fun e => hne e.symm)
      have ha : a ∈ l₂ := by
        have := hp.mem_iff.mp (List.mem_cons_self (a := a) (l := l₁))
        simp only [List.mem_cons] at this
        exact this.resolve_left hne
      have k1 := (List.pairwise_cons.mp h₁).1 b hb
      have k2 := (List.pairwise_cons.mp h₂).1 a ha
      exact hne (eq_of_key_eq hn (List.mem_cons_self) (List.mem_cons_of_mem _ hb)
        (antisymm _ _ k1 k2))
    subst hab
    have hp' := hp.cons_inv
    rw [sorted_perm_eq antisymm hp' (List.nodup_cons.mp hn).2 (List.pairwise_cons.mp h₁).2
      (List.pairwise_cons.mp h₂).2]

theorem lookup_perm {b b' : Batch N E} (hp : b.Perm b') (hb : (b.map (·.1)).Nodup) (n : N) :
    lookup b n = lookup b' n := by
  have hb' : (b'.map (·.1)).Nodup := (hp.map _).nodup_iff.mp hb
  cases h : lookup b n with
  | none =>
    rw [lookup_none_iff] at h
    rw [eq_comm, lookup_none_iff]
    exact fun hm => h ((hp.map _).mem_iff.mpr hm)
  | some op =>
    have hm : (n, op) ∈ b := by
      have hn : n ∈ b.map (·.1) := by
        by_cases hn : n ∈ b.map (·.1)
        · exact hn
        · rw [(lookup_none_iff b n).mpr hn] at h; simp at h
      obtain ⟨⟨m, op'⟩, hmem, e⟩ := List.mem_map.mp hn
      simp only at e; subst e
      rw [lookup_of_mem hb hmem] at h
      simp only [Option.some.injEq] at h; subst h; exact hmem
    exact (lookup_of_mem hb' (hp.mem_iff.mp hm)).symm

theorem refused_perm {b b' : Batch N E} (hp : b.Perm b') (f : File N L E R) :
    refused b f = refused b' f := by
  have h1 : decide (b.map (·.1)).Nodup = decide (b'.map (·.1)).Nodup := by
    simp only [decide_eq_decide]; exact (hp.map _).nodup_iff
  have h2 : ∀ g : N × Op E → Bool, b.any g = b'.any g := by
    intro g
    apply Bool.eq_iff_iff.mpr
    simp only [List.any_eq_true]
    exact ⟨fun ⟨x, hx, h⟩ => ⟨x, hp.mem_iff.mp hx, h⟩, fun ⟨x, hx, h⟩ => ⟨x, hp.mem_iff.mpr hx, h⟩⟩
  simp only [refused, h1, h2]

/-- With a linear order on names, the batch's order does not change what is written. -/
theorem merged_perm (c : Ctx N L R) (f : File N L E R) {b b' : Batch N E} (hp : b.Perm b')
    (hb : (b.map (·.1)).Nodup)
    (trans : ∀ x y z, c.le x y = true → c.le y z = true → c.le x z = true)
    (total : ∀ x y, (c.le x y || c.le y x) = true)
    (antisymm : ∀ x y, c.le x y = true → c.le y x = true → x = y) :
    merged c b f = merged c b' f := by
  have hs : step (L := L) b = step b' := by
    funext x; obtain ⟨n, l, e⟩ := x; simp only [step, lookup_perm hp hb n]
  have hnp : (newPuts b f).Perm (newPuts b' f) := hp.filterMap _
  have hsp : sortedPuts c b f = sortedPuts c b' f := by
    apply sorted_perm_eq (key := (·.1)) antisymm
    · exact ((sortedPuts_perm c b f).trans hnp).trans (sortedPuts_perm c b' f).symm
    · exact ((sortedPuts_perm c b f).map _).nodup_iff.mpr
        ((newPuts_names_sublist b f).nodup hb)
    · exact new_sorted c b f trans total
    · exact new_sorted c b' f trans total
  simp only [merged, hs, hsp]

/-- Line W5c: under a linear order on names, any merge satisfying the spec gives the same outcome
for two batches holding the same changes in any order. -/
theorem batch_order_free {m : Merger} (hm : MergeSpec m) (c : Ctx N L R)
    (trans : ∀ x y z, c.le x y = true → c.le y z = true → c.le x z = true)
    (total : ∀ x y, (c.le x y || c.le y x) = true)
    (antisymm : ∀ x y, c.le x y = true → c.le y x = true → x = y)
    (s : Source N L E R) {b b' : Batch N E} (hp : b.Perm b') :
    m.run c s b = m.run c s b' := by
  have l := hm N L E R c
  have hf : ∀ f, m.run c (.parsed f) b = m.run c (.parsed f) b' := by
    intro f
    cases hr : refused b f
    · have hr' : refused b' f = false := by rw [← refused_perm hp]; exact hr
      rw [l.write f b hr, l.write f b' hr']
      simp only [outcomeOf, merged_perm c f hp (not_refused hr).1 trans total antisymm]
    · have hr' : refused b' f = true := by rw [← refused_perm hp]; exact hr
      rw [l.refuse f b hr, l.refuse f b' hr']
  cases s with
  | missing => rw [l.missing, l.missing, hf]
  | unparseable => rw [l.unparseable, l.unparseable]
  | parsed f => exact hf f

end

/-! ## Examples from the request (gate G3) -/

/-- OpenCode-like layouts: flat `mcp.<name>` and native `mcp.servers`. -/
inductive Lay where
  | flat | native
  deriving DecidableEq, Repr

abbrev oc : Ctx Nat Lay Nat := ⟨.native, 0, fun a b => decide (a ≤ b)⟩

abbrev F (es : List (Nat × Lay × Nat)) : File Nat Lay Nat Nat := ⟨es, 7⟩

/-- D11: a new entry in a flat file is written flat. -/
theorem example_flat_file {m : Merger} (hm : MergeSpec m) :
    m.run oc (.parsed (F [(1, .flat, 10)])) [(2, .put 20)] =
      .write (F [(1, .flat, 10), (2, .flat, 20)]) := by
  rw [output hm _ _ _ (by decide)]; decide

/-- D11: a new entry in an empty file gets the default layout, native for OpenCode. -/
theorem example_missing_file {m : Merger} (hm : MergeSpec m) :
    m.run oc .missing [(2, .put 20)] = .write ⟨[(2, .native, 20)], 0⟩ := by
  rw [(hm Nat Lay Nat Nat oc).missing, output hm _ _ _ (by decide)]; decide

/-- D11, M2: a file already mixed (as V2's own `mcp add` leaves it) gets the default for new
entries, and its flat entry stays flat when replaced. -/
theorem example_mixed_file {m : Merger} (hm : MergeSpec m) :
    m.run oc (.parsed (F [(1, .flat, 10), (3, .native, 30)])) [(1, .put 11), (2, .put 20)] =
      .write (F [(1, .flat, 11), (3, .native, 30), (2, .native, 20)]) := by
  rw [output hm _ _ _ (by decide)]; decide

/-- D19 (the PI's example): one command removes the only flat entry and adds another; the new
entry takes the layout of what remains, here nothing, so the default. -/
theorem example_layout_after_removal {m : Merger} (hm : MergeSpec m) :
    m.run oc (.parsed (F [(1, .flat, 10)])) [(1, .remove), (2, .put 20)] =
      .write (F [(2, .native, 20)]) := by
  rw [output hm _ _ _ (by decide)]; decide

/-- D20: new entries are appended in name order, whatever the batch order; existing entries
stay where they are. -/
theorem example_sorted_new {m : Merger} (hm : MergeSpec m) :
    m.run oc (.parsed (F [(9, .flat, 90)])) [(3, .put 30), (2, .put 20)] =
      .write (F [(9, .flat, 90), (2, .flat, 20), (3, .flat, 30)]) := by
  rw [output hm _ _ _ (by decide)]; decide

/-- I4: a removal closes the gap, nothing else moves; the rest of the file passes through. -/
theorem example_remove {m : Merger} (hm : MergeSpec m) :
    m.run oc (.parsed (F [(1, .flat, 10), (2, .flat, 20), (3, .flat, 30)])) [(2, .remove)] =
      .write (F [(1, .flat, 10), (3, .flat, 30)]) := by
  rw [output hm _ _ _ (by decide)]; decide

/-- G4: removing from a host that has no file creates no file. -/
theorem example_noop_missing {m : Merger} (hm : MergeSpec m) :
    m.run oc .missing [(1, (.remove : Op Nat))] = .unchanged := by
  rw [(hm Nat Lay Nat Nat oc).missing, output hm _ _ _ (by decide)]; decide

/-- G4: an unparseable file is not written. -/
theorem example_unparseable {m : Merger} (hm : MergeSpec m) :
    m.run oc .unparseable [(2, .put 20)] = .failed :=
  (hm Nat Lay Nat Nat oc).unparseable _

/-- M3: a name the file holds twice (flat and native) is not written. -/
theorem example_name_twice {m : Merger} (hm : MergeSpec m) :
    m.run oc (.parsed (F [(1, .flat, 10), (1, .native, 11)])) [(1, .put 12)] = .refused :=
  (hm Nat Lay Nat Nat oc).refuse _ _ (by decide)

/-! ## Non-witnesses -/

def putOf {E : Type} : Op E → Option E
  | .put e => some e
  | .remove => none

/-- A candidate built from a file-producing function, with the spec's refusals. -/
def mkMerger (g : ∀ {N L E R : Type} [DecidableEq N] [DecidableEq L] [DecidableEq E]
    [DecidableEq R], Ctx N L R → Batch N E → File N L E R → File N L E R) : Merger :=
  ⟨fun c s b =>
    match s with
    | .unparseable => .failed
    | .missing => if refused b (emptyFile c) then .refused else
        if g c b (emptyFile c) = emptyFile c then .unchanged else .write (g c b (emptyFile c))
    | .parsed f => if refused b f then .refused else
        if g c b f = f then .unchanged else .write (g c b f)⟩

/-- Wrong: replaces by removing and appending, which moves the entry to the end. -/
def removeAppend : Merger := mkMerger fun c b f =>
  let kept := f.entries.filter (fun x => (lookup b x.1).isNone)
  let puts := b.filterMap (fun p => (putOf p.2).map (fun e => (p.1, layoutFor c kept, e)))
  ⟨kept ++ puts, f.rest⟩

theorem removeAppend_excluded : ¬ MergeSpec removeAppend := by
  intro h
  have := example_mixed_file h
  revert this
  decide

/-- Wrong: rewrites every written entry in the default layout (moves flat entries to native). -/
def rewriteDefault : Merger := mkMerger fun c b f =>
  ⟨(merged c b f).entries.map (fun x =>
    if (lookup b x.1).isNone then x else (x.1, c.default, x.2.2)), f.rest⟩

theorem rewriteDefault_excluded : ¬ MergeSpec rewriteDefault := by
  intro h
  have := example_flat_file h
  revert this
  decide

/-- Wrong: treats an unparseable file as empty and writes over it. -/
def overwriteUnparseable : Merger := ⟨fun c s b =>
  match s with
  | .unparseable | .missing => decideOut c b (emptyFile c)
  | .parsed f => decideOut c b f⟩

theorem overwriteUnparseable_excluded : ¬ MergeSpec overwriteUnparseable := by
  intro h
  have := example_unparseable h
  revert this
  decide

/-- Wrong: rebuilds the file from its entries and drops the rest (other keys, G4). -/
def dropRest : Merger := mkMerger fun c b f => ⟨(merged c b f).entries, c.emptyRest⟩

theorem dropRest_excluded : ¬ MergeSpec dropRest := by
  intro h
  have := example_remove h
  revert this
  decide

/-- Wrong: writes even when nothing changes, so removing from a host with no file creates one
(review finding M-1). -/
def alwaysWrite : Merger := ⟨fun c s b =>
  match s with
  | .unparseable => .failed
  | .missing => if refused b (emptyFile c) then .refused else .write (merged c b (emptyFile c))
  | .parsed f => if refused b f then .refused else .write (merged c b f)⟩

theorem alwaysWrite_excluded : ¬ MergeSpec alwaysWrite := by
  intro h
  have := example_noop_missing h
  revert this
  decide

/-- Wrong: takes the new entries' layout from the file before the batch's removals (review
finding M-2, overturned by D19). -/
def layoutBefore : Merger := mkMerger fun c b f =>
  ⟨f.entries.filterMap (step b) ++ (sortedPuts c b f).map (fun p => (p.1, layoutFor c f.entries, p.2)),
   f.rest⟩

theorem layoutBefore_excluded : ¬ MergeSpec layoutBefore := by
  intro h
  have := example_layout_after_removal h
  revert this
  decide

/-- Wrong: appends new entries in batch order (review finding M-3, overturned by D20). -/
def batchOrder : Merger := mkMerger fun c b f =>
  ⟨f.entries.filterMap (step b) ++
     (newPuts b f).map (fun p => (p.1, layoutFor c (f.entries.filterMap (step b)), p.2)),
   f.rest⟩

theorem batchOrder_excluded : ¬ MergeSpec batchOrder := by
  intro h
  have := example_sorted_new h
  revert this
  decide

/-- Without antisymmetry the batch's order leaks (second review, M2-1): under an order that does
not tell 2 from 3 (as a case-insensitive order does not tell `a` from `A`), the two orders of one
batch write different files. Hence the antisymmetry hypothesis of `batch_order_free`. -/
abbrev ci : Ctx Nat Lay Nat := ⟨.native, 0, fun a b => decide (a / 2 ≤ b / 2)⟩

theorem batch_order_leaks_without_linear_order :
    model.run ci (.parsed (F [])) [(2, .put 20), (3, .put 30)] ≠
      model.run ci (.parsed (F [])) [(3, .put 30), (2, .put 20)] := by
  decide

end WriteMerge
