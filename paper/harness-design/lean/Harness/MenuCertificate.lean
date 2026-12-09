import Harness.Vertices
import Harness.InformationGeometry
import Harness.InformationMenuCells
import Mathlib.Topology.Baire.Lemmas
import Mathlib.Topology.Baire.CompleteMetrizable

namespace Harness.Information
open Set Filter
open scoped Topology
variable {Θ D : Type*} [Fintype Θ] [Fintype D]

/-- Full dimension is relative to the supported simplex, including when it
consists of a single posterior. -/
def InteriorCell (C : D → Set (Θ → ℝ)) (d : D) : Prop :=
  (interior ((Subtype.val : stdSimplex ℝ Θ → (Θ → ℝ)) ⁻¹' C d)).Nonempty

theorem pieces_from_cells {k : ℕ} (C : D → Set (Θ → ℝ)) (g : (Θ → ℝ) → ℝ)
    (plane : D → (Θ → ℝ) →ₗ[ℝ] ℝ) (closed : ∀ d, IsClosed (C d))
    (cover : ∀ p ∈ stdSimplex ℝ Θ, ∃ d, p ∈ C d)
    (affine : ∀ d p, p ∈ C d → plane d p = g p)
    (v : Fin k → Θ → ℝ) (valid : ∀ j, v j ∈ stdSimplex ℝ Θ) :
    Pieces v g (fun d : {d // InteriorCell C d} => plane d.val) := by
  classical
  let S := stdSimplex ℝ Θ
  let region (d : D) : Set S := Subtype.val ⁻¹' C d
  have hc d : IsClosed (region d) := (closed d).preimage continuous_subtype_val
  have un : (⋃ d, region d) = univ := by
    apply eq_univ_of_forall; intro x
    obtain ⟨d, hd⟩ := cover x.val x.property
    exact mem_iUnion.mpr ⟨d, hd⟩
  haveI : CompactSpace S := isCompact_iff_compactSpace.mp (isCompact_stdSimplex Θ)
  refine ⟨?_, ?_⟩
  · intro p hp
    let x : S := ⟨p,hp⟩
    have hx := (dense_iUnion_interior_of_closed hc un) x
    rw [closure_iUnion_of_finite] at hx
    obtain ⟨d, hd⟩ := mem_iUnion.mp hx
    have hd' : (interior (region d)).Nonempty := (closure_nonempty_iff.mp ⟨x,hd⟩)
    refine ⟨⟨d,hd'⟩, affine d p ?_⟩
    exact (closure_minimal interior_subset (hc d)) hd
  · intro d j
    obtain ⟨p, hp⟩ := d.property
    obtain ⟨ε, hε, ball⟩ := Metric.isOpen_iff.mp isOpen_interior p hp
    let line (t : ℝ) := (1-t) • p.val + t • v j
    have limit : Tendsto line (𝓝 0) (𝓝 p.val) := by
      have hc' : Continuous line := by dsimp [line]; fun_prop
      simpa [line] using hc'.continuousAt (x := (0:ℝ)) |>.tendsto
    obtain ⟨r, hr, near⟩ := Metric.eventually_nhds_iff.mp (limit (Metric.ball_mem_nhds _ hε))
    let t := min (r/2) (1/2)
    have ht : 0 < t := lt_min (by linarith) (by norm_num)
    have ht' : t ≤ 1 := (min_le_right _ _).trans (by norm_num)
    have small : dist t 0 < r := by rw [Real.dist_eq, sub_zero, abs_of_pos ht]; linarith [min_le_left (r/2) (1/2)]
    let q : S := ⟨line t, convex_stdSimplex _ _ p.property (valid j)
      (sub_nonneg.mpr ht') ht.le (by ring)⟩
    have close : q ∈ Metric.ball p ε := near small
    have pin : p ∈ region d.val := interior_subset (s := region d.val) hp
    have qin : q ∈ region d.val := interior_subset (s := region d.val) (ball close)
    exact ⟨p.val,p.property,t,ht,ht',(affine d.val p.val pin).symm,
      (affine d.val q.val qin).symm⟩

variable {A B : Type*} [Fintype A] [Nonempty A] [Fintype B] [Nonempty B]

/-- Actual finite loss menus determine a vertex list and all full-dimensional
pieces. Neither an oracle for the envelope nor a vertex decomposition is an
input. These witnesses feed both the corner test and the worst-refinement LP. -/
theorem finite_menu_certificates (LA : A → Θ → ℝ) (LB : B → Θ → ℝ) :
    let C := fun d => Polyhedron.cell (MenuCells.row LA LB d) (MenuCells.rhs (Θ := Θ) (A := A) (B := B))
    let g := fun p => risk LB p - risk LA p
    ∃ (k : ℕ) (v : Fin k → Θ → ℝ), Corners v g ∧
      Pieces v g (fun d : {d // InteriorCell C d} => MenuCells.plane LA LB d.val) := by
  classical
  dsimp only
  obtain ⟨k,v,hv⟩ := corners_from_cells (MenuCells.row LA LB)
    (fun _ => MenuCells.rhs (Θ := Θ) (A := A) (B := B)) _ (MenuCells.plane LA LB)
    (MenuCells.compact LA LB) (MenuCells.subset_simplex LA LB)
    (MenuCells.cover LA LB) (MenuCells.affine_on LA LB)
  exact ⟨k,v,hv,pieces_from_cells _ _ _ (fun d => (MenuCells.compact LA LB d).isClosed)
    (MenuCells.cover LA LB) (MenuCells.affine_on LA LB) v hv.valid⟩

end Harness.Information
