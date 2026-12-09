import Harness.InformationExpert
import Mathlib.Analysis.Convex.Jensen
import Mathlib.Analysis.Convex.StdSimplex
import Mathlib.Algebra.BigOperators.Field
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.NormNum

/-! Finite signals are distributions of posterior beliefs. A refinement splits each
coarse report independently. All vectors live on the support of the original prior.
Zero-mass reports are allowed and never contribute to mean gain. -/

namespace Harness.Information

open scoped BigOperators

variable {Θ : Type*} [Fintype Θ]

structure Signal (Θ : Type*) [Fintype Θ] where
  n : ℕ
  weight : Fin n → ℝ
  weight_mem : weight ∈ stdSimplex ℝ (Fin n)
  point : Fin n → Θ → ℝ
  point_mem : ∀ i, point i ∈ stdSimplex ℝ Θ

namespace Signal

noncomputable def bary (s : Signal Θ) : Θ → ℝ := ∑ i, s.weight i • s.point i

noncomputable def gain (s : Signal Θ) (g : (Θ → ℝ) → ℝ) : ℝ :=
  ∑ i, s.weight i * g (s.point i)

lemma bary_apply (s : Signal Θ) (θ : Θ) : s.bary θ = ∑ i, s.weight i * s.point i θ := by
  simp [bary, Finset.sum_apply, smul_eq_mul]

section Realization

/-- The probability of label i given a state of positive mass. -/
noncomputable def channel (s : Signal Θ) (θ : Θ) (i : Fin s.n) : ℝ :=
  s.weight i * s.point i θ / s.bary θ

