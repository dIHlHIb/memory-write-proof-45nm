import Write

namespace Window.Vertex
open Line
variable {R I : Type} [Line R]

/-- At a reference charge contact use diagonal dominance on whichever
    voltage deviation is larger. dx = Xref-X, dy = Y-Yref. The scalar
    signs below mean the tested charge equals its reference and the
    other one is no greater. Also apply after negating both coordinates. -/
theorem quadrant {dx dy zero qi qj ri rj : R}
    (hit : qi = ri) (cap : qj ≤ rj)
    (first : ¬ dx ≤ zero → dy ≤ dx → ¬ ri ≤ qi)
    (second : ¬ dy ≤ zero → dx ≤ dy → ¬ qj ≤ rj) :
    dx ≤ zero ∧ dy ≤ zero := by
  rcases total dx dy with small|big
  · have h : dy ≤ zero := by
      apply Classical.byContradiction
      intro no
      exact second no small cap
    exact ⟨trans small h,h⟩
  · have h : dx ≤ zero := by
      apply Classical.byContradiction
      intro no
      exact first no big (by rw [hit]; exact refl _)
    exact ⟨h,trans big h⟩

/-- Signed comparison functions minus their reference, including any
    outer voltage walls. At a charge contact the strict rate margin
    supplies a positive-length terminal interval with strict decrease.
    For a voltage contact the reference headroom gives a contradiction
    directly. -/
def Safe (ls : List I) (d : I → R → R) (z t : R) :=
  ∀ i ∈ ls, ¬ z ≤ d i t

structure Segment (ls : List I) (d : I → R → R) (z a b : R) : Prop where
  time : a ≤ b
  inward : ∀ t, Between a b t → ¬ t ≤ a →
    (∀ r, Between a t r → ∀ i ∈ ls, d i r ≤ z) →
    ∀ i ∈ ls, d i t = z → ∃ s, Between a t s ∧ ¬ t ≤ s ∧ ¬ d i s ≤ d i t

variable {ls : List I} {d : I → R → R} {z a b : R}
variable (reg : ∀ i ∈ ls, Crossings (d i))
variable (anti : ∀ {u v : R}, u ≤ v → v ≤ u → u = v)

include reg anti in
theorem one (seed : Safe ls d z a) (seg : Segment ls d z a b)
    (t : R) (ht : Between a b t) : Safe ls d z t := by
  intro i hi bad
  obtain ⟨u,hu,⟨j,hj,hit⟩,box⟩ := contact ht.1 reg
    (fun k hk => (total _ _).resolve_right (seed k hk)) ⟨i,hi,bad⟩
  have later : ¬ u ≤ a := by
    intro e
    apply seed j hj
    rw [anti hu.1 e,hit]
    exact refl _
  obtain ⟨s,hs,_,dec⟩ := seg.inward u ⟨hu.1,trans hu.2 ht.2⟩ later box j hj hit
  rw [hit] at dec
  exact dec (box s hs j hj)

inductive Moves (ls : List I) (d : I → R → R) (z : R) : R → R → Prop
  | start {u} : Moves ls d z u u
  | next {u v w} : Moves ls d z u v → Segment ls d z v w → Moves ls d z u w

include reg anti in
theorem path (seed : Safe ls d z a) (rows : Moves ls d z a b) :
    Safe ls d z b := by
  induction rows with
  | start => exact seed
  | next _ seg ih => exact one reg anti ih seg _ ⟨seg.time,refl _⟩

/-- At the end of the descent the terminal point is still free to
    move. Compare its charge to a fixed outer level, either from the
    start of retention or from a last inner crossing. -/
structure Tail (is : List I) (x q : I → R → R) (g l : I → R) (u e : R) : Prop where
  order : ∀ i ∈ is, l i ≤ g i
  init : ∀ i ∈ is, x i u ≤ g i
  rate : ∀ t, Between u e t → (∀ r, Between u t r → ∀ i ∈ is, x i r ≤ g i) →
    ∀ i ∈ is, x i t = g i → ∀ s, Between u t s →
    (∀ r, Between s t r → l i ≤ x i r) → q i t ≤ q i s
  gap : ∀ t, Between u e t → (∀ r, Between u t r → ∀ i ∈ is, x i r ≤ g i) →
    ∀ i ∈ is, x i t = g i → ∀ s, Between u t s →
    (s = u ∨ x i s = l i) → ¬ q i t ≤ q i s

theorem retain {is : List I} {x q : I → R → R} {g l : I → R} {u e : R}
    (cx : ∀ i ∈ is, Crossings (x i)) (h : Tail is x q g l u e)
    (v : R) (hv : Between u e v) : ∀ i ∈ is, ¬ g i ≤ x i v := by
  intro i hi bad
  obtain ⟨t,ht,⟨j,hj,hit⟩,box⟩ := contact hv.1 cx h.init ⟨i,hi,bad⟩
  have ok : Between u e t := ⟨ht.1,trans ht.2 hv.2⟩
  have rate := h.rate t ok box j hj hit
  have gap := h.gap t ok box j hj hit
  by_cases dip : ∃ s, Between u t s ∧ x j s ≤ l j
  · obtain ⟨s,hs,low⟩ := dip
    have high : l j ≤ x j t := by rw [hit]; exact h.order j hj
    obtain ⟨w,hw,eq,band⟩ := (cx j hj).last hs.2 low high
    have e : Between u t w := ⟨trans hs.1 hw.1,hw.2⟩
    exact gap w e (.inr eq) (rate w e band)
  · have e : Between u t u := ⟨refl _,ht.1⟩
    exact gap u e (.inl rfl) (rate u e fun s hs =>
      (total _ _).resolve_right fun fail => dip ⟨s,hs,fail⟩)

include reg anti in
theorem writeRatio {is : List I} {x q : I → R → R} {g l : I → R} {e : R}
    (cx : ∀ i ∈ is, Crossings (x i)) (seed : Safe ls d z a)
    (rows : Moves ls d z a b) (bridge : Safe ls d z b → Tail is x q g l b e)
    (t : R) (ht : Between b e t) : ∀ i ∈ is, ¬ g i ≤ x i t :=
  retain cx (bridge (path reg anti seed rows)) t ht

open Write
include reg anti in
theorem rejectedWrite {is : List I} {x q : I → R → R}
    (rx : ∀ i ∈ is, Crossings (x i)) (rq : ∀ i ∈ is, Crossings (q i))
    {t r e : R} {v k w n h u f j m o : I → R} {P : R → Prop}
    (init : State is x q t v k)
    (rise : Chain is x q (fun _ => True) t a v k w n)
    (enter : State is x q a w n → Safe ls d z a)
    (dwell : Moves ls d z a b)
    (leave : Safe ls d z b → State is x q b h u)
    (fall : Chain is x q (fun _ => True) b r h u f j)
    (hold : Chain is x q P r e f j m o) :
    ∀ s, Between r e s → P s := by
  have onState := enter (carry rx rq rise init).1
  have offState := leave (path reg anti onState dwell)
  exact (carry rx rq hold (carry rx rq fall offState).1).2

#print axioms quadrant
#print axioms writeRatio
#print axioms rejectedWrite
end Window.Vertex
