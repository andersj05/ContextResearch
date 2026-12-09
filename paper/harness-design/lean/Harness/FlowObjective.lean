import Harness.Architecture
import Harness.Control

/-! The forward linear program and the backward policy recursion, Section 3.
`t` counts elapsed stages, `n` counts remaining stages. All flow constraints
are imposed only at decision times strictly before the horizon. -/
namespace Harness.Architecture

noncomputable section
open scoped BigOperators
variable {H A M : Type*} [Fintype H] [Fintype A] [DecidableEq A] [DecidableEq M]

structure AdmissibleRows (T : ℕ) (I : Finset M) (required : ℕ → H → A → Finset M)
    (π : ℕ → H → A → ℝ) : Prop where
  nonneg : ∀ t < T, ∀ h a, 0 ≤ π t h a
  total : ∀ t < T, ∀ h, ∑ a, π t h a = 1
  permitted : ∀ t < T, ∀ h a, ¬required t h a ⊆ I → π t h a = 0

structure BinaryFlow (T : ℕ) (I : Finset M) (required : ℕ → H → A → Finset M)
    (initial : H → ℝ) (K : ℕ → H → A → H → ℝ)
    (d : ℕ → H → ℝ) (x : ℕ → H → A → ℝ) : Prop where
  start : d 0 = initial
  nonneg : ∀ t < T, ∀ h a, 0 ≤ x t h a
  row : ∀ t < T, ∀ h, ∑ a, x t h a = d t h
  forward : ∀ t < T, ∀ h', d (t+1) h' = ∑ h, ∑ a, x t h a * K t h a h'
  binary : ∀ t < T, ∀ h a j, j ∈ required t h a → x t h a ≤ if j ∈ I then 1 else 0

def jointMass (initial : H → ℝ) (K : ℕ → H → A → H → ℝ) (π : ℕ → H → A → ℝ)
    (t : ℕ) (h : H) (a : A) := occupancy initial K π t h * π t h a

omit [DecidableEq A] in
theorem policy_to_binary_flow {T : ℕ} {I : Finset M} {required : ℕ → H → A → Finset M}
    {initial : H → ℝ} {K : ℕ → H → A → H → ℝ} {π : ℕ → H → A → ℝ}
    (initPos : ∀ h, 0 ≤ initial h) (initTotal : ∑ h, initial h = 1)
    (kPos : ∀ t h a h', 0 ≤ K t h a h') (kTotal : ∀ t h a, ∑ h', K t h a h' = 1)
    (hp : AdmissibleRows T I required π) :
    BinaryFlow T I required initial K (occupancy initial K π) (jointMass initial K π) := by
  classical
  have dist (t : ℕ) (ht : t ≤ T) :
      (∀ h, 0 ≤ occupancy initial K π t h) ∧ ∑ h, occupancy initial K π t h = 1 := by
    induction t with
    | zero => exact ⟨initPos, initTotal⟩
    | succ t ih =>
      have lt : t < T := by omega
      obtain ⟨pos, tot⟩ := ih (by omega)
      constructor
      · intro j
        exact Finset.sum_nonneg fun h _ => Finset.sum_nonneg fun a _ =>
          mul_nonneg (mul_nonneg (pos h) (hp.nonneg t lt h a)) (kPos t h a j)
      · simp only [occupancy]
        rw [Finset.sum_comm]
        calc
          _ = ∑ h, occupancy initial K π t h := by
            apply Finset.sum_congr rfl
            intro h _
            rw [Finset.sum_comm]
            simp only [← Finset.mul_sum, kTotal, mul_one, hp.total t lt]
          _ = 1 := tot
  refine ⟨rfl, ?_, ?_, fun _ _ _ => rfl, ?_⟩
  · intro t ht h a
    exact mul_nonneg ((dist t ht.le).1 h) (hp.nonneg t ht h a)
  · intro t ht h
    simp only [jointMass, ← Finset.mul_sum, hp.total t ht, mul_one]
  · intro t ht h a
    obtain ⟨pos, tot⟩ := dist t ht.le
    have h₁ : occupancy initial K π t h ≤ 1 :=
      tot ▸ Finset.single_le_sum (f := occupancy initial K π t) (fun j _ => pos j) (Finset.mem_univ h)
    have h₂ : π t h a ≤ 1 := (hp.total t ht h) ▸
      Finset.single_le_sum (f := π t h) (fun b _ => hp.nonneg t ht h b) (Finset.mem_univ a)
    apply (binary_feasibility I (required t h a) _ (mul_nonneg (pos h) (hp.nonneg t ht h a)) _).mpr
    · intro bad
      simp [hp.permitted t ht h a bad]
    · exact (mul_le_of_le_one_right (pos h) h₂).trans h₁

