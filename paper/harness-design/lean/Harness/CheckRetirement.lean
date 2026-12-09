import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Harness.CheckRetirement
open scoped BigOperators
open Finset

/-- Mass in the first k strata, in the order in which we fill them. -/
noncomputable def prefixMass (mass : ℕ → ℝ) (k : ℕ) : ℝ :=
  ∑ i ∈ range k, mass i

theorem prefix_succ (mass : ℕ → ℝ) (k : ℕ) :
    prefixMass mass (k+1) = prefixMass mass k + mass k := by
  simp [prefixMass, sum_range_succ]

def Feasible (n : ℕ) (cap : ℕ → ℝ) (p : ℝ) (mass : ℕ → ℝ) : Prop :=
  (∀ i < n, 0 ≤ mass i ∧ mass i ≤ cap i) ∧ prefixMass mass n = p

/-- Fill strata in order until the error budget p is exhausted. -/
noncomputable def fill (cap : ℕ → ℝ) (p : ℝ) (i : ℕ) : ℝ :=
  min p (prefixMass cap (i+1)) - min p (prefixMass cap i)

theorem fill_prefix (cap : ℕ → ℝ) {p : ℝ} (hp : 0 ≤ p) (k : ℕ) :
    prefixMass (fill cap p) k = min p (prefixMass cap k) := by
  induction k with
  | zero => simp [prefixMass, min_eq_right hp]
  | succ k ih => rw [prefix_succ, ih, fill]; ring

theorem fill_feasible {n : ℕ} {cap : ℕ → ℝ} {p : ℝ}
    (hc : ∀ i < n, 0 ≤ cap i) (hp : 0 ≤ p) (hfits : p ≤ prefixMass cap n) :
    Feasible n cap p (fill cap p) := by
  constructor
  · intro i hi
    rw [fill, prefix_succ]
    have hb := hc i hi
    constructor
    · exact sub_nonneg.mpr (min_le_min_left p (by linarith))
    · rcases le_total p (prefixMass cap i) with h | h
      · rw [min_eq_left h, min_eq_left (by linarith : p ≤ prefixMass cap i + cap i)]
        linarith
      · rw [min_eq_right h]
        linarith [min_le_right p (prefixMass cap i + cap i)]
  · rw [fill_prefix cap hp n, min_eq_left hfits]

theorem prefix_le_fill {n k : ℕ} {p : ℝ} {cap mass : ℕ → ℝ}
    (hp : 0 ≤ p) (hx : Feasible n cap p mass) (hk : k ≤ n) :
    prefixMass mass k ≤ prefixMass (fill cap p) k := by
  rw [fill_prefix cap hp]
  apply le_min
  · rw [← hx.2]
    exact sum_le_sum_of_subset_of_nonneg (range_mono hk)
      (fun i hi _ => (hx.1 i (mem_range.mp hi)).1)
  · exact sum_le_sum (fun i hi => (hx.1 i (lt_of_lt_of_le (mem_range.mp hi) hk)).2)

noncomputable def exposure (n : ℕ) (score mass : ℕ → ℝ) : ℝ :=
  ∑ i ∈ range n, score i * mass i

theorem exposure_by_prefix (n : ℕ) (score mass : ℕ → ℝ) :
    exposure n score mass = score n * prefixMass mass n +
      ∑ i ∈ range n, (score i - score (i+1)) * prefixMass mass (i+1) := by
  induction n with
  | zero => simp [exposure, prefixMass]
  | succ n ih =>
    rw [exposure, sum_range_succ, ← exposure, ih, sum_range_succ, prefix_succ]
    ring

/-- A sorted score sequence uses its last score once more as a sentinel.
Any score no larger than the last one works. The sentinel term cancels
because both allocations carry exactly the same total error probability. -/
theorem fill_maximizes {n : ℕ} {cap score mass : ℕ → ℝ} {p : ℝ}
    (hc : ∀ i < n, 0 ≤ cap i) (hp : 0 ≤ p) (hfits : p ≤ prefixMass cap n)
    (ordered : ∀ i < n, score (i+1) ≤ score i) (hx : Feasible n cap p mass) :
    exposure n score mass ≤ exposure n score (fill cap p) := by
  rw [exposure_by_prefix, exposure_by_prefix, hx.2, (fill_feasible hc hp hfits).2]
  apply add_le_add_left
  exact sum_le_sum fun i hi => mul_le_mul_of_nonneg_left
    (prefix_le_fill hp hx (mem_range.mp hi)) (sub_nonneg.mpr (ordered i (mem_range.mp hi)))

/-- Strictly positive saving on every compatible allocation iff it is
positive on the feasible worst case. Zero is a tie. -/
theorem retire_check_iff {n : ℕ} {cap score : ℕ → ℝ} {p base : ℝ}
    (hc : ∀ i < n, 0 ≤ cap i) (hp : 0 ≤ p) (hfits : p ≤ prefixMass cap n)
    (ordered : ∀ i < n, score (i+1) ≤ score i) :
    (∀ mass, Feasible n cap p mass → 0 < base - exposure n score mass) ↔
    exposure n score (fill cap p) < base := by
  constructor
  · intro h
    exact sub_pos.mp (h _ (fill_feasible hc hp hfits))
  · intro h mass hx
    exact sub_pos.mpr (lt_of_le_of_lt (fill_maximizes hc hp hfits ordered hx) h)

