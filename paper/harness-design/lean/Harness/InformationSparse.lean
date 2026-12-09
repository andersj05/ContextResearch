import Harness.InformationEnvelope
import Mathlib.Analysis.Convex.KreinMilman
import Mathlib.LinearAlgebra.Dimension.Constructions

/-! Support bound in the vertex program. An extreme optimal distribution has
linearly independent positive-mass posterior columns. Normalization of each
posterior column makes the extra weight-sum equation redundant. -/

namespace Harness.Information

open scoped BigOperators
open Set

variable {Θ : Type*} [Fintype Θ] {k : ℕ}

private theorem zero_mass {v : Fin k → Θ → ℝ} (hv : ∀ j, v j ∈ stdSimplex ℝ Θ)
    {d : Fin k → ℝ} (hd : combine v d = 0) : ∑ j, d j = 0 := by
  calc
    ∑ j, d j = ∑ j, ∑ θ, d j * v j θ := by
      exact Finset.sum_congr rfl (fun j _ => by rw [← Finset.mul_sum, (hv j).2, mul_one])
    _ = ∑ θ, ∑ j, d j * v j θ := Finset.sum_comm
    _ = ∑ θ, combine v d θ := by simp [combine, Finset.sum_apply, smul_eq_mul]
    _ = 0 := by simp [hd]

theorem sparse_optimal_weights {v : Fin k → Θ → ℝ} {g : (Θ → ℝ) → ℝ}
    (hv : ∀ j, v j ∈ stdSimplex ℝ Θ) {p : Θ → ℝ} (hne : (fiber v p).Nonempty) :
    ∃ w ∈ fiber v p, objective v g w = cornerValue v g p ∧
      Fintype.card {j // 0 < w j} ≤ Fintype.card Θ := by
  classical
  let opt := fiber v p ∩ {w | objective v g w = cornerValue v g p}
  have hc : Continuous (combine v) := by unfold combine; fun_prop
  have ho : Continuous (objective v g) := by unfold objective; fun_prop
  have compact : IsCompact opt := ((isCompact_stdSimplex (Fin k)).inter_right
    (isClosed_eq hc continuous_const)).inter_right (isClosed_eq ho continuous_const)
  obtain ⟨u,hu,heu,_⟩ := optimal_weights v g p hne
  obtain ⟨w,extreme⟩ := compact.extremePoints_nonempty ⟨u,hu,heu⟩
  have hw : w ∈ fiber v p := extreme.1.1
  have hew : objective v g w = cornerValue v g p := extreme.1.2
  refine ⟨w,hw,hew,?_⟩
  let S := {j : Fin k // 0 < w j}
  suffices lind : LinearIndependent ℝ (fun j : S => v j.val) by
    simpa using lind.fintype_card_le_finrank
  by_contra nind
  obtain ⟨b,hb,j₀,hb₀⟩ := Fintype.not_linearIndependent_iff.mp nind
  let d (j : Fin k) := if h : 0 < w j then b ⟨j,h⟩ else 0
  have kernel : combine v d = 0 := by
    unfold combine
    rw [← Fintype.sum_subtype_add_sum_subtype (fun j => 0 < w j)]
    have hpos (j : S) : d j.val = b j := dif_pos j.property
    have hneg (j : {i : Fin k // ¬ 0 < w i}) : d j.val = 0 := dif_neg j.property
    simpa only [hpos, hneg, zero_smul, Finset.sum_const_zero, add_zero] using hb
  have mass := zero_mass hv kernel
  haveI : Nonempty (Fin k) := ⟨j₀.val⟩
  let radius (j : Fin k) := if 0 < w j then w j / (|d j| + 1) else 1
  have hrad (j : Fin k) : 0 < radius j := by
    dsimp [radius]
    split_ifs with h
    · exact div_pos h (by linarith [abs_nonneg (d j)])
    · exact zero_lt_one
  let t := minimum radius
  have ht : 0 < t := hrad _
  let shift (a : ℝ) := (1 : ℝ) • w + a • d
  have hn (j : Fin k) : 0 ≤ shift t j ∧ 0 ≤ shift (-t) j := by
    change 0 ≤ 1 * w j + t * d j ∧ 0 ≤ 1 * w j + (-t) * d j
    by_cases hj : 0 < w j
    · have hlim : t ≤ w j / (|d j| + 1) := by simpa [t, radius, hj] using minimum_le radius j
      have hbnd := (le_div_iff₀ (show 0 < |d j| + 1 by linarith [abs_nonneg (d j)])).mp hlim
      have h₁ := mul_le_mul_of_nonneg_left (le_abs_self (d j)) ht.le
      have h₂ := mul_le_mul_of_nonneg_left (neg_le_abs (d j)) ht.le
      constructor <;> nlinarith
    · simp [d, hj, (hw.1.1 j)]
  have feasible (a : ℝ) (ha : ∀ j, 0 ≤ shift a j) : shift a ∈ fiber v p := by
    refine ⟨⟨ha, ?_⟩, ?_⟩
    · simp [shift, Pi.add_apply, Pi.smul_apply, smul_eq_mul, Finset.sum_add_distrib,
        ← Finset.mul_sum, hw.1.2, mass]
    · change combine v ((1 : ℝ) • w + a • d) = p
      rw [combine_affine, kernel, smul_zero, add_zero, one_smul, hw.2]
  have hp := feasible t (fun j => (hn j).1)
  have hm := feasible (-t) (fun j => (hn j).2)
  have obj (a : ℝ) : objective v g (shift a) = cornerValue v g p + a * objective v g d := by
    change objective v g (1 • w + a • d) = _
    rw [objective_affine, one_mul, hew]
  have lower₁ := cornerValue_le v g p hp
  have lower₂ := cornerValue_le v g p hm
  rw [obj] at lower₁ lower₂
  have zp : shift t ∈ opt := ⟨hp, by change objective v g (shift t) = _; rw [obj]; linarith⟩
  have zm : shift (-t) ∈ opt := ⟨hm, by change objective v g (shift (-t)) = _; rw [obj]; linarith⟩
  have segment : w ∈ openSegment ℝ (shift t) (shift (-t)) := by
    refine ⟨1/2, 1/2, by norm_num, by norm_num, by norm_num, ?_⟩
    funext j
    change 1/2 * (1 * w j + t * d j) + 1/2 * (1 * w j + (-t) * d j) = w j
    ring
  have collapse := congrFun (extreme.2 zp zm segment) j₀.val
  change 1 * w j₀.val + t * d j₀.val = w j₀.val at collapse
  have bad : t * d j₀.val = 0 := by linarith
  exact hb₀ (by simpa [d,j₀.property] using (mul_eq_zero.mp bad).resolve_left ht.ne')

end Harness.Information
