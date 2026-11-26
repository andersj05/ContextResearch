# Related-work map for drafting

Angelic Debugging substitutes expression values to localize repair candidates. Nopol applies conditional forcing and collects runtime values to synthesize predicates [@chandra2011angelic; @xuan2017nopol]. QuixBugs supplies the small single-line algorithm defects used here [@lin2017quixbugs]. QuickCheck already encodes correctness as executable properties [@claessen2000quickcheck]. Our comparison measures which proposed checks actually change an agent's next action, the elapsed time of those calls, and whether the resulting patches satisfy the stated properties. The long-established methods set the appropriate novelty boundary.

ROSE ranks related locations by mining earlier change transactions and evaluates whether its suggestions include future edits [@zimmermann2004guide]. Fregnan, Petrulio and Bacchelli distinguish reviewer-triggered changes from other edits across successive Gerrit patch sets [@fregnan2022review]. Our file-opening comparison uses the next edit as a localization outcome and derives the best possible score under the same candidate set and open budget. A match cannot establish that the reviewer requested a change or that an agent could implement it.

These are distinctions to verify and explain, not declarations of novelty. The detailed review is in the September 16 proposal and survey. The focused bibliography records verified titles and authors; outstanding final publication metadata are identified in its notes.

SWE-bench Verified documents overly specific tests, including a warning whose wording an issue did not supply [@swebenchverified2024]. Conidfine retrieves review conversation to disambiguate code refinements [@song2026conidfine]. Nujhat reconstructs multi-round reviews, resets to historical developer snapshots and grades patches by execution [@nujhat2026review]. The present study asks which decision a fresh editor could know at a particular instant, varies the review text while holding the code fixed, and scores each submission under the earlier and later tests. The available sources establish methodological overlap. They do not establish priority for this combination.

DiffTGen generated inputs that distinguish a candidate from the faulty program, evaluated the outputs with an oracle and used new tests to steer subsequent repair [@xin2017difftgen]. Executable counterexamples and patch filtering have direct precedent. The historical-example comparison measures a different information constraint. Its example output must be recoverable at the review cutoff, before the accepted implementation exists.

Ahmed et al. compared LLM patches under generated, hidden and original SWE-bench tests and examined how test-based refinement affects other functionality [@ahmed2026testoverfitting]. Gao separated reaching a check, producing its witness and validating the requested operation in agent repair workflows [@gao2026evidenceinterpretation]. Our temporal comparison adds the reviewer's documented change of requirement to the interpretation of the test result.

SWT-Bench uses issue descriptions to generate regression tests and evaluates
their capacity to filter candidate fixes [@mundler2024swtbench]. Draft 0.5
supplies the requested invocation and measures scoped reuse, abstention and
actual rerun costs. A future issue-to-checklist experiment would need to
charge discovery and evaluate its effect on independently graded repairs.

Draft 0.4's [recovery result](../research/CODEBASE_MODEL_DRAFT_0_4_2026-11-14.md) reduces its probe
ordering to classical independent series-system testing: the prefix-weighted
expected cost and c/(1-p) order are explicitly prior work
[@catay2008sequential]. Adding a fixed-price exact recovery option yields an
elementary cost threshold under a declared evidence contract, not a new general
sequential-testing method. Correlation and individually priced recovery are
separate controls. The [bounded source review](../sources/CODEBASE_RECOVERY_SOURCES_2026-11-14.md)
records the readings and does not claim a complete priority search.

The codebase-tool comparison now includes CPGs and demand analysis
[@yamaguchi2014cpg; @horwitz1995demand], shared graph schemas and agent queries
in CodexGraph [@liu2025codexgraph], entity search/traversal/source retrieval in
LocAgent [@chen2025locagent], structural retrieval in GraphCoder
[@liu2024graphcoder], and incremental dependency-guided editing in CodePlan
[@bairi2023codeplan]. These precedents narrow any systems contribution to a
specific tested evidence/recovery mechanism. History compression has a further
information-state connection [@subramanian2022information]; only that source's
abstract was read, and no approximation theorem is imported.

The [exact-priced group note](../research/EXACT_PRICED_GROUP_CODE_2026-10-02.md)
instantiates the same established ECVQ precedent [@chou1989entropy].
Its contribution is a specific independently checked finite construction
with a small gain and larger public storage/runtime. Exact price rewriting,
tensor minimization, entropy-slack mixing and arithmetic coding are
elementary or established methods. Existing bounded Section III reading
is reused; no new source, review upgrade or generic novelty claim.