theorem feasible_complement {n : ℕ} {cap mass : ℕ → ℝ} {p : ℝ}
    (hx : Feasible n cap p mass) :
    Feasible n cap (prefixMass cap n - p) (fun i => cap i - mass i) := by
  constructor
  · intro i hi
    have h := hx.1 i hi
    exact ⟨sub_nonneg.mpr h.2, sub_le_self _ h.1⟩
  · simp [prefixMass, sum_sub_distrib, ← hx.2]

theorem exposure_complement (n : ℕ) (cap score mass : ℕ → ℝ) :
    exposure n score (fun i => cap i - mass i) =
      exposure n score cap - exposure n score mass := by
  simp [exposure, mul_sub, sum_sub_distrib]

/-- Filling the last strata first is equivalent to filling the unused
capacity from the first stratum. Both ends of the exposure interval
therefore occur for feasible allocations in the same stratum order. -/
theorem sharp_extremes {n : ℕ} {cap score : ℕ → ℝ} {p : ℝ}
    (hc : ∀ i < n, 0 ≤ cap i) (hp : 0 ≤ p) (hfits : p ≤ prefixMass cap n)
    (ordered : ∀ i < n, score (i+1) ≤ score i) :
    let highest := fill cap p
    let lowest := fun i => cap i - fill cap (prefixMass cap n - p) i
    Feasible n cap p highest ∧ Feasible n cap p lowest ∧
    ∀ mass, Feasible n cap p mass →
      exposure n score lowest ≤ exposure n score mass ∧
      exposure n score mass ≤ exposure n score highest := by
  dsimp only
  have hn : 0 ≤ prefixMass cap n - p := sub_nonneg.mpr hfits
  have ht : prefixMass cap n - p ≤ prefixMass cap n := sub_le_self _ hp
  refine ⟨fill_feasible hc hp hfits, ?_, ?_⟩
  · have hf := feasible_complement (fill_feasible hc hn ht)
    rwa [sub_sub_cancel] at hf
  · intro mass hx
    refine ⟨?_, fill_maximizes hc hp hfits ordered hx⟩
    have h := fill_maximizes hc hn ht ordered (feasible_complement hx)
    rw [exposure_complement] at h ⊢
    linarith

/-- On a skipped draft, the forced check saves a fraction r of errors
and damages a fraction d of correct drafts. The expected cost saved
by skipping is affine in the initial error mass e. -/
theorem skipped_saving (b c w r d e : ℝ) :
    b*c + w*((1-r)*e + d*(b-e)) - w*e = b*(c+w*d) - (w*(r+d))*e := by
  ring

/-- Splitting every cell in the same proportion realizes every
intermediate exposure without changing the aggregate error mass. -/
theorem attain_between {n : ℕ} {cap score x y : ℕ → ℝ} {p z : ℝ}
    (hx : Feasible n cap p x) (hy : Feasible n cap p y)
    (hl : exposure n score x ≤ z) (hu : z ≤ exposure n score y) :
    ∃ m, Feasible n cap p m ∧ exposure n score m = z := by
  rcases eq_or_lt_of_le (hl.trans hu) with he | he
  · exact ⟨x, hx, le_antisymm hl (he ▸ hu)⟩
  let t := (z - exposure n score x) / (exposure n score y - exposure n score x)
  have hd := sub_pos.mpr he
  have ht₀ : 0 ≤ t := div_nonneg (sub_nonneg.mpr hl) hd.le
  have ht₁ : t ≤ 1 := (div_le_one hd).2 (by linarith)
  have h₁ : 0 ≤ 1-t := sub_nonneg.mpr ht₁
  let m := fun i => (1-t)*x i + t*y i
  refine ⟨m, ⟨?_, ?_⟩, ?_⟩
  · intro i hi
    refine ⟨add_nonneg (mul_nonneg h₁ (hx.1 i hi).1) (mul_nonneg ht₀ (hy.1 i hi).1), ?_⟩
    change (1-t)*x i + t*y i ≤ cap i
    linarith [mul_le_mul_of_nonneg_left (hx.1 i hi).2 h₁,
      mul_le_mul_of_nonneg_left (hy.1 i hi).2 ht₀]
  · change (∑ i ∈ range n, ((1-t)*x i + t*y i)) = p
    rw [sum_add_distrib, ← mul_sum, ← mul_sum, ← prefixMass, ← prefixMass, hx.2, hy.2]
    ring
  · have hm : exposure n score m = (1-t)*exposure n score x + t*exposure n score y := by
      have term (i : ℕ) : score i * ((1-t)*x i + t*y i) =
          (1-t)*(score i*x i) + t*(score i*y i) := by ring
      simp only [exposure, m, term, sum_add_distrib, mul_sum]
    rw [hm]
    have ht := div_mul_cancel₀ (z - exposure n score x) hd.ne'
    change t * (exposure n score y - exposure n score x) = _ at ht
    linarith

/-- The four cells formed by initial error and the optional policy's
decision are nonnegative exactly on the stated overlap interval. -/
theorem overlap_iff (p s q : ℝ) :
    (0 ≤ q ∧ 0 ≤ p-q ∧ 0 ≤ s-q ∧ 0 ≤ 1-p-s+q) ↔
    max 0 (p+s-1) ≤ q ∧ q ≤ min p s := by
  rw [max_le_iff, le_min_iff]
  constructor
  · rintro ⟨h₁,h₂,h₃,h₄⟩
    exact ⟨⟨h₁, by linarith⟩, ⟨by linarith, by linarith⟩⟩
  · rintro ⟨⟨h₁,h₂⟩,h₃,h₄⟩
    exact ⟨h₁, by linarith, by linarith, by linarith⟩

end Harness.CheckRetirement
