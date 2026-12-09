import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

/-! Appendix B. A first-route miss has the same recovery probability and extra
cost for each route. The second example relaxes the common recovery rate. -/
namespace Harness.Routing

noncomputable section

def success (r x : ℝ) := x + (1-x)*r
def operating (c d x : ℝ) := c + (1-x)*d
def priced (w r c d x : ℝ) := w * (1 - success r x) + operating c d x

theorem route_differences (p s r c d η : ℝ) :
    success r s - success r p = (1-r)*(s-p) ∧
    operating c d p - (operating c d s + η) = d*(s-p)-η := by
  constructor <;> simp only [success, operating] <;> ring

theorem success_threshold {p s r : ℝ} (hr : r < 1) :
    success r p < success r s ↔ p < s := by
  have hs := (route_differences p s r 0 0 0).1
  have h : 0 < 1-r := sub_pos.mpr hr
  rw [← sub_pos, hs, mul_pos_iff_of_pos_left h, sub_pos]

theorem joint_threshold {p s r c d η : ℝ} (hr : r < 1) (hd : 0 < d) (hη : 0 ≤ η) :
    success r p < success r s ∧ operating c d s + η < operating c d p ↔ p + η/d < s := by
  have hc := (route_differences p s r c d η).2
  have hcost : operating c d s + η < operating c d p ↔ η < (s-p)*d := by
    rw [mul_comm (s-p) d]
    constructor <;> intro h <;> linarith
  rw [success_threshold hr, hcost, ← div_lt_iff₀ hd]
  constructor
  · intro ⟨_, h⟩; linarith
  · intro h
    have := div_nonneg hη hd.le
    exact ⟨by linarith, by linarith⟩

theorem priced_threshold {p s r c d η w : ℝ} (hr : r < 1) (hd : 0 < d) (hw : 0 < w) :
    priced w r c d s + η < priced w r c d p ↔ p + η/(w*(1-r)+d) < s := by
  have h : 0 < w*(1-r)+d := add_pos (mul_pos hw (sub_pos.mpr hr)) hd
  have delta : priced w r c d p - (priced w r c d s + η) = (s-p)*(w*(1-r)+d)-η := by
    unfold priced success operating; ring
  rw [← sub_pos, delta, sub_pos, ← div_lt_iff₀ h]
  constructor <;> intro h' <;> linarith

theorem route_example (c : ℝ) :
    success (1/2) (72/100) - success (1/2) (7/10) = 1/100 ∧
    operating c 2 (7/10) - (operating c 2 (72/100) + 1/10) = -(6/100) := by
  constructor <;> simp only [success, operating] <;> ring

theorem unequal_recovery_example :
    (4/5:ℝ)*(7/8) + (1/5)*(3/4) = 85/100 ∧
    (4/5:ℝ)*(7/8) + 1/5 = 90/100 ∧ (90/100:ℝ) < 1 := by norm_num

end

end Harness.Routing