/-- Expected remaining loss conditional on the current history. -/
def backward (K : ℕ → H → A → H → ℝ) (π c : ℕ → H → A → ℝ) (L : H → ℝ)
    (t n : ℕ) : H → ℝ :=
  match n with
  | 0 => L
  | k+1 => fun h => ∑ a, π t h a *
      (c t h a + ∑ j, K t h a j * backward K π c L (t+1) k j)

def linearObjective (T : ℕ) (c : ℕ → H → A → ℝ) (L : H → ℝ)
    (d : ℕ → H → ℝ) (x : ℕ → H → A → ℝ) :=
  (∑ t ∈ Finset.range T, ∑ h, ∑ a, x t h a * c t h a) + ∑ h, d T h * L h

omit [DecidableEq A] in
private theorem next_pairing (initial : H → ℝ) (K : ℕ → H → A → H → ℝ)
    (π : ℕ → H → A → ℝ) (t : ℕ) (v : H → ℝ) :
    (∑ j, occupancy initial K π (t+1) j * v j) =
      ∑ h, ∑ a, jointMass initial K π t h a * ∑ j, K t h a j * v j := by
  simp only [occupancy, jointMass, Finset.sum_mul, Finset.mul_sum]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro h _
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro a _
  apply Finset.sum_congr rfl
  intro j _
  ring

