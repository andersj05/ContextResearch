import Harness.Control
import Mathlib.Data.Fintype.Prod
import Mathlib.Data.Fintype.Fin
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Reachability of a strictly suboptimal decision under a restricted
menu. Both the loss-minimizing and the probability-minimizing controllers
are constructed; their actions can differ. -/
namespace Harness.Control.Model
noncomputable section

variable {H A : Type*} [Fintype H] [Fintype A]
variable (M : Model H A)

def gap (n : ℕ) (h : H) (a : A) : ℝ := M.step n h a (M.value n) - M.value (n+1) h

omit [Fintype A] in
theorem gap_nonneg {n : ℕ} {h : H} {a : A} (ha : a ∈ M.menu n h) :
    0 ≤ M.gap n h a := sub_nonneg.mpr (M.value_lower.action n h a ha)

/-- Probability of a positive gap at this action or on the continuation. -/
def hitStep (n : ℕ) (h : H) (a : A) (w : H → ℝ) : ℝ :=
  if 0 < M.gap n h a then 1 else (M.kernel n h a).mean w

def hit (π : Policy H A) : ℕ → H → ℝ
  | 0 => fun _ => 0
  | n+1 => fun h => (π n h).mean fun a => M.hitStep n h a (hit π n)

theorem hit_range (π : Policy H A) (n : ℕ) (h : H) :
    0 ≤ M.hit π n h ∧ M.hit π n h ≤ 1 := by
  induction n generalizing h with
  | zero => change (0:ℝ) ≤ 0 ∧ (0:ℝ) ≤ 1; norm_num
  | succ n ih =>
    have range (a : A) : 0 ≤ M.hitStep n h a (M.hit π n) ∧
        M.hitStep n h a (M.hit π n) ≤ 1 := by
      unfold hitStep
      split
      · norm_num
      · constructor
        · rw [← (M.kernel n h a).mean_const 0]
          exact (M.kernel n h a).mean_mono fun j _ => (ih j).1
        · rw [← (M.kernel n h a).mean_const 1]
          exact (M.kernel n h a).mean_mono fun j _ => (ih j).2
    constructor
    · rw [hit, ← (π n h).mean_const 0]
      exact (π n h).mean_mono fun a _ => (range a).1
    · rw [hit, ← (π n h).mean_const 1]
      exact (π n h).mean_mono fun a _ => (range a).2

