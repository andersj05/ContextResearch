import Harness.Polyhedron
import Harness.InformationEnvelope
import Mathlib.Analysis.Convex.Combination
import Mathlib.Data.Fintype.EquivFin

namespace Harness.Information
open Set
open scoped BigOperators
variable {Θ D B : Type*} [Fintype Θ] [Fintype D] [Fintype B]

/-- Extending a cell's weights by zero embeds them in the common vertex table. -/
private theorem sum_on_vertices {E G : Type*} [DecidableEq E] [AddCommMonoid G]
    (S V : Finset E) (sub : S ⊆ V) (f : E → G) :
    (∑ i : Fin V.card, if (V.equivFin.symm i).val ∈ S then f (V.equivFin.symm i).val else 0)
      = ∑ s ∈ S, f s := by
  calc
    _ = ∑ z : V, if z.val ∈ S then f z.val else 0 :=
      V.equivFin.symm.sum_comp (fun z => if z.val ∈ S then f z.val else 0)
    _ = ∑ z ∈ V, if z ∈ S then f z else 0 :=
      Finset.sum_coe_sort V (fun z => if z ∈ S then f z else 0)
    _ = _ := by rw [Finset.sum_ite_mem, Finset.inter_eq_right.mpr sub]

/-- A finite cover of the simplex by compact half-space cells on each of
which the gap is linear supplies the vertex hypotheses of the envelope LP. -/
theorem corners_from_cells (row : D → B → (Θ → ℝ) →ₗ[ℝ] ℝ)
    (rhs : D → B → ℝ) (g : (Θ → ℝ) → ℝ) (plane : D → (Θ → ℝ) →ₗ[ℝ] ℝ)
    (compact : ∀ d, IsCompact (Polyhedron.cell (row d) (rhs d)))
    (valid : ∀ d, Polyhedron.cell (row d) (rhs d) ⊆ stdSimplex ℝ Θ)
    (cover : ∀ p ∈ stdSimplex ℝ Θ, ∃ d, p ∈ Polyhedron.cell (row d) (rhs d))
    (affine : ∀ d p, p ∈ Polyhedron.cell (row d) (rhs d) → plane d p = g p) :
    ∃ (k : ℕ) (v : Fin k → Θ → ℝ), Corners v g := by
  classical
  choose vertices extreme hull using fun d => Polyhedron.vertex_hull (row d) (rhs d) (compact d)
  let V := Finset.univ.biUnion vertices
  let v (i : Fin V.card) := (V.equivFin.symm i).val
  have sub d : vertices d ⊆ V := Finset.subset_biUnion_of_mem vertices (Finset.mem_univ d)
  have cellmem d x (hx : x ∈ vertices d) : x ∈ Polyhedron.cell (row d) (rhs d) := by
    apply extremePoints_subset (𝕜 := ℝ)
    rw [← extreme d]; exact hx
  refine ⟨V.card, v, ⟨?_, ?_⟩⟩
  · intro i
    obtain ⟨d, _, hv⟩ := Finset.mem_biUnion.mp (V.equivFin.symm i).property
    exact valid d (cellmem d _ hv)
  · intro p hp
    obtain ⟨d, hd⟩ := cover p hp
    have hp' := hd
    rw [← hull d, Finset.mem_convexHull'] at hp'
    obtain ⟨w, nonneg, total, average⟩ := hp'
    let weight (i : Fin V.card) := if v i ∈ vertices d then w (v i) else 0
    refine ⟨weight, ⟨⟨?_, ?_⟩, ?_⟩, ?_⟩
    · intro i; dsimp [weight]; split <;> rename_i h
      · exact nonneg _ h
      · exact le_refl _
    · exact (sum_on_vertices _ _ (sub d) w).trans total
    · unfold combine
      simpa [weight, v, ite_smul] using
        (sum_on_vertices _ _ (sub d) (fun x => w x • x)).trans average
    · unfold objective
      calc
        _ = ∑ s ∈ vertices d, w s * g s := by
          simpa [weight, v, ite_mul] using sum_on_vertices _ _ (sub d) (fun x => w x * g x)
        _ = ∑ s ∈ vertices d, w s * (plane d) s := Finset.sum_congr rfl fun x hx =>
          by rw [affine d x (cellmem d x hx)]
        _ = (plane d) (∑ s ∈ vertices d, w s • s) := by simp
        _ = g p := by rw [average, affine d p hd]

end Harness.Information
