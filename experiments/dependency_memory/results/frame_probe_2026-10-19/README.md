# Strict-versus-weak derivation probe — prepared

This separate 48-task development probe follows the negative natural-failure
ablation. It uses **authored counterfactual failed records**, not sampled LLM
initial mistakes. The [protocol](../../inspectable_explanation/PROTOCOL_FRAME_PROBE.md)
and [manifest](manifest.json) freeze every fresh task, incorrect multiset count,
correct/incorrect partial derivation and four-arm order before collection.

All four arms preserve the complete task. Correct-frame and wrong-frame share
the same incorrect final number and differ in the transformed-coordinate
inequality and whether repeated values are permitted. Answer-only and removal
are controls. Neither derivation states the correct final count. Every wrong
record number is verified unequal to the true answer.

The fixed ceiling is 192 model requests, eight workers, GPT-5.6 Luna low via
the existing subscription. No retries or outcome-dependent extension. Primary
contrast is correct-frame minus wrong-frame, with >=40 complete pairs, >=20
points benefit, conservative exact p <= .05 and positive missing-score lower
bound required for a scoped candidate effect. Secondary contrasts are
descriptive. Authored context responses do not establish a practical gain on
naturally generated failures, a general policy, native compaction or novelty.

Pre-live checks compare strict enumeration with the existing true-answer DP,
and weak enumeration with an independent repetition-permitted DP. Two focused
invariant tests pass, including all 192 synthetic fixture dispositions. These
fixtures are not model observations. Fresh preflight passes six loopback probes.
Live responses have not yet been reported in this prepared checkpoint.
