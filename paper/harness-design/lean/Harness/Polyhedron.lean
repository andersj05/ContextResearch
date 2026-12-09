import Mathlib.Analysis.Convex.KreinMilman
import Mathlib.Analysis.Convex.Topology
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! The vertex representation underlying the finite information certificate.
Beta and theta below index a finite system of inequalities and the coordinates
of a posterior. Equalities can be included as two opposite inequalities. -/
namespace Harness.Polyhedron
open Set Filter
open scoped Topology
variable {β Θ : Type*} [Fintype β] [Fintype Θ]

def cell (L : β → (Θ → ℝ) →ₗ[ℝ] ℝ) (b : β → ℝ) : Set (Θ → ℝ) :=
  {x | ∀ i, L i x ≤ b i}

omit [Fintype Θ] in
theorem finite_vertices (L : β → (Θ → ℝ) →ₗ[ℝ] ℝ) (b : β → ℝ) :
    ((cell L b).extremePoints ℝ).Finite := by
  classical
  let active (x : Θ → ℝ) : Finset β := Finset.univ.filter fun i => L i x = b i
  apply Set.Finite.of_finite_image (f := active) (Set.toFinite _)
  intro x hx y hy he
  have hactive i (hi : L i x = b i) : L i y = b i := by
    have mem : i ∈ active x := by simp [active, hi]
    rw [he] at mem
    simpa [active] using mem
  let z (s : ℝ) := x + s • (y - x)
  have formula (i : β) (s : ℝ) : L i (z s) = L i x + s * (L i y - L i x) := by
    simp [z, map_add, map_smul, map_sub]
  have near : ∀ᶠ s in 𝓝 (0 : ℝ), z s ∈ cell L b := by
    apply Filter.eventually_all.mpr
    intro i
    by_cases hi : L i x = b i
    · exact Filter.Eventually.of_forall (fun s => by simp [formula, hi, hactive i hi])
    · have hlt := lt_of_le_of_ne (hx.1 i) hi
      have hc : Continuous (fun s : ℝ => L i x + s * (L i y - L i x)) := by fun_prop
      have hh := hc.continuousAt (x := (0:ℝ)) |>.tendsto
      have hlim : Tendsto (fun s : ℝ => L i x + s * (L i y - L i x)) (𝓝 0) (𝓝 (L i x)) := by
        simpa using hh
      filter_upwards [hlim.eventually_lt_const hlt] with s hs
      exact (formula i s).le.trans hs.le
  obtain ⟨ε, heps, around⟩ := Metric.eventually_nhds_iff.mp near
  have ht : 0 < ε / 2 := by linarith
  have hp : z (ε/2) ∈ cell L b := around (by rw [Real.dist_eq, sub_zero, abs_of_pos ht]; linarith)
  have hm : z (-(ε/2)) ∈ cell L b := around (by rw [Real.dist_eq, sub_zero, abs_neg, abs_of_pos ht]; linarith)
  have mid : x ∈ openSegment ℝ (z (ε/2)) (z (-(ε/2))) := by
    refine ⟨1/2, 1/2, by norm_num, by norm_num, by norm_num, ?_⟩
    funext θ
    simp [z, Pi.add_apply, Pi.sub_apply, Pi.smul_apply, smul_eq_mul]
    ring
  have endpoint := hx.2 hp hm mid
  funext θ
  have htθ := congrFun endpoint θ
  change x θ + (ε/2)*(y θ - x θ) = x θ at htθ
  have prod0 : (ε/2)*(y θ - x θ) = 0 := by linarith
  linarith [(mul_eq_zero.mp prod0).resolve_left ht.ne']

omit [Fintype Θ] in
/-- A bounded closed cell is the convex hull of finitely many vertices. -/
theorem vertex_hull (L : β → (Θ → ℝ) →ₗ[ℝ] ℝ) (b : β → ℝ)
    (hc : IsCompact (cell L b)) :
    ∃ V : Finset (Θ → ℝ), (↑V : Set (Θ → ℝ)) = (cell L b).extremePoints ℝ ∧
      convexHull ℝ (↑V : Set (Θ → ℝ)) = cell L b := by
  classical
  have hv := finite_vertices L b
  refine ⟨hv.toFinset, hv.coe_toFinset, ?_⟩
  rw [hv.coe_toFinset, ← hv.isClosed_convexHull.closure_eq]
  apply closure_convexHull_extremePoints hc
  intro x hx y hy a b' ha hb hab i
  simp only [map_add, map_smul, smul_eq_mul]
  calc
    _ ≤ a * b i + b' * b i := add_le_add (mul_le_mul_of_nonneg_left (hx i) ha)
      (mul_le_mul_of_nonneg_left (hy i) hb)
    _ = _ := by rw [← add_mul, hab, one_mul]

end Harness.Polyhedron
