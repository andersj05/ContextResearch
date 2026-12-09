import Harness.InformationExamples

/-! The two-state corner check in the hinge representation of a continuous
piecewise-affine gap on [0,1]. A hinge contributes zero slope before its knot
and slope one after it. The coefficient is exactly the right-minus-left slope
jump, or the unrestricted minus restricted risk's downward slope jump. -/

namespace Harness.Information

open scoped BigOperators

noncomputable def hinge (t x : ℝ) := max 0 (x-t)

noncomputable def spline {k : ℕ} (intercept slope : ℝ) (t jump : Fin k → ℝ) (x : ℝ) :=
  intercept + slope*x + ∑ i, jump i * hinge (t i) x

/-- On each interval between knots the slope is the initial slope plus all
the jumps already reached. A knot at the left endpoint is included. -/
theorem slope_between_knots {k : ℕ} (u s : ℝ) (t jump : Fin k → ℝ) {x y : ℝ}
    (hxy : x ≤ y) (clear : ∀ i, t i ≤ x ∨ y ≤ t i) :
    spline u s t jump y - spline u s t jump x =
      (s + ∑ i, if t i ≤ x then jump i else 0) * (y-x) := by
  have diff (i : Fin k) : jump i * hinge (t i) y - jump i * hinge (t i) x =
      (if t i ≤ x then jump i else 0) * (y-x) := by
    by_cases h : t i ≤ x
    · simp only [h, if_true, hinge, max_eq_right (sub_nonneg.mpr h),
        max_eq_right (sub_nonneg.mpr (h.trans hxy))]
      ring
    · have hy := (clear i).resolve_left h
      simp [h, hinge, max_eq_left (sub_nonpos.mpr hy), max_eq_left (sub_nonpos.mpr (hxy.trans hy))]
  have hsum := Finset.sum_congr (s₁ := Finset.univ) rfl (fun i _ => diff i)
  rw [Finset.sum_sub_distrib, ← Finset.sum_mul] at hsum
  unfold spline
  linarith [show s*(y-x) = s*y-s*x by ring,
    show (s + ∑ i, if t i ≤ x then jump i else 0) * (y-x) =
      s*(y-x) + (∑ i, if t i ≤ x then jump i else 0) * (y-x) by ring]

private theorem symmetric_difference {k : ℕ} (u s : ℝ) (t j : Fin k → ℝ) (x ε : ℝ) :
    spline u s t j (x-ε) + spline u s t j (x+ε) - 2*spline u s t j x =
      ∑ i, j i * (hinge (t i) (x-ε) + hinge (t i) (x+ε) - 2*hinge (t i) x) := by
  unfold spline
  simp only [mul_sub, mul_add, Finset.sum_sub_distrib, Finset.sum_add_distrib]
  have h : ∑ i, j i * (2 * hinge (t i) x) = 2 * ∑ i, j i * hinge (t i) x := by
    rw [Finset.mul_sum]; exact Finset.sum_congr rfl fun i _ => by ring
  rw [h]
  ring

theorem convex_iff_slope_jumps {k : ℕ} (u s : ℝ) (t jump : Fin k → ℝ)
    (interior : ∀ i, t i ∈ Set.Ioo (0:ℝ) 1) (distinct : Function.Injective t) :
    ConvexOn ℝ (Set.Icc (0:ℝ) 1) (spline u s t jump) ↔ ∀ i, 0 ≤ jump i := by
  constructor
  · intro hc j
    haveI : Nonempty (Fin k) := ⟨j⟩
    let radius (i : Fin k) := if i=j then min (t j) (1-t j) else |t j - t i|
    have hr (i : Fin k) : 0 < radius i := by
      dsimp [radius]; split_ifs with h
      · exact lt_min (interior j).1 (sub_pos.mpr (interior j).2)
      · exact abs_pos.mpr (sub_ne_zero.mpr (fun hti => h (distinct hti.symm)))
    let ε := minimum radius
    have he : 0 < ε := hr _
    have bound : ε ≤ min (t j) (1-t j) := by simpa [ε,radius] using minimum_le radius j
    have low : t j-ε ∈ Set.Icc (0:ℝ) 1 := by
      constructor <;> linarith [le_trans bound (min_le_left _ _), (interior j).2]
    have high : t j+ε ∈ Set.Icc (0:ℝ) 1 := by
      constructor <;> linarith [le_trans bound (min_le_right _ _), (interior j).1]
    have cv := hc.2 low high (show 0 ≤ (1/2 : ℝ) by norm_num)
      (show 0 ≤ (1/2 : ℝ) by norm_num) (by norm_num)
    simp only [smul_eq_mul, show (1/2:ℝ)*(t j-ε) + 1/2*(t j+ε) = t j by ring] at cv
    have nonneg : 0 ≤ spline u s t jump (t j-ε) + spline u s t jump (t j+ε)
        - 2*spline u s t jump (t j) := by linarith
    rw [symmetric_difference, Finset.sum_eq_single j] at nonneg
    · have hhinge : hinge (t j) (t j-ε) + hinge (t j) (t j+ε) - 2*hinge (t j) (t j) = ε := by
        unfold hinge
        rw [max_eq_left (by linarith : t j-ε-t j ≤ 0),
          max_eq_right (by linarith : 0 ≤ t j+ε-t j), sub_self, max_self]; ring
      rw [hhinge] at nonneg
      exact nonneg_of_mul_nonneg_left nonneg he
    · intro i _ hij
      have hb : ε ≤ |t j-t i| := by simpa [ε,radius,hij] using minimum_le radius i
      by_cases side : t i ≤ t j
      · rw [abs_of_nonneg (sub_nonneg.mpr side)] at hb
        simp only [hinge, max_eq_right (by linarith : 0 ≤ t j-ε-t i),
          max_eq_right (by linarith : 0 ≤ t j+ε-t i), max_eq_right (sub_nonneg.mpr side)]
        ring
      · rw [abs_of_nonpos (sub_nonpos.mpr (le_of_not_ge side))] at hb
        simp only [hinge, max_eq_left (by linarith : t j-ε-t i ≤ 0),
          max_eq_left (by linarith : t j+ε-t i ≤ 0),
          max_eq_left (by linarith : t j-t i ≤ 0)]
        ring
    · simp
  · intro jumps
    refine ⟨convex_Icc _ _, ?_⟩
    intro x _ y _ a b ha hb hab
    have hhinge (i : Fin k) : hinge (t i) (a*x+b*y) ≤ a*hinge (t i) x+b*hinge (t i) y := by
      unfold hinge
      apply max_le (add_nonneg (mul_nonneg ha (le_max_left _ _)) (mul_nonneg hb (le_max_left _ _)))
      have hx := mul_le_mul_of_nonneg_left (le_max_right 0 (x-t i)) ha
      have hy := mul_le_mul_of_nonneg_left (le_max_right 0 (y-t i)) hb
      nlinarith [congrArg (· * t i) hab]
    have hsum := Finset.sum_le_sum (s := Finset.univ) (fun i _ => mul_le_mul_of_nonneg_left
      (hhinge i) (jumps i))
    have rearrange : ∑ i, jump i * (a * hinge (t i) x + b * hinge (t i) y) =
        a * (∑ i, jump i * hinge (t i) x) + b * (∑ i, jump i * hinge (t i) y) := by
      rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
      exact Finset.sum_congr rfl fun i _ => by ring
    rw [rearrange] at hsum
    simp only [spline, smul_eq_mul]
    nlinarith [congrArg (· * u) hab]

end Harness.Information
