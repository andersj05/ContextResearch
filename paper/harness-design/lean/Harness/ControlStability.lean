import Harness.Control
import Mathlib.Tactic.Ring

/-! The error estimate includes a finite total-variation inequality, a
backward induction on true and estimated controlled kernels, and the
transfer of the resulting bound to minimizers and strict comparisons. -/
namespace Harness.Control
noncomputable section
open scoped BigOperators

namespace Law
variable {α : Type*} [Fintype α]

def tv (p q : Law α) : ℝ := (∑ i, |p.mass i - q.mass i|) / 2

/-- Only states in the union of the two supports need a range bound. -/
theorem tv_span (p q : Law α) (f : α → ℝ) (l B : ℝ)
    (hr : ∀ i, 0 < p.mass i ∨ 0 < q.mass i → l ≤ f i ∧ f i ≤ l+B) :
    |p.mean f - q.mean f| ≤ B * p.tv q := by
  let c := l + B/2
  have center : p.mean f - q.mean f =
      ∑ i, (p.mass i - q.mass i) * (f i - c) := by
    simp only [sub_mul, mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul,
      p.total, q.total, one_mul, mean]
    ring
  rw [center]
  calc
    _ ≤ ∑ i, |(p.mass i - q.mass i) * (f i - c)| := Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ i, |p.mass i - q.mass i| * (B/2) := by
      apply Finset.sum_le_sum
      intro i _
      by_cases hs : 0 < p.mass i ∨ 0 < q.mass i
      · obtain ⟨hl, hu⟩ := hr i hs
        rw [abs_mul]
        apply mul_le_mul_of_nonneg_left _ (abs_nonneg _)
        change |f i - (l+B/2)| ≤ B/2
        exact abs_le.mpr ⟨by linarith, by linarith⟩
      · have hp := p.nonneg i
        have hq := q.nonneg i
        push_neg at hs
        obtain ⟨hp', hq'⟩ := hs
        simp [le_antisymm hp' hp, le_antisymm hq' hq]
    _ = B * p.tv q := by rw [← Finset.sum_mul]; unfold tv; ring

theorem mean_error (d : Law α) (f g : α → ℝ) (e : ℝ)
    (he : ∀ i, 0 < d.mass i → |f i-g i| ≤ e) :
    |d.mean f - d.mean g| ≤ e := by
  rw [← mean_sub]
  apply abs_le.mpr
  constructor
  · rw [← d.mean_const (-e)]
    exact d.mean_mono (fun i hi => (abs_le.mp (he i hi)).1)
  · rw [← d.mean_const e]
    exact d.mean_mono (fun i hi => (abs_le.mp (he i hi)).2)

end Law

variable {H A : Type*} [Fintype H] [Fintype A]

def errorBound (terminal : ℝ) (b B δ : ℕ → ℝ) : ℕ → ℝ
  | 0 => terminal
  | n+1 => b n + errorBound terminal b B δ n + B n * δ n

namespace Model

variable (M N : Model H A)

omit [Fintype A] in
theorem step_error (n : ℕ) (h : H) (a : A) (v w : H → ℝ) (b B δ e : ℝ)
    (hc : |M.cost n h a - N.cost n h a| ≤ b)
    (hk : (M.kernel n h a).tv (N.kernel n h a) ≤ δ)
    (hB : 0 ≤ B)
    (hr : ∃ l, ∀ j, 0 < (M.kernel n h a).mass j ∨ 0 < (N.kernel n h a).mass j →
      l ≤ w j ∧ w j ≤ l+B)
    (hw : ∀ j, 0 < (M.kernel n h a).mass j → |v j-w j| ≤ e) :
    |M.step n h a v - N.step n h a w| ≤ b + e + B*δ := by
  obtain ⟨l, hl⟩ := hr
  have ht := ((M.kernel n h a).tv_span (N.kernel n h a) w l B hl).trans
    (mul_le_mul_of_nonneg_left hk hB)
  have he := (M.kernel n h a).mean_error v w e hw
  unfold step
  calc
    _ = |((M.cost n h a - N.cost n h a) +
          ((M.kernel n h a).mean v - (M.kernel n h a).mean w)) +
          ((M.kernel n h a).mean w - (N.kernel n h a).mean w)| := by congr 1; ring
    _ ≤ _ := (abs_add_le ..).trans (add_le_add ((abs_add_le ..).trans (add_le_add hc he)) ht)

