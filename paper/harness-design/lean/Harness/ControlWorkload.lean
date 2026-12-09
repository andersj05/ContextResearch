import Harness.Control
import Mathlib.Tactic.Ring

/-! Repeated jobs with observable information between jobs. Under reset,
the conditional expected cost of a newly selected policy is its one-job
cost under the common initial law and controlled kernels. The next public
history may depend on both the previous history and the selected policy. -/
namespace Harness.Control.Model
noncomputable section

variable {H A P : Type*} [Fintype H] [Fintype A] [Fintype P]

/-- A workload controller selects a complete, possibly randomized one-job
policy as a function of the public history. The countdown also identifies
the job index for a fixed workload length. -/
abbrev Scheduler (P H A : Type*) [Fintype A] := ℕ → P → Policy H A

def workload (M : Model H A) (initial : Law H) (horizon : ℕ)
    (next : ℕ → P → Policy H A → Law P) (select : Scheduler P H A) : ℕ → P → ℝ
  | 0 => fun _ => 0
  | n+1 => fun history =>
    let π := select n history
    initial.mean (M.evaluate π horizon) +
      (next n history π).mean (workload M initial horizon next select n)

theorem adaptive_workload_lower (M : Model H A) (initial : Law H) (horizon : ℕ)
    (next : ℕ → P → Policy H A → Law P) (select : Scheduler P H A)
    (legal : ∀ n history, M.admissible (select n history))
    (jobs : ℕ) (history : P) :
    jobs * initial.mean (M.value horizon) ≤ M.workload initial horizon next select jobs history := by
  induction jobs generalizing history with
  | zero => simp [workload]
  | succ n ih =>
    let π := select n history
    have hc : initial.mean (M.value horizon) ≤ initial.mean (M.evaluate π horizon) :=
      initial.mean_mono fun h _ => M.lower_le_evaluate (legal n history) M.value_lower horizon h
    have hf := (next n history π).mean_mono
      (f := fun _ => (n:ℝ) * initial.mean (M.value horizon))
      (fun j _ => ih j)
    rw [Law.mean_const] at hf
    change ((n+1:ℕ):ℝ) * initial.mean (M.value horizon) ≤
      initial.mean (M.evaluate π horizon) +
        (next n history π).mean (M.workload initial horizon next select n)
    rw [Nat.cast_succ, add_mul, one_mul]
    linarith

theorem repeat_greedy_workload (M : Model H A) (initial : Law H) (horizon : ℕ)
    (next : ℕ → P → Policy H A → Law P) (jobs : ℕ) (history : P) :
    M.workload initial horizon next (fun _ _ => M.greedy) jobs history =
      jobs * initial.mean (M.value horizon) := by
  induction jobs generalizing history with
  | zero => simp [workload]
  | succ n ih =>
    change initial.mean (M.evaluate M.greedy horizon) +
      (next n history M.greedy).mean (M.workload initial horizon next (fun _ _ => M.greedy) n) = _
    rw [M.greedy_attains horizon,
      show M.workload initial horizon next (fun _ _ => M.greedy) n =
        fun _ => (n:ℝ) * initial.mean (M.value horizon) from funext ih,
      Law.mean_const, Nat.cast_succ, add_mul, one_mul, add_comm]

/-- Integrating arbitrary pre-workload public information preserves both
the lower bound and its attainment. Such information cannot change the
next job's task law under the stated reset assumption. -/
theorem workload_optimum (M : Model H A) (initial : Law H) (horizon : ℕ)
    (next : ℕ → P → Policy H A → Law P) (before : Law P) (jobs : ℕ) :
    before.mean (M.workload initial horizon next (fun _ _ => M.greedy) jobs) =
      jobs * initial.mean (M.value horizon) ∧
    ∀ select : Scheduler P H A, (∀ n h, M.admissible (select n h)) →
      jobs * initial.mean (M.value horizon) ≤ before.mean (M.workload initial horizon next select jobs) := by
  constructor
  · rw [show M.workload initial horizon next (fun _ _ => M.greedy) jobs =
        fun _ => (jobs:ℝ)*initial.mean (M.value horizon) from
          funext (M.repeat_greedy_workload initial horizon next jobs), Law.mean_const]
  · intro select legal
    rw [← before.mean_const ((jobs:ℝ)*initial.mean (M.value horizon))]
    exact before.mean_mono fun history _ =>
      M.adaptive_workload_lower initial horizon next select legal jobs history

end
end Harness.Control.Model
