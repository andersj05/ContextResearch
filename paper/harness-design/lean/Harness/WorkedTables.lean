import Mathlib.Data.Real.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Exact finite decisions in Table 2 and the four-filing advice example.
The finite enumerations below use kernel reduction on integer counts. -/
namespace Harness.WorkedTables

namespace Diagnostic

inductive Signal | coarse | intermediate | full
inductive Menu | openMenu | required | forbidden

/-- Four equiprobable atoms. Only the final atom has defect type one.
The partial signal separates atoms 0,1 from 2,3. The full signal
additionally distinguishes the two states inside the second group. -/
def report : Signal → Nat → Nat
  | .coarse, _ => 0
  | .intermediate, w => if w < 2 then 0 else 1
  | .full, w => if w < 2 then 0 else if w = 2 then 1 else 2

/-- Costs in sixteenths. On a single atom an incorrect guess costs four
units, while the perfect test costs one. Minimize *after* seeing a report. -/
def riskUnits (s : Signal) (m : Menu) : Nat :=
  ((List.range 3).map fun label =>
    let atoms := (List.range 4).filter fun w => report s w == label
    let wrongZero := 4 * atoms.countP (fun w => w == 3)
    let wrongOne := 4 * atoms.countP (fun w => w != 3)
    let test := atoms.length
    match m with
    | .openMenu => min test (min wrongZero wrongOne)
    | .required => test
    | .forbidden => min wrongZero wrongOne).sum

def risks (m : Menu) := [Signal.coarse, .intermediate, .full].map (fun s => riskUnits s m)

theorem table_two_losses :
    risks .openMenu = [4,2,0] ∧ risks .required = [4,4,4] ∧ risks .forbidden = [4,4,0] := by
  decide

/-- Deduct the one-sixteenth delegation fee after averaging. -/
def netGains (m : Menu) : List ℚ :=
  List.zipWith (fun (prescribed unrestricted : Nat) =>
    ((prescribed : ℚ) - unrestricted - 1) / 16) (risks m) (risks .openMenu)

theorem table_two_net_gains :
    netGains .required = [-1/16, 1/16, 3/16] ∧
    netGains .forbidden = [-1/16, 1/16, -1/16] := by
  norm_num [netGains, table_two_losses.1, table_two_losses.2.1, table_two_losses.2.2,
    List.zipWith]

end Diagnostic

namespace Advice

inductive Source | independent | repeated
inductive Team | one | two

/-- A four-bit mask gives the inspected files. A world gives their binary
contents, with bit j representing filing j in both encodings. -/
def worlds : Source → List Nat
  | .independent => List.range 16
  | .repeated => [0, 15]

def choices : Team → Nat × List Nat
  | .one => (1, [2,4,8])
  | .two => (3, [5,6,9,10,12])

def workers : Team → Nat | .one => 1 | .two => 2

/-- These nonempty menus contain every inspection set of the stated size. -/
theorem complete_choices (team : Team) : ∀ m : Fin 16,
    (m.val ∈ (choices team).1 :: (choices team).2) ↔
    (List.range 4).countP (fun j => m.val.testBit j) = workers team := by
  cases team <;> decide

/-- The receiver knows target j and the visible report (world AND mask).
For each report the minority label count is the smallest mistake count
of either final answer. Unattainable reports contribute zero. -/
def writerErrors (source : Source) (mask j : Nat) : Nat :=
  ((List.range 16).map fun report =>
    let group := (worlds source).filter fun w => (w &&& mask) == report
    min (group.countP fun w => w.testBit j) (group.countP fun w => !(w.testBit j))).sum

set_option maxRecDepth 10000 in
set_option maxHeartbeats 0 in
/-- Enumerating bit worlds independently recovers the missing-mass formula.
One missing independent bit is wrong on eight of the sixteen worlds. Any
nonempty report recovers the common bit in the two repeated-bit worlds. -/
theorem posterior_errors : ∀ m : Fin 16, ∀ j : Fin 4,
    writerErrors .independent m j = (if m.val.testBit j then 0 else 8) ∧
    writerErrors .repeated m j = (if m.val = 0 then 1 else 0) := by decide

/-- J is independent of the worlds with four target weights 4,3,2,1.
The expert reports whether the target lies in {0,1} or {2,3}. Each row
already includes the probability of that answer. -/
def row (source : Source) (mask pair : Nat) : Nat :=
  ((List.range 4).map fun j =>
    if j/2 = pair then (4-j) * writerErrors source mask j else 0).sum

def best {α : Type*} [Min α] (team : Team) (cost : Nat → α) : α :=
  (choices team).2.foldr (fun m rest => min (cost m) rest) (cost (choices team).1)

def lateCount (source : Source) (team : Team) : Nat :=
  best team fun m => row source m 0 + row source m 1

def earlyCount (source : Source) (team : Team) : Nat :=
  best team (fun m => row source m 0) + best team (fun m => row source m 1)

def riskPair (source : Source) (team : Team) : ℚ × ℚ :=
  let total : ℚ := 10 * (worlds source).length
  (lateCount source team / total, earlyCount source team / total)

