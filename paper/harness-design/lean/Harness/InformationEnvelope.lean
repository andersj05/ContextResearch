import Harness.Information
import Mathlib.Topology.Order.Compact
import Mathlib.Tactic.FunProp

/-! The finite vertex program for the worst-case value of information. The input
describes the vertices of the paper's piecewise-affine cells. Its geometric
contract says that interpolating the vertices of a cell reproduces both the
posterior and its gap. Optimizers, the convex envelope and attaining refinements
are derived below. -/

namespace Harness.Information

open scoped BigOperators
open Set

variable {Θ : Type*} [Fintype Θ] {k : ℕ}

noncomputable def combine (v : Fin k → Θ → ℝ) (w : Fin k → ℝ) : Θ → ℝ :=
  ∑ j, w j • v j

noncomputable def objective (v : Fin k → Θ → ℝ) (g : (Θ → ℝ) → ℝ) (w : Fin k → ℝ) : ℝ :=
  ∑ j, w j * g (v j)

def fiber (v : Fin k → Θ → ℝ) (p : Θ → ℝ) : Set (Fin k → ℝ) :=
  stdSimplex ℝ (Fin k) ∩ {w | combine v w = p}

/-- A checkable description of the piecewise-affine graph using its vertices. -/
structure Corners (v : Fin k → Θ → ℝ) (g : (Θ → ℝ) → ℝ) : Prop where
  valid : ∀ j, v j ∈ stdSimplex ℝ Θ
  represent : ∀ p ∈ stdSimplex ℝ Θ, ∃ w ∈ fiber v p, objective v g w = g p

noncomputable def cornerValue (v : Fin k → Θ → ℝ) (g : (Θ → ℝ) → ℝ) (p : Θ → ℝ) : ℝ :=
  sInf (objective v g '' fiber v p)

omit [Fintype Θ] in
theorem optimal_weights (v : Fin k → Θ → ℝ) (g : (Θ → ℝ) → ℝ)
    (p : Θ → ℝ) (hne : (fiber v p).Nonempty) :
    ∃ w ∈ fiber v p, objective v g w = cornerValue v g p ∧
      ∀ z ∈ fiber v p, objective v g w ≤ objective v g z := by
  have hcont : Continuous (combine v) := by unfold combine; fun_prop
  have compact : IsCompact (fiber v p) :=
    (isCompact_stdSimplex (Fin k)).inter_right (isClosed_eq hcont continuous_const)
  have hcost : Continuous (objective v g) := by unfold objective; fun_prop
  obtain ⟨w,hw,hmin⟩ := compact.exists_isMinOn hne hcost.continuousOn
  have low : IsLeast (objective v g '' fiber v p) (objective v g w) := by
    refine ⟨⟨w,hw,rfl⟩, ?_⟩
    rintro _ ⟨z,hz,rfl⟩
    exact hmin hz
  exact ⟨w, hw, low.csInf_eq.symm, fun _ hz => hmin hz⟩

omit [Fintype Θ] in
theorem cornerValue_le (v : Fin k → Θ → ℝ) (g : (Θ → ℝ) → ℝ) (p : Θ → ℝ)
    {w : Fin k → ℝ} (hw : w ∈ fiber v p) : cornerValue v g p ≤ objective v g w := by
  obtain ⟨z,_,hz,hmin⟩ := optimal_weights v g p ⟨w,hw⟩
  exact hz ▸ hmin w hw

