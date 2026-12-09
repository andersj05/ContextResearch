import Harness.Information

/-! Conditioning a stochastic garbling and realizing a prescribed refinement. -/

namespace Harness.Information.Signal

open scoped BigOperators

variable {Θ : Type*} [Fintype Θ] {m : ℕ}

noncomputable def reportMass (s : Signal Θ) (K : Fin s.n → Fin m → ℝ) (i : Fin m) : ℝ :=
  ∑ j, s.weight j * K j i

/-- Conditional fine-label probabilities after a coarse report i. -/
noncomputable def givenReport (s : Signal Θ) (K : Fin s.n → Fin m → ℝ)
    (i : Fin m) (j : Fin s.n) := s.weight j * K j i / reportMass s K i

theorem garbled_masses (s : Signal Θ) (K : Fin s.n → Fin m → ℝ)
    (hK : ∀ j, K j ∈ stdSimplex ℝ (Fin m)) :
    reportMass s K ∈ stdSimplex ℝ (Fin m) := by
  refine ⟨fun i => Finset.sum_nonneg (fun j _ => mul_nonneg (s.weight_mem.1 j) ((hK j).1 i)), ?_⟩
  unfold reportMass
  rw [Finset.sum_comm]
  simpa [← Finset.mul_sum, (hK _).2] using s.weight_mem.2

theorem givenReport_distribution (s : Signal Θ) (K : Fin s.n → Fin m → ℝ)
    (hK : ∀ j, K j ∈ stdSimplex ℝ (Fin m)) (i : Fin m) (hi : 0 < reportMass s K i) :
    givenReport s K i ∈ stdSimplex ℝ (Fin s.n) := by
  refine ⟨fun j => div_nonneg (mul_nonneg (s.weight_mem.1 j) ((hK j).1 i)) hi.le, ?_⟩
  simp only [givenReport, ← Finset.sum_div]
  exact div_self hi.ne'

/-- Upon receiving coarse label i, the posterior of the state is the
conditional mixture of the original posteriors. This identity includes the
fine experiment, the garbling kernel, and the unnormalized joint state mass. -/
theorem garbled_posterior (s : Signal Θ) (K : Fin s.n → Fin m → ℝ) (i : Fin m) (θ : Θ) :
    (∑ j, s.weight j * s.point j θ * K j i) / reportMass s K i =
      ∑ j, givenReport s K i j * s.point j θ := by
  rw [Finset.sum_div]
  exact Finset.sum_congr rfl (fun j _ => by unfold givenReport; ring)

/-- Expected gain decreases when a stochastic channel coarsens a finite signal,
for convex gain on the support simplex. The value assigned to a zero-probability
report has no effect. -/
theorem garbling_gain_le (s : Signal Θ) (K : Fin s.n → Fin m → ℝ)
    (hK : ∀ j, K j ∈ stdSimplex ℝ (Fin m)) (g : (Θ → ℝ) → ℝ)
    (hg : ConvexOn ℝ (stdSimplex ℝ Θ) g) :
    (∑ i, reportMass s K i * g (∑ j, givenReport s K i j • s.point j)) ≤ s.gain g := by
  have per (i : Fin m) : reportMass s K i * g (∑ j, givenReport s K i j • s.point j) ≤
      ∑ j, (s.weight j * K j i) * g (s.point j) := by
    by_cases hi : 0 < reportMass s K i
    · have hrow := givenReport_distribution s K hK i hi
      have jensen := hg.map_sum_le (fun j _ => hrow.1 j) hrow.2 (fun j _ => s.point_mem j)
      refine (mul_le_mul_of_nonneg_left jensen hi.le).trans_eq ?_
      rw [Finset.mul_sum]
      exact Finset.sum_congr rfl (fun j _ => by simp only [givenReport, smul_eq_mul]; field_simp [hi.ne'])
    · have hmass := (garbled_masses s K hK).1 i
      have hz : reportMass s K i = 0 := le_antisymm (le_of_not_gt hi) hmass
      have each := (Finset.sum_eq_zero_iff_of_nonneg (s := Finset.univ)
        (f := fun j => s.weight j * K j i)
        (fun j _ => mul_nonneg (s.weight_mem.1 j) ((hK j).1 i))).mp hz
      simp [hz, fun j => each j (Finset.mem_univ j)]
  refine (Finset.sum_le_sum (fun i _ => per i)).trans_eq ?_
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro j _
  rw [← Finset.sum_mul, ← Finset.mul_sum, (hK j).2, mul_one]

/-- The product channel for a coarse label followed by an extra fine label
has the prescribed mass row by row. Forgetting the extra label recovers the
coarse experiment. This version uses joint mass and remains valid on zero rows. -/
theorem refinement_forgets_label (s : Signal Θ) (fine : Fin s.n → Signal Θ)
    (rows : ∀ i, (fine i).bary = s.point i) (i : Fin s.n) (θ : Θ) :
    ∑ j, s.weight i * ((fine i).weight j * (fine i).point j θ) =
      s.weight i * s.point i θ := by
  rw [← Finset.mul_sum, ← bary_apply, rows i]

end Harness.Information.Signal
