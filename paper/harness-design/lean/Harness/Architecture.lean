import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Real.Basic
import Mathlib.Data.Finset.Lattice.Fold
import Mathlib.Tactic

/-! Ex ante installation, normalized occupation flows, and the core break-even rule. -/
namespace Harness.Architecture

open scoped BigOperators

/-- A feasible operation on each reset job costs at least the optimum for the
installed tools. Repeating an attaining operation realizes the joint lower bound.
The operations may differ by job. The hypothesis on costs also applies to
conditional expected losses after earlier jobs, provided jobs are independent. -/
theorem joint_optimum {I : Type*} {P : I → Type*} (N : ℕ)
    (fee v : I → ℝ) (loss : (i : I) → P i → ℝ)
    (lower : ∀ i a, v i ≤ loss i a) (attains : ∀ i, ∃ a, loss i a = v i)
    (i₀ : I) (best : ∀ i, fee i₀ + N * v i₀ ≤ fee i + N * v i) :
    (∀ i (a : Fin N → P i),
      fee i₀ + N * v i₀ ≤ fee i + ∑ t, loss i (a t)) ∧
    ∃ a : Fin N → P i₀, fee i₀ + ∑ t, loss i₀ (a t) = fee i₀ + N * v i₀ := by
  constructor
  · intro i a
    apply (best i).trans
    apply add_le_add_left
    simpa using Finset.sum_le_sum (s := Finset.univ)
      (f := fun _ : Fin N => v i) (g := fun t => loss i (a t)) (fun t _ => lower i (a t))
  · obtain ⟨a, ha⟩ := attains i₀
    exact ⟨fun _ => a, by simp [ha]⟩

theorem exists_best_installation {I : Type*} [Fintype I] [Nonempty I]
    (total : I → ℝ) : ∃ i, ∀ j, total i ≤ total j := by
  classical
  obtain ⟨i, _, hi⟩ := Finset.exists_min_image Finset.univ total Finset.univ_nonempty
  exact ⟨i, fun j => hi j (Finset.mem_univ _)⟩

theorem core_optimal_iff {I : Type*} (core : I) (fee v : I → ℝ) (N : ℕ)
    (free : fee core = 0) :
    (∀ i, fee core + N * v core ≤ fee i + N * v i) ↔
      ∀ i, N * (v core - v i) ≤ fee i := by
  simp only [free, zero_add, mul_sub]
  constructor <;> intro h i <;> linarith [h i]

theorem core_strict_of_full_gap {I : Type*} (core full : I) (fee v : I → ℝ) (N : ℕ)
    (free : fee core = 0) (full_le : ∀ i, v full ≤ v i) (priceFloor : ℝ)
    (fees : ∀ i, i ≠ core → priceFloor ≤ fee i)
    (gap : N * (v core - v full) < priceFloor) :
    ∀ i, i ≠ core → fee core + N * v core < fee i + N * v i := by
  intro i hi
  have h := mul_le_mul_of_nonneg_left (full_le i) (Nat.cast_nonneg N : 0 ≤ (N : ℝ))
  rw [free, zero_add]
  rw [mul_sub] at gap
  linarith [fees i hi]

section Flow
variable {H A : Type*} [Fintype H] [Fintype A] [DecidableEq A]

/-- The transition at each stage can depend on the public history and action. -/
def occupancy (initial : H → ℝ) (K : ℕ → H → A → H → ℝ)
    (π : ℕ → H → A → ℝ) : ℕ → H → ℝ
  | 0 => initial
  | t + 1 => fun h' => ∑ h, ∑ a, occupancy initial K π t h * π t h a * K t h a h'

