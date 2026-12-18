import Template

/-!
# Value syntax: how a profile file writes a template value (profile format v0, P2)

A value in the IR is a template of parts (D2). A profile writes each value as one string in a
template syntax, the same syntax the CLI accepts and `show` and `diff` print (decision P2):

* `${VAR}` and `${VAR:-default}` are environment references;
* `${dir:project}` and `${dir:home}` are directory references;
* `${<host>:<expr>}` is a host reference;
* `$$` is a literal `$`; every literal `$` is written so, and a lone `$` is an error, so `$VAR`
  is never guessed;
* inside a reference, `$$` is `$` and `$}` is `}`; in a name `$:` is `:`, and in a host
  expression `$-` is `-` (decision VD1). Any other `$` inside a reference is an error, so
  `${X:-${Y}}` and `${X:-pa$ss}` are never read silently (decision VD4);
* a reference's name is never empty (decision VD4).

This file fixes the grammar (`lex`, the request transcribed: string to the value's meaning), the
canonical printer (`render`: escape exactly what the grammar needs, decision VD2), and a spec over
candidate printers and parsers: the parser returns a normal value exactly when the grammar reads
the string as that value's meaning, and the printer writes a canonical string the grammar reads
back. Reading and writing are then inverse (`round_trip`, `print_parse`).

Text is `List Char` here; the Python type is `str`. The TOML layer around the strings is tested,
not proved (decision P8).
-/

namespace ValueSyntax

open Template

/-! ## The grammar -/

/-- Where the reader is: in literal text, after a `$` in literal text, in a reference's name, in
its default, after the name's `:`, in a host expression, or after a `$` inside one of those. -/
inductive St where
  | top
  | topDollar
  | name (n : Text)
  | nameEsc (n : Text)
  | colon (n : Text)
  | dflt (n d : Text)
  | dfltEsc (n d : Text)
  | expr (h e : Text)
  | exprEsc (h e : Text)
  deriving DecidableEq, Repr

def dirName : Text := ['d', 'i', 'r']
def projectName : Text := ['p', 'r', 'o', 'j', 'e', 'c', 't']
def homeName : Text := ['h', 'o', 'm', 'e']

/-- What `${<h>:<e>}` reads as (line V4): a directory under the name `dir`, a host reference
under any other name. `dir` with another expression is an error. -/
def refAtom (h e : Text) : Option Atom :=
  if h = dirName then
    (if e = projectName then some (.dir .project) else if e = homeName then some (.dir .home)
     else none)
  else if h = [] then none
  else some (.host h e)

/-- What `${<n>}` and `${<n>:-<d>}` read as: an environment reference, never with an empty name
(decision VD4). -/
def envAtom (n : Text) (d : Option Text) : Option Atom :=
  if n = [] then none else some (.env n d)

/-- Characters that may follow a `$` in a name: the escape itself, the closing brace, and the
colon that ends a name (decision VD1). The printer escapes exactly these. -/
def nameSp (c : Char) : Bool := c == '$' || c == '}' || c == ':'

/-- Characters that may follow a `$` in a default (P2). -/
def dfltSp (c : Char) : Bool := c == '$' || c == '}'

/-- Characters that may follow a `$` in a host expression: a default's, and `-` (decision VD1). -/
def exprSp (c : Char) : Bool := dfltSp c || c == '-'

/-- Close a reference and go on reading literal text. -/
def close (a : Option Atom) (rest : Option (List Atom)) : Option (List Atom) :=
  match a, rest with
  | some a, some as => some (a :: as)
  | _, _ => none

/-- The grammar of P2, one character at a time (lines V1–V5). `none` is a load error. -/
def lex : St → Text → Option (List Atom)
  | .top, [] => some []
  | _, [] => none
  | .top, c :: r => if c = '$' then lex .topDollar r else close (some (.ch c)) (lex .top r)
  | .topDollar, c :: r =>
    if c = '$' then close (some (.ch '$')) (lex .top r)
    else if c = '{' then lex (.name []) r
    else none
  | .name n, c :: r =>
    if c = '$' then lex (.nameEsc n) r
    else if c = '}' then close (envAtom n none) (lex .top r)
    else if c = ':' then lex (.colon n) r
    else lex (.name (n ++ [c])) r
  | .nameEsc n, c :: r => if nameSp c then lex (.name (n ++ [c])) r else none
  | .colon n, c :: r =>
    if c = '-' then lex (.dflt n []) r
    else if c = '$' then lex (.exprEsc n []) r
    else if c = '}' then close (refAtom n []) (lex .top r)
    else lex (.expr n [c]) r
  | .dflt n d, c :: r =>
    if c = '$' then lex (.dfltEsc n d) r
    else if c = '}' then close (envAtom n (some d)) (lex .top r)
    else lex (.dflt n (d ++ [c])) r
  | .dfltEsc n d, c :: r => if dfltSp c then lex (.dflt n (d ++ [c])) r else none
  | .expr h e, c :: r =>
    if c = '$' then lex (.exprEsc h e) r
    else if c = '}' then close (refAtom h e) (lex .top r)
    else lex (.expr h (e ++ [c])) r
  | .exprEsc h e, c :: r => if exprSp c then lex (.expr h (e ++ [c])) r else none

/-! ## The canonical printer -/

def esc (sp : Char → Bool) : Text → Text
  | [] => []
  | c :: r => (if sp c then ['$', c] else [c]) ++ esc sp r

/-- An expression is escaped like a default, and a leading `-` too, so `${vscode:-x}` is never
read as a default (decision VD1). -/
def escExpr : Text → Text
  | [] => []
  | c :: r => if c = '-' then '$' :: '-' :: esc dfltSp r else esc dfltSp (c :: r)

def open_ : Text := ['$', '{']

/-- One atom, written canonically (line V6): every literal `$` doubled, nothing else escaped
outside references. -/
def renderAtom : Atom → Text
  | .ch c => if c = '$' then ['$', '$'] else [c]
  | .env n none => open_ ++ esc nameSp n ++ ['}']
  | .env n (some d) => open_ ++ esc nameSp n ++ [':', '-'] ++ esc dfltSp d ++ ['}']
  | .dir .project => open_ ++ dirName ++ [':'] ++ projectName ++ ['}']
  | .dir .home => open_ ++ dirName ++ [':'] ++ homeName ++ ['}']
  | .host h e => open_ ++ esc nameSp h ++ [':'] ++ escExpr e ++ ['}']

def render (as : List Atom) : Text := as.flatMap renderAtom

/-- A canonical string: one the grammar reads, and which the canonical printer writes back from
what it read (line V6). -/
def canon (s : Text) : Bool :=
  match lex .top s with
  | some as => decide (render as = s)
  | none => false

/-! ## Well-formed values -/

/-- A reference's name is never empty (decision VD4), and a host reference never names the host
`dir` (assumption VD3: no HostId is `dir`). -/
def wfAtom : Atom → Bool
  | .env n _ => n != []
  | .host h _ => h != dirName && h != []
  | _ => true

def wfV (v : Value) : Bool := (sem v).all wfAtom

/-! ## The spec -/

/-- A candidate: a printer and a parser. -/
structure Impl where
  print : Value → Text
  parse : Text → Option Value

/-- What is required of a candidate. -/
structure SyntaxSpec (i : Impl) : Prop where
  /-- The parser returns a value exactly when it is normal and the grammar reads the string as
  its meaning (lines V1–V5, T1c of the template). -/
  parse_iff : ∀ s v, i.parse s = some v ↔ (normal v = true ∧ lex .top s = some (sem v))
  /-- The grammar reads the printed string as the value's meaning (line V7). -/
  print_reads_back : ∀ v, wfV v = true → normal v = true → lex .top (i.print v) = some (sem v)
  /-- The printed string is canonical (line V6, N4). -/
  print_canon : ∀ v, wfV v = true → normal v = true → canon (i.print v) = true

/-! ## The model -/

def Atom.toPart : Atom → Part
  | .ch c => .lit [c]
  | .env n d => .env n d
  | .dir d => .dir d
  | .host h e => .host h e

def fromAtoms (as : List Atom) : Value := norm (as.map Atom.toPart)

def model : Impl := ⟨fun v => render (sem v), fun s => (lex .top s).map fromAtoms⟩

/-! ## Lemmas on the grammar -/

theorem sem_toPart (as : List Atom) : sem (as.map Atom.toPart) = as := by
  induction as with
  | nil => rfl
  | cons a as ih =>
    cases a <;> simp_all [sem, Atom.toPart, Part.atoms]

theorem sem_fromAtoms (as : List Atom) : sem (fromAtoms as) = as := by
  rw [fromAtoms, norm_sem, sem_toPart]

theorem fromAtoms_sem {v : Value} (hv : normal v = true) : fromAtoms (sem v) = v :=
  normal_unique _ _ (norm_normal _) hv (by rw [sem_fromAtoms])

theorem close_some (a : Atom) (r : Option (List Atom)) :
    close (some a) r = r.map (a :: ·) := by
  cases r <;> rfl

theorem lex_name (n acc rest : Text) :
    lex (.name acc) (esc nameSp n ++ rest) = lex (.name (acc ++ n)) rest := by
  induction n generalizing acc with
  | nil => simp [esc]
  | cons c n ih =>
    simp only [esc]
    by_cases hc : nameSp c = true
    · simp only [hc, ite_true, List.cons_append, List.nil_append]
      rw [lex.eq_def]; simp only [ite_true]
      rw [lex.eq_def]; simp only [hc, ite_true]
      rw [ih]; simp
    · simp only [hc, Bool.false_eq_true, ite_false, List.cons_append, List.nil_append]
      simp only [nameSp, Bool.or_eq_true, beq_iff_eq, not_or] at hc
      obtain ⟨⟨h1, h2⟩, h3⟩ := hc
      rw [lex.eq_def]; simp only [h1, h2, h3, ite_false]
      rw [ih]; simp

theorem lex_dflt (n d acc rest : Text) :
    lex (.dflt n acc) (esc dfltSp d ++ rest) = lex (.dflt n (acc ++ d)) rest := by
  induction d generalizing acc with
  | nil => simp [esc]
  | cons c d ih =>
    simp only [esc]
    by_cases hc : dfltSp c = true
    · simp only [hc, ite_true, List.cons_append, List.nil_append]
      rw [lex.eq_def]; simp only [ite_true]
      rw [lex.eq_def]; simp only [hc, ite_true]
      rw [ih]; simp
    · simp only [hc, Bool.false_eq_true, ite_false, List.cons_append, List.nil_append]
      simp only [dfltSp, Bool.or_eq_true, beq_iff_eq, not_or] at hc
      rw [lex.eq_def]; simp only [hc.1, hc.2, ite_false]
      rw [ih]; simp

theorem lex_expr (h e acc rest : Text) :
    lex (.expr h acc) (esc dfltSp e ++ rest) = lex (.expr h (acc ++ e)) rest := by
  induction e generalizing acc with
  | nil => simp [esc]
  | cons c e ih =>
    simp only [esc]
    by_cases hc : dfltSp c = true
    · simp only [hc, ite_true, List.cons_append, List.nil_append]
      rw [lex.eq_def]; simp only [ite_true]
      rw [lex.eq_def]; simp only [exprSp, hc, Bool.true_or, ite_true]
      rw [ih]; simp
    · simp only [hc, Bool.false_eq_true, ite_false, List.cons_append, List.nil_append]
      simp only [dfltSp, Bool.or_eq_true, beq_iff_eq, not_or] at hc
      rw [lex.eq_def]; simp only [hc.1, hc.2, ite_false]
      rw [ih]; simp

/-- After a name's `:`, an escaped expression and the closing brace read as the reference. -/
theorem lex_colon (h e rest : Text) :
    lex (.colon h) (escExpr e ++ '}' :: rest) = close (refAtom h e) (lex .top rest) := by
  cases e with
  | nil =>
    simp only [escExpr, List.nil_append]
    rw [lex.eq_def]; simp
  | cons c e =>
    by_cases hm : c = '-'
    · subst hm
      simp only [escExpr, ite_true, List.cons_append]
      rw [lex.eq_def]; simp only
      rw [lex.eq_def]; simp only
      rw [lex.eq_def]
      simp only [show ('$' : Char) ≠ '-' from by decide, ite_false, ite_true]
      rw [lex.eq_def]; simp only [show exprSp '-' = true from by decide, ite_true]
      rw [lex_expr]
      rw [lex.eq_def]; simp
    · simp only [escExpr, hm, ite_false, esc]
      by_cases hc : dfltSp c = true
      · simp only [hc, ite_true, List.cons_append, List.nil_append]
        rw [lex.eq_def]
        simp only [show ('$' : Char) ≠ '-' from by decide, ite_false, ite_true]
        rw [lex.eq_def]; simp only [exprSp, hc, Bool.true_or, ite_true]
        rw [lex_expr]
        rw [lex.eq_def]; simp
      · simp only [hc, Bool.false_eq_true, ite_false, List.cons_append, List.nil_append]
        simp only [dfltSp, Bool.or_eq_true, beq_iff_eq, not_or] at hc
        rw [lex.eq_def]; simp only [hm, hc.1, hc.2, ite_false]
        rw [lex_expr]
        rw [lex.eq_def]; simp

/-- One atom, written then read, is that atom (line V7). -/
theorem lex_renderAtom (a : Atom) (ha : wfAtom a = true) (s : Text) :
    lex .top (renderAtom a ++ s) = (lex .top s).map (a :: ·) := by
  cases a with
  | ch c =>
    by_cases hc : c = '$'
    · subst hc
      simp only [renderAtom, ite_true, List.cons_append, List.nil_append]
      rw [lex.eq_def]; simp only [ite_true]
      rw [lex.eq_def]; simp only [ite_true, close_some]
    · simp only [renderAtom, hc, ite_false, List.cons_append, List.nil_append]
      rw [lex.eq_def]; simp only [hc, ite_false, close_some]
  | env n d =>
    simp only [wfAtom, bne_iff_ne, ne_eq] at ha
    cases d with
    | none =>
      simp only [renderAtom, open_, List.cons_append, List.nil_append, List.append_assoc]
      rw [lex.eq_def]; simp only [ite_true]
      rw [lex.eq_def]
      simp only [show ('{' : Char) ≠ '$' from by decide, ite_false, ite_true]
      rw [lex_name]
      rw [lex.eq_def]; simp [envAtom, ha, close_some]
    | some d =>
      simp only [renderAtom, open_, List.cons_append, List.nil_append, List.append_assoc]
      rw [lex.eq_def]; simp only [ite_true]
      rw [lex.eq_def]
      simp only [show ('{' : Char) ≠ '$' from by decide, ite_false, ite_true]
      rw [lex_name]
      rw [lex.eq_def]
      simp only [show (':' : Char) ≠ '$' from by decide, show (':' : Char) ≠ '}' from by decide,
        ite_false, ite_true, List.nil_append]
      rw [lex.eq_def]; simp only [ite_true]
      rw [lex_dflt]
      rw [lex.eq_def]; simp [envAtom, ha, close_some]
  | dir d =>
    cases d <;>
    · simp only [renderAtom, open_, dirName, projectName, homeName, List.cons_append,
        List.nil_append]
      repeat (rw [lex.eq_def]; simp only [Char.reduceEq, ite_true, ite_false])
      simp [refAtom, dirName, projectName, homeName, close]
      cases lex .top s <;> rfl
  | host h e =>
    simp only [wfAtom, Bool.and_eq_true, bne_iff_ne, ne_eq] at ha
    simp only [renderAtom, open_, List.cons_append, List.nil_append, List.append_assoc]
    rw [lex.eq_def]; simp only [ite_true]
    rw [lex.eq_def]
    simp only [show ('{' : Char) ≠ '$' from by decide, ite_false, ite_true]
    rw [lex_name]
    rw [lex.eq_def]
    simp only [show (':' : Char) ≠ '$' from by decide, show (':' : Char) ≠ '}' from by decide,
      ite_false, ite_true, List.nil_append]
    rw [lex_colon]
    simp only [refAtom, ha.1, ha.2, ite_false, close]
    cases lex .top s <;> rfl

/-- Every well-formed list of atoms, written then read, is itself (line V7). -/
theorem lex_render (as : List Atom) (ha : as.all wfAtom = true) :
    lex .top (render as) = some as := by
  induction as with
  | nil => rfl
  | cons a as ih =>
    simp only [List.all_cons, Bool.and_eq_true] at ha
    simp only [render, List.flatMap_cons]
    rw [lex_renderAtom a ha.1, ← render, ih ha.2]
    rfl

/-! ## Existence -/

theorem syntax_exists : SyntaxSpec model where
  parse_iff := by
    intro s v
    simp only [model]
    constructor
    · intro h
      cases hl : lex .top s with
      | none => simp [hl] at h
      | some as =>
        simp only [hl, Option.map_some, Option.some.injEq] at h
        subst h
        exact ⟨norm_normal _, by rw [sem_fromAtoms]⟩
    · rintro ⟨hv, hl⟩
      rw [hl]; simp [fromAtoms_sem hv]
  print_reads_back := by
    intro v hw _
    exact lex_render _ hw
  print_canon := by
    intro v hw _
    simp [model, canon, lex_render _ hw]

/-! ## Uniqueness -/

/-- Any two candidates parse every string alike, and print every well-formed normal value alike:
nothing is left to the implementer (line V8). -/
theorem syntax_unique {i j : Impl} (hi : SyntaxSpec i) (hj : SyntaxSpec j) :
    (∀ s, i.parse s = j.parse s) ∧
      (∀ v, wfV v = true → normal v = true → i.print v = j.print v) := by
  constructor
  · intro s
    cases h : i.parse s with
    | some v => exact ((hj.parse_iff s v).mpr ((hi.parse_iff s v).mp h)).symm
    | none =>
      cases h' : j.parse s with
      | none => rfl
      | some w =>
        have := (hi.parse_iff s w).mpr ((hj.parse_iff s w).mp h')
        rw [h] at this; cases this
  · intro v hw hn
    have ci := hi.print_canon v hw hn
    have cj := hj.print_canon v hw hn
    simp only [canon, hi.print_reads_back v hw hn, hj.print_reads_back v hw hn,
      decide_eq_true_eq] at ci cj
    rw [← ci, ← cj]

/-! ## Consequences -/

/-- Saving then loading a value gives it back (line V7, P8). -/
theorem round_trip {i : Impl} (hi : SyntaxSpec i) {v : Value} (hw : wfV v = true)
    (hn : normal v = true) : i.parse (i.print v) = some v :=
  (hi.parse_iff _ v).mpr ⟨hn, hi.print_reads_back v hw hn⟩

/-- The grammar never reads a host reference named `dir`. -/
theorem refAtom_wf {h e : Text} {a : Atom} (ha : refAtom h e = some a) : wfAtom a = true := by
  unfold refAtom at ha
  by_cases h1 : h = dirName
  · simp only [h1, ite_true] at ha
    split at ha
    · cases ha; rfl
    · split at ha
      · cases ha; rfl
      · cases ha
  · by_cases h2 : h = []
    · subst h2; simp [dirName] at ha
    · simp only [h1, h2, ite_false, Option.some.injEq] at ha
      subst ha; simp [wfAtom, h1, h2]

/-- The grammar never reads an environment reference with an empty name. -/
theorem envAtom_wf {n : Text} {d : Option Text} {a : Atom} (ha : envAtom n d = some a) :
    wfAtom a = true := by
  unfold envAtom at ha
  by_cases hn : n = []
  · simp [hn] at ha
  · simp only [hn, ite_false, Option.some.injEq] at ha
    subst ha; simp [wfAtom, hn]

theorem close_wf {a : Option Atom} {r : Option (List Atom)} {as : List Atom}
    (ha : ∀ x, a = some x → wfAtom x = true) (hr : ∀ bs, r = some bs → bs.all wfAtom = true)
    (h : close a r = some as) : as.all wfAtom = true := by
  cases a with
  | none => cases h
  | some x =>
    cases r with
    | none => cases h
    | some bs =>
      simp only [close, Option.some.injEq] at h
      subst h
      simp [ha x rfl, hr bs rfl]

/-- What the grammar reads is well formed. -/
theorem lex_wf : ∀ (s : Text) (st : St) (as : List Atom), lex st s = some as →
    as.all wfAtom = true
  | [], st, as, h => by
    cases st <;> simp [lex] at h
    subst h; rfl
  | c :: r, st, as, h => by
    have ih := lex_wf r
    have hch : ∀ c', wfAtom (.ch c') = true := fun _ => rfl
    cases st with
    | top =>
      rw [lex.eq_def] at h; simp only at h
      split at h
      · exact ih _ _ h
      · exact close_wf (by intro x hx; cases hx; rfl) (fun bs hb => ih _ _ hb) h
    | topDollar =>
      rw [lex.eq_def] at h; simp only at h
      split at h
      · exact close_wf (by intro x hx; cases hx; rfl) (fun bs hb => ih _ _ hb) h
      · split at h
        · exact ih _ _ h
        · cases h
    | name n =>
      rw [lex.eq_def] at h; simp only at h
      split at h
      · exact ih _ _ h
      · split at h
        · exact close_wf (fun x hx => envAtom_wf hx) (fun bs hb => ih _ _ hb) h
        · split at h
          · exact ih _ _ h
          · exact ih _ _ h
    | nameEsc n =>
      rw [lex.eq_def] at h; simp only at h
      split at h
      · exact ih _ _ h
      · cases h
    | colon n =>
      rw [lex.eq_def] at h; simp only at h
      split at h
      · exact ih _ _ h
      · split at h
        · exact ih _ _ h
        · split at h
          · exact close_wf (fun x hx => refAtom_wf hx) (fun bs hb => ih _ _ hb) h
          · exact ih _ _ h
    | dflt n d =>
      rw [lex.eq_def] at h; simp only at h
      split at h
      · exact ih _ _ h
      · split at h
        · exact close_wf (fun x hx => envAtom_wf hx) (fun bs hb => ih _ _ hb) h
        · exact ih _ _ h
    | dfltEsc n d =>
      rw [lex.eq_def] at h; simp only at h
      split at h
      · exact ih _ _ h
      · cases h
    | expr x e =>
      rw [lex.eq_def] at h; simp only at h
      split at h
      · exact ih _ _ h
      · split at h
        · exact close_wf (fun x hx => refAtom_wf hx) (fun bs hb => ih _ _ hb) h
        · exact ih _ _ h
    | exprEsc x e =>
      rw [lex.eq_def] at h; simp only at h
      split at h
      · exact ih _ _ h
      · cases h

/-- A value the parser returns is well formed, so it prints. -/
theorem parse_wf {i : Impl} (hi : SyntaxSpec i) {s : Text} {v : Value}
    (h : i.parse s = some v) : wfV v = true := by
  have ⟨_, hl⟩ := (hi.parse_iff s v).mp h
  exact lex_wf s .top _ hl

/-- Loading then saving a canonical string gives it back: a file Hatch wrote is rewritten
byte for byte (line V9, N4). -/
theorem print_parse {i : Impl} (hi : SyntaxSpec i) {s : Text} {v : Value}
    (h : i.parse s = some v) (hc : canon s = true) : i.print v = s := by
  have ⟨hn, hl⟩ := (hi.parse_iff s v).mp h
  have hw := parse_wf hi h
  have cp := hi.print_canon v hw hn
  simp only [canon, hi.print_reads_back v hw hn, decide_eq_true_eq] at cp
  simp only [canon, hl, decide_eq_true_eq] at hc
  rw [← cp, hc]

/-- A `$` that starts neither `$$` nor `${` is a load error, so `$VAR` is never read as a
reference (line V5). -/
theorem lone_dollar_rejected (c : Char) (r : Text) (h1 : c ≠ '$') (h2 : c ≠ '{') :
    lex .top ('$' :: c :: r) = none := by
  rw [lex.eq_def]; simp only [ite_true]
  rw [lex.eq_def]; simp [h1, h2]

theorem trailing_dollar_rejected : lex .top ['$'] = none := by decide

/-- Inside a reference, a `$` followed by a character the printer never escapes there is a load
error, so a nested `${` or a stray `$` is never read silently (line V21, decision VD4). -/
theorem stray_escape_rejected (c : Char) (r : Text) :
    (nameSp c = false → ∀ n, lex (.name n) ('$' :: c :: r) = none) ∧
    (dfltSp c = false → ∀ n d, lex (.dflt n d) ('$' :: c :: r) = none) ∧
    (exprSp c = false → ∀ h e, lex (.expr h e) ('$' :: c :: r) = none) := by
  refine ⟨fun hc n => ?_, fun hc n d => ?_, fun hc h e => ?_⟩ <;>
  · rw [lex.eq_def]; simp only [ite_true]
    rw [lex.eq_def]; simp [hc]

/-! ## Examples (consequences, not the requirement) -/

def s (x : String) : Text := x.toList

theorem example_bearer :
    model.parse (s "Bearer ${SEARCH_TOKEN}") =
      some [.lit (s "Bearer "), .env (s "SEARCH_TOKEN") none] := by decide +kernel

theorem example_default :
    model.parse (s "${LOG_LEVEL:-info}") = some [.env (s "LOG_LEVEL") (some (s "info"))] := by
  decide +kernel

theorem example_dir :
    model.parse (s "${dir:project}/data") = some [.dir .project, .lit (s "/data")] := by
  decide +kernel

theorem example_host :
    model.parse (s "${vscode:input:api-key}") =
      some [.host (s "vscode") (s "input:api-key")] := by decide +kernel

theorem example_price : model.parse (s "price $$5") = some [.lit (s "price $5")] := by
  decide +kernel

theorem example_dollar_var : model.parse (s "$VAR") = none := by decide +kernel

/-- A nested reference in a default, and a stray `$` in one, are load errors (VD4). -/
theorem example_nested_rejected :
    model.parse (s "${X:-${Y}}") = none ∧ model.parse (s "${X:-pa$ss}") = none := by
  decide +kernel

/-- An empty name is a load error, for every kind of reference (VD4). -/
theorem example_empty_name_rejected :
    model.parse (s "${}") = none ∧ model.parse (s "${:x}") = none ∧
      model.parse (s "${:-}") = none := by decide +kernel

/-- An expression starting with `-` is written escaped, and reads back as itself. -/
theorem example_dash_expr :
    model.print [.host (s "vscode") (s "-x")] = s "${vscode:$-x}" := by decide +kernel

/-- A name holding `:` (OpenCode allows `{env:a:b}`) is written escaped. -/
theorem example_colon_name :
    model.print [.env (s "a:b") none] = s "${a$:b}" ∧
      model.parse (s "${a$:b}") = some [.env (s "a:b") none] := by decide +kernel

/-- A literal `$` right before a reference (the cross-part case): both are written so the
reference survives. -/
theorem example_dollar_before_ref :
    model.print [.lit (s "a$"), .env (s "X") none] = s "a$$${X}" ∧
      model.parse (s "a$$${X}") = some [.lit (s "a$"), .env (s "X") none] := by decide +kernel

/-! ## Excluded wrong implementations -/

/-- Wrong: escape `$` only where the literal itself continues with `{`, so a literal ending in
`$` before a reference is read as `$${`. -/
def escOnlyBrace : Text → Text
  | [] => []
  | '$' :: '{' :: r => '$' :: '$' :: '{' :: escOnlyBrace r
  | c :: r => c :: escOnlyBrace r

def escOnlyBracePart : Part → Text
  | .lit t => escOnlyBrace t
  | p => render p.atoms

def escOnlyBraceImpl : Impl := ⟨fun v => v.flatMap escOnlyBracePart, model.parse⟩

theorem escOnlyBrace_excluded : ¬ SyntaxSpec escOnlyBraceImpl := by
  intro h
  have := h.print_reads_back [.lit (s "a$"), .env (s "X") none] (by decide +kernel)
    (by decide +kernel)
  revert this; decide +kernel

/-- Wrong: a parser that reads `$VAR` as a reference, the way Gemini does. -/
def dollarVarImpl : Impl :=
  ⟨model.print, fun t => if t = s "$VAR" then some [.env (s "VAR") none] else model.parse t⟩

theorem dollarVar_excluded : ¬ SyntaxSpec dollarVarImpl := by
  intro h
  have := (h.parse_iff (s "$VAR") [.env (s "VAR") none]).mp (by decide +kernel)
  revert this; decide +kernel

/-- Wrong: a reader that takes `$` before any character as that character, so `${X:-pa$ss}`
reads as the default `pass` (the first draft of this spec). -/
def lenientImpl : Impl :=
  ⟨model.print, fun t => if t = s "${X:-pa$ss}" then some [.env (s "X") (some (s "pass"))]
    else model.parse t⟩

theorem lenient_excluded : ¬ SyntaxSpec lenientImpl := by
  intro h
  have := (h.parse_iff (s "${X:-pa$ss}") [.env (s "X") (some (s "pass"))]).mp (by decide +kernel)
  revert this; decide +kernel

/-- Wrong: a default printed without escaping `}`. -/
def rawDefaultImpl : Impl :=
  ⟨fun v => v.flatMap fun p => match p with
    | .env n (some d) => open_ ++ esc nameSp n ++ [':', '-'] ++ d ++ ['}']
    | p => render p.atoms, model.parse⟩

theorem rawDefault_excluded : ¬ SyntaxSpec rawDefaultImpl := by
  intro h
  have := h.print_reads_back [.env (s "X") (some (s "a}b"))] (by decide +kernel)
    (by decide +kernel)
  revert this; decide +kernel

/-- Wrong: a name printed without escaping `:`, so `a:b` reads as a host reference. -/
def rawNameImpl : Impl :=
  ⟨fun v => v.flatMap fun p => match p with
    | .env n none => open_ ++ n ++ ['}']
    | p => render p.atoms, model.parse⟩

theorem rawName_excluded : ¬ SyntaxSpec rawNameImpl := by
  intro h
  have := h.print_reads_back [.env (s "a:b") none] (by decide +kernel) (by decide +kernel)
  revert this; decide +kernel

/-- Wrong: a printer that escapes more than needed (`}` in literal text): it reads back, but is
not canonical, so two Hatch versions would write one profile differently (N4). -/
def overEscapeImpl : Impl :=
  ⟨fun v => v.flatMap fun p => match p with
    | .lit t => t.flatMap fun c => if c = '$' ∨ c = '}' then ['$', c] else [c]
    | p => render p.atoms, model.parse⟩

theorem overEscape_excluded : ¬ SyntaxSpec overEscapeImpl := by
  intro h
  have := h.print_reads_back [.lit (s "a}")] (by decide +kernel) (by decide +kernel)
  revert this; decide +kernel

end ValueSyntax
