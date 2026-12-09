import Harness.InformationExpert
import Mathlib.Analysis.Convex.Function
import Mathlib.Tactic.NormNum

/-! Two diagnostic rules on a binary state (the paper's second worked example).
The variables parameterize the entire interval of beliefs, not a numerical grid. -/

namespace Harness.Information.Examples

noncomputable def required (x : ℝ) := max 0 (max (1/4-x) (x-3/4))
noncomputable def forbidden (x : ℝ) := max 0 (min x (1-x) - 1/4)

theorem required_from_loss (x : ℝ) : required x = 1/4 - min (1/4) (min x (1-x)) := by
  unfold required
  rcases le_total x (1-x) with h | h
  · rw [min_eq_left h, max_eq_left (by linarith : x - 3/4 ≤ 1/4-x)]
    by_cases hx : x ≤ 1/4
    · rw [min_eq_right hx, max_eq_right (by linarith)]
    · rw [min_eq_left (le_of_not_ge hx), max_eq_left (by linarith)]; ring
  · rw [min_eq_right h, max_eq_right (by linarith : 1/4-x ≤ x-3/4)]
    by_cases hx : 1-x ≤ 1/4
    · rw [min_eq_right hx, max_eq_right (by linarith)]; ring
    · rw [min_eq_left (le_of_not_ge hx), max_eq_left (by linarith)]; ring

theorem required_convex : ConvexOn ℝ (Set.Icc (0:ℝ) 1) required := by
  refine ⟨convex_Icc _ _, ?_⟩
  intro x _ y _ a b ha hb hab
  change required (a*x+b*y) ≤ a*required x + b*required y
  have zero (p : ℝ) : 0 ≤ required p := le_max_left _ _
  have left (p : ℝ) : 1/4-p ≤ required p := (le_max_left _ _).trans (le_max_right _ _)
  have right (p : ℝ) : p-3/4 ≤ required p := (le_max_right _ _).trans (le_max_right _ _)
  apply max_le (add_nonneg (mul_nonneg ha (zero x)) (mul_nonneg hb (zero y)))
  apply max_le
  · nlinarith [mul_le_mul_of_nonneg_left (left x) ha, mul_le_mul_of_nonneg_left (left y) hb]
  · nlinarith [mul_le_mul_of_nonneg_left (right x) ha, mul_le_mul_of_nonneg_left (right y) hb]

/-- A convex minorant of the forbidden-test gap lies below zero across the whole interval. -/
theorem forbidden_envelope {f : ℝ → ℝ} (hc : ConvexOn ℝ (Set.Icc (0:ℝ) 1) f)
    (hminor : ∀ x ∈ Set.Icc (0:ℝ) 1, f x ≤ forbidden x) {p : ℝ} (hp : p ∈ Set.Icc 0 1) :
    f p ≤ 0 ∧ 0 ≤ forbidden p := by
  have h0 : f 0 ≤ 0 := by simpa [forbidden] using hminor 0 (by constructor <;> norm_num)
  have h1 : f 1 ≤ 0 := by simpa [forbidden] using hminor 1 (by constructor <;> norm_num)
  have h := hc.2 (x := (0:ℝ)) (y := 1) (by constructor <;> norm_num)
    (by constructor <;> norm_num) (sub_nonneg.mpr hp.2) hp.1 (show 1-p+p=1 by ring)
  simp only [smul_eq_mul, mul_zero, zero_add, mul_one] at h
  exact ⟨h.trans (add_nonpos (mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr hp.2) h0)
    (mul_nonpos_of_nonneg_of_nonpos hp.1 h1)), le_max_left _ _⟩

theorem forbidden_not_convex : ¬ ConvexOn ℝ (Set.Icc (0:ℝ) 1) forbidden := by
  intro h
  have bad := (forbidden_envelope h (fun _ _ => le_rfl) (p := 1/2)
    (by constructor <;> norm_num)).1
  norm_num [forbidden] at bad

end Harness.Information.Examples
