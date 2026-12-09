import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Piecewise
import Mathlib.Data.Fintype.EquivFin
import Mathlib.Probability.Independence.Basic
import Mathlib.Tactic

namespace Harness.Checks
open scoped BigOperators
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- Completion probability under independent stages, using their individual
survival probabilities. Detection repairs the mistake and has no false alarms. -/
noncomputable def finish (p d : ι → ℝ) (K : Finset ι) : ℝ :=
  ∏ i, if i ∈ K then 1 - p i + p i * d i else 1 - p i

noncomputable def factor (p d : ι → ℝ) (i : ι) : ℝ := 1 + p i * d i / (1 - p i)

theorem independent_completion {Ω : Type*} [MeasurableSpace Ω] (μ : MeasureTheory.Measure Ω)
    (survives : ι → Set Ω) (K : Finset ι) (p d : ι → ℝ)
    (independent : ProbabilityTheory.iIndepSet survives μ)
    (marginals : ∀ i, μ.real (survives i) =
      if i ∈ K then 1 - p i + p i * d i else 1 - p i) :
    μ.real (⋂ i, survives i) = finish p d K := by
  have h := congrArg ENNReal.toReal (independent.meas_biInter Finset.univ)
  simpa [MeasureTheory.measureReal_def, finish, ← marginals] using h

theorem finish_factor (p d : ι → ℝ) (hp : ∀ i, p i < 1) (K : Finset ι) :
    finish p d K = (∏ i : ι, (1 - p i)) * ∏ i ∈ K, factor p d i := by
  rw [finish, ← Fintype.prod_ite_mem K (factor p d), ← Finset.prod_mul_distrib]
  apply Finset.prod_congr rfl
  intro i _
  by_cases hi : i ∈ K
  · simp only [hi, if_true, factor]
    field_simp [ne_of_gt (sub_pos.mpr (hp i))]
  · simp [hi]

omit [Fintype ι] in
/-- If every selected score dominates every omitted score, the selected sum
dominates every sum with the same cardinality. Matching the two set
differences handles ties without an arbitrary distinctness assumption. -/
theorem top_sum (s : ι → ℝ) (K J : Finset ι) (hc : J.card = K.card)
    (top : ∀ i ∈ K, ∀ j ∉ K, s j ≤ s i) :
    ∑ j ∈ J, s j ≤ ∑ i ∈ K, s i := by
  classical
  apply Finset.sum_sdiff_le_sum_sdiff.mp
  have cd : (J \ K).card = (K \ J).card := by
    simp only [Finset.card_sdiff, hc, Finset.inter_comm J K]
  let e := Finset.equivOfCardEq cd
  calc
    ∑ j ∈ J \ K, s j = ∑ j : ↥(J \ K), s j := (Finset.sum_coe_sort _ _).symm
    _ ≤ ∑ j : ↥(J \ K), s (e j) := Finset.sum_le_sum fun j _ =>
      top _ (Finset.mem_sdiff.mp (e j).property).1 _ (Finset.mem_sdiff.mp j.property).2
    _ = ∑ i : ↥(K \ J), s i := e.sum_comp (fun i => s i)
    _ = _ := Finset.sum_coe_sort _ _

theorem optimal_checks (p d : ι → ℝ) (hp₀ : ∀ i, 0 ≤ p i) (hp : ∀ i, p i < 1)
    (hd₀ : ∀ i, 0 ≤ d i) (K J : Finset ι) (hc : J.card = K.card)
    (top : ∀ i ∈ K, ∀ j ∉ K, Real.log (factor p d j) ≤ Real.log (factor p d i)) :
    finish p d J ≤ finish p d K := by
  have hpos (i : ι) : 0 < factor p d i := by
    unfold factor
    exact add_pos_of_pos_of_nonneg zero_lt_one
      (div_nonneg (mul_nonneg (hp₀ i) (hd₀ i)) (sub_pos.mpr (hp i)).le)
  have prodpos (S : Finset ι) : 0 < ∏ i ∈ S, factor p d i :=
    Finset.prod_pos fun i _ => hpos i
  rw [finish_factor p d hp J, finish_factor p d hp K]
  apply mul_le_mul_of_nonneg_left _ (Finset.prod_nonneg fun i _ => (sub_pos.mpr (hp i)).le)
  apply (Real.log_le_log_iff (prodpos J) (prodpos K)).mp
  rw [Real.log_prod _ _ (fun i _ => (hpos i).ne'), Real.log_prod _ _ (fun i _ => (hpos i).ne')]
  exact top_sum _ K J hc top

end Harness.Checks