/-- Uniform branchwise model errors give a policywise error at every history. -/
theorem simulation_bound (π : Policy H A) (hπ : M.admissible π)
    (terminal : ℝ) (b B δ : ℕ → ℝ)
    (ht : ∀ h, |M.terminal h - N.terminal h| ≤ terminal)
    (hc : ∀ n h a, a ∈ M.menu n h → |M.cost n h a - N.cost n h a| ≤ b n)
    (hk : ∀ n h a, a ∈ M.menu n h → (M.kernel n h a).tv (N.kernel n h a) ≤ δ n)
    (hB : ∀ n, 0 ≤ B n)
    (hr : ∀ n h a, a ∈ M.menu n h → ∃ l, ∀ j,
       0 < (M.kernel n h a).mass j ∨ 0 < (N.kernel n h a).mass j →
       l ≤ N.evaluate π n j ∧ N.evaluate π n j ≤ l+B n)
    (n : ℕ) (h : H) :
    |M.evaluate π n h - N.evaluate π n h| ≤ errorBound terminal b B δ n := by
  induction n generalizing h with
  | zero => exact ht h
  | succ n ih =>
    simp only [evaluate, errorBound]
    apply Law.mean_error
    intro a ha
    have hm := hπ n h a ha
    exact M.step_error N n h a _ _ _ _ _ _ (hc n h a hm) (hk n h a hm)
      (hB n) (hr n h a hm) (fun j _ => ih j)

/-- Taking minima preserves a common uniform error when both controllers
have the same menus. Their minimizing policies need not coincide. -/
theorem optimal_value_error (hm : ∀ π, M.admissible π ↔ N.admissible π)
    (n : ℕ) (h : H) (e : ℝ)
    (hb : ∀ π, M.admissible π → |M.evaluate π n h - N.evaluate π n h| ≤ e) :
    |M.value n h - N.value n h| ≤ e := by
  have hM := (hm _).mp M.greedy_admissible
  have hN := (hm _).mpr N.greedy_admissible
  have eM := abs_le.mp (hb _ M.greedy_admissible)
  have eN := abs_le.mp (hb _ hN)
  rw [M.greedy_attains] at eM
  rw [N.greedy_attains] at eN
  have loM := M.lower_le_evaluate hN M.value_lower n h
  have loN := N.lower_le_evaluate hM N.value_lower n h
  exact abs_le.mpr ⟨by linarith, by linarith⟩

/-- One set of error bounds covering the two kernels and every permitted
policy. Menus are shared. Span bounds allow an action-dependent origin. -/
structure Errors (terminal : ℝ) (b B δ : ℕ → ℝ) : Prop where
  sameMenus : ∀ n h, M.menu n h = N.menu n h
  terminalError : ∀ h, |M.terminal h - N.terminal h| ≤ terminal
  costError : ∀ n h a, a ∈ M.menu n h → |M.cost n h a - N.cost n h a| ≤ b n
  kernelError : ∀ n h a, a ∈ M.menu n h → (M.kernel n h a).tv (N.kernel n h a) ≤ δ n
  spanNonneg : ∀ n, 0 ≤ B n
  span : ∀ π, M.admissible π → ∀ n h a, a ∈ M.menu n h → ∃ l, ∀ j,
      0 < (M.kernel n h a).mass j ∨ 0 < (N.kernel n h a).mass j →
      l ≤ N.evaluate π n j ∧ N.evaluate π n j ≤ l+B n

variable {M N} {terminal : ℝ} {b B δ : ℕ → ℝ}

theorem Errors.sameAdmissible (E : M.Errors N terminal b B δ) (π : Policy H A) :
    M.admissible π ↔ N.admissible π := by simp only [admissible, E.sameMenus]

theorem Errors.policyError (E : M.Errors N terminal b B δ) (π : Policy H A)
    (hp : M.admissible π) (n : ℕ) (h : H) :
    |M.evaluate π n h - N.evaluate π n h| ≤ errorBound terminal b B δ n :=
  M.simulation_bound N π hp terminal b B δ E.terminalError E.costError
    E.kernelError E.spanNonneg (E.span π hp) n h

theorem Errors.valueError (E : M.Errors N terminal b B δ) (n : ℕ) (h : H) :
    |M.value n h - N.value n h| ≤ errorBound terminal b B δ n :=
  M.optimal_value_error N E.sameAdmissible n h _ (fun π hp => E.policyError π hp n h)

theorem Errors.actionError (E : M.Errors N terminal b B δ) (n : ℕ) (h : H) (a : A)
    (ha : a ∈ M.menu n h) :
    |M.step n h a (M.value n) - N.step n h a (N.value n)| ≤ errorBound terminal b B δ (n+1) := by
  have g := E.span N.greedy ((E.sameAdmissible _).mpr N.greedy_admissible) n h a ha
  rw [N.greedy_attains n] at g
  exact M.step_error N n h a _ _ _ _ _ _ (E.costError n h a ha)
    (E.kernelError n h a ha) (E.spanNonneg n) g (fun j _ => E.valueError n j)

/-- A strict fitted margin identifies the unique true optimal first action
among the same feasible interventions, with later actions reoptimized. -/
theorem Errors.action_margin (E : M.Errors N terminal b B δ) (n : ℕ) (h : H) (a : A)
    (ha : a ∈ M.menu n h) (margin : ∀ j ∈ M.menu n h, j ≠ a →
      N.step n h a (N.value n) + 2*errorBound terminal b B δ (n+1) <
      N.step n h j (N.value n)) :
    ∀ j ∈ M.menu n h, j ≠ a → M.step n h a (M.value n) < M.step n h j (M.value n) := by
  intro j hj hn
  have h1 := abs_le.mp (E.actionError n h a ha)
  have h2 := abs_le.mp (E.actionError n h j hj)
  have hg := margin j hj hn
  linarith