omit [Fintype Θ] in
theorem combine_affine (v : Fin k → Θ → ℝ) (w z : Fin k → ℝ) (a b : ℝ) :
    combine v (a • w + b • z) = a • combine v w + b • combine v z := by
  funext θ
  simp only [combine, Finset.sum_apply, Pi.add_apply, Pi.smul_apply, smul_eq_mul, Finset.mul_sum,
    ← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl fun j _ => by ring

omit [Fintype Θ] in
theorem objective_affine (v : Fin k → Θ → ℝ) (g : (Θ → ℝ) → ℝ)
    (w z : Fin k → ℝ) (a b : ℝ) :
    objective v g (a • w + b • z) = a * objective v g w + b * objective v g z := by
  simp only [objective, Pi.add_apply, Pi.smul_apply, smul_eq_mul, Finset.mul_sum,
    ← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl fun j _ => by ring

theorem convex_cornerValue {v : Fin k → Θ → ℝ} {g : (Θ → ℝ) → ℝ} (h : Corners v g) :
    ConvexOn ℝ (stdSimplex ℝ Θ) (cornerValue v g) := by
  refine ⟨convex_stdSimplex _ _, ?_⟩
  intro p hp q hq a b ha hb hab
  obtain ⟨w₀,hw₀,_⟩ := h.represent p hp
  obtain ⟨z₀,hz₀,_⟩ := h.represent q hq
  obtain ⟨w,hw,hwp,_⟩ := optimal_weights v g p ⟨w₀,hw₀⟩
  obtain ⟨z,hz,hzq,_⟩ := optimal_weights v g q ⟨z₀,hz₀⟩
  have hmix : a • w + b • z ∈ fiber v (a • p + b • q) := by
    refine ⟨convex_stdSimplex _ _ hw.1 hz.1 ha hb hab, ?_⟩
    change combine v (a • w + b • z) = _
    rw [combine_affine, hw.2, hz.2]
  simpa [objective_affine, hwp, hzq, smul_eq_mul] using cornerValue_le v g _ hmix

theorem cornerValue_minorant {v : Fin k → Θ → ℝ} {g : (Θ → ℝ) → ℝ} (h : Corners v g)
    {p : Θ → ℝ} (hp : p ∈ stdSimplex ℝ Θ) : cornerValue v g p ≤ g p := by
  obtain ⟨w,hw,he⟩ := h.represent p hp
  exact (cornerValue_le v g p hw).trans_eq he

/-- Any convex lower bound is dominated by the vertex program. -/
theorem greatest_convex_minorant {v : Fin k → Θ → ℝ} {g f : (Θ → ℝ) → ℝ}
    (h : Corners v g) (hf : ConvexOn ℝ (stdSimplex ℝ Θ) f)
    (hminor : ∀ p ∈ stdSimplex ℝ Θ, f p ≤ g p) {p : Θ → ℝ} (hp : p ∈ stdSimplex ℝ Θ) :
    f p ≤ cornerValue v g p := by
  obtain ⟨w₀,hw₀,_⟩ := h.represent p hp
  obtain ⟨w,hw,he,_⟩ := optimal_weights v g p ⟨w₀,hw₀⟩
  have hbar : combine v w = p := hw.2
  calc
    f p = f (combine v w) := congrArg f hbar.symm
    _ ≤ ∑ j, w j * f (v j) := hf.map_sum_le (fun j _ => hw.1.1 j) hw.1.2 (fun j _ => h.valid j)
    _ ≤ objective v g w := Finset.sum_le_sum fun j _ =>
      mul_le_mul_of_nonneg_left (hminor _ (h.valid j)) (hw.1.1 j)
    _ = _ := he

/-- Every finite refinement obeys the lower bound, and a finite refinement
attaining it exists for each coarse signal. -/
theorem worst_refinement {v : Fin k → Θ → ℝ} {g : (Θ → ℝ) → ℝ}
    (h : Corners v g) (s : Signal Θ) :
    (∀ (fine : Fin s.n → Signal Θ), (∀ i, (fine i).bary = s.point i) →
      s.gain (cornerValue v g) ≤ ∑ i, s.weight i * (fine i).gain g) ∧
    (∃ fine : Fin s.n → Signal Θ, (∀ i, (fine i).bary = s.point i) ∧
      s.gain (cornerValue v g) = ∑ i, s.weight i * (fine i).gain g) := by
  constructor
  · intro fine hsplit
    apply Finset.sum_le_sum
    intro i _
    apply mul_le_mul_of_nonneg_left _ (s.weight_mem.1 i)
    rw [← hsplit i]
    calc
      cornerValue v g (fine i).bary ≤ (fine i).gain (cornerValue v g) :=
        (convex_cornerValue h).map_sum_le (fun j _ => (fine i).weight_mem.1 j)
          (fine i).weight_mem.2 (fun j _ => (fine i).point_mem j)
      _ ≤ _ := Finset.sum_le_sum fun j _ => mul_le_mul_of_nonneg_left
        (cornerValue_minorant h ((fine i).point_mem j)) ((fine i).weight_mem.1 j)
  · have witness (i : Fin s.n) : ∃ w ∈ fiber v (s.point i),
          objective v g w = cornerValue v g (s.point i) := by
      obtain ⟨w₀,hw₀,_⟩ := h.represent _ (s.point_mem i)
      obtain ⟨w,hw,he,_⟩ := optimal_weights v g _ ⟨w₀,hw₀⟩
      exact ⟨w,hw,he⟩
    choose w hw he using witness
    let fine (i : Fin s.n) : Signal Θ := ⟨k, w i, (hw i).1, v, h.valid⟩
    refine ⟨fine, fun i => (hw i).2, ?_⟩
    exact Finset.sum_congr rfl fun i _ => congrArg (s.weight i * ·) (he i).symm

omit [Fintype Θ] in
/-- Dual and primal certificates with matching objective prove global optimality. -/
theorem matching_certificate {v : Fin k → Θ → ℝ} {g : (Θ → ℝ) → ℝ} {p : Θ → ℝ}
    {w : Fin k → ℝ} (hw : w ∈ fiber v p) (plane : (Θ → ℝ) →ₗ[ℝ] ℝ)
    (lower : ∀ j, plane (v j) ≤ g (v j)) (equal : objective v g w = plane p) :
    objective v g w = cornerValue v g p := by
  obtain ⟨z,hz,he,_⟩ := optimal_weights v g p ⟨w,hw⟩
  apply le_antisymm _ (cornerValue_le v g p hw)
  rw [equal, ← he, ← show combine v z = p from hz.2]
  simp only [combine, map_sum, map_smul, smul_eq_mul]
  exact Finset.sum_le_sum fun j _ => mul_le_mul_of_nonneg_left (lower j) (hz.1.1 j)

end Harness.Information
