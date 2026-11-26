# Experiment catalog

Generated from [registry.csv](registry.csv). Edit the registry, then run
`python scripts/build_experiment_index.py`. Dates describe the evidence checkpoint,
not when this index was built. Read [current status](../docs/STATUS.md) first.

A row is a study or diagnostic family, **not** an independent trial. Continuations
are grouped with their original study; dispatches, valid answers and host attempts
must not be added across overlapping reports. Plans and retrospective replays are
separate from observed model outcomes. Imported third-party releases are outside
this catalog; see [scope and maintenance](README.md).

## Model studies

[Read all 60 summaries](summaries/model-studies.md).

| Study | Evidence date | Status |
|---|---|---|
| [Do changed input identities help a fresh reviewer repair a proposal?](summaries/model-studies.md#guard-feedback) | 2026-11-26 | completed |
| [Which failed checks should send an agent back to the code?](summaries/model-studies.md#retry-scale) | 2026-11-26 | completed |
| [When should a failed check trigger another agent edit?](summaries/model-studies.md#repair-feasibility) | 2026-11-26 | completed |
| [Does starting from a review or failing test improve repository search?](summaries/model-studies.md#review-search) | 2026-11-26 | completed |
| [Showing, executing and reporting one historical example](summaries/model-studies.md#review-behavior-examples) | 2026-11-25 | completed |
| [Fresh editors graded before and after the review decision](summaries/model-studies.md#formatting-review-editors) | 2026-11-24 | completed |
| [Fresh editors at a NetworkX review decision](summaries/model-studies.md#networkx-review-editors) | 2026-11-24 | completed |
| [Tracing a failing example on fresh repair issues](summaries/model-studies.md#trace-repair) | 2026-11-24 | closed-with-gaps |
| [When a failing test would undo a correct repair](summaries/model-studies.md#repair-check-pilot) | 2026-11-23 | completed |
| [Model decisions after two bounded coding handoffs](summaries/model-studies.md#handoff-model) | 2026-11-18 | completed |
| [Optional source tools against an ordinary native tool baseline](summaries/model-studies.md#native-tool-transfer) | 2026-11-08 | closed-with-gaps |
| [Fresh comparison of complete roots with selected support](summaries/model-studies.md#decision-tools-fresh) | 2026-11-07 | completed |
| [Fine source views and repair-evidence controller on fresh tasks](summaries/model-studies.md#context-controller-v2-fresh) | 2026-11-06 | closed-with-gaps |
| [Practical context controller on fresh Codex coding tasks](summaries/model-studies.md#context-controller-fresh) | 2026-11-06 | completed |
| [Authored native exposure of decision-sensitive tools](summaries/model-studies.md#decision-tools-exposure) | 2026-11-06 | completed |
| [Native Codex context-helper development pilot](summaries/model-studies.md#codex-workflow-development) | 2026-11-05 | closed-with-gaps |
| [Public-verifier source-context recovery](summaries/model-studies.md#verified-context-recovery) | 2026-10-23 | completed |
| [Real repository functions with controlled bugs](summaries/model-studies.md#repository-context) | 2026-10-23 | completed |
| [Dependency source-context retrieval development](summaries/model-studies.md#dependency-source-context) | 2026-10-23 | completed |
| [Grouped real-function repair development comparison](summaries/model-studies.md#batched-context) | 2026-10-23 | completed |
| [Fresh natural derivation-error follow-up](summaries/model-studies.md#natural-derivation) | 2026-10-19 | closed-with-gaps |
| [Strict versus weak derivation authored-context probe](summaries/model-studies.md#inspectable-frame-probe) | 2026-10-19 | completed |
| [Failed-answer versus failed-explanation retention](summaries/model-studies.md#inspectable-explanation) | 2026-10-19 | closed-with-gaps |
| [Inspectable GPT-5.5 repair lab](summaries/model-studies.md#inspectable-repair) | 2026-10-16 | closed-with-gaps |
| [Math and abstract reasoning ladder](summaries/model-studies.md#inspectable-math-v1) | 2026-10-16 | closed-with-gaps |
| [Repeated repairs of fixed math failures](summaries/model-studies.md#inspectable-math-repeats) | 2026-10-16 | completed |
| [Larger paired text-only mathematics batch](summaries/model-studies.md#inspectable-math-batch) | 2026-10-16 | completed |
| [Inspectable GPT-5.6 Luna low pilot](summaries/model-studies.md#inspectable-luna56-low) | 2026-10-16 | completed |
| [Fact-preserving patch rollback factorial](summaries/model-studies.md#rollback-patch-v9) | 2026-10-13 | completed |
| [Exploratory patch deletion and lesson factorial](summaries/model-studies.md#rollback-patch-v11) | 2026-10-13 | completed |
| [Composite fact-preserving patch rollback factorial](summaries/model-studies.md#rollback-patch-v10) | 2026-10-13 | completed |
| [Parallel rollback runner efficiency development](summaries/model-studies.md#rollback-parallel-v8) | 2026-10-13 | completed |
| [Matched checkpoint rollback development pilot](summaries/model-studies.md#rollback-checkpoint-v7) | 2026-10-13 | completed |
| [V6 fixed four-action rollback confirmation](summaries/model-studies.md#rollback-challenge-v6-four-actions-confirmation) | 2026-10-10 | completed |
| [Staged rollback development v5](summaries/model-studies.md#rollback-development-v5) | 2026-10-09 | completed |
| [V6 independent revision-ledger validation](summaries/model-studies.md#rollback-challenge-v6-validation) | 2026-10-09 | completed |
| [V6 six-action ledger calibration](summaries/model-studies.md#rollback-challenge-v6-six-actions) | 2026-10-09 | completed |
| [V6 independent thirty-four-transaction validation](summaries/model-studies.md#rollback-challenge-v6-intermediate34-validation) | 2026-10-09 | completed |
| [V6 thirty-four-transaction ledger calibration](summaries/model-studies.md#rollback-challenge-v6-intermediate34) | 2026-10-09 | completed |
| [V6 intermediate ledger calibration with bounded missing controls](summaries/model-studies.md#rollback-challenge-v6-intermediate) | 2026-10-09 | completed |
| [V6 retained-history difficulty screen](summaries/model-studies.md#rollback-challenge-v6-headroom) | 2026-10-09 | completed |
| [V6 independent four-action ledger validation](summaries/model-studies.md#rollback-challenge-v6-four-actions-validation) | 2026-10-09 | completed |
| [V6 four-action intermediate-ledger calibration](summaries/model-studies.md#rollback-challenge-v6-four-actions) | 2026-10-09 | completed |
| [V6 candidate-required development screen](summaries/model-studies.md#rollback-challenge-v6-candidates) | 2026-10-09 | completed |
| [Rollback challenge v6 difficulty screen](summaries/model-studies.md#rollback-challenge-v6) | 2026-10-09 | completed |
| [Rollback subscription adapter and E1 calibration](summaries/model-studies.md#rollback-subscription) | 2026-10-08 | completed |
| [Harder-task rollback development study](summaries/model-studies.md#rollback-recovery-v3) | 2026-10-08 | closed-with-gaps |
| [Corrected Python-language subscription engineering retest](summaries/model-studies.md#rollback-python-retest) | 2026-10-08 | completed |
| [Instrumented mathematical rollback follow-up](summaries/model-studies.md#rollback-math-followup-v4) | 2026-10-08 | completed |
| [Authored subscription rollback engineering pilot](summaries/model-studies.md#rollback-authored-pilot) | 2026-10-08 | completed |
| [Source-only scope inference and launch phases](summaries/model-studies.md#scope-inference) | 2026-10-01 | closed-with-gaps |
| [Executed-workflow comparison and stopped suffix](summaries/model-studies.md#workflow-executed) | 2026-09-29 | closed-with-gaps |
| [Observed-handoff development comparison](summaries/model-studies.md#workflow-live) | 2026-09-29 | completed |
| [Cross-record stress test and continuation](summaries/model-studies.md#cross-record) | 2026-09-22 | closed-with-gaps |
| [Different-schema prospective test](summaries/model-studies.md#schema-transfer) | 2026-09-22 | completed |
| [Annotated-schema transfer test](summaries/model-studies.md#schema-checks) | 2026-09-22 | completed |
| [Luna 6 memory pilot and prompt follow-up](summaries/model-studies.md#luna6-memory) | 2026-09-22 | completed |
| [Matched retention transfer study](summaries/model-studies.md#retention-transfer) | 2026-09-19 | closed-with-gaps |
| [Separate revision-direction diagnostic](summaries/model-studies.md#revision-diagnostic) | 2026-09-19 | completed |
| [First Luna development tranche](summaries/model-studies.md#luna-development) | 2026-09-19 | completed |

## Mathematical checks and coding constructions

[Read all 27 summaries](summaries/mathematical-checks.md).

| Study | Evidence date | Status |
|---|---|---|
| [Two-bit test scopes and exact fallback](summaries/mathematical-checks.md#two-bit-handoff) | 2026-11-24 | completed |
| [Optimal memory for a late test comparison](summaries/mathematical-checks.md#late-reference-scope) | 2026-11-23 | completed |
| [What bounded handoffs can guarantee about a test run](summaries/mathematical-checks.md#paired-receipt-theory) | 2026-11-18 | offline-complete |
| [Exact cost of incomplete evidence probing with reliable recovery](summaries/mathematical-checks.md#codebase-recovery-model) | 2026-11-14 | offline-complete |
| [Finite semantics for a general codebase graph model](summaries/mathematical-checks.md#codebase-graph-model) | 2026-11-14 | offline-complete |
| [Conservative exact paired-test completion bound](summaries/mathematical-checks.md#rollback-missingness-bound) | 2026-10-09 | offline-complete |
| [Exact-priced larger-group construction](summaries/mathematical-checks.md#priced-code) | 2026-10-02 | completed |
| [Loss-weighted overflow and allocation bounds](summaries/mathematical-checks.md#weighted-overflow) | 2026-10-02 | completed |
| [Deterministic convergence construction](summaries/mathematical-checks.md#greedy-code) | 2026-10-02 | completed |
| [Coordinated equal-loss response construction](summaries/mathematical-checks.md#tie-code) | 2026-10-02 | completed |
| [Hard-cap entropy construction](summaries/mathematical-checks.md#entropy-code) | 2026-10-02 | completed |
| [Query-prior allocation and timing](summaries/mathematical-checks.md#query-priors) | 2026-10-02 | completed |
| [Conditional six-block construction](summaries/mathematical-checks.md#conditional-code) | 2026-10-02 | completed |
| [Finite trellis construction](summaries/mathematical-checks.md#trellis-code) | 2026-10-02 | completed |
| [Full unrestricted asymptotic rate curve](summaries/mathematical-checks.md#full-rate-curve) | 2026-10-02 | completed |
| [Balanced-source complementary completion](summaries/mathematical-checks.md#decoder-completion) | 2026-10-02 | completed |
| [Parent-rate support spectrum](summaries/mathematical-checks.md#parent-rate-spectrum) | 2026-10-01 | completed |
| [Unrestricted three-block converse](summaries/mathematical-checks.md#all-decoder-cover) | 2026-10-01 | completed |
| [Complementary three-block converse](summaries/mathematical-checks.md#complementary-cover) | 2026-10-01 | completed |
| [Restricted three-block converse](summaries/mathematical-checks.md#three-block-cover) | 2026-10-01 | completed |
| [Explicit three-block witness](summaries/mathematical-checks.md#three-block-witness) | 2026-10-01 | completed |
| [Decoder-complete rate-two frontier](summaries/mathematical-checks.md#decoder-frontier) | 2026-09-21 | completed |
| [Two-block witness and asymptotic threshold](summaries/mathematical-checks.md#joint-block) | 2026-09-21 | completed |
| [Exact four-bit chain optimum](summaries/mathematical-checks.md#exact-chain) | 2026-09-19 | completed |
| [Scaling, leave-one-out and independent proof checks](summaries/mathematical-checks.md#scaling-audit) | 2026-09-19 | completed |
| [Four-bit parent/child compatibility](summaries/mathematical-checks.md#parent-compatibility) | 2026-09-16 | completed |
| [Single-cut coding and reveal timing](summaries/mathematical-checks.md#single-cut) | 2026-09-16 | completed |

## Offline diagnostics and evidence replays

[Read all 31 summaries](summaries/offline-diagnostics.md).

| Study | Evidence date | Status |
|---|---|---|
| [Which two files should an agent reopen after review?](summaries/offline-diagnostics.md#review-paths) | 2026-11-26 | offline-complete |
| [What did the review require before the test?](summaries/offline-diagnostics.md#review-contract-transfer) | 2026-11-24 | completed |
| [Which repair checks survived code review?](summaries/offline-diagnostics.md#issue-checks) | 2026-11-24 | offline-complete |
| [Which repairs could a better handoff have saved?](summaries/offline-diagnostics.md#patch-selection-replay) | 2026-11-24 | offline-complete |
| [What a skipped regression actually verified](summaries/offline-diagnostics.md#test-configuration-recovery) | 2026-11-24 | offline-complete |
| [When do test verdicts change together?](summaries/offline-diagnostics.md#late-reference-grade-replay) | 2026-11-23 | offline-complete |
| [Hidden template examples can link a repair to the wrong issue](summaries/offline-diagnostics.md#repair-check-link-audit) | 2026-11-23 | offline-complete |
| [Can an editor obtain the failure evidence in a handoff?](summaries/offline-diagnostics.md#public-repair-handoff-feasibility) | 2026-11-23 | offline-complete |
| [How many recorded test results survive a short receipt?](summaries/offline-diagnostics.md#paired-receipt-grade-replay) | 2026-11-18 | offline-complete |
| [Reusing exact execution evidence across coding handoffs](summaries/offline-diagnostics.md#handoff-reuse) | 2026-11-18 | offline-complete |
| [Exact inspection policies on small codebases](summaries/offline-diagnostics.md#codebase-policy) | 2026-11-06 | offline-complete |
| [Unused literal constants: offline context refinement](summaries/offline-diagnostics.md#literal-context-refinement) | 2026-10-23 | completed |
| [Complete inspectable results and model-access audit](summaries/offline-diagnostics.md#inspectable-complete-review) | 2026-10-19 | offline-complete |
| [Inspectable replay software fixture](summaries/offline-diagnostics.md#inspectable-replay-fixture) | 2026-10-16 | offline-complete |
| [Rollback E0 controller and grader verification](summaries/offline-diagnostics.md#rollback-e0) | 2026-10-08 | offline-complete |
| [Static source-analysis control](summaries/offline-diagnostics.md#scope-static) | 2026-10-01 | offline-complete |
| [Common-codec and cached-outcome controls](summaries/offline-diagnostics.md#scope-codebook) | 2026-10-01 | offline-complete |
| [Receipt-method redundancy and timing audit](summaries/offline-diagnostics.md#workflow-method) | 2026-10-01 | offline-complete |
| [Observed workflow intake E0001](summaries/offline-diagnostics.md#workflow-intake) | 2026-10-01 | offline-complete |
| [Retained-evidence decision audit](summaries/offline-diagnostics.md#evidence-use) | 2026-10-01 | offline-complete |
| [Decoder-compatible handoff correction](summaries/offline-diagnostics.md#decoder-handoff) | 2026-09-24 | offline-complete |
| [Historical workflow replay](summaries/offline-diagnostics.md#historical-replay) | 2026-09-22 | offline-complete |
| [Independent strategy/coloring reformulation](summaries/offline-diagnostics.md#novelty-reduction) | 2026-09-22 | offline-complete |
| [Feedback before forgetting](summaries/offline-diagnostics.md#feedback-loop) | 2026-09-22 | offline-complete |
| [Finite collision auditor](summaries/offline-diagnostics.md#collision-audit) | 2026-09-21 | offline-complete |
| [Held-out clue renderer checkpoint](summaries/offline-diagnostics.md#heldout-renderers) | 2026-09-19 | offline-complete |
| [Post-hoc grading of original selections](summaries/offline-diagnostics.md#revision-replay) | 2026-09-19 | offline-complete |
| [Development pilot fake-client controls](summaries/offline-diagnostics.md#pilot-fake-controls) | 2026-09-19 | offline-complete |
| [Exact restricted recovery frontier](summaries/offline-diagnostics.md#recovery-frontier) | 2026-09-19 | offline-complete |
| [Scripted artifact/manifest environment](summaries/offline-diagnostics.md#artifact-workflow) | 2026-09-18 | offline-complete |
| [Record-retention baseline diagnostic](summaries/offline-diagnostics.md#record-retention) | 2026-09-16 | offline-complete |

## Prepared studies and unperformed evaluations

[Read all 6 summaries](summaries/planned-studies.md).

| Study | Evidence date | Status |
|---|---|---|
| [One authored required-use native MCP repair smoke](summaries/planned-studies.md#navigation-mcp-smoke) | 2026-11-08 | prepared |
| [Fresh optional source policies through native MCP](summaries/planned-studies.md#mcp-policy-transfer) | 2026-11-08 | prepared |
| [Luna rollback experiment design and review](summaries/planned-studies.md#rollback-pilot) | 2026-10-08 | prepared |
| [Prospective workflow method v1](summaries/planned-studies.md#prospective-method) | 2026-10-01 | prepared |
| [Observed-workflow evaluation packet](summaries/planned-studies.md#workflow-evaluation-plan) | 2026-09-29 | prepared |
| [Historical staged pilot and held-out extension](summaries/planned-studies.md#pilot-plan) | 2026-09-19 | prepared |

## Shared infrastructure and verification records

[Read all 8 summaries](summaries/infrastructure.md).

| Study | Evidence date | Status |
|---|---|---|
| [Shared instance-state views for code navigation](summaries/infrastructure.md#shared-state-development) | 2026-11-08 | offline-complete |
| [Quality-term sensitivity on saved source requests](summaries/infrastructure.md#quality-objective-diagnostic) | 2026-11-08 | offline-complete |
| [Direct MCP delivery of existing source-navigation policies](summaries/infrastructure.md#navigation-mcp-development) | 2026-11-08 | offline-complete |
| [Paired regression-witness tool development](summaries/infrastructure.md#repair-witness-development) | 2026-11-07 | offline-complete |
| [Decision-sensitive source bundles and diagnostic planning](summaries/infrastructure.md#decision-tools-development) | 2026-11-06 | checkpoint |
| [Five Python code navigation prototypes](summaries/infrastructure.md#code-navigation-prototypes) | 2026-11-05 | offline-complete |
| [October 2 scientific checkpoint](summaries/infrastructure.md#october-closeout) | 2026-10-02 | checkpoint |
| [Shared transport and preparation audits](summaries/infrastructure.md#runtime-support) | 2026-10-01 | offline-complete |