end Model

/-- Transfer to the complete design, including architecture and policy. -/
theorem estimated_design_regret {D : Type*} (truth fit : D → ℝ) (winner : D)
    (e : ℝ) (near : ∀ d, |truth d - fit d| ≤ e)
    (best : ∀ d, fit winner ≤ fit d) (d : D) :
    truth winner ≤ truth d + 2*e := by
  have hw := abs_le.mp (near winner)
  have hd := abs_le.mp (near d)
  have hb := best d
  linarith

theorem strict_gap_transfer {D : Type*} (truth fit : D → ℝ) (winner : D)
    (e : ℝ) (near : ∀ d, |truth d - fit d| ≤ e)
    (gap : ∀ d, d ≠ winner → fit winner + 2*e < fit d) :
    ∀ d, d ≠ winner → truth winner < truth d := by
  intro d h
  have hw := abs_le.mp (near winner)
  have hd := abs_le.mp (near d)
  have hg := gap d h
  linarith

/-- Charging a fixed installation fee and repeating the job N times scales
the one-job bound exactly as in Proposition 6. -/
theorem fleet_error (N : ℕ) (fee a b e : ℝ) (h : |a-b| ≤ e) :
    |(fee + N*a) - (fee + N*b)| ≤ N*e := by
  rw [show (fee + N*a) - (fee + N*b) = (N:ℝ)*(a-b) by ring, abs_mul,
      abs_of_nonneg (Nat.cast_nonneg N)]
  exact mul_le_mul_of_nonneg_left h (Nat.cast_nonneg N)

section Fleet
variable {I : Type*} (truth fit : I → Model H A) (fee : I → ℝ)
variable (jobs horizon : ℕ) (d : Law H) (terminal : ℝ) (b B δ : ℕ → ℝ)
variable (E : ∀ i, (truth i).Errors (fit i) terminal b B δ)
include E

/-- The policy actually deployed is the fitted minimizer for the selected
installation. Compare its true loss to *every* feasible installation/policy
pair, including one chosen with full knowledge of the true model. -/
theorem fitted_joint_regret (winner : I) (best : ∀ i,
    fee winner + jobs * d.mean ((fit winner).value horizon) ≤
    fee i + jobs * d.mean ((fit i).value horizon))
    (i : I) (π : Policy H A) (hp : (truth i).admissible π) :
    fee winner + jobs * d.mean ((truth winner).evaluate (fit winner).greedy horizon) ≤
      fee i + jobs * d.mean ((truth i).evaluate π horizon) +
        2*(jobs * errorBound terminal b B δ horizon) := by
  let e := errorBound terminal b B δ horizon
  have policyBound (k : I) (σ : Policy H A) (hσ : (truth k).admissible σ) :
      |(fee k + jobs * d.mean ((truth k).evaluate σ horizon)) -
        (fee k + jobs * d.mean ((fit k).evaluate σ horizon))| ≤ jobs*e :=
    fleet_error jobs _ _ _ e (d.mean_error _ _ _ (fun h _ => (E k).policyError σ hσ horizon h))
  have hw := ((E winner).sameAdmissible _).mpr (fit winner).greedy_admissible
  have hwerr := abs_le.mp (policyBound winner _ hw)
  rw [(fit winner).greedy_attains] at hwerr
  have hierr := abs_le.mp (policyBound i π hp)
  have hfit := (fit i).lower_le_evaluate (((E i).sameAdmissible _).mp hp) (fit i).value_lower
  have hcost := mul_le_mul_of_nonneg_left (d.mean_mono (fun h _ => hfit horizon h))
    (Nat.cast_nonneg (α := ℝ) jobs)
  have hc := best i
  change _ ≤ _ + 2*((jobs:ℝ)*e)
  linarith

/-- A fleet-level margin also identifies the uniquely minimizing
installation after reoptimizing its controller in the true model. -/
theorem fitted_installation_margin (winner : I) (margin : ∀ i, i ≠ winner →
    fee winner + jobs * d.mean ((fit winner).value horizon) +
      2*(jobs * errorBound terminal b B δ horizon) <
    fee i + jobs * d.mean ((fit i).value horizon)) :
    ∀ i, i ≠ winner → fee winner + jobs * d.mean ((truth winner).value horizon) <
      fee i + jobs * d.mean ((truth i).value horizon) := by
  apply strict_gap_transfer (fun i => fee i + jobs * d.mean ((truth i).value horizon))
    (fun i => fee i + jobs * d.mean ((fit i).value horizon)) winner
    (jobs * errorBound terminal b B δ horizon) _ margin
  intro i
  exact fleet_error jobs _ _ _ _ (d.mean_error _ _ _ fun h _ => (E i).valueError horizon h)

end Fleet

end
end Harness.Control
