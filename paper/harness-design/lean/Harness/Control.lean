import Mathlib.Data.Real.Basic
import Mathlib.Data.Finset.Max
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Abel

/-! Finite observable-history control. The index `n` counts decisions remaining:
at a decision with `n+1` remaining, costs, kernels and menus carry index `n`.
Histories may include the full observation and action sequence. -/
namespace Harness.Control

noncomputable section
open scoped BigOperators

structure Law (α : Type*) [Fintype α] where
  mass : α → ℝ
  nonneg : ∀ i, 0 ≤ mass i
  total : ∑ i, mass i = 1

namespace Law
variable {α : Type*} [Fintype α]

def mean (d : Law α) (f : α → ℝ) : ℝ := ∑ i, d.mass i * f i

@[simp] theorem mean_const (d : Law α) (c : ℝ) : d.mean (fun _ => c) = c := by
  simp only [mean, ← Finset.sum_mul, d.total, one_mul]

theorem mean_add (d : Law α) (f g : α → ℝ) :
    d.mean (fun i => f i + g i) = d.mean f + d.mean g := by
  simp only [mean, mul_add, Finset.sum_add_distrib]

theorem mean_sub (d : Law α) (f g : α → ℝ) :
    d.mean (fun i => f i - g i) = d.mean f - d.mean g := by
  simp only [mean, mul_sub, Finset.sum_sub_distrib]

theorem mean_mono (d : Law α) {f g : α → ℝ}
    (h : ∀ i, 0 < d.mass i → f i ≤ g i) : d.mean f ≤ d.mean g := by
  apply Finset.sum_le_sum
  intro i _
  rcases (d.nonneg i).eq_or_lt with hz | hp
  · simp [← hz]
  · exact mul_le_mul_of_nonneg_left (h i hp) hp.le

