import Harness.ControlReach

/-! Forward occupation weights and the performance difference in Appendix A. -/
namespace Harness.Control.Model
noncomputable section
open scoped BigOperators
variable {H A : Type*} [Fintype H] [Fintype A]

def nextMass (M : Model H A) (π : Policy H A) (n : ℕ) (w : H → ℝ) (j : H) : ℝ :=
  ∑ h, ∑ a, w h * (π n h).mass a * (M.kernel n h a).mass j

theorem nextMass_pairing (M : Model H A) (π : Policy H A) (n : ℕ)
    (w f : H → ℝ) : ∑ j, M.nextMass π n w j * f j =
      ∑ h, w h * (π n h).mean (fun a => (M.kernel n h a).mean f) := by
  simp only [nextMass, Law.mean, Finset.sum_mul, Finset.mul_sum]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro h _
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro a _
  apply Finset.sum_congr rfl
  intro j _
  ring

def nextLaw (M : Model H A) (π : Policy H A) (n : ℕ) (d : Law H) : Law H where
  mass := M.nextMass π n d.mass
  nonneg j := Finset.sum_nonneg (fun h _ => Finset.sum_nonneg (fun a _ =>
    mul_nonneg (mul_nonneg (d.nonneg h) ((π n h).nonneg a)) ((M.kernel n h a).nonneg j)))
  total := by
    have h := M.nextMass_pairing π n d.mass (fun _ => 1)
    simpa [d.total] using h

def localGap (M : Model H A) (π : Policy H A) (n : ℕ) (h : H) : ℝ :=
  (π n h).mean (M.gap n h)

/-- This forward recursion sums exactly one weighted local gap per stage. -/
def occupationSum (M : Model H A) (π : Policy H A) : ℕ → Law H → ℝ
  | 0 => fun _ => 0
  | n+1 => fun d => d.mean (M.localGap π n) + occupationSum M π n (M.nextLaw π n d)

theorem occupation_sum_eq_path (M : Model H A) (π : Policy H A)
    (n : ℕ) (d : Law H) : M.occupationSum π n d = d.mean (M.pathGap π M.value n) := by
  induction n generalizing d with
  | zero =>
    change 0 = d.mean (fun h => M.terminal h - M.terminal h)
    simp
  | succ n ih =>
    change d.mean (M.localGap π n) + M.occupationSum π n (M.nextLaw π n d) = _
    rw [ih]
    change d.mean (M.localGap π n) +
        (∑ j, M.nextMass π n d.mass j * M.pathGap π M.value n j) = _
    rw [M.nextMass_pairing]
    change d.mean (M.localGap π n) +
        d.mean (fun h => (π n h).mean (fun a => (M.kernel n h a).mean (M.pathGap π M.value n))) = _
    rw [← Law.mean_add]
    apply congrArg d.mean
    funext h
    unfold localGap
    rw [← Law.mean_add]
    rfl

theorem occupation_identity (M : Model H A) (π : Policy H A) (n : ℕ) (d : Law H) :
    d.mean (M.evaluate π n) - d.mean (M.value n) = M.occupationSum π n d := by
  rw [M.occupation_sum_eq_path, ← Law.mean_sub]
  exact congrArg d.mean (funext fun h => (M.performance_difference π M.value n h).symm)

/-- R supplies the restricted menu; M supplies the unrestricted action gaps. -/
def prescribedGap (M R : Model H A) (n : ℕ) (h : H) : ℝ :=
  M.gap n h (R.minimizer n h (M.gap n h))

theorem split_gap (M R : Model H A) (sub : ∀ n h, R.menu n h ⊆ M.menu n h)
    (π : Policy H A) (hp : R.admissible π) (n : ℕ) (h : H) :
    let b := M.prescribedGap R n h
    let e := M.localGap π n h - b
    0 ≤ b ∧ 0 ≤ e ∧ M.localGap π n h = b + e := by
  dsimp only
  have hb : 0 ≤ M.prescribedGap R n h :=
    M.gap_nonneg (sub n h (R.minimizer_spec n h (M.gap n h)).1)
  have he : M.prescribedGap R n h ≤ M.localGap π n h := by
    rw [← (π n h).mean_const (M.prescribedGap R n h)]
    exact (π n h).mean_mono fun a ha =>
      (R.minimizer_spec n h (M.gap n h)).2 a (hp n h a ha)
  exact ⟨hb, sub_nonneg.mpr he, by ring⟩

end
end Harness.Control.Model
