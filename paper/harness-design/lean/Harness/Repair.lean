import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.SplitIfs

/-! The binary repair problem in Sections 2–3. Costs below are unnormalized:
on one branch, `a` is the joint mass of defect one and the report and
`b` the joint mass of defect zero and the report. This convention covers
reports of probability zero without ever forming a conditional ratio. -/

namespace Harness.Repair

noncomputable section

inductive Terminal where
  | zero | one | delegate | stop
  deriving DecidableEq

/-- Private accuracy is constant conditional on the defect and on either public
report. Thus delegation costs the same `m = 1 - accuracy + call fee` per job
reaching either branch. -/
def terminalCost (a b m : ℝ) : Terminal → ℝ
  | .zero => a
  | .one => b
  | .delegate => (a + b) * m
  | .stop => a + b

def branchValue (a b m : ℝ) : ℝ := min a (min b ((a + b) * m))

theorem branch_optimum {a b : ℝ} (_ha : 0 ≤ a) (hb : 0 ≤ b) (m : ℝ) :
    (∀ u, branchValue a b m ≤ terminalCost a b m u) ∧
    ∃ u, terminalCost a b m u = branchValue a b m := by
  constructor
  · intro u
    cases u with
    | zero => exact min_le_left _ _
    | one => exact (min_le_right _ _).trans (min_le_left _ _)
    | delegate => exact (min_le_right _ _).trans (min_le_right _ _)
    | stop =>
      exact (min_le_left _ _).trans (show a ≤ a + b by linarith)
  · unfold branchValue
    by_cases h : a ≤ min b ((a+b)*m)
    · exact ⟨.zero, (min_eq_left h).symm⟩
    · rw [min_eq_right (le_of_not_ge h)]
      by_cases h' : b ≤ (a+b)*m
      · exact ⟨.one, (min_eq_left h').symm⟩
      · exact ⟨.delegate, (min_eq_right (le_of_not_ge h')).symm⟩

def core (p m : ℝ) := branchValue p (1-p) m

/-- A negative report has joint masses p/4 and 3(1-p)/4. A positive
report has joint masses 3p/4 and (1-p)/4. -/
def tested (p m : ℝ) :=
  1/50 + branchValue (p/4) (3*(1-p)/4) m + branchValue (3*p/4) ((1-p)/4) m

inductive Plan where
  | immediate (u : Terminal)
  | test (onZero onOne : Terminal)
  deriving DecidableEq

def cost (p m : ℝ) : Plan → ℝ
  | .immediate u => terminalCost p (1-p) m u
  | .test u v => 1/50 + terminalCost (p/4) (3*(1-p)/4) m u +
    terminalCost (3*p/4) ((1-p)/4) m v

def equipped (p m : ℝ) := min (core p m) (tested p m)

/-- Grade a realized terminal action using its defect and the model's chosen
repair. The public test has already been paid for on any tested branch. -/
def outcomeCost (defect cue : Bool) : Terminal → ℝ
  | .zero => if defect then 1 else 0
  | .one => if defect then 0 else 1
  | .delegate => (if defect = cue then 0 else 1) + 1/20
  | .stop => 1

/-- Conditional independence: after either report the private cue is correct
with probability s in each defect state. The four terms are disjoint events. -/
def outcomeSum (a b s : ℝ) (u : Terminal) :=
  a*s*outcomeCost true true u + a*(1-s)*outcomeCost true false u +
  b*s*outcomeCost false false u + b*(1-s)*outcomeCost false true u

theorem terminal_from_outcomes (a b s : ℝ) (u : Terminal) :
    outcomeSum a b s u = terminalCost a b (1-s+1/20) u := by
  cases u <;> simp [outcomeSum, outcomeCost, terminalCost] <;> ring

/-- This identity expands both reports into the eight joint elementary
outcomes used by the independent Python enumerator. -/
theorem tested_plan_from_outcomes (p s : ℝ) (u v : Terminal) :
    1/50 + outcomeSum (p/4) (3*(1-p)/4) s u + outcomeSum (3*p/4) ((1-p)/4) s v =
    cost p (1-s+1/20) (.test u v) := by simp [cost, terminal_from_outcomes]

/-- Both nested minima are attained in the actual menu of 4 immediate and
16 test-contingent plans, including at ties. -/
theorem plan_optimum {p : ℝ} (hp : 0 ≤ p) (hp' : p ≤ 1) (m : ℝ) :
    (∀ u, equipped p m ≤ cost p m u) ∧ ∃ u, cost p m u = equipped p m := by
  obtain ⟨ic, i, hi⟩ := branch_optimum hp (sub_nonneg.mpr hp') m
  obtain ⟨nc, n, hn⟩ := branch_optimum (show 0 ≤ p/4 by linarith)
    (show 0 ≤ 3*(1-p)/4 by linarith) m
  obtain ⟨pc, j, hj⟩ := branch_optimum (show 0 ≤ 3*p/4 by linarith)
    (show 0 ≤ (1-p)/4 by linarith) m
  constructor
  · intro u
    cases u with
    | immediate u => exact (min_le_left _ _).trans (ic u)
    | test u v =>
      apply (min_le_right _ _).trans
      change 1/50 + _ + _ ≤ 1/50 + _ + _
      exact add_le_add (add_le_add_left (nc u) _) (pc v)
  · by_cases h : core p m ≤ tested p m
    · exact ⟨.immediate i, hi.trans (min_eq_left h).symm⟩
    · refine ⟨.test n j, ?_⟩
      rw [equipped, min_eq_right (le_of_not_ge h)]
      simp only [cost, tested, hn, hj]

private theorem branch_zero {a b m : ℝ} (hb : a ≤ b) (hm : a ≤ (a+b)*m) :
    branchValue a b m = a := min_eq_left (le_min hb hm)

private theorem branch_delegate {a b m : ℝ} (ha : (a+b)*m ≤ a) (hb : (a+b)*m ≤ b) :
    branchValue a b m = (a+b)*m := by
  rw [branchValue, min_eq_right hb, min_eq_right ha]

private theorem branch_two {a b m : ℝ} (h : (a+b)*m ≤ b) :
    branchValue a b m = min a ((a+b)*m) := by rw [branchValue, min_eq_right h]

theorem core_simplify (p m : ℝ) : core p m = min p (min (1-p) m) := by
  rw [core, branchValue, show p + (1-p) = 1 by ring, one_mul]

private theorem branch_swap (a b m : ℝ) : branchValue a b m = branchValue b a m := by
  simp only [branchValue, add_comm b a, min_left_comm]

theorem core_symmetry (p m : ℝ) : core (1-p) m = core p m := by
  rw [core, show 1-(1-p) = p by ring, branch_swap]
  rfl

theorem tested_symmetry (p m : ℝ) : tested (1-p) m = tested p m := by
  unfold tested
  rw [show 1-(1-p) = p by ring,
    branch_swap ((1-p)/4) (3*p/4), branch_swap (3*(1-p)/4) (p/4)]
  ring

/-- Optimal cost conditional on buying the test at accuracy 17/20. These
three affine pieces agree at their common endpoints. State zero is the
prior-majority repair; symmetry gives the reflected half of the diagram. -/
theorem tested_curve {x : ℝ} (_hx : 0 ≤ x) (hx' : x ≤ 1/2) :
    tested x (1/5) = if x ≤ 1/13 then 1/50 + x
      else if x ≤ 3/7 then 7/100 + 7*x/20 else 11/50 := by
  unfold tested
  split_ifs with h₁ h₂
  · rw [branch_zero, branch_zero] <;> linarith
  · rw [branch_zero, branch_delegate] <;> linarith
  · rw [branch_delegate, branch_delegate] <;> linarith

private theorem min3_first (a b c : ℝ) :
    min (min a b) c = a ↔ a ≤ b ∧ a ≤ c := by
  constructor
  · intro h
    exact ⟨h ▸ (min_le_left (min a b) c).trans (min_le_right a b), h ▸ min_le_right (min a b) c⟩
  · rintro ⟨ab, ac⟩
    rw [min_eq_left ab, min_eq_left ac]

private theorem min3_second (a b c : ℝ) :
    min (min a b) c = b ↔ b ≤ a ∧ b ≤ c := by rw [min_comm a b, min3_first]

private theorem min3_third (a b c : ℝ) :
    min (min a b) c = c ↔ c ≤ a ∧ c ≤ b := by
  constructor
  · intro h
    exact ⟨h ▸ (min_le_left (min a b) c).trans (min_le_left a b),
      h ▸ (min_le_left (min a b) c).trans (min_le_right a b)⟩
  · rintro ⟨ca, cb⟩
    exact min_eq_right (le_min ca cb)

/-- Complete characterization of which of the three possible first
interventions attains the optimal cost. Both neighbors attain it exactly
at each switching point. The other prescription and stopping are dominated. -/
theorem first_intervention {x : ℝ} (hx : 0 ≤ x) (hx' : x ≤ 1/2) :
    (equipped x (1/5) = x ↔ x ≤ 7/65) ∧
    (equipped x (1/5) = tested x (1/5) ↔ 7/65 ≤ x ∧ x ≤ 13/35) ∧
    (equipped x (1/5) = 1/5 ↔ 13/35 ≤ x) := by
  rw [equipped, core_simplify, min_eq_right (show (1:ℝ)/5 ≤ 1-x by linarith),
    min3_first, min3_third, min3_second, tested_curve hx hx']
  split_ifs <;>
    refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩, ⟨?_, ?_⟩⟩ <;> intro h <;>
    try obtain ⟨_, _⟩ := h
  all_goals first | exact ⟨by linarith, by linarith⟩ | linarith

theorem first_intervention_all_priors {p : ℝ} (hp : 0 ≤ p) (hp' : p ≤ 1) :
    let x := min p (1-p)
    (equipped p (1/5) = x ↔ x ≤ 7/65) ∧
    (equipped p (1/5) = tested p (1/5) ↔ 7/65 ≤ x ∧ x ≤ 13/35) ∧
    (equipped p (1/5) = 1/5 ↔ 13/35 ≤ x) := by
  dsimp only
  by_cases h : p ≤ 1-p
  · rw [min_eq_left h]
    exact first_intervention hp (by linarith)
  · rw [min_eq_right (le_of_not_ge h)]
    have result := first_intervention (x := 1-p) (by linarith) (by linarith)
    have reflect : equipped (1-p) (1/5) = equipped p (1/5) := by
      rw [equipped, core_symmetry, tested_symmetry]
      rfl
    rwa [reflect, tested_symmetry] at result

theorem other_actions_strictly_worse {x : ℝ} (hx : x ≤ 1/2) :
    equipped x (1/5) < cost x (1/5) (.immediate .one) ∧
    equipped x (1/5) < cost x (1/5) (.immediate .stop) := by
  have h : equipped x (1/5) ≤ 1/5 := by
    rw [equipped, core_simplify]
    exact (min_le_left _ _).trans ((min_le_right _ _).trans (min_le_right _ _))
  simp only [cost, terminalCost]
  constructor <;> linarith

/-- While testing is optimal, a negative report prescribes zero and a
positive report delegates. This includes both switching points. -/
theorem testing_continuation {x : ℝ} (hx : 7/65 ≤ x) (hx' : x ≤ 13/35) :
    cost x (1/5) (.test .zero .delegate) = tested x (1/5) := by
  simp only [cost, tested, terminalCost]
  rw [branch_zero, branch_delegate] <;> linarith

set_option maxHeartbeats 800000 in
/-- Savings for the three publicly distinguishable job classes, on the
entire range of delegation costs in the paper. -/
theorem savings_by_prior {m : ℝ} (lo : 1/20 ≤ m) (hi : m ≤ 1/5) :
    core (1/20) m - equipped (1/20) m = max 0 (7/400 - 11*m/40) ∧
    core (1/5) m - equipped (1/5) m = max 0 (13*m/20 - 7/100) ∧
    core (1/2) m - equipped (1/2) m = 0 := by
  have c₁ : core (1/20) m = 1/20 := by
    rw [core_simplify, min_eq_right (by linarith : m ≤ 1-(1:ℝ)/20), min_eq_left lo]
  have c₂ : core (1/5) m = m := by
    rw [core_simplify, min_eq_right (by linarith : m ≤ 1-(1:ℝ)/5), min_eq_right hi]
  have c₃ : core (1/2) m = m := by
    rw [core_simplify, min_eq_right (by linarith : m ≤ 1-(1:ℝ)/2),
      min_eq_right (by linarith : m ≤ (1:ℝ)/2)]
  have t₁ : tested (1/20) m = 13/400 + min (3/80) (11*m/40) := by
    unfold tested
    rw [branch_zero, branch_two]
    all_goals first | (norm_num <;> ring_nf <;> done) | linarith
  have t₂ : tested (1/5) m = 1/50 + min (1/20) (13*m/20) + 7*m/20 := by
    unfold tested
    rw [branch_two, branch_delegate]
    all_goals first | (norm_num; ring_nf <;> done) | linarith
  have t₃ : tested (1/2) m = 1/50 + m := by
    unfold tested
    rw [branch_delegate, branch_delegate] <;> linarith
  unfold equipped
  rw [c₁,c₂,c₃,t₁,t₂,t₃]
  refine ⟨?_, ?_, ?_⟩ <;> simp only [min_def, max_def] <;> split_ifs <;> linarith

def mean (f : ℝ → ℝ) := (f (1/20) + f (1/5) + f (1/2))/3

def savings (m : ℝ) := (max 0 (7/400 - 11*m/40) + max 0 (13*m/20 - 7/100))/3

theorem mean_savings {m : ℝ} (lo : 1/20 ≤ m) (hi : m ≤ 1/5) :
    mean (core · m) - mean (equipped · m) = savings m := by
  obtain ⟨a,b,c⟩ := savings_by_prior lo hi
  unfold mean savings
  linarith

inductive Installation where
  | neither | acquisition | disclosure | both
  deriving DecidableEq

/-- One-time fees are paid before any of the N jobs is observed. A lone
module cannot activate a public test. -/
def fleet (N : ℕ) (m : ℝ) : Installation → ℝ
  | .neither => N * mean (core · m)
  | .acquisition | .disclosure => 3/10 + N * mean (core · m)
  | .both => 3/5 + N * mean (equipped · m)

def Optimal (N : ℕ) (m : ℝ) (i : Installation) := ∀ j, fleet N m i ≤ fleet N m j

theorem fleet_difference (N : ℕ) {m : ℝ} (lo : 1/20 ≤ m) (hi : m ≤ 1/5) :
    fleet N m .neither - fleet N m .both = N * savings m - 3/5 := by
  rw [← mean_savings lo hi]
  unfold fleet
  ring

private theorem neither_iff (N : ℕ) (m : ℝ) :
    Optimal N m .neither ↔ fleet N m .neither ≤ fleet N m .both := by
  constructor
  · exact fun h => h _
  · intro h j
    cases j <;> first | exact h | exact le_rfl | unfold fleet; linarith

private theorem both_iff (N : ℕ) (m : ℝ) :
    Optimal N m .both ↔ fleet N m .both ≤ fleet N m .neither := by
  constructor
  · exact fun h => h _
  · intro h j
    cases j <;> first | exact h | exact le_rfl | apply h.trans; unfold fleet; linarith

theorem installation_rule (N : ℕ) {m : ℝ} (lo : 1/20 ≤ m) (hi : m ≤ 1/5) :
    (Optimal N m .neither ↔ N * savings m ≤ 3/5) ∧
    (Optimal N m .both ↔ 3/5 ≤ N * savings m) ∧
    ¬ Optimal N m .acquisition ∧ ¬ Optimal N m .disclosure := by
  have d := fleet_difference N lo hi
  rw [neither_iff, both_iff]
  refine ⟨⟨fun h => ?_, fun h => ?_⟩, ⟨fun h => ?_, fun h => ?_⟩, ?_, ?_⟩
  all_goals first | linarith | intro h; have hh := h .neither; unfold fleet at hh; linarith

def modelCost (accuracy : ℝ) := 1 - accuracy + 1/20

/-- Complete closed optimality intervals for all four installations. Endpoints
belong to both neighboring intervals, so ties are part of the result. -/
theorem installation_600 {s : ℝ} (lo : 17/20 ≤ s) (hi : s ≤ 1) :
    (Optimal 600 (modelCost s) .neither ↔ 1219/1300 ≤ s ∧ s ≤ 1097/1100) ∧
    (Optimal 600 (modelCost s) .both ↔ s ≤ 1219/1300 ∨ 1097/1100 ≤ s) ∧
    ¬ Optimal 600 (modelCost s) .acquisition ∧ ¬ Optimal 600 (modelCost s) .disclosure := by
  obtain ⟨n, b, a, d⟩ := installation_rule 600
    (show 1/20 ≤ modelCost s by unfold modelCost; linarith)
    (show modelCost s ≤ 1/5 by unfold modelCost; linarith)
  rw [n, b]
  refine ⟨?_, ?_, a, d⟩
  · unfold savings modelCost
    norm_num only [Nat.cast_ofNat]
    simp only [max_def]
    split_ifs <;> constructor <;> intro h
    all_goals first | exact ⟨by linarith, by linarith⟩ | obtain ⟨_, _⟩ := h; linarith
  · unfold savings modelCost
    norm_num only [Nat.cast_ofNat]
    simp only [max_def]
    split_ifs <;> constructor <;> intro h
    all_goals first | left; linarith | right; linarith | rcases h with h | h <;> linarith

/-- Three witnessed optimal fleet totals in Table 1. -/
theorem table_totals :
    (Optimal 600 (modelCost (17/20)) .both ∧ fleet 600 (modelCost (17/20)) .both = 393/5) ∧
    (Optimal 600 (modelCost (49/50)) .neither ∧ fleet 600 (modelCost (49/50)) .neither = 38) ∧
    (Optimal 600 (modelCost 1) .both ∧ fleet 600 (modelCost 1) .both = 597/20) := by
  have a := installation_600 (s := (17:ℝ)/20) (by norm_num) (by norm_num)
  have b := installation_600 (s := (49:ℝ)/50) (by norm_num) (by norm_num)
  have c := installation_600 (s := (1:ℝ)) (by norm_num) (by norm_num)
  refine ⟨⟨a.2.1.mpr (Or.inl (by norm_num)), ?_⟩,
    ⟨b.1.mpr ⟨by norm_num, by norm_num⟩, ?_⟩, ⟨c.2.1.mpr (Or.inr (by norm_num)), ?_⟩⟩
  all_goals norm_num [modelCost, fleet, mean, equipped, core, tested, branchValue, min_def]

/-- Direct witnesses for every operating choice in Table 1. The two tested
cells use the same report-contingent pair. -/
theorem table_controllers :
    let z := Plan.immediate .zero
    let d := Plan.immediate .delegate
    let t := Plan.test .zero .delegate
    (cost (1/20) (modelCost (17/20)) z = equipped (1/20) (modelCost (17/20)) ∧
     cost (1/5) (modelCost (17/20)) t = equipped (1/5) (modelCost (17/20)) ∧
     cost (1/2) (modelCost (17/20)) d = equipped (1/2) (modelCost (17/20))) ∧
    (cost (1/20) (modelCost (49/50)) z = core (1/20) (modelCost (49/50)) ∧
     cost (1/5) (modelCost (49/50)) d = core (1/5) (modelCost (49/50)) ∧
     cost (1/2) (modelCost (49/50)) d = core (1/2) (modelCost (49/50))) ∧
    (cost (1/20) (modelCost 1) t = equipped (1/20) (modelCost 1) ∧
     cost (1/5) (modelCost 1) d = equipped (1/5) (modelCost 1) ∧
     cost (1/2) (modelCost 1) d = equipped (1/2) (modelCost 1)) := by
  norm_num [modelCost, cost, terminalCost, equipped, core, tested, branchValue, min_def]

/-- Exact margin used by Section 3.1's stability example. If only accuracy
changes, the sharp switch below the perfect model follows from the full
installation theorem. -/
theorem perfect_model_margin :
    fleet 600 (modelCost 1) .neither - fleet 600 (modelCost 1) .both = 3/20 ∧
    ∀ j : Installation, j ≠ .both →
      fleet 600 (modelCost 1) .both + 3/20 ≤ fleet 600 (modelCost 1) j := by
  constructor
  · norm_num [modelCost, fleet, mean, equipped, core, tested, branchValue, min_def]
  · intro j hj
    cases j <;> norm_num [modelCost, fleet, mean, equipped, core, tested, branchValue, min_def] at *

end

end Harness.Repair
