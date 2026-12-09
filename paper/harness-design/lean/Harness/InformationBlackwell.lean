import Harness.InformationSignal
import Mathlib.Data.Fintype.BigOperators

/-! A direct equivalence for stochastic garblings of finite signals. A channel
acts on the fine label alone. Its two balance equations give the coarse label
mass and its joint mass with each hidden state, including zero-mass labels. -/

namespace Harness.Information

open scoped BigOperators

variable {Θ : Type*} [Fintype Θ]

def Garbles (s f : Signal Θ) : Prop :=
  ∃ K : Fin f.n → Fin s.n → ℝ, (∀ j, K j ∈ stdSimplex ℝ (Fin s.n)) ∧
    (∀ i, s.weight i = f.reportMass K i) ∧
    (∀ i θ, s.weight i * s.point i θ = ∑ j, f.weight j * f.point j θ * K j i)

def BlackwellMonotoneAt (μ : Θ → ℝ) (g : (Θ → ℝ) → ℝ) : Prop :=
  ∀ s f : Signal Θ, s.bary = μ → Garbles s f → s.gain g ≤ f.gain g

private abbrev Labels (s : Signal Θ) (fine : Fin s.n → Signal Θ) :=
  (i : Fin s.n) × Fin (fine i).n

private noncomputable def label (s : Signal Θ) (fine : Fin s.n → Signal Θ) :=
  (Fintype.equivFin (Labels s fine)).symm

private theorem sum_labels (s : Signal Θ) (fine : Fin s.n → Signal Θ)
    (F : Labels s fine → ℝ) :
    ∑ j, F (label s fine j) = ∑ i, ∑ l, F ⟨i,l⟩ :=
  ((label s fine).sum_comp F).trans (Fintype.sum_sigma F)

private theorem sum_matching (s : Signal Θ) (fine : Fin s.n → Signal Θ)
    (F : Labels s fine → ℝ) (i : Fin s.n) :
    ∑ j, (if (label s fine j).1 = i then F (label s fine j) else 0) = ∑ l, F ⟨i,l⟩ := by
  calc
    _ = ∑ x, ∑ l, if x = i then F ⟨x,l⟩ else 0 :=
      sum_labels s fine (fun z => if z.1 = i then F z else 0)
    _ = _ := by
      rw [Finset.sum_eq_single i]
      · simp
      · intro x _ hx; simp [hx]
      · simp

/-- Flatten conditional refinements into one finite signal. The deterministic
kernel that forgets the extra label realizes the original coarse experiment. -/
theorem realize_refinement (s : Signal Θ) (fine : Fin s.n → Signal Θ)
    (rows : ∀ i, (fine i).bary = s.point i) :
    ∃ f : Signal Θ, Garbles s f ∧ ∀ g, f.gain g = ∑ i, s.weight i * (fine i).gain g := by
  let w (z : Labels s fine) := s.weight z.1 * (fine z.1).weight z.2
  let p (z : Labels s fine) := (fine z.1).point z.2
  let ℓ := label s fine
  have hw : (fun j => w (ℓ j)) ∈ stdSimplex ℝ (Fin (Fintype.card (Labels s fine))) := by
    refine ⟨fun j => mul_nonneg (s.weight_mem.1 _) ((fine _).weight_mem.1 _), ?_⟩
    rw [show (∑ j, w (ℓ j)) = ∑ i, ∑ l, w ⟨i,l⟩ from sum_labels s fine w]
    simpa [w, ← Finset.mul_sum, (fine _).weight_mem.2] using s.weight_mem.2
  let f : Signal Θ := ⟨_,fun j => w (ℓ j),hw,fun j => p (ℓ j),fun _ => (fine _).point_mem _⟩
  let K (j : Fin f.n) (i : Fin s.n) : ℝ := if (ℓ j).1 = i then 1 else 0
  refine ⟨f,⟨K,?_,?_,?_⟩,?_⟩
  · intro j
    refine ⟨fun i => by dsimp [K]; split <;> norm_num, by simp [K]⟩
  · intro i
    change s.weight i = ∑ j, w (ℓ j) * (if (ℓ j).1 = i then 1 else 0)
    simp only [mul_ite, mul_one, mul_zero]
    rw [sum_matching s fine w i]
    simp [w, ← Finset.mul_sum, (fine i).weight_mem.2]
  · intro i θ
    change s.weight i * s.point i θ =
      ∑ j, (w (ℓ j) * p (ℓ j) θ) * (if (ℓ j).1 = i then 1 else 0)
    simp only [mul_ite, mul_one, mul_zero]
    rw [sum_matching s fine (fun z => w z * p z θ) i]
    simpa only [w,p,mul_assoc] using (Signal.refinement_forgets_label s fine rows i θ).symm
  · intro g
    change (∑ j, w (ℓ j) * g (p (ℓ j))) = _
    rw [sum_labels s fine (fun z => w z * g (p z))]
    exact Finset.sum_congr rfl fun i _ => by simp [w,p,Signal.gain, Finset.mul_sum, mul_assoc]

/-- The paper's fixed-prior theorem with the stochastic garbling explicitly
quantified. Restrict Θ to the support of μ. -/
theorem blackwell_iff_convex [Nonempty Θ] (μ : Θ → ℝ) (hμ : μ ∈ stdSimplex ℝ Θ)
    (positive : ∀ θ, 0 < μ θ) (g : (Θ → ℝ) → ℝ) :
    BlackwellMonotoneAt μ g ↔ ConvexOn ℝ (stdSimplex ℝ Θ) g := by
  constructor
  · intro h
    apply (refinement_iff_convex μ hμ positive g).mp
    intro s prior fine rows
    obtain ⟨f,hf,hgain⟩ := realize_refinement s fine rows
    exact (h s f prior hf).trans_eq (hgain g)
  · intro hg s f _ hsf
    obtain ⟨K,hK,hm,hj⟩ := hsf
    refine Eq.trans_le ?_ (Signal.garbling_gain_le f K hK g hg)
    unfold Signal.gain
    apply Finset.sum_congr rfl
    intro i _
    rw [← hm i]
    by_cases hi : 0 < s.weight i
    · congr 2
      funext θ
      simp only [Finset.sum_apply,Pi.smul_apply,smul_eq_mul, ← Signal.garbled_posterior,
        ← hj i θ, ← hm i]
      field_simp [hi.ne']
    · simp [le_antisymm (le_of_not_gt hi) (s.weight_mem.1 i)]

end Harness.Information
