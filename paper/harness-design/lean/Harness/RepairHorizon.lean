import Mathlib.Analysis.SpecialFunctions.Complex.LogBounds
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Section 8's limit for the independent-stage completion formula. The
probabilistic parameter constraints ensure the displayed factors are success
probabilities for large T. The analytic result itself holds for any fixed
real a and d. -/
open Filter
open scoped Topology

namespace Harness.Horizon

private theorem partial_power {m : ℕ → ℕ} {w : ℝ}
    (hm : Tendsto (fun n : ℕ => (m n : ℝ)/n) atTop (𝓝 w)) (z : ℝ) :
    Tendsto (fun n : ℕ => (1 + z/(n:ℝ))^(m n)) atTop (𝓝 (Real.exp (w*z))) := by
  have hlog : Tendsto (fun n : ℕ => (n:ℝ)*Real.log (1 + z/n)) atTop (𝓝 z) :=
    (Real.tendsto_mul_log_one_add_div_atTop z).comp tendsto_natCast_atTop_atTop
  have hz := (tendsto_const_div_atTop_nhds_zero_nat z).eventually_const_lt
    (show (-1:ℝ) < 0 by norm_num)
  refine (Real.continuous_exp.continuousAt.tendsto.comp (hm.mul hlog)).congr' ?_
  filter_upwards [hz, eventually_gt_atTop (0:ℕ)] with n hz' hn
  have hn' : (n:ℝ) ≠ 0 := by exact_mod_cast hn.ne'
  have hlog' : (m n : ℝ)/n * (n * Real.log (1 + z/n)) =
      (m n : ℝ) * Real.log (1 + z/n) := by field_simp
  change Real.exp ((m n : ℝ)/n * (n * Real.log (1 + z/n))) = _
  rw [hlog', ← Real.log_pow, Real.exp_log (pow_pos (by linarith : 0 < 1 + z/(n:ℝ)) _)]

theorem completion_limit {m : ℕ → ℕ} {α : ℝ}
    (feasible : ∀ᶠ n in atTop, m n ≤ n)
    (fraction : Tendsto (fun n : ℕ => (m n : ℝ)/n) atTop (𝓝 α))
    (a d : ℝ) :
    Tendsto (fun n : ℕ => (1-a/(n:ℝ))^(n-m n) * (1-a*(1-d)/(n:ℝ))^(m n))
      atTop (𝓝 (Real.exp (-a*(1-α*d)))) := by
  have unchecked : Tendsto (fun n : ℕ => ((n-m n : ℕ):ℝ)/n) atTop (𝓝 (1-α)) := by
    refine (tendsto_const_nhds.sub fraction).congr' ?_
    filter_upwards [feasible, eventually_gt_atTop (0:ℕ)] with n h hn
    rw [Nat.cast_sub h, sub_div, div_self (by exact_mod_cast hn.ne')]
  have prod := (partial_power unchecked (-a)).mul (partial_power fraction (-(a*(1-d))))
  rw [← Real.exp_add, show (1-α)*(-a) + α * -(a*(1-d)) = -a*(1-α*d) by ring] at prod
  simpa only [sub_eq_add_neg, neg_div] using prod

theorem fixed_checks_limit (k : ℕ) (a d : ℝ) :
    Tendsto (fun n : ℕ => (1-a/(n:ℝ))^(n-k) * (1-a*(1-d)/(n:ℝ))^k)
      atTop (𝓝 (Real.exp (-a))) := by
  simpa using completion_limit (m := fun _ => k) (eventually_ge_atTop k)
    (tendsto_const_div_atTop_nhds_zero_nat (k:ℝ)) a d

theorem all_checked_limit (a d : ℝ) :
    Tendsto (fun n : ℕ => (1-a*(1-d)/(n:ℝ))^n) atTop (𝓝 (Real.exp (-a*(1-d)))) := by
  have fraction : Tendsto (fun n : ℕ => (n:ℝ)/n) atTop (𝓝 1) := by
    refine tendsto_const_nhds.congr' ?_
    filter_upwards [eventually_gt_atTop (0:ℕ)] with n hn
    exact (div_self (by exact_mod_cast hn.ne' : (n:ℝ) ≠ 0)).symm
  simpa using completion_limit (m := id) (Eventually.of_forall (fun _ => le_rfl)) fraction a d

end Harness.Horizon