The [loss-weighted finite note](../research/LOSS_WEIGHTED_OVERFLOW_2026-10-02.md)
applies established Chernoff reasoning and ECVQ [@chou1989entropy].
Its scoped contribution is a stronger finite certificate and checked public
allocation for the existing delayed-query actors. All 384 failed quantizer
starts remain preserved. Section III pp. 33–35 was read as a bounded primary
comparison; no generic algorithm novelty, full review or global optimality
is claimed.

The [deterministic near-limit code](../research/DETERMINISTIC_NEAR_LIMIT_CODE_2026-10-02.md)
applies established greedy coverage [@nemhauser1978greedy] and excess-distortion
source coding [@polyanskiywu2016coding]. Greedy coding under error-control
families is also explicit prior work [@smieja2015entropy], relevant to the
coordinated-tie approach. Formal polynomial convergence with logarithmic
groups is not generic algorithmic novelty or useful finite convergence.
The local contribution remains the specific delayed-query curve and scoped
consequences; bounded reading and external priority limits stay explicit.

The [coordinated-tie construction](../research/COORDINATED_TIE_CODE_2026-10-02.md)
uses established minimum-entropy weighted set cover [@cardinal2008entropy].
Its scoped compatible-answer reduction and code bounds are local deductions;
greedy approximation and general entropy quantization are prior work.

The [October 2 hard-cap code](../research/HARD_CAP_ENTROPY_CODE_2026-10-02.md)
instantiates established entropy-constrained quantization and time sharing
[@chou1989entropy]. Its specific charged-cap construction and finite bounds
are local deductions; the reading guide records the bounded primary scope.

The [October 2 finite code](../research/FINITE_TRELLIS_CODE_2026-10-02.md)
applies established trellis/Viterbi, bit-window and cyclic-boundary methods
[@marcellinfischer1990tcq; @qtip2024]. Its local evidence is a fixed witness for
the delayed-query loss with a one-bit child before J. General method novelty,
Gaussian weight-quantization performance and hardware speed are not claimed.
The source note and reading guide record the bounded primary reading scopes.

The [October 2 unrestricted curve](../research/UNRESTRICTED_RATE_CURVE_2026-10-02.md)
uses established fixed-length coding and supporting optimization
[@polyanskiywu2016coding], with the existing strategy-alphabet comparison
[@dupuis2004strategies]. Its local candidate contribution is the complete
decoder comparison and particular delayed-query curve. Neither rate-distortion
duality nor polynomial positivity is claimed new; proof and priority review
remain open. The reading guide records the bounded primary rereading.

The [September 22 feedback comparison](../research/FEEDBACK_PRIOR_ART_2026-09-22.md)
adds explicit cumulative-constraint and refinement precedents. Our new execution
adapter is a finite calibration; feedback alone, persistence of old failures and
finite candidate elimination are not novelty claims. The critical-field baseline
matches it in the tested family.

The [subsequent novelty audit](../research/FEEDBACK_NOVELTY_AUDIT_2026-09-22.md)
finds closer architectural precedent in Self-GC [@selfgc2026] and formal-methods
precedent in black-box checking [@meijer2019blackbox]. It explicitly reduces the
finite repair objective to shared accepted strategies and weak coloring of
minimal unsafe groups (C40). This removes a general algorithmic novelty claim;
useful extraction and cost-effective application remain unperformed.