omit [DecidableEq A] in
theorem objective_eq_backward (T : ℕ) (initial : H → ℝ) (K : ℕ → H → A → H → ℝ)
    (π c : ℕ → H → A → ℝ) (L : H → ℝ) :
    linearObjective T c L (occupancy initial K π) (jointMass initial K π) =
      ∑ h, initial h * backward K π c L 0 T h := by
  classical
  let d := occupancy initial K π
  let x := jointMass initial K π
  let w := fun t => backward K π c L t (T-t)
  have step (t : ℕ) (ht : t < T) :
      (∑ h, d t h * w t h) =
        (∑ h, ∑ a, x t h a * c t h a) + ∑ j, d (t+1) j * w (t+1) j := by
    rw [next_pairing initial K π t (w (t+1)), ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro h _
    have en : T-t = (T-(t+1))+1 := by omega
    simp only [w, en, backward, Finset.mul_sum, ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro a _
    dsimp [d, x, jointMass]
    simp only [mul_add, Finset.mul_sum, ← mul_assoc]
  have prefixEq (t : ℕ) (ht : t ≤ T) :
      (∑ s ∈ Finset.range t, ∑ h, ∑ a, x s h a * c s h a) + ∑ h, d t h * w t h =
        ∑ h, initial h * backward K π c L 0 T h := by
    induction t with
    | zero => simp [d, w, occupancy]
    | succ t ih =>
      rw [Finset.sum_range_succ, add_assoc, ← step t (by omega)]
      exact ih (by omega)
  simpa only [d, x, w, Nat.sub_self, backward, linearObjective] using prefixEq T (le_refl T)

omit [DecidableEq A] in
private theorem objective_congr (T : ℕ) (c : ℕ → H → A → ℝ) (L : H → ℝ)
    {d e : ℕ → H → ℝ} {x y : ℕ → H → A → ℝ}
    (dd : ∀ t ≤ T, d t = e t) (xx : ∀ t < T, ∀ h a, x t h a = y t h a) :
    linearObjective T c L d x = linearObjective T c L e y := by
  unfold linearObjective
  rw [dd T (le_refl T)]
  congr 1
  apply Finset.sum_congr rfl
  intro t ht
  simp only [xx t (Finset.mem_range.mp ht)]

/-- Equality of attainable cost sets for the installed controller and the
binary-constrained flow. Finite installation choice and the common affine
map z ↦ fee + N z therefore give the same optimization in either form. -/
theorem flow_policy_cost_iff (T : ℕ) (I : Finset M) (required : ℕ → H → A → Finset M)
    (initial : H → ℝ) (K : ℕ → H → A → H → ℝ) (c : ℕ → H → A → ℝ) (L : H → ℝ)
    (initPos : ∀ h, 0 ≤ initial h) (initTotal : ∑ h, initial h = 1)
    (kPos : ∀ t h a h', 0 ≤ K t h a h') (kTotal : ∀ t h a, ∑ h', K t h a h' = 1)
    (fallback : ℕ → H → A) (ok : ∀ t h, required t h (fallback t h) ⊆ I) (z : ℝ) :
    (∃ d x, BinaryFlow T I required initial K d x ∧ linearObjective T c L d x = z) ↔
      ∃ π, AdmissibleRows T I required π ∧ (∑ h, initial h * backward K π c L 0 T h) = z := by
  constructor
  · rintro ⟨d, x, f, hz⟩
    have support t (ht : t < T) h a (bad : ¬ required t h a ⊆ I) : x t h a = 0 := by
      obtain ⟨j, hj, hi⟩ := Finset.not_subset.mp bad
      exact le_antisymm (by simpa [hi] using f.binary t ht h a j hj) (f.nonneg t ht h a)
    obtain ⟨π, pos, rows, perm, d_eq, x_eq⟩ :=
      realize_flow initial K (fun t h a => required t h a ⊆ I) fallback ok d x T
        f.start f.nonneg f.row support f.forward
    refine ⟨π, ⟨pos, rows, perm⟩, ?_⟩
    rw [← objective_eq_backward T initial K π c L]
    exact (objective_congr T c L d_eq x_eq).trans hz
  · rintro ⟨π, hπ, hz⟩
    exact ⟨_, _, policy_to_binary_flow initPos initTotal kPos kTotal hπ,
      (objective_eq_backward T initial K π c L).trans hz⟩

/-- Also optimize over the installed module set. This equality of attainable
totals is stronger than equality of the two minima. -/
theorem joint_cost_set_iff (T N : ℕ) (fee : Finset M → ℝ) (required : ℕ → H → A → Finset M)
    (initial : H → ℝ) (K : ℕ → H → A → H → ℝ) (c : ℕ → H → A → ℝ) (L : H → ℝ)
    (initPos : ∀ h, 0 ≤ initial h) (initTotal : ∑ h, initial h = 1)
    (kPos : ∀ t h a h', 0 ≤ K t h a h') (kTotal : ∀ t h a, ∑ h', K t h a h' = 1)
    (fallback : ℕ → H → A) (core : ∀ t h, required t h (fallback t h) = ∅) (z : ℝ) :
    (∃ I d x, BinaryFlow T I required initial K d x ∧ fee I + N * linearObjective T c L d x = z) ↔
      ∃ I π, AdmissibleRows T I required π ∧
        fee I + N * (∑ h, initial h * backward K π c L 0 T h) = z := by
  have eqv I v := flow_policy_cost_iff T I required initial K c L initPos initTotal kPos kTotal
    fallback (fun t h => by simp [core t h]) v
  constructor
  · rintro ⟨I, d, x, f, hz⟩
    obtain ⟨π, p, hp⟩ := (eqv I _).mp ⟨d, x, f, rfl⟩
    exact ⟨I, π, p, by rw [hp]; exact hz⟩
  · rintro ⟨I, π, p, hz⟩
    obtain ⟨d, x, f, hf⟩ := (eqv I _).mpr ⟨π, p, rfl⟩
    exact ⟨I, d, x, f, by rw [hf]; exact hz⟩

omit [DecidableEq A] in
/-- The chronological recursion is the policy evaluation from Theorem 1
after translating elapsed stages to decisions remaining. -/
theorem backward_agrees_with_control (model : Harness.Control.Model H A)
    (π : Harness.Control.Policy H A) (T t n : ℕ) (clock : t+n=T) :
    backward (fun u h a j => (model.kernel (T-(u+1)) h a).mass j)
      (fun u h a => (π (T-(u+1)) h).mass a) (fun u => model.cost (T-(u+1)))
      model.terminal t n = model.evaluate π n := by
  induction n generalizing t with
  | zero => rfl
  | succ n ih =>
    have index : T-(t+1) = n := by omega
    have rest := ih (t+1) (by omega)
    funext h
    simp only [backward, rest, index, Harness.Control.Model.evaluate,
      Harness.Control.Model.step, Harness.Control.Law.mean]

end
end Harness.Architecture
