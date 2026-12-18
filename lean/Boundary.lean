import Std

/- Arithmetic and prefix-tree core of the boundary-state bound.
   For a route, store the number of children minus one at each step.
   Three lists record the number of two-colour paths whose earlier end
   is that step, one list for each pair of colours. The graph argument in
   the note supplies the certificate for every route. -/
namespace Boundary

inductive Tree where
  | tip
  | unary (x : Tree)
  | binary (x y : Tree)
  | ternary (x y z : Tree)

def leaves : Tree → Nat
  | .tip => 1
  | .unary x => leaves x
  | .binary x y => leaves x + leaves y
  | .ternary x y z => leaves x + leaves y + leaves z

inductive Route : Tree → List Nat → Prop where
  | stop : Route .tip []
  | u : Route a xs → Route (.unary a) (0::xs)
  | left : Route a xs → Route (.binary a b) (1::xs)
  | right : Route b xs → Route (.binary a b) (1::xs)
  | first : Route a xs → Route (.ternary a b c) (2::xs)
  | second : Route b xs → Route (.ternary a b c) (2::xs)
  | third : Route c xs → Route (.ternary a b c) (2::xs)

inductive Fits : List Nat → List Nat → List Nat → List Nat → Prop where
  | nil : Fits [] [] [] []
  | step : a+b+c ≤ d → Fits ds xs ys zs →
      Fits (d::ds) (a::xs) (b::ys) (c::zs)

theorem fits_sum (f : Fits ds xs ys zs) : xs.sum + ys.sum + zs.sum ≤ ds.sum := by
  induction f with
  | nil => simp
  | step _ _ ih => simp only [List.sum_cons]; omega

def HasSwitchCounts (m : Nat) (ds : List Nat) : Prop :=
  ∃ (r g b : Nat) (rg gb br : List Nat),
    r + g + b = m ∧ 2 * rg.sum = r + g ∧ 2 * gb.sum = g + b ∧
    2 * br.sum = b + r ∧ Fits ds rg gb br

theorem route_bound (h : HasSwitchCounts m ds) : m ≤ ds.sum := by
  obtain ⟨r,g,b,rg,gb,br,h1,h2,h3,h4,f⟩ := h
  have := fits_sum f
  omega

def lower : Nat → Nat
  | 0 => 1
  | 1 => 2
  | n+2 => 3 * lower n

theorem le_two (n : Nat) : lower n ≤ 2 * lower (n-1) := by
  match n with
  | 0 => decide
  | 1 => decide
  | 2 => decide
  | k+3 =>
    have h := le_two (k+1)
    change lower (k+1) ≤ 2 * lower k at h
    change 3 * lower (k+1) ≤ 2 * (3 * lower k)
    omega
termination_by n

theorem le_three (n : Nat) : lower n ≤ 3 * lower (n-2) := by
  match n with
  | 0 => decide
  | 1 => decide
  | _+2 => exact Nat.le_refl _

theorem leaf_bound (t : Tree) (n : Nat)
    (h : ∀ ds, Route t ds → n ≤ ds.sum) : lower n ≤ leaves t := by
  induction t generalizing n with
  | tip =>
    have h0 := h [] Route.stop
    simp at h0
    subst n
    exact Nat.le_refl _
  | unary a ih =>
    apply ih n
    intro ds u
    simpa using h _ (.u u)
  | binary a b l r =>
    have hl := l (n-1) (by
      intro ds u
      have hs := h _ (.left u)
      simp only [List.sum_cons] at hs; omega)
    have hr := r (n-1) (by
      intro ds u
      have hs := h _ (.right u)
      simp only [List.sum_cons] at hs; omega)
    have := le_two n
    simp only [leaves]; omega
  | ternary a b c l mid r =>
    have hl := l (n-2) (by
      intro ds u
      have hs := h _ (.first u)
      simp only [List.sum_cons] at hs; omega)
    have hm := mid (n-2) (by
      intro ds u
      have hs := h _ (.second u)
      simp only [List.sum_cons] at hs; omega)
    have hr := r (n-2) (by
      intro ds u
      have hs := h _ (.third u)
      simp only [List.sum_cons] at hs; omega)
    have := le_three n
    simp only [leaves]; omega

theorem labeled (t : Tree) (m : Nat)
    (h : ∀ ds, Route t ds → HasSwitchCounts m ds) : lower m ≤ leaves t :=
  leaf_bound t m (fun ds r => route_bound (h ds r))

theorem even_value (k : Nat) : lower (2*k) = 3^k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [Nat.mul_succ, lower, ih, Nat.pow_succ, Nat.mul_comm]

theorem odd_value (k : Nat) : lower (2*k+1) = 2*3^k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [show 2*(k+1)+1=2*k+1+2 by omega, lower, ih, Nat.pow_succ]
    omega

theorem even_states (t : Tree) (k states : Nat)
    (h : ∀ ds, Route t ds → HasSwitchCounts (2*(k+1)) ds)
    (orbit : leaves t ≤ 6*states) : (3^k+1)/2 ≤ states := by
  have b := labeled _ _ h
  rw [even_value, Nat.pow_succ] at b
  omega

theorem odd_states (t : Tree) (k states : Nat)
    (h : ∀ ds, Route t ds → HasSwitchCounts (2*(k+1)+1) ds)
    (orbit : leaves t ≤ 6*states) : 3^k ≤ states := by
  have b := labeled _ _ h
  rw [odd_value, Nat.pow_succ] at b
  omega

#print axioms labeled
#print axioms even_states
#print axioms odd_states
end Boundary