| Work | Connection | Distinction to maintain |
|---|---|---|
| Interprocedural slicing [@horwitz1990slicing] | Established dependency analysis across helper calls | Our limited access-use heuristic is a zero-model baseline, with finite catalog agreement rather than a universal Python soundness proof. |
| Nagle et al. [@nagle2024] | Black-box prompt rate–distortion and query visibility | Our updater cannot reread the original source after the first bottleneck. |
| Equitz and Cover [@equitz1991] | Compatibility of successively refined descriptions | Their classical coding result is not automatically the theorem for this finite shrinking-memory query protocol. |
| Kaspi and Merhav [@kaspi2013] | Causal coding with side information | Timing and encoder/decoder access must match before importing a bound. |
| Nayak [@nayak1999] | Random-access memory lower bounds | The classical entropy argument is an established foundation, not the proposed contribution. |
| DeMem [@demem2026] | Decision-based distortion and memory partitions | The reviewed formal encoder uses H and Q; our first encoding precedes the realized future subset/query. Do not claim DeMem lacks memory theory. |
| HiAgent [@hiagent2025] | Subgoal working memory and subtask summaries | Hierarchical summarization is already an implemented method. |
| MemoBrain [@memobrain2026] | Dependency-aware trajectory memory, folding and flushing | A dependency graph plus completed-subtask folding is not sufficient for a new method claim. |
| The Compaction Cliff [@compactioncliff2026] | Typed retention and exact constraints under assumptions | Constraint pinning and strong structured baselines must be compared fairly. |
| TRACE [@trace2026] | Paired continuations with restored state | Immediate continuation checks may miss a corrupted delayed obligation; inspect verifier scope. |
| The Complexity Trap [@complexitytrap2025] | Observation masking versus summarization | Strong simple baselines can compete; results in its harness are not savings against current Codex. |
| ARC [@arc2026] | Active internal context revision | The reviewed method separates reflection from external action generation. The proposed extension selects actions for their effect on future memory needs. |
| Side-information vending machines [@vending2009] | Actions jointly affect source-coding rate, distortion, and cost | Section II and Theorem 1 statement reviewed. Acquiring information to improve compression is established; our hard record budgets differ from the asymptotic coding setting. |
| Cascade vending machines [@cascadevending2012] | Multistage coding with costed side information | Definitions II-A/III-A and Proposition 1 reviewed. Intermediate encoding from received messages and local side information is close prior art; an exact reduction remains open. |
| Sequential coding for computing [@caching2016] | Cache before requests, followed by request-dependent updates | Section II gives the update encoder both source and request; our updater cannot reread the source. |
| Graph coloring [@graphcoloring] | Functional descriptions and confusability | Our exact branch signature induces a complete multipartite graph; the general graph viewpoint is established. |
| Functional compression [@functionalcoloring2010] | Characteristic graphs, graph powers, and conditional coloring entropy | The reviewed manuscript's definitions cover the signature viewpoint; its asymptotic rate characterization does not directly give our hard state-count and intermediate one-bit restriction. |
| Information-cost direct sum [@jain2003compression] | Information requirements across independent copies, including joint encodings | The information superadditivity step is established. The local work must be identified in the branch-signature and excess-error lemmas. |
| Optimal one-way direct sum [@jain2008directsum] | Linear scaling for classical public-coin one-way relations and indexed-copy problems | Overall-output success and receiver access differ from our average single-query error after replacing the parent by one bit; no exact coefficient or error-gap transfer is established. |
| Fixed-length coding foundations [@polyanskiywu2016coding] | Entropy and rate-distortion achievability | The joint-coding extension applies established coding theorems to branch-decision words; vector-coding gains and entropy versus support-size distinctions are not new principles. |
| Strategy alphabets and dual objectives [@dupuis2004strategies; @polyanskiywu2016coding] | Encode potential responses to side information and certify a supporting rate-distortion objective | These are established methods; the candidate contribution is the particular all-decoder quantitative penalty and exact certificate. |
| Hypergraph functional coding [@basu2022hypergraph] | A cascade codec re-encodes its received message | The checked II-A4/V-B formulation does not include our late block/omission reveal and one-bit replacement before the final coordinate; a timing-preserving reduction remains open. |
| Compaction survey and benchmark proposal [@compactionview2026] | Repeated compaction, query timing, reversibility, and recovery | Broad overlap. Our proposed differentiator is a restricted compatibility result plus an exact, costed timing intervention. Priority is unresolved. |

See the [September 18 positioning note](../research/LITERATURE_POSITIONING_2026-09-18.md) for reviewed sections, information-access distinctions, and the remaining novelty boundary.