omit [DecidableEq A] in
theorem occupancy_law (initial : H → ℝ) (K : ℕ → H → A → H → ℝ)
    (π : ℕ → H → A → ℝ) (hi : ∀ h, 0 ≤ initial h) (hs : ∑ h, initial h = 1)
    (hk : ∀ t h a h', 0 ≤ K t h a h') (hk1 : ∀ t h a, ∑ h', K t h a h' = 1)
    (hp : ∀ t h a, 0 ≤ π t h a) (hp1 : ∀ t h, ∑ a, π t h a = 1) (t : ℕ) :
    (∀ h, 0 ≤ occupancy initial K π t h) ∧ ∑ h, occupancy initial K π t h = 1 := by
  induction t with
  | zero => exact ⟨hi, hs⟩
  | succ t ih =>
    constructor
    · intro h'; exact Finset.sum_nonneg fun h _ => Finset.sum_nonneg fun a _ =>
        mul_nonneg (mul_nonneg (ih.1 h) (hp t h a)) (hk t h a h')
    · simp only [occupancy]
      rw [Finset.sum_comm]
      calc
        _ = ∑ h, occupancy initial K π t h := by
          apply Finset.sum_congr rfl
          intro h _
          rw [Finset.sum_comm]
          simp only [← Finset.mul_sum, hk1, mul_one, hp1]
        _ = 1 := ih.2

/-- For a probability flow, the binary installation inequalities are
equivalent to zero probability on every action missing a required module. -/
theorem binary_feasibility {M : Type*} [DecidableEq M] (I R : Finset M)
    (mass : ℝ) (h₀ : 0 ≤ mass) (h₁ : mass ≤ 1) :
    (∀ j ∈ R, mass ≤ if j ∈ I then 1 else 0) ↔ (¬ R ⊆ I → mass = 0) := by
  classical
  constructor
  · intro h missing
    obtain ⟨j, hj, hji⟩ := Finset.not_subset.mp missing
    exact le_antisymm (by simpa [hji] using h j hj) h₀
  · intro support j hj
    by_cases hji : j ∈ I
    · simpa [hji] using h₁
    · simp [hji, support (fun hs => hji (hs hj))]

/-- Any feasible nonnegative occupation flow induces an admissible controller.
Choose a permitted fallback at histories of zero mass. -/
theorem realize_flow (initial : H → ℝ) (K : ℕ → H → A → H → ℝ)
    (allowed : ℕ → H → A → Prop) (fallback : ℕ → H → A)
    (fallback_ok : ∀ t h, allowed t h (fallback t h))
    (d : ℕ → H → ℝ) (x : ℕ → H → A → ℝ) (T : ℕ)
    (initial_eq : d 0 = initial)
    (pos : ∀ t < T, ∀ h a, 0 ≤ x t h a)
    (row : ∀ t < T, ∀ h, ∑ a, x t h a = d t h)
    (support : ∀ t < T, ∀ h a, ¬allowed t h a → x t h a = 0)
    (flow : ∀ t < T, ∀ h', d (t+1) h' = ∑ h, ∑ a, x t h a * K t h a h') :
    ∃ π : ℕ → H → A → ℝ,
      (∀ t < T, ∀ h a, 0 ≤ π t h a) ∧
      (∀ t < T, ∀ h, ∑ a, π t h a = 1) ∧
      (∀ t < T, ∀ h a, ¬allowed t h a → π t h a = 0) ∧
      (∀ t ≤ T, occupancy initial K π t = d t) ∧
      (∀ t < T, ∀ h a, occupancy initial K π t h * π t h a = x t h a) := by
  classical
  let π := fun t h a => if d t h = 0 then (if a = fallback t h then (1 : ℝ) else 0)
    else x t h a / d t h
  have hd t (ht : t < T) h : 0 ≤ d t h := by
    rw [← row t ht h]; exact Finset.sum_nonneg (fun a _ => pos t ht h a)
  have hzero t (ht : t < T) h (hz : d t h = 0) a : x t h a = 0 := by
    have hh := Finset.single_le_sum (f := x t h) (fun b _ => pos t ht h b)
      (Finset.mem_univ a)
    rw [row t ht h, hz] at hh
    exact le_antisymm hh (pos t ht h a)
  have hmass t (ht : t < T) h a : d t h * π t h a = x t h a := by
    by_cases hz : d t h = 0
    · simp [hz, hzero t ht h hz a]
    · dsimp [π]; rw [if_neg hz]; field_simp
  have hocc t (ht : t ≤ T) : occupancy initial K π t = d t := by
    induction t with
    | zero => exact initial_eq.symm
    | succ t ih =>
      have ht' : t < T := by omega
      funext h'
      simp only [occupancy, ih (by omega), hmass t ht', flow t ht']
  refine ⟨π, ?_, ?_, ?_, hocc, ?_⟩
  · intro t ht h a
    by_cases hz : d t h = 0
    · simp [π, hz]; split <;> norm_num
    · simpa [π, hz] using div_nonneg (pos t ht h a) (hd t ht h)
  · intro t ht h
    by_cases hz : d t h = 0
    · simp [π, hz]
    · simp [π, hz, ← Finset.sum_div, row t ht h]
  · intro t ht h a forbidden
    have hn : a ≠ fallback t h := fun he => forbidden (he ▸ fallback_ok t h)
    by_cases hz : d t h = 0 <;> simp [π, hz, hn, support t ht h a forbidden]
  · intro t ht h a
    rw [hocc t (Nat.le_of_lt ht)]
    exact hmass t ht h a

end Flow
end Harness.Architecture