theorem channel_is_distribution (s : Signal Θ) (θ : Θ) (h : 0 < s.bary θ) :
    (s.channel θ) ∈ stdSimplex ℝ (Fin s.n) := by
  refine ⟨fun i => div_nonneg (mul_nonneg (s.weight_mem.1 i) ((s.point_mem i).1 θ)) h.le, ?_⟩
  simp only [channel, ← Finset.sum_div, ← bary_apply, div_self h.ne']

theorem channel_realizes_joint (s : Signal Θ) (θ : Θ) (h : 0 < s.bary θ) (i : Fin s.n) :
    s.bary θ * s.channel θ i = s.weight i * s.point i θ := by
  unfold channel
  field_simp [h.ne']

end Realization

noncomputable def single (p : Θ → ℝ) (hp : p ∈ stdSimplex ℝ Θ) : Signal Θ where
  n := 1
  weight := fun _ => 1
  weight_mem := ⟨fun _ => zero_le_one, by simp⟩
  point := fun _ => p
  point_mem := fun _ => hp

@[simp] theorem single_bary (p : Θ → ℝ) (hp : p ∈ stdSimplex ℝ Θ) :
    (single p hp).bary = p := by simp [bary, single]

@[simp] theorem single_gain (p : Θ → ℝ) (hp : p ∈ stdSimplex ℝ Θ) (g) :
    (single p hp).gain g = g p := by simp [gain, single]

noncomputable def binary (a b : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hab : a+b=1)
    (p r : Θ → ℝ) (hp : p ∈ stdSimplex ℝ Θ) (hr : r ∈ stdSimplex ℝ Θ) : Signal Θ where
  n := 2
  weight := ![a,b]
  weight_mem := ⟨by intro i; fin_cases i <;> assumption, by simpa [Fin.sum_univ_two]⟩
  point := ![p,r]
  point_mem := by intro i; fin_cases i <;> assumption

@[simp] theorem binary_bary (a b : ℝ) (ha hb hab) (p r : Θ → ℝ) (hp hr) :
    (binary a b ha hb hab p r hp hr).bary = a • p + b • r := by
  simp [binary, bary, Fin.sum_univ_two]

@[simp] theorem binary_gain (a b : ℝ) (ha hb hab) (p r : Θ → ℝ) (hp hr) (g) :
    (binary a b ha hb hab p r hp hr).gain g = a * g p + b * g r := by
  simp [binary, gain, Fin.sum_univ_two]

end Signal

/-- Aggregate monotonicity for every coarse experiment with this prior and every
Bayes-plausible family of conditional refinements. -/
def MonotoneAt (μ : Θ → ℝ) (g : (Θ → ℝ) → ℝ) : Prop :=
  ∀ (s : Signal Θ), s.bary = μ → ∀ (fine : Fin s.n → Signal Θ),
    (∀ i, (fine i).bary = s.point i) →
    s.gain g ≤ ∑ i, s.weight i * (fine i).gain g

/-- Embed any belief on the support as a positive-mass coarse posterior. -/
theorem embed_posterior [Nonempty Θ] (μ p : Θ → ℝ)
    (hμ : μ ∈ stdSimplex ℝ Θ) (hpos : ∀ θ, 0 < μ θ) (hp : p ∈ stdSimplex ℝ Θ) :
    ∃ (a : ℝ) (r : Θ → ℝ), 0 < a ∧ a < 1 ∧ r ∈ stdSimplex ℝ Θ ∧
      a • p + (1-a) • r = μ := by
  let a := minimum μ / 2
  have amin : 0 < minimum μ := hpos (minimizer μ)
  have amx : minimum μ ≤ 1 := (mem_Icc_of_mem_stdSimplex hμ (minimizer μ)).2
  have ha : 0 < a := by dsimp [a]; linarith
  have ha' : a < 1 := by dsimp [a]; linarith
  have hden : 0 < 1-a := by linarith
  let r := fun θ => (μ θ - a * p θ) / (1-a)
  refine ⟨a,r,ha,ha',⟨?_,?_⟩,?_⟩
  · intro θ
    apply div_nonneg _ hden.le
    have h₁ := mul_le_mul_of_nonneg_left (mem_Icc_of_mem_stdSimplex hp θ).2 ha.le
    have h₂ := minimum_le μ θ
    dsimp [a] at *
    linarith
  · simp only [r, ← Finset.sum_div, Finset.sum_sub_distrib, ← Finset.mul_sum, hμ.2, hp.2,
      mul_one, div_self hden.ne']
  · funext θ
    change a * p θ + (1-a) * ((μ θ - a * p θ) / (1-a)) = μ θ
    field_simp [hden.ne']
    ring

/-- The fixed-prior comparative-value theorem. Positive prior masses mean Θ is
the support face. Both directions quantify over all finite posterior experiments. -/
theorem refinement_iff_convex [Nonempty Θ] (μ : Θ → ℝ) (hμ : μ ∈ stdSimplex ℝ Θ)
    (hpos : ∀ θ, 0 < μ θ) (g : (Θ → ℝ) → ℝ) :
    MonotoneAt μ g ↔ ConvexOn ℝ (stdSimplex ℝ Θ) g := by
  constructor
  · intro hall
    refine ⟨convex_stdSimplex _ _, ?_⟩
    intro p hp q hq a b ha hb hab
    let split := Signal.binary a b ha hb hab p q hp hq
    let mid := a • p + b • q
    have hm : mid ∈ stdSimplex ℝ Θ := convex_stdSimplex _ _ hp hq ha hb hab
    obtain ⟨c,r,hc,hc',hr,hmix⟩ := embed_posterior μ mid hμ hpos hm
    let coarse := Signal.binary c (1-c) hc.le (by linarith) (by ring) mid r hm hr
    let rest := Signal.single r hr
    let rows : Fin 2 → Signal Θ := ![split, rest]
    have prior : coarse.bary = μ := by simpa [coarse] using hmix
    have hrows : ∀ i : Fin 2, (rows i).bary = coarse.point i := by
      intro i
      fin_cases i
      · exact Signal.binary_bary a b ha hb hab p q hp hq
      · exact Signal.single_bary r hr
    have h := hall coarse prior rows hrows
    change coarse.gain g ≤ ∑ i : Fin 2, coarse.weight i * (rows i).gain g at h
    simp only [coarse, Signal.binary_gain, Fin.sum_univ_two] at h
    change c * g mid + (1-c) * g r ≤ c * split.gain g + (1-c) * rest.gain g at h
    rw [show rest.gain g = g r from Signal.single_gain r hr g] at h
    simpa [mid, split, smul_eq_mul] using
      (le_of_mul_le_mul_left (le_of_add_le_add_right h) hc :
        g mid ≤ split.gain g)
  · intro hg s _ fine hrows
    apply Finset.sum_le_sum
    intro i _
    apply mul_le_mul_of_nonneg_left _ (s.weight_mem.1 i)
    rw [← hrows i]
    exact hg.map_sum_le (fun j _ => (fine i).weight_mem.1 j) (fine i).weight_mem.2
      (fun j _ => (fine i).point_mem j)

end Harness.Information
