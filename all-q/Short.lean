import Std

/- Exact rational checks for the short proof, using only natural numbers.
   Fractions below are kept as numerator and positive denominator.
   This checks constants, not the combinatorial or analytic reductions. -/
namespace BoundaryAudit

abbrev Q := Nat × Nat

def add (a b : Q) : Q := (a.1*b.2 + b.1*a.2, a.2*b.2)
def mul (a b : Q) : Q := (a.1*b.1,a.2*b.2)
def powQ (a : Q) (i : Nat) : Q := (a.1^i,a.2^i)
def leQ (a b : Q) : Bool :=
  decide (0 < a.2 ∧ 0 < b.2 ∧ a.1*b.2 ≤ b.1*a.2)
def ltQ (a b : Q) : Bool :=
  decide (0 < a.2 ∧ 0 < b.2 ∧ a.1*b.2 < b.1*a.2)
def eqQ (a b : Q) : Bool := leQ a b && leQ b a

def fact : Nat → Nat
 | 0 => 1
 | n+1 => (n+1)*fact n

def z : Nat → Q
 | 3 => (2,3)
 | 4 => (1,2)
 | 5 => (5,12)
 | 6 => (7,20)
 | 7 => (1,3)
 | 8 => (3,10)
 | 9 => (1,4)
 | k => (3,k)

def f (k : Nat) : Q :=
  if k ≤ 2 then (1,1) else
  let (a,b) := z k
  (k*a+2*(b-a), k*b)

def localChecks : Bool :=
  (List.range' 3 7).all fun k =>
    let (a,b) := z k
    decide (a < b) && leQ (z k) (3,k) &&
    (List.range' 1 (k-2)).all fun i =>
      leQ (k^(i*k),(i+1)^(k*(k-1))) (powQ (z k) (k-1))

def gain (h i : Nat) (value bound : Q) : Bool :=
  let k := h+i
  let (a,b) := bound
  decide (a < b) &&
  leQ (powQ value (2*h*(h-1))) (powQ (b-a,b) (k*(k-1)))

def row (h : Nat) (x y z' : Q) : Bool :=
  gain h 0 (f h) x && gain h 1 (f (h+1)) y && gain h 2 (f (h+2)) z'

def gainChecks : Bool :=
  row 3 (1,5) (1,4) (1,5) && row 4 (2,5) (2,5) (9,25) &&
  row 5 (1,2) (1,2) (9,20) && row 6 (27,50) (27,50) (27,50) &&
  row 7 (3,5) (3,5) (3,5) &&
  (List.range 3).all fun i =>
    let k := 8+i
    gain 8 i (5*k-6,k*k) (3,5)

def sumQ (n : Nat) (g : Nat → Q) : Q :=
  (List.range' 1 n).foldl (fun acc j => add acc (g j)) (0,1)

def mass (h : Nat) : Q := sumQ (h-1) fun j =>
  mul (fact j*j^(h-j),fact h) (powQ (f j) 2)

def massChecks : Bool :=
  eqQ (mass 5) (341,360) && eqQ (mass 6) (1261,1440) &&
  eqQ (mass 7) (39677,50400) &&
  ltQ (add (mul (7,1) (powQ (f 7) 2)) (powQ (f 6) 2)) (3,1) &&
  ltQ (add (34^2,8^3) (9,25)) (3,1)

def T (j r : Nat) : Q := (j^r, fact j)

def loss (h r last : Nat) (limit : Q) : Bool :=
  ltQ (mul (powQ (f h) 2) (sumQ last (fun i => T i r)))
      (mul (mul (2,1) (T h r)) limit)

def lossChecks : Bool :=
  loss 3 3 1 (1,5) && loss 3 5 2 (1,6) &&
  loss 4 4 2 (2,5) && loss 4 5 3 (2,5) && loss 4 6 3 (3,10) &&
  loss 5 7 4 (3,8) &&
  ltQ (mul (17,1) (powQ (f 3) 2)) (T 3 4) &&
  leQ (T 3 4) (mul (18,1) (powQ (f 3) 2)) &&
  ltQ (add (mul (1,2) (T 2 4)) (mul (1,3) (T 1 4))) (18,4)

set_option maxRecDepth 4096
set_option maxHeartbeats 800000
theorem constants :
    (localChecks && gainChecks && massChecks && lossChecks) = true := by
  decide +kernel
#print axioms constants
end BoundaryAudit