set_option maxRecDepth 10000 in
set_option maxHeartbeats 0 in
/-- Exact minima over the one- and two-worker assignments, with advice
arriving after and before assignment, in that order. -/
theorem four_filing_risks :
    riskPair .independent .one = (3/10,1/5) ∧ riskPair .independent .two = (3/20,0) ∧
    riskPair .repeated .one = (0,0) ∧ riskPair .repeated .two = (0,0) := by
  have h : lateCount .independent .one = 48 ∧ earlyCount .independent .one = 32 ∧
      lateCount .independent .two = 24 ∧ earlyCount .independent .two = 0 ∧
      lateCount .repeated .one = 0 ∧ earlyCount .repeated .one = 0 ∧
      lateCount .repeated .two = 0 ∧ earlyCount .repeated .two = 0 := by decide
  obtain ⟨a,b,c,d,e,f,g,i⟩ := h
  norm_num [riskPair, a,b,c,d,e,f,g,i,worlds]

theorem meeting_surcharge :
    let one := riskPair .independent .one
    let two := riskPair .independent .two
    one.1 - one.2 < 3/25 ∧ 3/25 < two.1 - two.2 := by
  norm_num [four_filing_risks.1, four_filing_risks.2.1]

private theorem min_affine (u b x y : ℝ) (hu : 0 ≤ u) :
    min (u*x+b) (u*y+b) = u*min x y+b := by
  rcases le_total x y with h | h
  · rw [min_eq_left h, min_eq_left (add_le_add_right (mul_le_mul_of_nonneg_left h hu) _)]
  · rw [min_eq_right h, min_eq_right (add_le_add_right (mul_le_mul_of_nonneg_left h hu) _)]

private theorem fold_affine (l : List Nat) (f : Nat → ℝ) (z u b : ℝ) (hu : 0 ≤ u) :
    l.foldr (fun m rest => min (u*f m+b) rest) (u*z+b) =
      u * l.foldr (fun m rest => min (f m) rest) z + b := by
  induction l with
  | nil => rfl
  | cons a l ih => simp only [List.foldr_cons, ih]; exact min_affine u b (f a) _ hu

private theorem best_affine (team : Team) (f : Nat → ℝ) (u b : ℝ) (hu : 0 ≤ u) :
    best team (fun m => u*f m+b) = u * best team f + b :=
  fold_affine _ _ _ _ _ hu

private theorem cast_best (team : Team) (f : Nat → Nat) :
    best team (fun m => (f m : ℝ)) = ((best team f : Nat) : ℝ) := by
  unfold best
  generalize (choices team).2 = l
  induction l with
  | nil => rfl
  | cons m l ih => simp only [List.foldr_cons, ih, Nat.cast_min]

/-- With an explicit failure receipt, failed delivery has mistake probability
one half at either answer. There are 160 world-target units. Failure costs
56 units for the first pair and 24 for the second (pair probabilities 7/10
and 3/10). Independent delivery mixes these row costs for every assignment. -/
noncomputable def deliveredRow (u : ℝ) (m pair : Nat) : ℝ :=
  u * row .independent m pair + (1-u) * row .independent 0 pair

theorem fallback_rows : row .independent 0 0 = 56 ∧ row .independent 0 1 = 24 := by decide

noncomputable def deliveryGain (u : ℝ) : ℝ :=
  (best .two (fun m => deliveredRow u m 0 + deliveredRow u m 1) -
    (best .two (fun m => deliveredRow u m 0) + best .two (fun m => deliveredRow u m 1))) / 160

theorem delivery_breakpoint (u : ℝ) (hu : 0 ≤ u) (_hu' : u ≤ 1) :
    deliveryGain u = u * (3/20) ∧ (3/25 < deliveryGain u ↔ 4/5 < u) := by
  have l : lateCount .independent .two = 24 := by decide
  have e : earlyCount .independent .two = 0 := by decide
  have late : best .two (fun m => deliveredRow u m 0 + deliveredRow u m 1) =
      u * lateCount .independent .two + (1-u)*80 := by
    have he (m : Nat) : deliveredRow u m 0 + deliveredRow u m 1 =
        u * ((row .independent m 0 + row .independent m 1 : Nat) : ℝ) + (1-u)*80 := by
      simp only [deliveredRow, Nat.cast_add, fallback_rows.1, fallback_rows.2, Nat.cast_ofNat]; ring
    simp only [he, best_affine _ _ _ _ hu, cast_best, lateCount]
  have early : best .two (fun m => deliveredRow u m 0) + best .two (fun m => deliveredRow u m 1) =
      u * earlyCount .independent .two + (1-u)*80 := by
    simp only [deliveredRow, fallback_rows.1, fallback_rows.2, Nat.cast_ofNat,
      best_affine _ _ _ _ hu, cast_best, earlyCount, Nat.cast_add]
    ring
  have gain : deliveryGain u = u*(3/20) := by unfold deliveryGain; rw [late, early, l, e]; norm_num; ring
  exact ⟨gain, by rw [gain]; constructor <;> intro h <;> linarith⟩

end Advice
end Harness.WorkedTables
