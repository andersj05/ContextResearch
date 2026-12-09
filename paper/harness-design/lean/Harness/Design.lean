import Harness.Architecture
import Harness.Control
import Mathlib.Topology.Instances.Real.Lemmas

namespace Harness.Architecture
open Harness.Control Filter
open scoped BigOperators Topology

/-- Joint existence over actual admissible randomized controllers. The finite
installation type may be the powerset of the module library. A model per
installation specifies its feasible interventions and controlled responses. -/
theorem optimal_installed_controller {I H A : Type*} [Fintype I] [Nonempty I]
    [Fintype H] [Fintype A] (M : I → Model H A) (d : Law H)
    (fee : I → ℝ) (N T : ℕ) :
    ∃ i₀ : I, (M i₀).admissible (M i₀).greedy ∧
      (∀ i (π : Fin N → Policy H A), (∀ t, (M i).admissible (π t)) →
        fee i₀ + N * d.mean ((M i₀).evaluate (M i₀).greedy T) ≤
          fee i + ∑ t, d.mean ((M i).evaluate (π t) T)) := by
  let v := fun i => d.mean ((M i).value T)
  obtain ⟨i₀, hb⟩ := exists_best_installation (fun i => fee i + N * v i)
  refine ⟨i₀, (M i₀).greedy_admissible, ?_⟩
  intro i π hπ
  rw [(M i₀).greedy_attains]
  apply (hb i).trans
  apply add_le_add_left
  have h (t : Fin N) : v i ≤ d.mean ((M i).evaluate (π t) T) :=
    d.mean_mono fun h _ => (M i).lower_le_evaluate (hπ t) (M i).value_lower T h
  simpa using Finset.sum_le_sum (s := Finset.univ) (fun t _ => h t)

/-- The eventual simplicity statement is for a fixed workload. A positive
lower bound on every nonempty installation price is essential. -/
theorem eventually_core {I : Type*} (core full : I) (fee : I → ℝ)
    (v : ℕ → I → ℝ) (N : ℕ) (free : fee core = 0)
    (least : ∀ k i, v k full ≤ v k i) (price : ℝ) (pos : 0 < price)
    (floor : ∀ i, i ≠ core → price ≤ fee i)
    (closes : Tendsto (fun k => v k core - v k full) atTop (𝓝 0)) :
    ∀ᶠ k in atTop, ∀ i, i ≠ core → fee core + N*v k core < fee i + N*v k i := by
  have hlim : Tendsto (fun k => (N:ℝ)*(v k core-v k full)) atTop (𝓝 0) := by
    simpa using closes.const_mul (N : ℝ)
  filter_upwards [hlim.eventually_lt_const pos] with k hk
  exact core_strict_of_full_gap core full fee (v k) N free (least k) price floor hk

end Harness.Architecture