Additional leads from the proposal: [query-visibility audit](https://arxiv.org/abs/2607.11942), [online KV compaction](https://arxiv.org/html/2608.00902v1), [MemRefine](https://arxiv.org/html/2606.13177v1), [caching with fallible predictions](https://proceedings.mlr.press/v80/lykouris18a.html), and [approximate information states](https://jmlr.org/papers/v23/20-1165.html).

The [September 19 scaling check](../research/SCALING_LITERATURE_CHECK_2026-09-19.md) records the primary sections reviewed and sharpens the attribution: functional signatures and information direct-sum methods are established [@functionalcoloring2010; @jain2003compression; @jain2008directsum]. Describe the local result as a specific finite delayed-query separation using those methods, with priority of the construction and constants unresolved. The distinctive restriction to preserve in any reduction is that the child forms its one-bit replacement before learning the final coordinate. If the final decoder may retain the parent instead, two raw bits per block already attain error 1/4, so a lower bound for that relaxed access model cannot establish our strict excess.

Outstanding novelty work: determine whether prior results imply the particular four-bit construction, exact 3k attainment threshold, or uniform gap at 2k under this access contract. The joint-signature graph's complete-multipartite interpretation and information superadditivity are not open novelty claims. The [September 18 derivation](../research/CREATIVE_RESEARCH_DIRECTIONS_2026-09-18.md) and [September 19 exact computation](../research/EXACT_CHAIN_OPTIMUM_2026-09-19.md) remain local results awaiting external review and specific priority comparison. Retain counterexamples to attractive but overbroad entropy claims.

## Compaction audit direction, September 21

The [new primary-source comparison](../research/COMPACTION_AUDIT_PRIOR_ART_2026-09-21.md)
covers WiCER's diagnostic refinement [@wicer2026], TRACE's paired execution
verifier [@trace2026], and Context Codec's typed commitment checks
[@contextcodec2026]. The finite auditor instead certifies a budget obstruction
over an entire collision group under all declared adaptive recovery policies.
That restricted protocol is a candidate contribution, not established priority.

The later C40 reduction sharpens this assessment: the finite objective is an
ordinary strategy/weak-coloring construction. A compaction-specific interface
could still support an engineering contribution, but is not by itself a new
general algorithm. Weak coloring forbids monochromatic unsafe groups; it does
not require pairwise different colors inside each group [@bennett2016weakstrong].

The recurrence uses ordinary information-state planning [@subramanian2022ais],
and grouping inputs by shared acceptable outcomes has direct hypergraph coding
precedents [@basu2022hypergraph]. The pairwise/triple example is elementary.
Natural-task extraction, exact channel equality, scaling and comparison with a
simple critical-field baseline are open; the implementation is not evidence of
a new general semantic theory or measured model improvement.

## Retained-evidence use, October 1

The [bounded primary-source comparison](../research/EVIDENCE_USE_AUDIT_2026-10-01.md#focused-primary-source-comparison)
adds TierMem v1's provenance-linked summaries, selective raw-log escalation and
omission-versus-reasoning diagnostics [@tiermem2026]. Those mechanisms precede
any generic claim about evidence sufficiency or recovery. Its query-phase cost
scope does not supply a complete lifecycle-cost comparison for our intervention.

Mem2ActBench evaluates memory-dependent tool parameters using synthesized evolving
memory chains; its main evaluation supplies the ground-truth tool [@mem2act2026].
It is a useful memory-use precedent, distinct from untouched repository task
intake or repeated irreversible handoffs. Our hand-written interpreter of known
public rules is a diagnostic control. No new verification-method priority,
unfamiliar-workflow compiler or prospective task improvement is established.

The [subsequent exact-table audit](../research/WORKFLOW_METHOD_AUDIT_2026-10-01.md)
derives checked/direct state equality only for the supplied receipt roles and
fixed JSON grammar. This is an elementary projection argument, not a new
functional-compression or verification algorithm. Its actual development query
is answerable from the late checkpoint alone, so that task provides no evidence
for a delayed-dependency capacity mechanism. Future comparisons must measure
actual parent dependence alongside costs and final evidence use.

Dependency-hash checking and cached result reuse also have direct build-system
precedents [@buildsystems2018]. The [source-only inference design](../research/SCOPE_INFERENCE_DESIGN_2026-10-01.md)
tests obtaining a complete retention contract automatically; scope-bound evidence
or caching alone is not a novel mechanism.

### What a bounded test record can certify

In complementary delivery a common message serves receivers with different
side information. An additive difference recovers either symbol given the
other [@kuzuoka2008complementary]. Source coding with a side-information
vending machine prices actions that obtain side information [@vending2009].
The finite model here fixes a pair after the first cut, reveals the target
and any free companion after the second, then allows exact purchases of
either endpoint. The converse in §8.33's supporting proof prices that menu.

Dorfman's negative pooled assay permits a conclusion about every sample in
the pool [@dorfman1943detection]. Our one-bit flag records a subpattern
after checks have already run, so its utility is limited to later queries.
Cover's enumerative encoder ranks vectors in a known set, including
fixed-weight vectors [@cover1973enumerative]. The ordered-ID construction
adds a requirement on overflow. It must retain named true failures even
outside the fully decodable sparse family. Its finite lower bound counts
distinct required failure sets. No priority or theorem-transfer claim is
made for using field order to encode a flag.
[Proof and assumptions](../research/PAIRED_RECEIPT_LIMITS_2026-11-18.md)

Requiring a fixed number of true failing IDs outside the sparse family
reduces the minimum number of additional messages to a Turán system. Liu
and Pikhurko define this finite parameter and its complementary extremal
hypergraph [@liupikhurko2025turan]. The two-failure formula applies
Mantel's classical triangle bound and its balanced bipartite construction
[@zhao2017mantel]. The reduction specifies which established extremal
problem a universally safe handoff has to solve.
