import Comparison

/- Ordered-line comparison. Time and charge may be interpreted in the reals.
   Only the scalar crossing properties in Comparison are needed. -/
namespace Window.Write
open Line
variable {R I : Type} [Line R]

def Above (q : R → R) (a t z : R) : Prop :=
  ∀ u, Between a t u → z ≤ q u

/-- For an interval ending at t, either a global rate is available, or
    a signed rate is available above a charge threshold. The whole-interval
    budget can be negative even when the suffix budget is zero. -/
inductive Budget (q : R → R) (a t k n : R) : Prop
  | free (cost : R) (whole : q t ≤ q a + cost) (pay : k + cost ≤ n)
  | cut (z cost part : R)
      (whole : Above q a t z → q t ≤ q a + cost)
      (suffix : ∀ s, Between a t s → Above q s t z → q t ≤ q s + part)
      (pay : k + cost ≤ n) (restart : z + part ≤ n) (low : z ≤ n)

theorem advance {q : R → R} {a t k n : R}
    (cont : Crossings q) (start : q a ≤ k) (row : Budget q a t k n) : q t ≤ n := by
  cases row with
  | free cost whole pay => exact trans whole (trans (mono start (refl _)) pay)
  | cut z cost part whole suffix pay restart low =>
    rcases total (q t) z with below|high
    · exact trans below low
    by_cases dip : ∃ u, Between a t u ∧ q u ≤ z
    · obtain ⟨u,hu,hq⟩ := dip
      obtain ⟨s,hs,eq,up⟩ := cont.last hu.2 hq high
      have r := suffix s ⟨trans hu.1 hs.1,hs.2⟩ up
      rw [eq] at r
      exact trans r restart
    · have run : Above q a t z := fun u hu =>
        (total _ _).resolve_right (fun b => dip ⟨u,hu,b⟩)
      exact trans (whole run) (trans (mono start (refl _)) pay)

/-- A point below the projected ceiling cannot lie on the excluded layer. -/
theorem projection {q u x c : R} (known : q ≤ u)
    (layer : c ≤ x → ¬ q ≤ u) : x ≤ c :=
  (total _ _).resolve_right fun bad => layer bad known

variable (ls : List I) (x q : I → R → R)

def State (a : R) (v k : I → R) : Prop :=
  ∀ i ∈ ls, x i a ≤ v i ∧ q i a ≤ k i

def Closed (a b : R) (v k : I → R) : Prop :=
  ∀ t, Between a b t → State ls x q t v k

def both (xs : List I) := xs.map (Prod.mk false) ++ xs.map (Prod.mk true)

theorem mem {b : Bool} {i : I} : (b,i) ∈ both ls ↔ i ∈ ls := by
  cases b <;> simp [both]

/-- The voltage and charge faces are one finite family. A charge
    projection may depend on another charge ceiling on the very same prefix. -/
structure Slab (a b : R) (v k w n g p : I → R) : Prop where
  time : a ≤ b
  fit : ∀ i ∈ ls, v i ≤ g i ∧ k i ≤ p i
  prefixBudget : ∀ t, Between a b t → Closed ls x q a t g p →
    ∀ i ∈ ls, ∃ u, Budget (q i) a t (k i) u ∧ ¬ p i ≤ u
  face : ∀ t, Between a b t → State ls x q t g p →
    ∀ i ∈ ls, x i t = g i → ¬ q i t ≤ p i
  finish : Closed ls x q a b g p → ∀ i ∈ ls, Budget (q i) a b (k i) (n i)
  translate : State ls x q b g p → ∀ i ∈ ls, q i b ≤ n i → x i b ≤ w i

variable {ls x q}
variable (vx : ∀ i ∈ ls, Crossings (x i)) (cq : ∀ i ∈ ls, Crossings (q i))

include vx cq in
theorem guard {a b : R} {v k w n g p : I → R}
    (init : State ls x q a v k) (row : Slab ls x q a b v k w n g p) :
    (∀ t, Between a b t → ∀ i ∈ ls, ¬ g i ≤ x i t) ∧ State ls x q b w n := by
  let f : Bool × I → R → R := fun (s,i) => if s then q i else x i
  let h : Bool × I → R := fun (s,i) => if s then p i else g i
  have reg : ∀ j ∈ both ls, Crossings (f j) := by
    rintro ⟨s,i⟩ hi
    have m := (mem ls).mp hi
    cases s
    · exact vx i m
    · exact cq i m
  have fit : ∀ j ∈ both ls, f j a ≤ h j := by
    rintro ⟨s,i⟩ hi
    have m := (mem ls).mp hi
    cases s
    · exact trans (init i m).1 (row.fit i m).1
    · exact trans (init i m).2 (row.fit i m).2
  have safe : ∀ t, Between a b t → ∀ j ∈ both ls, ¬ h j ≤ f j t := by
    intro t ht j hj bad
    obtain ⟨u,hu,⟨⟨s,i⟩,mi,hit⟩,box⟩ := contact ht.1 reg fit ⟨j,hj,bad⟩
    have m := (mem ls).mp mi
    have hb : Between a b u := ⟨hu.1,trans hu.2 ht.2⟩
    have closed : Closed ls x q a u g p :=
      fun z hz l hl => ⟨box z hz (false,l) ((mem ls).mpr hl),
                         box z hz (true,l) ((mem ls).mpr hl)⟩
    have atU := closed u ⟨hu.1,refl _⟩
    cases s
    · exact row.face u hb atU i m hit (atU i m).2
    · obtain ⟨o,r,gap⟩ := row.prefixBudget u hb closed i m
      have up := advance (cq i m) (init i m).2 r
      change q i u = p i at hit
      rw [hit] at up
      exact gap up
  have closed : Closed ls x q a b g p := fun z hz i hi =>
    ⟨(total _ _).resolve_right (safe z hz (false,i) ((mem ls).mpr hi)),
     (total _ _).resolve_right (safe z hz (true,i) ((mem ls).mpr hi))⟩
  refine ⟨fun t ht i hi => safe t ht (false,i) ((mem ls).mpr hi),?_⟩
  intro i hi
  have up := advance (cq i hi) (init i hi).2 (row.finish closed i hi)
  exact ⟨row.translate (closed b ⟨row.time,refl _⟩) i hi up,up⟩

