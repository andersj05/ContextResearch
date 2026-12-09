import Mathlib.Probability.Moments.SubGaussian
import Mathlib.Tactic

/-! Appendix C. Only independence between clusters within each tier is used. -/
namespace Harness.Inference
open MeasureTheory ProbabilityTheory Real
open scoped BigOperators

variable {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
variable {n : ℕ}

/-- The observed cluster mean minus its population target. -/
noncomputable def err (X : Fin n → Ω → ℝ) (ω : Ω) : ℝ :=
  (∑ i, (X i ω - ∫ z, X i z ∂μ)) / n

omit [IsProbabilityMeasure μ] in
theorem err_eq_difference (X : Fin n → Ω → ℝ) (ω : Ω) :
    err μ X ω = (∑ i, X i ω) / n - (∑ i, ∫ z, X i z ∂μ) / n := by
  simp [err, Finset.sum_sub_distrib, sub_div]

theorem tier_tail (hn : 0 < n) (X : Fin n → Ω → ℝ)
    (hm : ∀ i, AEMeasurable (X i) μ)
    (hb : ∀ i, ∀ᵐ ω ∂μ, X i ω ∈ Set.Icc (-1 : ℝ) 1)
    (hi : iIndepFun X μ) (r : ℝ) (hr : 0 ≤ r) :
    μ.real {ω | r < |err μ X ω|} ≤ 2 * Real.exp (-(n : ℝ) * r^2 / 2) := by
  classical
  let Y (i : Fin n) := fun ω => X i ω - ∫ z, X i z ∂μ
  have subG (i : Fin n) : HasSubgaussianMGF (Y i) 1 μ := by
    have h := hasSubgaussianMGF_of_mem_Icc (hm i) (hb i)
    convert h using 1
    norm_num [Y, Real.nnnorm_of_nonneg]
  have indY : iIndepFun Y μ :=
    hi.comp (fun i x => x - ∫ z, X i z ∂μ) (fun i => measurable_id.sub_const _)
  have indM : iIndepFun (fun i => -(Y i)) μ :=
    indY.comp (fun _ x => -x) (fun _ => measurable_neg)
  have hnR : 0 < (n : ℝ) := by exact_mod_cast hn
  let s := (n : ℝ) * r
  have hs : 0 ≤ s := mul_nonneg hnR.le hr
  have bound (Z : Fin n → Ω → ℝ) (hI : iIndepFun Z μ)
      (hZ : ∀ i, HasSubgaussianMGF (Z i) 1 μ) :
      μ.real {ω | s ≤ ∑ i, Z i ω} ≤ Real.exp (-(n : ℝ)*r^2/2) := by
    have h := HasSubgaussianMGF.measure_sum_ge_le_of_iIndepFun hI
      (s := Finset.univ) (c := fun _ => 1) (fun i _ => hZ i) hs
    convert h using 2
    simp [s]
    field_simp
  have cover : {ω | r < |err μ X ω|} ⊆
      {ω | s ≤ ∑ i, Y i ω} ∪ {ω | s ≤ ∑ i, (-Y i) ω} := by
    intro ω hω
    change r < |(∑ i, Y i ω) / (n : ℝ)| at hω
    rw [lt_abs] at hω
    rcases hω with h | h
    · left; change s ≤ ∑ i, Y i ω
      dsimp [s]; linarith [(lt_div_iff₀ hnR).mp h]
    · right; change s ≤ ∑ i, -(Y i ω)
      rw [Finset.sum_neg_distrib]
      dsimp [s]; linarith [(div_lt_iff₀ hnR).mp (show (∑ i, Y i ω) / (n:ℝ) < -r by linarith)]
  exact (measureReal_mono cover).trans ((measureReal_union_le _ _).trans
    (by linarith [bound Y indY subG, bound _ indM (fun i => (subG i).neg)]))

/-- At this radius the probability that either tier or the interaction misses
its claimed interval is at most α. No cross-tier independence is assumed. -/
theorem simultaneous (hn : 0 < n) (X : Bool → Fin n → Ω → ℝ)
    (hm : ∀ k i, AEMeasurable (X k i) μ)
    (hb : ∀ k i, ∀ᵐ ω ∂μ, X k i ω ∈ Set.Icc (-1 : ℝ) 1)
    (hi : ∀ k, iIndepFun (X k) μ) (α : ℝ) (hα : 0 < α) (hα' : α < 1) :
    let r := Real.sqrt (2 * Real.log (4 / α) / n)
    μ.real {ω | r < |err μ (X false) ω| ∨ r < |err μ (X true) ω| ∨
      2*r < |err μ (X true) ω - err μ (X false) ω|} ≤ α := by
  let r := Real.sqrt (2 * Real.log (4 / α) / n)
  have hnR : 0 < (n : ℝ) := by exact_mod_cast hn
  have hl : 0 ≤ Real.log (4 / α) := Real.log_nonneg ((le_div_iff₀ hα).mpr (by linarith))
  have hsq : r^2 = 2 * Real.log (4 / α) / n := Real.sq_sqrt (by positivity)
  have hexp : Real.exp (-(n : ℝ)*r^2/2) = α / 4 := by
    rw [hsq]
    have : -(n : ℝ) * (2 * Real.log (4 / α) / n) / 2 = -Real.log (4/α) := by
      field_simp
    rw [this, Real.exp_neg, Real.exp_log (by positivity)]
    field_simp
  have h := fun k => tier_tail μ hn (X k) (hm k) (hb k) (hi k) r (Real.sqrt_nonneg _)
  have cover : {ω | r < |err μ (X false) ω| ∨ r < |err μ (X true) ω| ∨
      2*r < |err μ (X true) ω - err μ (X false) ω|} ⊆
      {ω | r < |err μ (X false) ω|} ∪ {ω | r < |err μ (X true) ω|} := by
    intro ω hω
    rcases hω with h | h | h
    · exact Or.inl h
    · exact Or.inr h
    · change r < |err μ (X false) ω| ∨ r < |err μ (X true) ω|
      by_contra! bad
      linarith [abs_sub (err μ (X true) ω) (err μ (X false) ω)]
  apply (measureReal_mono cover).trans
  apply (measureReal_union_le _ _).trans
  have h₀ := h false
  have h₁ := h true
  rw [hexp] at h₀ h₁
  linarith

end Harness.Inference