/-- Equality in monotonicity imposes equality precisely at positive-mass atoms. -/
theorem mean_eq_iff (d : Law α) {f g : α → ℝ}
    (h : ∀ i, 0 < d.mass i → f i ≤ g i) :
    d.mean f = d.mean g ↔ ∀ i, 0 < d.mass i → f i = g i := by
  constructor
  · intro he i hi
    have hn : ∀ j ∈ Finset.univ, 0 ≤ d.mass j * (g j - f j) := by
      intro j _
      rcases (d.nonneg j).eq_or_lt with hz | hp
      · simp [← hz]
      · exact mul_nonneg hp.le (sub_nonneg.mpr (h j hp))
    have hs : ∑ j, d.mass j * (g j - f j) = 0 := by
      change d.mean (fun j => g j - f j) = 0
      rw [mean_sub, he, sub_self]
    have hz := (Finset.sum_eq_zero_iff_of_nonneg hn).mp hs i (Finset.mem_univ i)
    exact (sub_eq_zero.mp ((mul_eq_zero.mp hz).resolve_left hi.ne')).symm
  · intro he
    exact le_antisymm (d.mean_mono h) (d.mean_mono fun i hi => (he i hi).ge)

def point [DecidableEq α] (x : α) : Law α where
  mass := fun i => if i = x then 1 else 0
  nonneg := by intro i; split <;> norm_num
  total := by simp

@[simp] theorem mean_point [DecidableEq α] (x : α) (f : α → ℝ) :
    (point x).mean f = f x := by classical simp [mean, point, ite_mul]

end Law

structure Model (H A : Type*) [Fintype H] where
  menu : ℕ → H → Finset A
  inhabitedMenu : ∀ n h, (menu n h).Nonempty
  terminal : H → ℝ
  cost : ℕ → H → A → ℝ
  kernel : ℕ → H → A → Law H

variable {H A : Type*} [Fintype H] [Fintype A]
abbrev Policy (H A : Type*) [Fintype A] := ℕ → H → Law A

namespace Model
variable (M : Model H A)

def admissible (π : Policy H A) : Prop :=
  ∀ n h a, 0 < (π n h).mass a → a ∈ M.menu n h

def step (n : ℕ) (h : H) (a : A) (w : H → ℝ) : ℝ :=
  M.cost n h a + (M.kernel n h a).mean w

def evaluate (π : Policy H A) : ℕ → H → ℝ
  | 0 => M.terminal
  | n + 1 => fun h => (π n h).mean fun a => M.step n h a (evaluate π n)

def minimizer (n : ℕ) (h : H) (f : A → ℝ) : A :=
  Classical.choose ((M.menu n h).exists_min_image f (M.inhabitedMenu n h))

omit [Fintype A] in
theorem minimizer_spec (n : ℕ) (h : H) (f : A → ℝ) :
    M.minimizer n h f ∈ M.menu n h ∧
      ∀ a ∈ M.menu n h, f (M.minimizer n h f) ≤ f a :=
  Classical.choose_spec ((M.menu n h).exists_min_image f (M.inhabitedMenu n h))

def value : ℕ → H → ℝ
  | 0 => M.terminal
  | n + 1 => fun h =>
    let q := fun a => M.step n h a (value n)
    q (M.minimizer n h q)

def choice (n : ℕ) (h : H) : A :=
  M.minimizer n h fun a => M.step n h a (M.value n)

def greedy : Policy H A := by
  classical exact fun n h => Law.point (M.choice n h)

theorem greedy_admissible : M.admissible M.greedy := by
  classical
  intro n h a ha
  by_cases he : a = M.choice n h
  · subst a; exact (M.minimizer_spec n h _).1
  · simp [greedy, Law.point, he] at ha

theorem greedy_attains (n : ℕ) : M.evaluate M.greedy n = M.value n := by
  classical
  induction n with
  | zero => rfl
  | succ n ih =>
    funext h
    simp only [evaluate, ih, greedy, Law.mean_point]
    rfl

structure Lower (z : ℕ → H → ℝ) : Prop where
  terminal : ∀ h, z 0 h ≤ M.terminal h
  action : ∀ n h a, a ∈ M.menu n h → z (n+1) h ≤ M.step n h a (z n)

omit [Fintype A] in
theorem value_lower : M.Lower M.value where
  terminal _ := le_rfl
  action n h := (M.minimizer_spec n h (fun a => M.step n h a (M.value n))).2

/-- Delegation which only mixes existing prescriptions and charges a
nonnegative fee is weakly dominated by a feasible prescription. The
continuation cost of each response must agree with direct prescription. -/
theorem prescription_dominates_mixture (n : ℕ) (h : H) (q : A → ℝ) (d : Law A)
    (hs : ∀ a, 0 < d.mass a → a ∈ M.menu n h) (fee : ℝ) (hf : 0 ≤ fee) :
    ∃ a ∈ M.menu n h, q a ≤ d.mean q + fee := by
  obtain ⟨hm, hl⟩ := M.minimizer_spec n h q
  refine ⟨_, hm, ?_⟩
  have hmean := d.mean_mono (f := fun _ => q (M.minimizer n h q))
    (fun a ha => hl a (hs a ha))
  rw [Law.mean_const] at hmean
  linarith

theorem lower_le_evaluate {π : Policy H A} (hp : M.admissible π)
    {z : ℕ → H → ℝ} (hz : M.Lower z) (n : ℕ) (h : H) :
    z n h ≤ M.evaluate π n h := by
  induction n generalizing h with
  | zero => exact hz.terminal h
  | succ n ih =>
    rw [evaluate, ← (π n h).mean_const (z (n+1) h)]
    apply Law.mean_mono
    intro a ha
    exact (hz.action n h a (hp n h a ha)).trans
      (add_le_add_left ((M.kernel n h a).mean_mono (fun j _ => ih j)) _)

/-- Tight inequalities only along paths with positive probability. -/
def tight (π : Policy H A) (z : ℕ → H → ℝ) : ℕ → H → Prop
  | 0 => fun h => z 0 h = M.terminal h
  | n + 1 => fun h => ∀ a, 0 < (π n h).mass a →
      z (n+1) h = M.step n h a (z n) ∧
      ∀ j, 0 < (M.kernel n h a).mass j → tight π z n j

theorem tight_iff {π : Policy H A} (hp : M.admissible π)
    {z : ℕ → H → ℝ} (hz : M.Lower z) (n : ℕ) (h : H) :
    z n h = M.evaluate π n h ↔ M.tight π z n h := by
  induction n generalizing h with
  | zero => rfl
  | succ n ih =>
    have lo (a : A) (ha : 0 < (π n h).mass a) :=
      hz.action n h a (hp n h a ha)
    have cont (a : A) := (M.kernel n h a).mean_mono
      (fun j _ => M.lower_le_evaluate hp hz n j)
    have hall (a : A) (ha : 0 < (π n h).mass a) :
        z (n+1) h ≤ M.step n h a (M.evaluate π n) :=
      (lo a ha).trans (add_le_add_left (cont a) _)
    rw [evaluate, ← (π n h).mean_const (z (n+1) h), (π n h).mean_eq_iff hall]
    constructor
    · intro he a ha
      have left := lo a ha
      have right := cont a
      have total := he a ha
      unfold step at left total
      have eqMean : (M.kernel n h a).mean (z n) =
          (M.kernel n h a).mean (M.evaluate π n) := by linarith
      refine ⟨by unfold step; linarith, ?_⟩
      intro j hj
      exact (ih j).mp (((M.kernel n h a).mean_eq_iff
        (fun i _ => M.lower_le_evaluate hp hz n i)).mp eqMean j hj)
    · intro ht a ha
      obtain ⟨he, hnext⟩ := ht a ha
      have eqMean := ((M.kernel n h a).mean_eq_iff
        (fun i _ => M.lower_le_evaluate hp hz n i)).mpr
          (fun i hi => (ih i).mpr (hnext i hi))
      exact he.trans (congrArg (fun x => M.cost n h a + x) eqMean)

def optimal (π : Policy H A) (d : Law H) (n : ℕ) : Prop :=
  ∀ σ, M.admissible σ → d.mean (M.evaluate π n) ≤ d.mean (M.evaluate σ n)

theorem greedy_optimal (d : Law H) (n : ℕ) : M.optimal M.greedy d n := by
  intro σ hσ
  rw [M.greedy_attains n]
  exact d.mean_mono fun h _ => M.lower_le_evaluate hσ M.value_lower n h

/-- Theorem 1, including an arbitrary distribution of initial histories. -/
theorem optimal_iff_certificate {π : Policy H A} (hp : M.admissible π)
    (d : Law H) (n : ℕ) : M.optimal π d n ↔
    ∃ z, M.Lower z ∧ ∀ h, 0 < d.mass h → M.tight π z n h := by
  constructor
  · intro ho
    have hmin := ho M.greedy M.greedy_admissible
    rw [M.greedy_attains n] at hmin
    have hlo := fun h (_ : 0 < d.mass h) => M.lower_le_evaluate hp M.value_lower n h
    have he := (d.mean_eq_iff hlo).mp (le_antisymm (d.mean_mono hlo) hmin)
    exact ⟨M.value, M.value_lower, fun h hh => (M.tight_iff hp M.value_lower n h).mp (he h hh)⟩
  · rintro ⟨z, hz, ht⟩ σ hσ
    have hlo := fun h (_ : 0 < d.mass h) => M.lower_le_evaluate hp hz n h
    have he := (d.mean_eq_iff hlo).mpr (fun h hh => (M.tight_iff hp hz n h).mpr (ht h hh))
    exact he.symm.le.trans (d.mean_mono (fun h _ => M.lower_le_evaluate hσ hz n h))

/-- Expected sum of the per-action slacks on the generated trajectory. -/
def pathGap (π : Policy H A) (z : ℕ → H → ℝ) : ℕ → H → ℝ
  | 0 => fun h => M.terminal h - z 0 h
  | n+1 => fun h => (π n h).mean fun a =>
      (M.step n h a (z n) - z (n+1) h) +
      (M.kernel n h a).mean (pathGap π z n)

theorem performance_difference (π : Policy H A) (z : ℕ → H → ℝ) (n : ℕ) (h : H) :
    M.pathGap π z n h = M.evaluate π n h - z n h := by
  induction n generalizing h with
  | zero => rfl
  | succ n ih =>
    rw [pathGap, evaluate, ← (π n h).mean_const (z (n+1) h), ← Law.mean_sub]
    apply congrArg (π n h).mean
    funext a
    rw [show M.pathGap π z n = fun j => M.evaluate π n j - z n j from funext ih,
      Law.mean_sub]
    unfold step
    abel

end Model
end
end Harness.Control
