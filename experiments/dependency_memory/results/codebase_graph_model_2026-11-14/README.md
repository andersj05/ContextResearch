# Finite codebase graph semantics verification

November 14, 2026. The [fixed protocol](../../codebase_graph_model/PROTOCOL.md)
and [reference implementation](../../codebase_graph_model/README.md) check a
restricted executable part of the [central model](../../../../research/CODEBASE_MODEL_DRAFT_0_3_2026-11-14.md).

The [saved verification](verification.json) passes:

- 30 ordered incidence-tuple cases, retaining duplicate evidence identities;
- 256 nested relation triples and 768 positive path-query bound checks;
- 2,304 comparisons with a separate complete-assignment evaluator;
- 32,768 coarse-path configurations checked against complete fine sequences.

The focused unittest run additionally passes 15 tests, including malformed
facts/incidences, n-ary association loss, incompatible worlds, correlated
certainty lost by relation bounds, nonmonotone absence and Boolean lineage.
The saved exhaustive report binds the protocol, model, checker and test code.

These counts are constructed finite configurations, not independent trials or
real-code measurements. The independent formulations are implemented within
this project; there is no external proof certification. No source extractor,
runtime program behavior, agent performance, empirical scaling or monetary
saving is verified. Full repository integration checks are recorded separately.

See the [integration validation record](VALIDATION.md) for repository-wide
checks and the retained dashboard environment recheck.
