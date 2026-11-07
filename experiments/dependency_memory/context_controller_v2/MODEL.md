# Declared proxy model and limits

This controller selects source observations, not repairs. It does not know the
true repair, hidden tests, semantic equivalence class or probability of success.
Its quality term is a conservative engineering preference for retaining visible
behavior evidence. End-to-end grading tests whether that preference is useful.

Each AST statement or control/header range forms a witness. Base weights are
interface 3, conditional/loop header 4, exception header 5, state update 3,
return/raise 5, assertion 6, other statement 1 and docstring 0.15. Up to two
task-term matches multiply a weight by `1 + 0.8 * matches`. All witness lines
must be present in a selected view or a recorded unchanged earlier helper view
to count as covered. Comments are not separately weighted; exact source ranges
can include them. These choices are uncalibrated and omit many semantic hazards.

The weighted covered fraction is c_j. Requested definitions have priority 1.5;
direct callees start at 0.65, callers at 0.5, and public-test candidates at 0.8
for a static path or 0.5 for a text match. Name/doc task overlap adds up to 0.36,
capped at 1.2 for support. Candidate quotas are initially four callees, two
callers and two tests; unused capacity can be filled by the remaining ranked
candidates, up to eight total. Static resolution and test matching are incomplete.

The omitted-evidence score is

`Q = sum_j priority_j * (1 - c_j) + sum_(root,j) 0.3 * priority_j * (1 - min(c_root,c_j))`.

The second term encodes complementary interface evidence. It is not an estimated
regression probability. Estimated later reading is

`F = sum_j min(0.95, priority_j/2) * (1-c_j) * (350 + full_source_bytes_j)`.

The heuristic objective is `actual_serialized_packet_bytes + F + 1800*Q`.
The common current round-trip term is omitted because it cannot change a choice.
The `cost` diagnostic sets the quality multiplier to zero. Byte equivalents
cannot be interpreted as provider tokens, seconds or dollars. Runtime overhead,
later shell batches, attention burden, wrong repairs and model reasoning are not
fully represented. The complete coding experiment measures those consequences.

An 80-state deterministic beam evaluates feasible combinations in component
order. The full serialized packet must fit the requested allowance, with no
truncation of a chosen exact slice. The beam is approximate; there is no global
optimality claim. If even mandatory headers/contracts cannot fit, the original
bounded reader supplies a visible fallback with continuation support. Explicit
full requests also remain byte-bounded and can require continuation.

Each view is a union of source intervals. Nearby intervals within two lines
merge using original text; overlapping returned ranges are deduplicated. The
signature contains the declaration; outline includes up to sixteen prioritized
control/interface/short-outcome witnesses; focus adds twelve prioritized
witnesses; full contains the whole definition. Duplicate views collapse. All
omissions remain recoverable from the current repository.

The state channel records file hashes and emitted intervals, not source bodies.
It includes only helper output, never ordinary reads. A changed file invalidates
all its recorded ranges. Assuming a previous helper response remains useful is
a modeling assumption, not evidence about inaccessible model-side memory. The
agent can inspect this metadata and its availability is declared in both arms.

This is a combined change in views, serialization, selection objective and
helper-history use. The live reader comparison estimates that complete package's
development performance. Offline cost-mode ablations do not separate causal
effects on coding outcomes. Decision-theoretic relevance is a hypothesis being
tested, not a new theorem or established optimal tool design.
