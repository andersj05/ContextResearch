# Decision tools in development

The ongoing goal is practical improvement in coding workflows, measured by
repair quality and complete resource accounting. The earlier native studies
remain frozen. The [fresh source-bundle comparison](../../../research/DECISION_TOOLS_FINDINGS_2026-11-07.md)
passes a selected-cohort quality gate: 15/16 trusted repairs versus reader 13/16,
with 2.08% more reported tokens and 4.46% less agent time. Both extra successes
are TOMLKit tasks. This is a candidate gain, with broader transfer and the quality
term's separate contribution still unestablished. The probe planner remains a
separately checked finite-model tool without measured native efficacy.

## Full root source with selected support

```powershell
python scripts/decision_context.py map --root PATH --query "function name"
python scripts/decision_context.py read SYMBOL --root PATH --question "behavior to inspect" --detail full
```

The requested definitions stay complete whenever they and their bindings fit.
The controller still chooses exact views of supporting callers, callees and
public tests. Thus `full` no longer bypasses the optimizer. Oversized roots
receive a labeled bounded fallback with continuation. `--support none` remains
an explicit escape, and is recorded separately from normal selection.

The frozen v2 source library is imported unchanged. Its evidence-loss and
estimated future-reading proxies remain uncalibrated. An 80-state beam searches
the support menu under the actual serialized byte cap; this is not unrestricted
optimal tool construction. `--mode reader` preserves the old reader's exact
packet; `--mode cost` removes the evidence penalty with the same new menu.
Normal standalone use is stateless. A study installation may enable declared
helper-range telemetry; it does not observe ordinary reads or model retention.

## Decision-sensitive probe planning

```powershell
python scripts/plan_code_probes.py experiments/dependency_memory/decision_tools/examples/complementary_contracts.json --depth 2
```

Supply explicit hypotheses, prior masses, candidate repair losses, deterministic
outcome predictions for each available observation, and observation costs in
the same declared loss units. The tool minimizes expected final decision loss
plus probe cost, including the option to stop. It reports information gain
separately: learning an irrelevant detail can reduce entropy without improving
the repair decision. Up to eight observation steps can capture complementary
evidence that a one-step rule misses.

The example is constructed: caller and callee units can each be seconds or
milliseconds, and a repair depends on their compatibility. It does not supply
calibrated probabilities about an actual codebase. After a real observation,
pass a JSON object mapping probe IDs to outcome labels via `--observations`.
An outcome absent from the supplied model fails explicitly; the tool never
silently treats it as proof of a hypothesis.

This planner executes no probes, invokes no model and infers no probabilities.
Any coding comparison must charge the agent's model-building work, planning
time and actual subsequent observations. Required validation remains required,
even when this deliberately limited decision model recommends stopping.

## Verification and next gates

Focused checks cover 13 source-reader invariants and 12 probe-planner
tests. An independent evaluator executes exported policies in each authored
world, and exhaustive tree enumeration checks 20 additional tiny models within
one test. These are engineering and mathematical checks, not model trials.

[Development protocol](PROTOCOL.md) separates old-task source diagnostics,
native exposure checks and a future frozen fresh-task comparison. The separate
[native exposure protocol](NATIVE_EXPOSURE_PROTOCOL.md) allocates two authored
episodes, not an efficacy comparison. Ten runner checks pass in addition to the
25 tool checks. The full core suite and runner allocation together cover all
1,293 current test IDs: 1,279 pass and 14 skip; all 259 scientific validation
categories pass. Both [authored native exposures](../results/decision_tools_exposure_2026-11-06/README.md)
complete and pass independent patch replay; neither is an efficacy comparison.
The [fresh comparison protocol](FRESH_PROTOCOL.md) freezes the controller before
new task intake. The
[development record](../results/decision_tools_development_2026-11-06/README.md)
will retain diagnostic failures and revisions instead of replacing old studies.
