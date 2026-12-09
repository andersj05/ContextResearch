import Mathlib.Data.Finset.Max
import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Finite decisions made before or after an expert supplies an answer. -/

namespace Harness.Information

open scoped BigOperators

variable {A E : Type*} [Fintype A] [Nonempty A] [Fintype E]

/-- An actual minimizing action, selected from a nonempty finite menu. -/
noncomputable def minimizer (c : A → ℝ) : A :=
  Classical.choose (Finset.exists_min_image Finset.univ c Finset.univ_nonempty)

theorem minimizer_le (c : A → ℝ) (a : A) : c (minimizer c) ≤ c a :=
  (Classical.choose_spec (Finset.exists_min_image Finset.univ c Finset.univ_nonempty)).2 a
    (Finset.mem_univ a)

noncomputable def minimum (c : A → ℝ) : ℝ := c (minimizer c)

theorem minimum_le (c : A → ℝ) (a : A) : minimum c ≤ c a := minimizer_le c a

noncomputable def early (w : E → ℝ) (q : A → E → ℝ) : ℝ :=
  ∑ e, w e * minimum (fun a => q a e)

noncomputable def late (w : E → ℝ) (q : A → E → ℝ) : ℝ :=
  minimum (fun a => ∑ e, w e * q a e)

/-- The timing comparison also holds for unnormalized nonnegative frequencies. -/
theorem early_le_late (w : E → ℝ) (hw : ∀ e, 0 ≤ w e) (q : A → E → ℝ) :
    early w q ≤ late w q := by
  unfold early late minimum
  exact Finset.sum_le_sum fun e _ => mul_le_mul_of_nonneg_left
    (minimizer_le (fun a => q a e) _) (hw e)

/-- Equality occurs precisely when one fixed assignment is best on every positive-mass answer. -/
theorem early_eq_late_iff (w : E → ℝ) (hw : ∀ e, 0 ≤ w e) (q : A → E → ℝ) :
    early w q = late w q ↔
      ∃ a : A, ∀ e, 0 < w e → ∀ b, q a e ≤ q b e := by
  classical
  let best := minimizer (fun a => ∑ e, w e * q a e)
  have hlate : late w q = ∑ e, w e * q best e := rfl
  constructor
  · intro eqv
    refine ⟨best, fun e he b => ?_⟩
    have hz : ∑ e, w e * (q best e - minimum (fun a => q a e)) = 0 := by
      simp only [mul_sub, Finset.sum_sub_distrib]
      change (∑ i, w i * q best i) - early w q = 0
      rw [eqv, hlate, sub_self]
    have heq := (Finset.sum_eq_zero_iff_of_nonneg (fun i _ => mul_nonneg
      (hw i) (sub_nonneg.mpr (minimum_le (fun a => q a i) best)))).mp hz e (Finset.mem_univ e)
    have hz' := (mul_eq_zero.mp heq).resolve_left he.ne'
    exact (sub_eq_zero.mp hz').le.trans (minimum_le _ b)
  · rintro ⟨a, ha⟩
    apply le_antisymm (early_le_late w hw q)
    refine (minimum_le (fun b => ∑ e, w e * q b e) a).trans ?_
    apply Finset.sum_le_sum
    intro e _
    by_cases he : 0 < w e
    · exact mul_le_mul_of_nonneg_left (ha e he (minimizer (fun b => q b e))) (hw e)
    · simp [le_antisymm (le_of_not_gt he) (hw e)]

/-- Adding an action-independent fallback and thinning delivery scales the value of early advice. -/
theorem timing_gain_delivery (w : E → ℝ) (q : A → E → ℝ) (u : ℝ) (hu : 0 ≤ u)
    (fallback : E → ℝ) :
    let delivered := fun a e => u * q a e + (1-u) * fallback e
    late w delivered - early w delivered = u * (late w q - early w q) := by
  classical
  have scale (c : A → ℝ) (b : ℝ) :
      minimum (fun a => u * c a + b) = u * minimum c + b := by
    apply le_antisymm (minimum_le (fun a => u * c a + b) (minimizer c))
    exact add_le_add_right (mul_le_mul_of_nonneg_left (minimum_le c _) hu) _
  let base := ∑ e, w e * ((1-u) * fallback e)
  have expand (f : E → ℝ) :
      ∑ e, w e * (u * f e + (1-u) * fallback e) = u * (∑ e, w e * f e) + base := by
    unfold base
    rw [Finset.mul_sum, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl (fun _ _ => by ring)
  dsimp only
  unfold early late
  simp_rw [scale, expand]
  rw [scale]
  ring

end Harness.Information
