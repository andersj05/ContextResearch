# What a receiver can infer from a public prefix policy

The partial-answer comparison counted only the verdicts that its decoder
returned. The encoder always takes the first failing IDs in public dictionary
order. A receiver that knows this choice can also certify every skipped ID
before the last listed one as passing. The earlier field order, cohorts,
failure totals and explicit-decoder scores are already known. Fix this
additional decoder comparison before scoring the implied coordinates.

Use the original two fields with zero padding and the same three archived
cohorts. Compare a plain two-ID prefix with unknown completeness, the same
prefix with completeness encoded in its order, and an explicit flag at one
extra bit. Give each receiver every individual verdict implied by its entire
message preimage on the full Boolean cube. No receiver uses a pre-fix mask.
For an ordered truncated list at least one test after the last listed ID
failed. If there is exactly one such test, its failure is therefore known.

Check the decoder against direct intersections of complete message preimages
on all small cubes through nine coordinates. Report all three cohorts, exact
answers, failing answers, complete patches and the number of wrong answers.
The original decoded outputs remain available. This is a post-hoc stronger
comparison on historical data and uses no additional model or grade.
