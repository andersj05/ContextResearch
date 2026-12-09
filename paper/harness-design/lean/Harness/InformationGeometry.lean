import Harness.InformationEnvelope

/-! A finite check for convexity of a piecewise-affine menu gap. On a probability
simplex each affine loss (including a constant fee) is a linear function of the
coordinates because these coordinates sum to one. -/

namespace Harness.Information

open scoped BigOperators

variable {Θ D : Type*} [Fintype Θ] {k : ℕ}

/-- Every point has an active piece. From an interior point of a full-dimensional
cell, each ray toward a vertex has a positive initial segment in that cell.
These two geometric conditions are precisely what the corner check uses. -/
structure Pieces (v : Fin k → Θ → ℝ) (g : (Θ → ℝ) → ℝ)
    (plane : D → (Θ → ℝ) →ₗ[ℝ] ℝ) : Prop where
  active : ∀ p ∈ stdSimplex ℝ Θ, ∃ d, plane d p = g p
  segment : ∀ d j, ∃ p ∈ stdSimplex ℝ Θ, ∃ t : ℝ, 0 < t ∧ t ≤ 1 ∧
    g p = plane d p ∧ g ((1-t) • p + t • v j) = plane d ((1-t) • p + t • v j)

theorem convex_iff_corner_test {v : Fin k → Θ → ℝ} {g : (Θ → ℝ) → ℝ}
    {plane : D → (Θ → ℝ) →ₗ[ℝ] ℝ} (cells : Corners v g) (pieces : Pieces v g plane) :
    ConvexOn ℝ (stdSimplex ℝ Θ) g ↔ ∀ d j, plane d (v j) ≤ g (v j) := by
  constructor
  · intro hg d j
    obtain ⟨p,hp,t,ht,ht',he,hm⟩ := pieces.segment d j
    have h := hg.2 hp (cells.valid j) (sub_nonneg.mpr ht') ht.le (show 1-t+t=1 by ring)
    rw [he, hm, map_add, map_smul, map_smul] at h
    exact le_of_mul_le_mul_left (le_of_add_le_add_left h) ht
  · intro htest
    have support (d : D) (p : Θ → ℝ) (hp : p ∈ stdSimplex ℝ Θ) : plane d p ≤ g p := by
      obtain ⟨w,hw,he⟩ := cells.represent p hp
      rw [← he, ← show combine v w = p from hw.2]
      simp only [combine, map_sum, map_smul, smul_eq_mul]
      exact Finset.sum_le_sum fun j _ => mul_le_mul_of_nonneg_left (htest d j) (hw.1.1 j)
    refine ⟨convex_stdSimplex _ _, ?_⟩
    intro p hp q hq a b ha hb hab
    obtain ⟨d,he⟩ := pieces.active _ (convex_stdSimplex _ _ hp hq ha hb hab)
    rw [← he, map_add, map_smul, map_smul]
    exact add_le_add (mul_le_mul_of_nonneg_left (support d p hp) ha)
      (mul_le_mul_of_nonneg_left (support d q hq) hb)

end Harness.Information