/-- obs may be True before shutdown, a signed difference through
    regeneration, or a pair of threshold inequalities during retention. -/
inductive Chain (ls : List I) (x q : I → R → R) (obs : R → Prop) :
    R → R → (I → R) → (I → R) → (I → R) → (I → R) → Prop
  | one {a b v k w n g p} : Slab ls x q a b v k w n g p →
    (∀ t, Between a b t → (∀ i ∈ ls, ¬ g i ≤ x i t) → obs t) →
    Chain ls x q obs a b v k w n
  | append {a b c v k w n u l} : Chain ls x q obs a b v k w n →
    Chain ls x q obs b c w n u l → Chain ls x q obs a c v k u l

include vx cq in
theorem carry {a b : R} {v k w n : I → R} {P : R → Prop}
    (rows : Chain ls x q P a b v k w n) (init : State ls x q a v k) :
    State ls x q b w n ∧ ∀ t, Between a b t → P t := by
  induction rows with
  | one row read =>
    have h := guard vx cq init row
    exact ⟨h.2,fun t ht => read t ht (h.1 t ht)⟩
  | @append a b c _ _ _ _ _ _ _ _ f g =>
    have first := f init
    have last := g first.1
    refine ⟨last.1,?_⟩
    intro t ht
    rcases total t b with l|r
    · exact first.2 t ⟨ht.1,l⟩
    · exact last.2 t ⟨r,ht.2⟩

/- Fixed trace and charges through rise, high dwell, fall, optional
    regeneration and any chosen retention endpoint. Either tail may
    consist of a single zero-length slab. -/
include vx cq in
theorem write {a d f h e : R} {P Q : R → Prop}
    {v k w n u l g p g' p' : I → R} (init : State ls x q a v k)
    (onPhase : Chain ls x q (fun _ => True) a d v k w n)
    (offPhase : Chain ls x q (fun _ => True) d f w n u l)
    (resolve : Chain ls x q P f h u l g p)
    (hold : Chain ls x q Q h e g p g' p') :
    (∀ t, Between f h t → P t) ∧ (∀ t, Between h e t → Q t) := by
  have atD := (carry vx cq onPhase init).1
  have atF := (carry vx cq offPhase atD).1
  have atH := carry vx cq resolve atF
  exact ⟨atH.2,(carry vx cq hold atH.1).2⟩

theorem polarity (cancel : ∀ a b c : R, a+c ≤ b+c → a ≤ b)
    {g h x y v : R} (a : ¬ g ≤ x) (b : ¬ h ≤ y) (gap : g+h ≤ v) :
    ¬ v ≤ x+y := fun bad => a (cancel _ _ _
      (trans gap (trans bad (mono (refl _) ((total _ _).resolve_right b)))))

#print axioms write
#print axioms polarity
end Window.Write

namespace Window.Write
open Line
variable {R I : Type} [Line R] {ls : List I} {x q : I → R → R}

/- The dwell grows by an arbitrary interval. For each shutoff trace
   fix the same voltage and charge functions in all four proofs.
   The final guard is checked through any later observation endpoint. -/
theorem writeNow
    (vx : ∀ i ∈ ls, Crossings (x i)) (cq : ∀ i ∈ ls, Crossings (q i))
    {a b d f e : R} {v k w n u l y j z h g p r s : I → R}
    (init : State ls x q a v k)
    (drive : Chain ls x q (fun _ => True) a b v k w n)
    (extend : Slab ls x q b d w n u l z h)
    (fall : Chain ls x q (fun _ => True) d f u l y j)
    (hold : Slab ls x q f e y j r s g p)
    (t : R) (ht : Between f e t) : ∀ i ∈ ls, ¬ g i ≤ x i t := by
  have atB := (carry vx cq drive init).1
  have atD := (guard vx cq atB extend).2
  have atF := (carry vx cq fall atD).1
  exact (guard vx cq atF hold).1 t ht

#print axioms writeNow
end Window.Write
