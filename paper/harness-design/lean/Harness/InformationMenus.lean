import Harness.InformationEnvelope

/-! Statewise loss tables, sensitivity of finite Bayes risks, and the
strict-saving certificate with fitted losses and imperfect execution. -/

namespace Harness.Information

open scoped BigOperators

variable {Θ A B : Type*} [Fintype Θ] [Fintype A] [Nonempty A] [Fintype B] [Nonempty B]

noncomputable def planLoss (L : A → Θ → ℝ) (p : Θ → ℝ) (a : A) : ℝ :=
  ∑ θ, p θ * L a θ

noncomputable def risk (L : A → Θ → ℝ) (p : Θ → ℝ) : ℝ := minimum (planLoss L p)

theorem risk_concave (L : A → Θ → ℝ) : ConcaveOn ℝ (stdSimplex ℝ Θ) (risk L) := by
  refine ⟨convex_stdSimplex _ _, ?_⟩
  intro p _ q _ a b ha hb _
  let t := minimizer (planLoss L (a • p + b • q))
  have mix : planLoss L (a • p + b • q) t = a * planLoss L p t + b * planLoss L q t := by
    simp only [planLoss, Pi.add_apply, Pi.smul_apply, smul_eq_mul, Finset.mul_sum,
      ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun θ _ => by ring
  exact (add_le_add (mul_le_mul_of_nonneg_left (minimum_le _ t) ha)
    (mul_le_mul_of_nonneg_left (minimum_le _ t) hb)).trans_eq mix.symm

theorem larger_menu_le (LA : A → Θ → ℝ) (LB : B → Θ → ℝ)
    (includePlan : B → A) (same : ∀ b, LA (includePlan b) = LB b) (p : Θ → ℝ) :
    risk LA p ≤ risk LB p := by
  let b := minimizer (planLoss LB p)
  have h := minimum_le (planLoss LA p) (includePlan b)
  simpa [risk, planLoss, same, b, minimum] using h

theorem weighted_upper {ι : Type*} [Fintype ι] (w : ι → ℝ) (hw : w ∈ stdSimplex ℝ ι)
    {f h : ι → ℝ} {ε : ℝ} (hb : ∀ i, f i ≤ h i + ε) :
    ∑ i, w i * f i ≤ (∑ i, w i * h i) + ε := by
  calc
    _ ≤ ∑ i, w i * (h i + ε) := Finset.sum_le_sum fun i _ =>
      mul_le_mul_of_nonneg_left (hb i) (hw.1 i)
    _ = _ := by simp only [mul_add, Finset.sum_add_distrib, ← Finset.sum_mul, hw.2, one_mul]

theorem risk_upper {L L' : A → Θ → ℝ} {ε : ℝ} (near : ∀ a θ, L a θ ≤ L' a θ + ε)
    {p : Θ → ℝ} (hp : p ∈ stdSimplex ℝ Θ) : risk L p ≤ risk L' p + ε := by
  let a := minimizer (planLoss L' p)
  exact (minimum_le (planLoss L p) a).trans (weighted_upper p hp (near a))

theorem fitted_gap_upper {LA LA' : A → Θ → ℝ} {LB LB' : B → Θ → ℝ} {τ : ℝ}
    (errA : ∀ a θ, |LA a θ - LA' a θ| ≤ τ) (errB : ∀ b θ, |LB b θ - LB' b θ| ≤ τ)
    {p : Θ → ℝ} (hp : p ∈ stdSimplex ℝ Θ) :
    risk LB' p - risk LA' p ≤ risk LB p - risk LA p + 2*τ := by
  have ha := risk_upper (L := LA) (L' := LA') (ε := τ)
    (fun a θ => by linarith [(abs_le.mp (errA a θ)).2]) hp
  have hb := risk_upper (L := LB') (L' := LB) (ε := τ)
    (fun b θ => by linarith [(abs_le.mp (errB b θ)).1]) hp
  linarith

theorem deployment_certificate {k : ℕ} {v : Fin k → Θ → ℝ} {g fitted : (Θ → ℝ) → ℝ}
    (cells : Corners v fitted) (s : Signal Θ) (fine : Fin s.n → Signal Θ)
    (rows : ∀ i, (fine i).bary = s.point i) (τ fee feeMax errOpen errMax errRestricted : ℝ)
    (near : ∀ p ∈ stdSimplex ℝ Θ, fitted p ≤ g p + 2*τ) (hf : fee ≤ feeMax)
    (ho : errOpen ≤ errMax) (hr : 0 ≤ errRestricted)
    (margin : feeMax + errMax + 2*τ < s.gain (cornerValue v fitted)) :
    0 < (∑ i, s.weight i * (fine i).gain g) - fee - errOpen + errRestricted := by
  have bound := (worst_refinement cells s).1 fine rows
  have uniform (i : Fin s.n) : (fine i).gain fitted ≤ (fine i).gain g + 2*τ :=
    weighted_upper _ (fine i).weight_mem (fun j => near _ ((fine i).point_mem j))
  have all := weighted_upper s.weight s.weight_mem uniform
  linarith

end Harness.Information