private theorem mean_scale {α : Type*} [Fintype α] (p : Law α) (c : ℝ) (f : α → ℝ) :
    p.mean (fun i => c * f i) = c * p.mean f := by
  simp only [Law.mean, Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro i _
  ring

/-- For a fixed controller, charge the minimum and maximum gap only on paths
that contain at least one positive gap. Bounds are needed only before T. -/
theorem hit_loss_bounds (π : Policy H A) (hp : M.admissible π) (T : ℕ) (γ Γ : ℝ)
    (hγ : 0 ≤ γ) (hΓ : 0 ≤ Γ)
    (bounds : ∀ n < T, ∀ h a, a ∈ M.menu n h → 0 < M.gap n h a →
      γ ≤ M.gap n h a ∧ M.gap n h a ≤ Γ)
    (n : ℕ) (hn : n ≤ T) (h : H) :
    γ * M.hit π n h ≤ M.pathGap π M.value n h ∧
    M.pathGap π M.value n h ≤ n * Γ * M.hit π n h := by
  induction n generalizing h with
  | zero => simp [hit, pathGap, value]
  | succ n ih =>
    have hn' : n < T := by omega
    let K := M.kernel n h
    let cont := M.pathGap π M.value n
    have inner (a : A) (ha : 0 < (π n h).mass a) :
        γ * M.hitStep n h a (M.hit π n) ≤ M.gap n h a + (K a).mean cont ∧
        M.gap n h a + (K a).mean cont ≤ ((n+1:ℕ):ℝ) * Γ * M.hitStep n h a (M.hit π n) := by
      have hL := (K a).mean_mono fun j _ => (ih hn'.le j).1
      have hU := (K a).mean_mono fun j _ => (ih hn'.le j).2
      rw [mean_scale] at hL hU
      have hv : 0 ≤ (K a).mean (M.hit π n) := by
        rw [← (K a).mean_const 0]
        exact (K a).mean_mono fun j _ => (M.hit_range π n j).1
      have hu : (K a).mean (M.hit π n) ≤ 1 := by
        rw [← (K a).mean_const 1]
        exact (K a).mean_mono fun j _ => (M.hit_range π n j).2
      change γ * (K a).mean (M.hit π n) ≤ (K a).mean cont at hL
      change (K a).mean cont ≤ (n:ℝ) * Γ * (K a).mean (M.hit π n) at hU
      unfold hitStep
      by_cases hg : 0 < M.gap n h a
      · rw [if_pos hg, mul_one, mul_one, Nat.cast_succ]
        obtain ⟨hl, hr⟩ := bounds n hn' h a (hp n h a ha) hg
        have hl' := mul_nonneg hγ hv
        have hr' := mul_le_mul_of_nonneg_left hu (mul_nonneg (Nat.cast_nonneg n) hΓ)
        constructor <;> nlinarith
      · rw [if_neg hg, show M.gap n h a = 0 from le_antisymm (le_of_not_gt hg)
            (M.gap_nonneg (hp n h a ha)), zero_add, Nat.cast_succ]
        change γ * (K a).mean (M.hit π n) ≤ _ ∧ _ ≤
          ((n:ℝ)+1) * Γ * (K a).mean (M.hit π n)
        exact ⟨hL, by nlinarith [mul_nonneg hΓ hv]⟩
    constructor
    · rw [hit, ← mean_scale, pathGap]
      exact (π n h).mean_mono fun a ha => (inner a ha).1
    · rw [hit, ← mean_scale, pathGap]
      exact (π n h).mean_mono fun a ha => (inner a ha).2

/-- A new menu leaves the cost and transition of every common action intact. -/
def withMenu (B : ℕ → H → Finset A) (hB : ∀ n h, (B n h).Nonempty) : Model H A :=
  { M with menu := B, inhabitedMenu := hB }

theorem evaluate_withMenu (B : ℕ → H → Finset A) (hB : ∀ n h, (B n h).Nonempty)
    (π : Policy H A) (n : ℕ) :
    (M.withMenu B hB).evaluate π n = M.evaluate π n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    funext h
    simp only [evaluate, ih]
    rfl

/-- R supplies the admissible menus for minimizing hit probability. -/
def minHit (R : Model H A) : ℕ → H → ℝ
  | 0 => fun _ => 0
  | n+1 => fun h =>
    let q := fun a => M.hitStep n h a (minHit R n)
    q (R.minimizer n h q)

def safest (R : Model H A) : Policy H A := by
  classical exact fun n h => Law.point (R.minimizer n h fun a => M.hitStep n h a (M.minHit R n))

theorem safest_admissible (R : Model H A) : R.admissible (M.safest R) := by
  classical
  intro n h a ha
  let f := fun a => M.hitStep n h a (M.minHit R n)
  by_cases he : a = R.minimizer n h f
  · rw [he]; exact (R.minimizer_spec n h f).1
  · change 0 < (Law.point (R.minimizer n h f)).mass a at ha
    simp [Law.point, he] at ha

theorem safest_attains (R : Model H A) (n : ℕ) : M.hit (M.safest R) n = M.minHit R n := by
  classical
  induction n with
  | zero => rfl
  | succ n ih =>
    funext h
    simp only [hit, ih, safest, Law.mean_point]
    rfl

theorem minHit_le (R : Model H A) (π : Policy H A) (hπ : R.admissible π) (n : ℕ) (h : H) :
    M.minHit R n h ≤ M.hit π n h := by
  induction n generalizing h with
  | zero => exact le_rfl
  | succ n ih =>
    rw [hit, ← (π n h).mean_const (M.minHit R (n+1) h)]
    apply Law.mean_mono
    intro a ha
    apply ((R.minimizer_spec n h (fun b => M.hitStep n h b (M.minHit R n))).2
      a (hπ n h a ha)).trans
    unfold hitStep
    split
    · exact le_rfl
    · exact (M.kernel n h a).mean_mono fun j _ => ih j

/-- The minimum expected hit probability bounds the loss of the *loss*
minimizer. The two extrema may be attained by different policies. -/
theorem restricted_loss_bounds (B : ℕ → H → Finset A) (hB : ∀ n h, (B n h).Nonempty)
    (sub : ∀ n h, B n h ⊆ M.menu n h) (T : ℕ) (γ Γ : ℝ) (hγ : 0 ≤ γ) (hΓ : 0 ≤ Γ)
    (bounds : ∀ n < T, ∀ h a, a ∈ M.menu n h → 0 < M.gap n h a →
      γ ≤ M.gap n h a ∧ M.gap n h a ≤ Γ) (d : Law H) :
    let R := M.withMenu B hB
    let q := d.mean (M.minHit R T)
    let excess := d.mean (R.value T) - d.mean (M.value T)
    γ*q ≤ excess ∧ excess ≤ T*Γ*q := by
  let R := M.withMenu B hB
  have lift (π : Policy H A) (hp : R.admissible π) : M.admissible π :=
    fun n h a ha => sub n h (hp n h a ha)
  have evalR (π : Policy H A) := M.evaluate_withMenu B hB π T
  have lossGreedy : M.evaluate R.greedy T = R.value T := (evalR _).symm.trans (R.greedy_attains T)
  have hL (h : H) : γ*M.minHit R T h ≤ R.value T h - M.value T h := by
    have lower := (M.hit_loss_bounds R.greedy (lift _ R.greedy_admissible)
      T γ Γ hγ hΓ bounds T le_rfl h).1
    rw [M.performance_difference, lossGreedy] at lower
    exact (mul_le_mul_of_nonneg_left (M.minHit_le R _ R.greedy_admissible T h) hγ).trans lower
  have hU (h : H) : R.value T h - M.value T h ≤ T*Γ*M.minHit R T h := by
    have hp := M.safest_admissible R
    have upper := (M.hit_loss_bounds (M.safest R) (lift _ hp)
      T γ Γ hγ hΓ bounds T le_rfl h).2
    rw [M.performance_difference, M.safest_attains] at upper
    have lo := R.lower_le_evaluate hp R.value_lower T h
    change R.value T h ≤ (M.withMenu B hB).evaluate (M.safest R) T h at lo
    rw [evalR] at lo
    linarith
  have lo := d.mean_mono fun h _ => hL h
  have hi := d.mean_mono fun h _ => hU h
  rw [mean_scale, Law.mean_sub] at lo
  rw [Law.mean_sub, mean_scale] at hi
  exact ⟨lo, hi⟩

theorem zero_excess_iff_zero_hit {γ Γ q excess : ℝ} {T : ℕ} (hγ : 0 < γ)
    (hq : 0 ≤ q) (lo : γ*q ≤ excess) (hi : excess ≤ T*Γ*q) :
    excess = 0 ↔ q = 0 := by
  constructor
  · intro h
    by_contra hn
    have := mul_pos hγ (lt_of_le_of_ne hq (Ne.symm hn))
    linarith
  · intro h
    rw [h, mul_zero] at lo hi
    linarith

/-- Finiteness supplies uniform bounds on the positive feasible gaps. On
an empty positive-gap set any positive lower bound works vacuously. -/
theorem exists_gap_bounds (T : ℕ) : ∃ γ Γ : ℝ, 0 < γ ∧ 0 ≤ Γ ∧
    ∀ n < T, ∀ h a, a ∈ M.menu n h → 0 < M.gap n h a →
      γ ≤ M.gap n h a ∧ M.gap n h a ≤ Γ := by
  classical
  let g := fun i : Fin T × H × A => M.gap i.1.val i.2.1 i.2.2
  let s := (Finset.univ.filter (fun i : Fin T × H × A =>
    i.2.2 ∈ M.menu i.1.val i.2.1 ∧ 0 < g i)).image g
  have mem (n : ℕ) (hn : n < T) (h : H) (a : A)
      (ha : a ∈ M.menu n h) (hp : 0 < M.gap n h a) : M.gap n h a ∈ s := by
    exact Finset.mem_image.mpr ⟨(⟨n,hn⟩,h,a), Finset.mem_filter.mpr
      ⟨Finset.mem_univ _, ha, hp⟩, rfl⟩
  have pos (x : ℝ) (hx : x ∈ s) : 0 < x := by
    obtain ⟨i, hi, rfl⟩ := Finset.mem_image.mp hx
    exact (Finset.mem_filter.mp hi).2.2
  by_cases hs : s.Nonempty
  · refine ⟨s.min' hs, s.max' hs, pos _ (s.min'_mem hs), (pos _ (s.max'_mem hs)).le, ?_⟩
    intro n hn h a ha hp
    exact ⟨s.min'_le _ (mem n hn h a ha hp), s.le_max' _ (mem n hn h a ha hp)⟩
  · refine ⟨1, 0, by norm_num, le_rfl, ?_⟩
    intro n hn h a ha hp
    exact (hs ⟨_, mem n hn h a ha hp⟩).elim

/-- Theorem 13 including the case when every action gap vanishes. -/
theorem preserving_optimal_iff (B : ℕ → H → Finset A) (hB : ∀ n h, (B n h).Nonempty)
    (sub : ∀ n h, B n h ⊆ M.menu n h) (T : ℕ) (d : Law H) :
    let R := M.withMenu B hB
    d.mean (R.value T) - d.mean (M.value T) = 0 ↔ d.mean (M.minHit R T) = 0 := by
  let R := M.withMenu B hB
  obtain ⟨γ, Γ, hγ, hΓ, b⟩ := M.exists_gap_bounds T
  obtain ⟨hl, hu⟩ := M.restricted_loss_bounds B hB sub T γ Γ hγ.le hΓ b d
  have hq : 0 ≤ d.mean (M.minHit R T) := by
    rw [← M.safest_attains R T, ← d.mean_const 0]
    exact d.mean_mono fun h _ => (M.hit_range _ T h).1
  exact zero_excess_iff_zero_hit hγ hq hl hu

end
end Harness.Control.Model
