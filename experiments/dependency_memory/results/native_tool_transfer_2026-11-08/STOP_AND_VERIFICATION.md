# Frozen stop and verification of admitted evidence

November 8, 2026. Written after the 25th admission's timeout and before the
stopped-allocation audit and independent replays. At 08:25:13 UTC,
`c3--r1--cost` reaches the original 600-second native limit without a terminal
usage event. Its saved patch has 524 passing cases, two failures and 16 skips;
the two instrumentation checks still fail. The original collector stops new
admissions. Do not rerun that identity, resume the allocation, change its limit
or infer missing usage from output size.

Close all 64 frozen identities explicitly: 24 known completions, one timeout
without terminal usage, and 39 never admitted. The 25 saved patches contain
23 passing and two failing repairs. All 19 helper-enabled admissions have zero
saved helper receipts. This is an incomplete availability comparison. It cannot
pass the frozen complete-cost gate or establish a gain for the source optimizer.
Unadmitted identities are neither failures nor free observations. Do not replace
the intended comparison with a favorable completed subset.

The separate `stopped.py` verifier is added after this stop. It must bind the
closure, retain the original 227 frozen inputs and the earlier export
continuation, check prompt/admission/helper identities and independently parse
terminal usage. Verify exact before-images against original archives, retain
every failed test and report literal helper-command markers only as a supplemental
diagnostic. The original final auditor assumes all 64 identities; this scoped
verification must not claim that condition was met.

Replay every one of the 25 admitted patches with the unchanged trusted grader,
fresh original source and production changes alone. Reuse completed replay
receipts; never rerun a model. Compare individual case names/statuses as well as
aggregate outcomes. Stop and inspect any disagreement, retaining both attempts.
The expected missing usage remains missing even if every patch replay matches.

Check the new closure classification before freezing its source: distinguish
timeouts and unadmitted slots, reject extra results/admissions and refuse a
purported known completion without usage. Then save the frozen original analysis
without relaxing its gate. Full repository checks follow the independent replay;
new MCP isolation and efficacy work stay separate from this closed allocation.
