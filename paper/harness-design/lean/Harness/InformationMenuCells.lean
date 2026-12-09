import Harness.InformationMenus
import Harness.Polyhedron
import Mathlib.Topology.Algebra.Module.FiniteDimension

/-! A pair of minimizing actions determines one closed cell in the space of
posteriors. The simplex and every pairwise plan comparison are encoded as linear
inequalities, so the geometric input for the finite vertex program can be
constructed directly from the two finite loss tables. -/

namespace Harness.Information.MenuCells

open scoped BigOperators
open Set Harness.Polyhedron

variable {Θ A B : Type*} [Fintype Θ] [Fintype A] [Nonempty A] [Fintype B] [Nonempty B]

noncomputable def mass : (Θ → ℝ) →ₗ[ℝ] ℝ := ∑ θ : Θ, LinearMap.proj θ

noncomputable def loss (L : A → Θ → ℝ) (a : A) : (Θ → ℝ) →ₗ[ℝ] ℝ :=
  ∑ θ, L a θ • LinearMap.proj θ

@[simp] theorem mass_apply (p : Θ → ℝ) : mass p = ∑ θ, p θ := by simp [mass, LinearMap.sum_apply]

omit [Fintype A] [Nonempty A] in
@[simp] theorem loss_apply (L : A → Θ → ℝ) (a : A) (p : Θ → ℝ) :
    loss L a p = planLoss L p a := by simp [loss, LinearMap.sum_apply, planLoss, mul_comm]

abbrev Row (Θ A B : Type*) := Bool ⊕ (Θ ⊕ (A ⊕ B))

noncomputable def row (LA : A → Θ → ℝ) (LB : B → Θ → ℝ) (d : A × B) :
    Row Θ A B → (Θ → ℝ) →ₗ[ℝ] ℝ
  | .inl false => mass
  | .inl true => -mass
  | .inr (.inl θ) => -(LinearMap.proj θ)
  | .inr (.inr (.inl a)) => loss LA d.1 - loss LA a
  | .inr (.inr (.inr b)) => loss LB d.2 - loss LB b

def rhs : Row Θ A B → ℝ
  | .inl false => 1
  | .inl true => -1
  | .inr _ => 0

noncomputable def plane (LA : A → Θ → ℝ) (LB : B → Θ → ℝ) (d : A × B) :
    (Θ → ℝ) →ₗ[ℝ] ℝ := loss LB d.2 - loss LA d.1

omit [Fintype A] [Nonempty A] [Fintype B] [Nonempty B] in
theorem mem_cell (LA : A → Θ → ℝ) (LB : B → Θ → ℝ) (d : A × B) (p : Θ → ℝ) :
    p ∈ cell (row LA LB d) rhs ↔ p ∈ stdSimplex ℝ Θ ∧
      (∀ a, planLoss LA p d.1 ≤ planLoss LA p a) ∧ (∀ b, planLoss LB p d.2 ≤ planLoss LB p b) := by
  constructor
  · intro h
    have upper := h (.inl false)
    have lower := h (.inl true)
    have ht : ∑ θ, p θ = 1 := by
      simpa [row,rhs] using le_antisymm upper (neg_le_neg_iff.mp lower)
    refine ⟨⟨fun θ => ?_, ht⟩, fun a => ?_, fun b => ?_⟩
    · simpa [row,rhs] using h (.inr (.inl θ))
    · simpa [row,rhs] using h (.inr (.inr (.inl a)))
    · simpa [row,rhs] using h (.inr (.inr (.inr b)))
  · rintro ⟨hp,ha,hb⟩ i
    rcases i with (_|_) | θ | a | b
    · simpa [row,rhs] using hp.2.le
    · simpa [row,rhs] using hp.2.ge
    · simpa [row,rhs] using hp.1 θ
    · simpa [row,rhs] using ha a
    · simpa [row,rhs] using hb b

omit [Fintype A] [Nonempty A] [Fintype B] [Nonempty B] in
theorem subset_simplex (LA : A → Θ → ℝ) (LB : B → Θ → ℝ) (d : A × B) :
    cell (row LA LB d) rhs ⊆ stdSimplex ℝ Θ := fun p hp => ((mem_cell LA LB d p).mp hp).1

omit [Fintype A] [Nonempty A] [Fintype B] [Nonempty B] in
theorem compact (LA : A → Θ → ℝ) (LB : B → Θ → ℝ) (d : A × B) :
    IsCompact (cell (row LA LB d) rhs) := by
  apply (isCompact_stdSimplex Θ).of_isClosed_subset _ (subset_simplex LA LB d)
  have eqn : cell (row LA LB d) rhs = ⋂ i, {p | row LA LB d i p ≤ rhs i} := by
    ext p; simp [cell]
  rw [eqn]
  exact isClosed_iInter fun i => isClosed_le (row LA LB d i).continuous_of_finiteDimensional
    continuous_const

theorem cover (LA : A → Θ → ℝ) (LB : B → Θ → ℝ) (p : Θ → ℝ) (hp : p ∈ stdSimplex ℝ Θ) :
    ∃ d : A × B, p ∈ cell (row LA LB d) rhs := by
  refine ⟨(minimizer (planLoss LA p),minimizer (planLoss LB p)),(mem_cell _ _ _ _).mpr ?_⟩
  exact ⟨hp,minimizer_le _,minimizer_le _⟩

theorem affine_on (LA : A → Θ → ℝ) (LB : B → Θ → ℝ) (d : A × B) (p : Θ → ℝ)
    (hp : p ∈ cell (row LA LB d) rhs) : plane LA LB d p = risk LB p - risk LA p := by
  obtain ⟨_,ha,hb⟩ := (mem_cell LA LB d p).mp hp
  have ea : planLoss LA p d.1 = risk LA p := le_antisymm (ha _) (minimum_le _ _)
  have eb : planLoss LB p d.2 = risk LB p := le_antisymm (hb _) (minimum_le _ _)
  simp [plane,ea,eb]

end Harness.Information.MenuCells
