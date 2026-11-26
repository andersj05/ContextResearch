# Focused reading guide

On November 26, 2026 we checked Appendix A of Jimenez et al. on SWE-bench's fail-to-pass and pass-to-pass tests. The latter track preservation of existing behavior. Our six-review experiment varies which of the results a subsequent editor can see and evaluates the returned patch on withheld inputs. The benchmark already established the value of tracking these two sets when grading repairs. [SWE-bench paper](https://openreview.net/pdf?id=VTF8yNQM66)

On November 26, 2026 we read the methods of ROSE, which derives related locations from past transactions and ranks future files, and Fregnan and colleagues’ study of what prompted changes between Gerrit patch sets. Both motivate treating the next changed file as a location measure. Gerrit's change API documents the revision creation clock, file deltas and the patch-set base parameter. The independent check reconstructs directories from Git object IDs. [ROSE paper](https://www.st.cs.uni-saarland.de/papers/icse2004/icse.pdf) · [Review changes](https://doi.org/10.1007/s10664-022-10205-7) · [Gerrit API](https://gerrit-review.googlesource.com/Documentation/rest-api-changes.html)

Two additional sources read November 25, 2026 narrow the interpretation of repository-level grading. Ahmed et al. compare LLM-refined patches against generated, hidden and pre-existing tests. Figure 1 shows one model fixing the observed case while losing other behavior. Gao's November 17 preprint distinguishes a passing check from evidence that the requested operation supplied its result. These comparisons motivate our focus on the historical change in a reviewer's requirement and the date of the same named test. [Ahmed et al., method and example](https://arxiv.org/html/2511.16858v3) · [FSE track](https://conf.researchr.org/details/fse-2026/fse-2026-ideas-visions-and-reflections/23/Investigating-Test-Overfitting-on-SWE-bench) · [Gao, study design and interventions](https://arxiv.org/html/2611.22835v1)

On November 25, 2026 we read the method and evaluation of Xin and Reiss's DiffTGen. It generates inputs that distinguish a candidate patch from the faulty program, then uses an oracle to determine the expected result. The authors also tested feeding new cases back into repair. The historical-example experiment asks whether supplying one output already observable before a review decision changes the next editor's submission, compared with supplying a nearby output from the same version. [Authors' paper](https://cs.brown.edu/people/qxin/papers/testgen_issta17.pdf) · [ISSTA publication record](https://doi.org/10.1145/3092703.3092718)

On November 24, 2026 we read the graph atlas loader at the NetworkX
pre-decision commit and used its bundled edge-list file. It yields
1,253 indexed graphs on up to seven nodes. The exported-patch
comparison records one verdict per ID and the excluded nonplanar inputs.
[Pinned loader](https://github.com/networkx/networkx/blob/fee3140b7dada53e0aeef5bf48b1eb7538d4a5ad/networkx/generators/atlas.py) · [Differential check](../experiments/dependency_memory/results/review_editors_2026-11-24/atlas.json.gz)

The December 2024 NetworkX PR 7750 discussion was read on November 24, 2026.
The December 1 comment limits the attribute change to planar embeddings.
The December 4 review and the author's December 7 response give successive
expectations for the same optional argument. The [local study](../experiments/dependency_memory/results/issue_checks_2026-11-24/REPORT.md)
executes both readings and distinguishes a commit-linked review from a
conversation dated between commits. [Scope comment](https://github.com/networkx/networkx/pull/7750#issuecomment-2509756625) · [View request](https://github.com/networkx/networkx/pull/7750#pullrequestreview-2479991421) · [Author decision](https://github.com/networkx/networkx/pull/7750#issuecomment-2525006679)

The separate [12-PR recruitment record](../experiments/dependency_memory/results/issue_checks_2026-11-24/transfer-screen.json)
lists the reviewed conversation and inline message URLs, text hashes,
dates, and the nearest competing interpretation for each PR.

For the [two-bit comparison](../research/TWO_BIT_TEST_HANDOFFS_2026-11-24.md),
Beaudou, Naserasr and Tardif's Lemma 2.1 and the extension argument in
Section 2 give the classical graph-theoretic basis of the child-width
formula. Kokkala and Östergård's introduction and Section 2 explain the
distinction between a number of colors and a fixed binary width. Their
eight-cube result uses thirteen colors. The local first-cut proof uses
the four forced color classes of two- and three-coordinate scopes.
[Binary Cayley graphs](https://www.irif.fr/~reza/pdfs/papers/BNT15.pdf) ·
[Square of the eight-cube](https://arxiv.org/abs/1607.01605)

The pathspec PR 147 description and its pinned upstream regression were
read on November 24. The directory matching assertions cover two public
classes and several backend configurations. Python documents the
`addSubTest` and `addSkip` callbacks used by the local recorder.
[Upstream change](https://github.com/cpburnz/python-pathspec/pull/147) ·
[Python result callbacks](https://docs.python.org/3/library/unittest.html#unittest.TestResult.addSubTest)

The public-check pilot uses four upstream records as primary evidence.
The Rich reporter described duplicated captured prints and questioned
whether they belonged in a recording. The accepted change revised a public
assertion to exclude them. The Arrow reporter documented two midnight
examples. Its GitHub closure predates the unrelated Korean spelling change
whose hidden template mentioned the same issue. The original bodies,
closure and pinned test files were reviewed on November 23, 2026. Keys
are `rich2563issue`, `rich3470fix`, `arrow703issue` and `arrow1181pr`.
[Rich issue](https://github.com/Textualize/rich/issues/2563), [Rich change](https://github.com/Textualize/rich/pull/3470),
[Arrow issue](https://github.com/arrow-py/arrow/issues/703) and [Arrow change](https://github.com/arrow-py/arrow/pull/1181).

For draft 0.5, Mündler, Müller, He and Vechev study issue-derived tests
and filtering candidate patches. Sections 3.1, 3.3, 5.3 and 6 of the
conference paper were reviewed on November 18, 2026. The handoff study
supplies the requested command and measures exact reuse or rerun. The
proposed issue-discovery comparison would start further upstream. Key
`mundler2024swtbench`. [SWT-Bench paper](https://proceedings.neurips.cc/paper_files/paper/2024/file/94f093b41fc2666376fb1f667fe282f3-Paper-Conference.pdf)

Draft 0.4: the [recovery source review](CODEBASE_RECOVERY_SOURCES_2026-11-14.md)
adds the classical series-testing cost/order precedent and close code-navigation
systems: LocAgent, CodexGraph, GraphCoder and CodePlan, plus CPGs, demand analysis
and an abstract-level information-state connection. Every review is bounded;
no benchmark was replicated. Keys: catay2008sequential, chen2025locagent,
liu2025codexgraph, liu2024graphcoder, bairi2023codeplan, yamaguchi2014cpg,
horwitz1995demand, subramanian2022information. The exact recovery formula is an
elementary specialization under supplied assumptions, not a novelty claim.

November 14 central-model iteration: the
[relational source addendum](CODEBASE_RELATIONAL_MODEL_SOURCES_2026-11-14.md)
records bounded primary readings of Green, Karvounarakis and Tannen on query
provenance and Libkin on incomplete-information answers. It also binds attrs
and TOMLKit source inspections to historical commits and verified archive
hashes. Keys: green2007provenance, libkin2014certain. The
[relational draft 0.3](../research/CODEBASE_MODEL_DRAFT_0_3_2026-11-14.md) and
[walkthroughs](../research/CODEBASE_MODEL_WALKTHROUGHS.md) distinguish established
ingredients, authored finite checks and unperformed extractor/agent evaluations.

November 14 graph/navigation iteration: the [source addendum](CODEBASE_GRAPH_SOURCES_2026-11-14.md)
records bounded readings of Joern CPG specification 1.1, CodeQL's Python
control-flow guide, RepoGraph's construction/agent interface and Aider's map
guide, with pinned CodeGraph and Jinja source reads. The
[graph specification](../research/CODEBASE_GRAPH_CONTRACT_2026-11-14.md) supplies
authored illustrations; the [navigation audit](../research/CODEBASE_NAVIGATION_MODEL_AUDIT_2026-11-14.md)
connects relationships to agent questions. No extractor was executed or
certified, and no benchmark replicated. Keys: joern-cpg-spec11,
codeql-python-control-flow, ouyang2025repograph, aider-repomap2026,
codegraph-f72c9d2. The source note bounds each review.

November 13 codebase-model foundation: the [bounded source review](CODEBASE_MODEL_SOURCES_2026-11-13.md)
records decision-tree and certificate definitions (Buhrman and de Wolf), the
local-computation model (Rubinfeld et al.), external-memory accounting (Vitter),
the authors' abstract-interpretation summary (Cousot and Cousot), and the IFDS
abstract (Reps et al.). It also maps inspected CodeGraph ranges at commit
`f72c9d2efb14454ff4f9fd7b8460abd82f19a287` to the proposed
[foundation](../research/CODEBASE_EVIDENCE_MODEL_2026-11-13.md). Review scopes,
upstream blob IDs and unverified transfers are explicit. Keys:
buhrman2002decisiontrees, rubinfeld2011local, vitter2006external,
cousot1977abstract, reps1995reachability, codegraph-f72c9d2. These are bounded
readings, not full proof audits or an upgrade of inherited archive reviews.

November 8 blocking-transport follow-up: read the MCP 2025-11-25 stdio transport,
initialization/version-negotiation and tool discovery/call sections
[@mcp-stdio-spec2025; @mcp-lifecycle-spec2025; @mcp-tools-spec2025]. Inspect the
installed SDK 1.26.0 tool-registration/argument-model code and Python 3.12.4
socket-pair/proactor initialization for the retained Windows startup diagnosis.
The [local attempt record](../experiments/dependency_memory/results/navigation_mcp_development_2026-11-08/SANDBOX_ATTEMPTS.md)
supplies execution evidence. Official Codex Windows documentation was also
rechecked for per-command MXC selection and its compatibility limits. These
bounded implementation readings establish neither tool efficacy nor universal
protocol or OS enforcement.

November 8 isolation follow-up: read the official
[permissions page](https://learn.chatgpt.com/docs/permissions) for path precedence
and the separation of command permissions from MCP control, the
[Windows sandbox page](https://learn.chatgpt.com/docs/windows/windows-sandbox) for
the selected elevated legacy fallback, and the
[CLI reference](https://learn.chatgpt.com/docs/cli/reference) for the sandbox helper.
Also inspected the pinned client's local help and generated thread-start schema.
These bounded operational readings guide the
[concurrent access probes](../experiments/dependency_memory/navigation_mcp/SANDBOX_PREFLIGHT.md).
Concrete enforcement, model delivery and repair gains require separate evidence.
Keys: openai-codex-permissions2026, openai-codex-windows-sandbox2026,
openai-codex-cli-reference2026. No inherited source review is upgraded.

November 8 tool-delivery review: read the official
[Codex MCP page](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) for local
stdio startup configuration, and the pinned
[Python SDK 1.26.0 README](https://github.com/modelcontextprotocol/python-sdk/blob/v1.26.0/README.md)
for FastMCP tools, direct results and client sessions. The tagged decorator
implementation and package metadata were also inspected. These bounded readings
support the separate [MCP adapter](../experiments/dependency_memory/navigation_mcp/README.md).
SDK transport checks remain distinct from native-agent discovery, adoption and
repair utility. Keys: openai-codex-mcp2026 and mcp-python-sdk126. No inherited
source-review status is upgraded.

The same-day native connection follow-up reads the official
[app-server MCP method descriptions](https://learn.chatgpt.com/docs/app-server)
and checks the installed client's generated schema for discovery and direct
tool-call parameters. This is a bounded addition to openai-codex-appserver2026.
The saved local preflight separately establishes tested client behavior; the
documentation supplies no model-adoption or server-internal isolation result.

November 8 objective-calibration review: read Sections 2-3 of Callaway et al.'s
[Learning to select computations, v3](https://cocosci.princeton.edu/papers/callawayLearningToSelect.pdf)
and verified [version/author metadata](https://arxiv.org/abs/1711.06892v3).
This informs the unperformed calibration design in the
[transfer note](../research/NATIVE_TOOL_TRANSFER_DESIGN_2026-11-08.md): decision-value
features, stopping and selector overhead. No proof audit, experimental replication,
LLM guarantee or inherited archive-review upgrade is claimed. Key:
callaway2018computations-v3.

November 8 native-tool transfer review: read [SWE-agent v3](https://arxiv.org/html/2405.15793v3),
Sections 4-5.1 and Tables 1 and 3, and [Agentless v2](https://arxiv.org/html/2407.01489v2),
Sections 3.1, 3.3, 5.1.3 and 5.2. These bounded readings inform the
[transfer design](../research/NATIVE_TOOL_TRANSFER_DESIGN_2026-11-08.md): ordinary-tool
controls, representation ablations and limits of reproduction tests. They are
historical published author results, not our replications or current product
comparisons. No inherited archive review status is upgraded. Keys:
yang2024sweagent-v3 and xia2024agentless-v2.

November 6 tool-design extension: read Tishby, Pereira and Bialek's
[information bottleneck manuscript](https://arxiv.org/html/physics/0004057v1),
Introduction and Section 3.1 (including the known joint-distribution assumption);
and Golovin and Krause's [revised adaptive-submodularity manuscript](https://arxiv.org/html/1003.3967v5),
abstract, Introduction and Section 3.1. Read Hay et al.'s
[Introduction and Section 3 discussion of the myopic policy](https://arxiv.org/pdf/1207.5879),
including Definition 6 and Theorem 7's statement, without a full proof audit.
These bounded readings inform the [codebase tool design note](../research/DECISION_THEORY_FOR_CODEBASE_TOOLS_2026-11-06.md).
The proposed applications are not new empirical results or transferred approximation
guarantees. Keys: tishby2000bottleneck, golovin2017adaptive, hay2012computations.
Inherited archive review labels remain unchanged.

November 6 decision-policy review: read the abstract and introduction of
[Hay et al., Selecting Computations](https://aima.cs.berkeley.edu/~russell/papers/uai12-meta.pdf)
and refreshed the [proceedings metadata](https://proceedings.mlr.press/r10/hay12a.html).
The original UAI paper is from 2012; the PMLR reissue is from 2026. This bounded
reading supports the established metalevel decision framework used in the
[finite codebase model](../experiments/dependency_memory/codebase_policy/MODEL.md),
not a complete proof audit, novelty claim or inherited archive-review upgrade.
Bibliography key: hay2012computations.

November 5 navigation review: read the [Aider repository-map guide](https://aider.chat/docs/repomap.html),
[Microsoft call-hierarchy specification](https://github.com/microsoft/language-server-protocol/blob/gh-pages/_specifications/lsp/3.17/language/callHierarchy.md),
[Python AST overview and grammar](https://docs.python.org/3/library/ast.html), and
[pytest collection-argument guide](https://docs.pytest.org/en/stable/how-to/usage.html).
The [bounded source note](../experiments/dependency_memory/code_navigation/SOURCES.md)
records the reviewed sections and existing design precedents. These inform
prototype engineering; no novelty or efficacy claim or inherited review upgrade
is made. Bibliography keys are aider-repomap2026, microsoft-lsp-callhierarchy2026,
python-ast-navigation2026 and pytest-selection2026.

October 23 transport review: the official [plan app-server guide](https://developers.openai.com/siwc/token-sharing-open-source/codex-app-server)
and [preview limitations](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations)
were read for catalog-versus-inference access and local history under `store:false`
(`openai-plan-appserver2026`, `openai-plan-limits2026`). This is a bounded
configuration review for the new source-context study, not an account inference
entitlement check, server-internals audit, API-key setup or scientific claim
upgrade. The installed client's fresh loopback probes are separate local evidence.

October 19 access refresh: the official [ChatGPT and Codex changelog](https://learn.chatgpt.com/docs/changelog)
was read for its GPT-5.5 retirement entry (October 14, 2026, 19:00 UTC for Codex
with ChatGPT sign-in). The [GPT-5.5 API model page](https://developers.openai.com/api/docs/models/gpt-5.5)
was read separately for documented API availability. This bounded provider
access review does not establish account API access or explain a historical
unspecified generation error. A fresh local subscription catalog omits GPT-5.5
and lists the user's selected GPT-5.6 Luna low configuration. No inherited
source review or scientific claim is upgraded.

The [October 2 exact-priced note](../research/EXACT_PRICED_GROUP_CODE_2026-10-02.md)
reuses the existing bounded Chou/Lookabaugh/Gray Section III reading for
ECVQ. No additional source was read or review status upgraded in C75.
Its new proof/finite records concern one delayed-query construction and
its tradeoffs, not priority for ECVQ, tensor minimization or arithmetic
coding. Focused bibliography metadata remain unchanged.

The [October 2 loss-weighted note](../research/LOSS_WEIGHTED_OVERFLOW_2026-10-02.md#5-preserved-failed-quantizer-search-and-prior-work)
extends the existing Chou/Lookabaugh/Gray (1989) bounded reading to Section III,
printed pp. 33–35, including the three alternating minimizations and Figure 3
(chou1989entropy), read October 2. Earlier Introduction/Section II metadata
remain unchanged. Established ECVQ motivates the preserved negative search;
this is not a full-paper review, replication or inherited archive-status
upgrade. No new bibliography entry is added.

The [October 2 deterministic-code note](../research/DETERMINISTIC_NEAR_LIMIT_CODE_2026-10-02.md#7-what-was-executed-and-what-stays-open)
adds bounded readings of Nemhauser/Wolsey/Fisher's original Section 4 greedy
definition, Proposition 4.1/proof and Theorem 4.2 statement, selected printed
pp. 276–281 (nemhauser1978greedy), plus verified publisher metadata.
It rereads existing Polyanskiy/Wu Chapter 24 Theorem 24.4/short proof and
selected following memoryless argument, printed pp. 251–252.
Śmieja/Tabor's publisher-indexed Introduction/Section 3.1
(smieja2015entropy) supplies a direct greedy-lossy-coding precedent.
Direct HTML/PDF retrieval failed; indexed primary text was read, with
Section 3.2's full proof unreviewed. No full-source review/replication or
inherited archive-label upgrade follows; generic methods are prior work.


The [October 2 coordinated-tie note](../research/COORDINATED_TIE_CODE_2026-10-02.md#6-what-was-executed-prior-work-and-remaining-scope)
adds Cardinal/Fiorini/Joret's author manuscript, Introduction/Section 2,
Theorem 1 with weighted extension and Lemma 2's statement, printed pp. 1–5
(cardinal2008entropy), read October 2. Joret's publication list corroborates
Algorithmica 51(1):49–60, 2008. Bounded reading only; no full review, replication
or inherited review-status upgrade.

The [October 2 hard-cap note](../research/HARD_CAP_ENTROPY_CODE_2026-10-02.md#6-discovery-primary-source-comparison-and-limits)
adds Chou, Lookabaugh and Gray (1989), original Introduction/Section II,
printed pp. 31–33 (`chou1989entropy`), read October 2. Gray's author publication
list, entry 68, corroborates metadata. Bounded reading only; no full review,
replication or inherited review-status upgrade.

The [October 2 query-prior/timing note](../research/QUERY_PRIOR_TIMING_2026-10-02.md#6-discovery-prior-work-and-validation)
rereads existing Polyanskiy/Wu Chapter 25 Section 25.2, Theorem 25.2 and support
remarks, printed pp. 258–259 (`polyanskiywu2016coding`). This bounded primary
rereading supports established optimization; the coding foundation remains
C67's bounded Chapter 24 reading. No new metadata, full-review upgrade,
replication or generic allocation/symmetry/side-information novelty is claimed.

The [October 2 conditional-code note](../research/CONDITIONAL_SIX_BLOCK_CODE_2026-10-02.md#5-product-extension-search-failures-and-established-precedents)
adds Jégou, Douze and Schmid's author manuscript inria-00514462v1,
Sections II-A/B, printed pp. 2–4 (`jegou2011product`). Read October 2, 2026;
bounded reading only, with no replication or inherited full-review upgrade.

The [October 2 finite trellis note](../research/FINITE_TRELLIS_CODE_2026-10-02.md#5-primary-source-comparison-and-remaining-work)
adds QTIP pinned v4 Sections 2.3, 3.1 and 3.2 (`qtip2024`) and Marcellin/Fischer's
author university abstract/metadata record (`marcellinfischer1990tcq`). These
bounded readings establish coding precedents, not full-paper review or
replication; inherited archive review labels are unchanged.

The [October 2 full-curve proof](../research/UNRESTRICTED_RATE_CURVE_2026-10-02.md#6-literature-discovery-and-limits)
rereads the existing Polyanskiy/Wu primary Chapter 24, Theorems 24.1-24.3 and
selected proof passages, printed pp. 246-249, and Chapter 25 Section 25.2/support
remarks, pp. 258-259. This is a bounded coding/duality rereading, not a full
source review or priority conclusion. Existing key `polyanskiywu2016coding`;
no new bibliographic metadata or provider claims.

The [October 1 parent-rate spectrum](../research/PARENT_RATE_SPECTRUM_2026-10-01.md#4-discovery-prior-work-and-validation-scope)
rereads Polyanskiy and Wu's original MIT 6.441 Chapter 25, Section 25.2,
Theorem 25.2 and support-condition remarks, pp. 258–259. This bounded rereading
supports established dual/support reasoning; it is not a new full review,
replication or novelty conclusion. Existing key `polyanskiywu2016coding`.

The [October 1 static scope control](../research/STATIC_SCOPE_CONTROL_2026-10-01.md#4-primary-source-comparison-and-limits)
adds Horwitz, Reps and Binkley (1990), original abstract and opening Introduction
pp. 26–27. The bounded primary reading establishes dependency/call-context
analysis as prior work; the full algorithm and proofs remain unreviewed.
Citation key `horwitz1990slicing`. No inherited corpus label is upgraded.

The [October 1 retained-evidence comparison](../research/EVIDENCE_USE_AUDIT_2026-10-01.md#focused-primary-source-comparison)
adds TierMem v1 (Sections 2.1–2.2, 3.1–3.2, 4.1.2 and 5.6) and the published
Mem2ActBench paper (abstract, Section 3.3 and Sections 4.1–4.2). These are bounded
primary readings for provenance routing, omission/reasoning diagnostics, cost
scope and memory-dependent tool parameters. Neither source was replicated or
fully reviewed; inherited corpus review statuses remain unchanged. Citation keys
and exact metadata are in the focused bibliography.

The [September 22 scope/pinning comparison](../research/LUNA6_SCOPE_PRIOR_ART_2026-09-22.md)
revisits *The Compaction Cliff* Sections 3.1/3.3 and adds Shiyang Chen's
[Governance Decay v1](https://arxiv.org/html/2606.22528v1), abstract, Sections 3–4
and 7–9. This is a bounded primary reading, not a replication or review upgrade
of the inherited corpus. The comparison separates retained rules from changing
release evidence and leaves general repair novelty unestablished.

Start with the [proposal](../research/LIVE_DEPENDENCY_RESEARCH_PROPOSAL_2026-09-16.md). It records the exact local reasoning and the distinctions checked in the September 16 investigation. Then read original sources for the claim you are drafting.

## Feedback before forgetting

The [September 22 source comparison](../research/FEEDBACK_PRIOR_ART_2026-09-22.md)
extends the audit review. WiCER Sections 7.1-7.2 and Appendix I were reread;
TRACE Sections 4.1-4.2 remain direct precedents. New primary readings are the
Microsoft Research Memento article's data-construction and information-channel
sections, the Clarke et al. CEGAR manuscript's introduction and refinement/
termination overview, and Zhang et al. v4's definitions and CEGAR overview.
Self-Refine v2 and Reflexion v4 received **abstract/metadata-only** readings.
Exact URLs, versions and limits are in the note and focused bibliography.
No full-proof, experiment replication or inherited review-status upgrade occurred.

The [completed finite feedback experiment](../research/FEEDBACK_BEFORE_FORGETTING_2026-09-22.md)
does not establish novelty for cumulative feedback or gains over strong static retention.

The [stricter novelty audit](../research/FEEDBACK_NOVELTY_AUDIT_2026-09-22.md)
adds Self-GC v1's framework and rehearsal/recovery sections, Meijer and van de
Pol's black-box checking introduction and Sections 2.2-2.3, and Bennett et al.'s
**abstract-only** coloring definitions. The Compaction Cliff Section 3.3 and
Basu et al.'s safe-group definitions were revisited. Exact links and bounded
read scopes are in the [source comparison](../research/FEEDBACK_PRIOR_ART_2026-09-22.md).
No broad-corpus records or full-paper review statuses were upgraded. The local
strategy/coloring reduction is an elementary deduction, not a transferred
source-coding theorem or a new algorithm claim.

## New audit direction

Latest research branch: the [compaction collision audit](../research/COMPACTION_COLLISION_AUDIT_2026-09-21.md)
has a [focused prior-art reading note](../research/COMPACTION_AUDIT_PRIOR_ART_2026-09-21.md).
It records September 21 reads of WiCER 7.1-7.2, TRACE 4.1-4.2,
Context Codec's verification algorithm and rejection criteria, Basu et al.'s
hypergraph definitions, and the JMLR approximate-information-state abstract.
Review scope is section-specific; the new bibliography entries do not imply
complete-paper review or independent replication. General summary repair,
typed commitments, state abstraction, and hypergraph coding remain prior art.

## Mathematical core

| Source | Read for | Local material |
|---|---|---|
| [Fundamental Limits of Prompt Compression](https://proceedings.neurips.cc/paper_files/paper/2024/hash/ac8fbba029dadca99d6b8c3f913d3ed6-Abstract-Conference.html) | Distortion–rate and query information | [PDF](../papers/academic/nagle-2024-prompt-compression-rate-distortion.pdf), [inherited note](../paper-notes/nagle-2024-prompt-compression-rate-distortion.md) |
| [Successive Refinement of Information](https://isl.stanford.edu/~cover/papers/transIT/0269equi.pdf) | Compatible descriptions | Proposal, Sections 2 and 6; original PDF is linked, not archived locally |
| [Causal source coding with side information](https://arxiv.org/abs/1301.0079) | Information timing | Proposal, Section 2; online original |
| [Random-access lower bounds](https://arxiv.org/abs/quant-ph/9904093) | Necessary memory and error | Proposal, Sections 1 and 4; online original |
| [Approximate information states](https://jmlr.org/papers/v23/20-1165.html) | State abstraction and conditional control bounds | [Mathematics addendum](../research/CONTEXT_COMPACTION_MATHEMATICS_2026-09-16.md) |

## Closest memory and evaluation methods

Read [the related-work map](../paper/related-work.md) for DeMem, HiAgent, MemoBrain, The Compaction Cliff, TRACE, and observation masking. Most recent preprints were reviewed online during the investigation; the import does not create PDFs that were never downloaded. Their versioned URLs and analysis are preserved in the proposal/survey. The broader [academic index](../paper-notes/INDEX.md) covers the inherited local library.

## Action-dependent information and the scaling extension

The [September 18 memo](../research/CREATIVE_RESEARCH_DIRECTIONS_2026-09-18.md) records a local scaling derivation and proposes selecting external actions before compaction. Review status is specific to the material actually read:

| Source | Read for | Review scope on September 18, 2026 |
|---|---|---|
| [ARC](https://arxiv.org/html/2601.12030v1) | Existing active revision of working context | Method Sections 3.1-3.3 read; reflection changes internal representations and is separated from action generation. |
| [Source Coding with a Side Information Vending Machine](https://arxiv.org/abs/0904.2311v2) | Established joint treatment of actions, side information, rate, distortion, and cost | Section II-A, Theorem 1 and its following remark read; full proof not audited. |
| [Cascade Source Coding with a Side Information Vending Machine](https://arxiv.org/abs/1207.2793v1) | Multistage descriptions and side-information acquisition | Sections II-A/B including Proposition 1 and III-A definitions read; full reduction outstanding. |
| [Information-Theoretic Caching: Sequential Coding for Computing](https://arxiv.org/abs/1504.00553v2) | Cache before a request, then a request-dependent update | Section II and Theorem 1 in Section III read; full proof not audited. |
| [Graph Coloring and Conditional Graph Entropy](https://www.mit.edu/~medard/itmanet/papers/asilomar.pdf) | Functional compression and confusability graphs | Section I definitions and Theorem 1 statement read; full proof and publication metadata unverified. |
| [What to Keep, What to Forget](https://arxiv.org/html/2607.08032v1) | Recent overlap in repeated compaction, query timing, and recovery evaluation | Sections 2 and 13 read; preprint claims and experiments not independently validated. |

The [focused positioning note](../research/LITERATURE_POSITIONING_2026-09-18.md) records the comparison and an elementary graph interpretation of our signature proof. It narrows the proposed contribution; it does not certify novelty.

The [local proof audit](../research/PROOF_AUDIT_2026-09-18.md) also rechecks Equitz-Cover Sections II-III and records an analytic entropy lemma. Independent external review and novelty assessment remain open.

TRACE Section 4.1 was reread for its paired, restored-environment continuations and blocked/repeated-action verifier. A delayed-obligation witness generator would extend this evaluation idea; paired continuations themselves are established. No broad-corpus review labels were upgraded.

## Pilot evaluation controls

The [September 19 evaluation review](../research/PILOT_EVALUATION_REVIEW_2026-09-19.md) adds two bounded source readings:

| Source | Read for | Review scope on September 19, 2026 |
|---|---|---|
| [MemoryAgentBench](https://arxiv.org/html/2507.05257v1) | Sequential ingestion and revisions | Sections 3.1-3.4, 4.1, 4.4/4.4.1, 4.4.3, and A.4; v1 only. |
| [AMemGym](https://arxiv.org/html/2603.01966v1) | Interactive evaluation and diagnostics | Sections 3.1-3.4 and 4.1-4.2; v1 only. |

These readings inform proposed controls, not a completed model experiment. The note distinguishes source observations from our proposed probe-isolation and cost-accounting rules. No inherited review labels were upgraded.

## Further mathematical review

The [external review packet](../research/EXTERNAL_REVIEW_PACKET_2026-09-19.md) adds two mathematical readings on September 19, 2026:

| Source | Read scope | Open comparison |
|---|---|---|
| [Functional Compression through Graph Coloring](https://www.mit.edu/~medard/2010papers/funccomp.pdf) [@functionalcoloring2010] | Hosted manuscript II-A/B and II-C/III-A through Theorem 13; no proof audit or journal-version comparison | The exact signature argument is a characteristic-graph special case; asymptotic rates do not directly give the hard-cardinality, nested-message result. |
| [Causal successive refinement, v2](https://arxiv.org/pdf/1901.01356v2) | II-A/B Definitions 1–2, Theorem 1; III-B Theorems 3–4; no proof audit | Account for source-aware encoders and later decoders retaining earlier messages. |

The packet gives exact theorem-transfer questions rather than novelty certification. No external review has yet occurred.

The [September 19 scaling literature check](../research/SCALING_LITERATURE_CHECK_2026-09-19.md) revisits the Doshi et al. manuscript above and adds two primary-source readings:

| Source | Review scope on September 19, 2026 | Implication and limit |
|---|---|---|
| [A direct sum theorem in communication complexity via message compression, v2](https://arxiv.org/pdf/cs/0304020v2) [@jain2003compression] | Introduction; Section 2.3 Definition 2 and Facts 6–7; Theorem 4 and Corollary 3 statements; no full proof audit | Information superadditivity across independent copies is established machinery; arbitrary joint encoders do not make that proof step new. |
| [Optimal Direct Sum and Privacy Trade-off Results, v1](https://arxiv.org/pdf/0807.1267v1) [@jain2008directsum] | Section 1.1, Theorem 1, Definition 1, and Section 3.2; no full proof audit; the detailed argument is quantum and analogous classical proofs are omitted in the manuscript | Classical one-way direct-sum scaling and indexed-copy query formulations are established; overall-output success and decoder access differ from our one-bit intermediate state and uniform single-query loss. |

The remaining priority question concerns the specific four-bit construction, exact 3k attainment threshold, and quantitative gap at 2k. The check supports attribution to established functional-compression and information methods; it does not certify novelty of those local results. Version and review statements apply only to the linked primary material. No inherited catalog metadata or review labels were upgraded.

## Joint coding and asymptotic thresholds

The [September 21 joint-coding note](../research/JOINT_BLOCK_CODING_2026-09-21.md)
records two additional primary readings. Polyanskiy and Wu's
[6.441 notes](https://ocw.mit.edu/courses/6-441-information-theory-spring-2016/pages/lecture-notes/)
[@polyanskiywu2016coding], Chapter 7.1's setup and Chapter 24 Theorems 24.1-24.2
with Section 24.2.1, provide the standard fixed-length coding foundations.
Basu et al. [v2](https://arxiv.org/html/2204.02586v2) [@basu2022hypergraph],
Sections II-A4 and V-B/Theorems 9-10, add a close cascade comparison.
The note states the access differences and priority limits; neither reading
is a full proof audit. Review date: September 21, 2026. Inherited source
metadata and review labels remain unchanged.

## Harness implementation

Read [the survey](../research/CONTEXT_MANAGEMENT_SURVEY_2026-09-16.md) alongside [the pinned snapshots](harness-snapshots/2026-09-16/README.md). Distinguish output truncation, observation masking, summaries, native opaque state, archives, and KV policies. Client source cannot reveal a remote service's private compactor or training objective.

## Provider contracts

The September 18 review checked [OpenAI compaction](https://developers.openai.com/api/docs/guides/compaction), [OpenAI caching](https://developers.openai.com/api/docs/guides/prompt-caching), [Anthropic preserved thinking](https://platform.claude.com/docs/en/build-with-claude/preserved-thinking), and [Anthropic context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing). These are living documents; the [protocol](../docs/EXPERIMENT_PROTOCOL.md) records their implications, not a permanent guarantee about all models.

The [September 19 subscription transport review](../research/CODEX_SUBSCRIPTION_TRANSPORT_2026-09-19.md) checks official Codex authentication, model selection, non-interactive execution, configuration, and pricing documentation against the installed CLI. Existing ChatGPT sign-in is verified, while complete request isolation, underlying retry bounds, and conservative subscription charges remain unresolved. These are dated client observations, not claims about inaccessible server internals.

## Before citing historical compaction data

Read [the qualified inspection](../research/COMPACTION_FRONTIER_REVERSE_ENGINEERING.md). Keep the supplied release's provenance, recovery procedure, and limitations attached to every use. It cannot establish a hidden model's full reasoning or exact compaction algorithm.

## Decoder-complete rate-two certificate

The [new proof](../research/DECODER_COMPLETE_FRONTIER_2026-09-21.md) adds a sharply certified converse allowing all decoder pairs. On September 21, 2026, the following primary material was read:

- Polyanskiy and Wu, [Chapter 25](https://ocw.mit.edu/courses/6-441-information-theory-spring-2016/5721b7df786b416dadad7c7bb3364d00_MIT6_441S16_chapter_25.pdf), Section 25.2, Theorem 25.2 and support-condition remarks, pages 258-259. This extends the existing reading to rate-distortion supporting objectives; it is not a full proof audit of the chapter. [@polyanskiywu2016coding]
- Dupuis, Yu, and Willems, [author-hosted ISIT 2004 slides](https://www.comm.toronto.edu/~weiyu/ab_isit04.pdf), title page and slides 11-16. Strategy alphabets and numerical duality are established prior art. This is a presentation reading, not a review of a journal/proceedings paper. [@dupuis2004strategies]
- Basu et al. [v2](https://arxiv.org/html/2204.02586v2), II-A4 and V-B, Theorems 9-10, revisited for the cascade comparison. The recorded review scope remains bounded; no full-proof upgrade.

The specific all-decoder numerical separation is the candidate contribution. Targeted searches did not settle priority; no external reviewer was contacted. Inherited broad-corpus review labels remain unchanged.

## Historical workflow evidence used in the September 22 replay

The [historical handoff note](../research/HISTORICAL_WORKFLOW_REPLAY_2026-09-22.md)
reads the four final worker-ledger slices, the saved continuation dispositions,
and the pure `classify_attempt`/`exact` functions in
[the continuation preparer](../scripts/prepare_transfer_continuation.py).
The [extraction module](../experiments/dependency_memory/workflow_replay/evidence.py)
pins original file hashes and retains array positions and record hashes. The
[continuation record](../docs/TRANSFER_CONTINUATION.md) supplies historical context.
These are internal primary artifacts, not newly reviewed academic publications.
No bibliography metadata or inherited review label is upgraded. Their real
transport observations support counterfactual handoff tests, not an attribution
of those failures to compaction or a measurement of deployed memory savings.

## September 29 Luna 6 development transport refresh

Read the official [app-server documentation](https://learn.chatgpt.com/docs/app-server)
on model listing, thread/turn calls, usage and reroute events; the
[Luna 6 model page](https://developers.openai.com/api/docs/models/gpt-6-luna)
on identifier, reasoning options and context/output limits; and
[Codex pricing](https://learn.chatgpt.com/docs/pricing) on Standard token-credit
rates. These living pages were opened September 29, 2026. Focused bibliography
keys are `openai-codex-appserver2026`, `openai-gpt6-luna2026` and
`openai-codex-pricing2026`. No academic corpus review status changes.

The [separate development launch](../experiments/dependency_memory/workflow_eval_live/CONTRACT.md)
uses the local client/catalog and a no-auth loopback audit to check actual
serialization. Current CLI 0.158.0-alpha.2.1 moves base instructions into a
developer message and tools into an additional-tools item. This is a checked
client observation, not an inference about provider internals. Published token
rates support planning-credit accounting, not a claim of measured account debit.

## October 1 source-only scope-inference design

Read Mokhov, Mitchell and Peyton Jones's [ICFP 2018 final manuscript](https://www.microsoft.com/en-us/research/wp-content/uploads/2018/03/build-systems-final.pdf),
Sections 2.2 and 4.2.2–4.2.4, for dynamic dependencies, verifying traces and
constructive reuse [@buildsystems2018]. Review is bounded; full proofs, replication
and the 2020 revision remain unreviewed. See the [design note](../research/SCOPE_INFERENCE_DESIGN_2026-10-01.md).

Reopened the official [Luna model page](https://developers.openai.com/api/docs/models/gpt-6-luna),
[app-server documentation](https://learn.chatgpt.com/docs/app-server) and
[Codex pricing](https://learn.chatgpt.com/docs/pricing) on October 1. Standard Luna
rates remain 2.5/0.25/12.5 credits per million input/cached/output tokens; the page
distinguishes credit rates from included-usage consumption. The fresh local CLI
0.159.2 loopback audit is a separate client observation. No server-internal
isolation or attributable account debit is inferred.

## October 7 rollback pilot design

The [design review](../research/ROLLBACK_PILOT_DESIGN_2026-10-07.md) and
[unperformed protocol](../experiments/dependency_memory/rollback_pilot/DRAFT_PROTOCOL.md)
compare retaining a failed branch against removing it with an identical lesson.
These are bounded primary readings; no paper was replicated, inherited archive
review label upgraded, or new experimental result added.

| Source | Reading on October 7, 2026 | Relevance |
|---|---|---|
| [Thought Rollback v1](https://arxiv.org/html/2412.19707v1) [@chen2024thoughtrollback] | Sections 3.3 and 4.1-4.4 | Checkpoint revision and error analysis are prior art |
| [LongSeeker v1](https://arxiv.org/html/2605.05191v1) [@lu2026longseeker] | Sections 3.1-3.4 and 4.1-4.2 | Direct suffix-removal precedent within a larger operation set |
| [ARC v1](https://arxiv.org/html/2601.12030v1) [@arc2026] | Sections 3.1-3.3 reread; Section 4.3 ablation read | Active memory revision and summary/checklist controls |
| [SCoRe v2](https://arxiv.org/html/2409.12917v2) [@kumar2024score] | Abstract, Section 3 and Sections 6.1-6.2 | Self-correction assumptions, regressions and parallel-attempt controls |
| [EvalPlus](https://arxiv.org/abs/2305.01210v3) [@liu2023evalplus] | v3 abstract/metadata and [official repository](https://github.com/evalplus/evalplus) evaluation/Docker sections | Tests for terminal grading; full paper and implementation unreviewed |
| [LiveCodeBench](https://arxiv.org/abs/2403.07974v2) [@jain2024livecodebench] | v2 abstract/metadata and [author project page](https://livecodebench.github.io/) evaluation/date filtering | Candidate coding cohort; release, task IDs and license remain unpinned |
| [MATH-500](https://huggingface.co/datasets/HuggingFaceH4/MATH-500) [@math500dataset] | Publisher schema/viewer | Candidate later transfer set; no corpus downloaded or evaluated |

Rechecked the official [Luna page](https://developers.openai.com/api/docs/models/gpt-6-luna),
[app-server documentation](https://learn.chatgpt.com/docs/app-server) and
[Codex pricing](https://learn.chatgpt.com/docs/pricing), using existing bibliography
keys. Read the [reasoning guide](https://developers.openai.com/api/docs/guides/reasoning)
for output caps, incomplete responses and stateless encrypted reasoning
[@openai-reasoning2026]. The design separates API dollars from subscription
planning credits and public documentation from the local CLI/schema observations.
No present account access, enforceable app-server output cap or private provider
mechanism is established by these readings.

## October 8 rollback experiment review

The [review handoff](../docs/ROLLBACK_REVIEW_HANDOFF_2026-10-08.md) expands the
unperformed pilot into task, controller, analysis and later-policy specifications.
Reopened the official Luna model and reasoning guides for pricing and total
generated-token limits; existing keys `openai-gpt6-luna2026` and
`openai-reasoning2026` apply. No current account or live endpoint was tested.

Read the [official LiveCodeBench README](https://github.com/LiveCodeBench/LiveCodeBench),
Dataset Versions and Evaluation sections, and the
[lite dataset card](https://huggingface.co/datasets/livecodebench/code_generation_lite)
and [original dataset card/viewer](https://huggingface.co/datasets/livecodebench/code_generation)
[@livecodebench-datasets2026]. This establishes the variant distinction and
available metadata, not a pinned release or verified runner. The original viewer
exposed partial reserved-test fields for ten preview tasks; their IDs are excluded
in [the task specification](../experiments/dependency_memory/rollback_pilot/TASKS_AND_GRADING.md).
No full source review, source-code execution, corpus download, license resolution,
model result or inherited archive-review upgrade is added.

## October 8 rollback implementation intake

The [bounded source record](../provenance/rollback_coding_source_review_2026-10-08.json)
pins candidate lite dataset revision `0fe84c3912ea0c4d4a78037083943e8f0c4dd505`.
Statically read its [loader](https://huggingface.co/datasets/livecodebench/code_generation_lite/blob/0fe84c3912ea0c4d4a78037083943e8f0c4dd505/code_generation_lite.py)
release selector, feature declaration and file iteration, plus the pinned card.
This is a bounded implementation reading; no loader execution or corpus import.

The selector includes six files for release_v6. The loader's MIT label and card's
generic Creative Commons tag do not resolve source-specific permissions. No
dedicated reference-solution field is declared; opaque metadata contents remain
uninspected. No new task/private-test preview IDs are exposed. Keep the real coding
cohort gate open; do not treat metadata as a reference or licensing audit.

## October 8 subscription route refresh

Read the official [authentication](https://learn.chatgpt.com/docs/auth),
[app-server](https://learn.chatgpt.com/docs/app-server),
[configuration](https://learn.chatgpt.com/docs/config-file/config-reference),
[model selection](https://learn.chatgpt.com/docs/models) and
[subscription pricing](https://learn.chatgpt.com/docs/pricing) pages for the
user-selected GPT-6 Luna route. Reopened the
[model page](https://developers.openai.com/api/docs/models/gpt-6-luna) for its
published envelope. The bounded reading establishes documented subscription
sign-in, scriptable protocol, current credit rates and rollout tracking. It
does not establish a configurable per-response output cap or an immutable
subscription model revision. The [versioned implementation finding](../research/ROLLBACK_SUBSCRIPTION_2026-10-08.md)
separates those sources from actual installed-client mock observations and live
calibration. No inherited source-review status is upgraded.

## November 6 coding-task inputs

The [fresh controller manifest](../experiments/dependency_memory/results/context_controller_2026-11-06/manifest.json)
pins eight historical changes from cachetools, sqlparse, pathspec and Click.
Original PR metadata, commit identities, archive hashes, reference changes and
test outcomes remain in that study's intake and evidence directories. These are
experimental code inputs, not newly reviewed literature or additions to the
inherited paper corpus. Use the [findings](../research/CONTEXT_CONTROLLER_FINDINGS_2026-11-06.md)
for the descriptive native-agent result and its limits; the focused bibliography's
existing decision/information-theory readings retain their separate scope.

The separate [fine-view controller manifest](../experiments/dependency_memory/results/context_controller_v2_2026-11-06/manifest.json)
pins eight further changes from packaging, dateutil, loguru and itsdangerous.
The controller was frozen before intake; all original-suite, failing-regression
and reference-repair checks are retained, including setup failures. These are
experimental code inputs, not literature review upgrades. The
[environment note](../experiments/dependency_memory/context_controller_v2/ENVIRONMENT.md)
records the November 6 check of official native non-interactive execution
documentation [@openai-codex-noninteractive2026] and distinguishes it from executable/catalog observations and
inaccessible provider state.

The [fine-view findings](../research/CONTEXT_CONTROLLER_V2_FINDINGS_2026-11-06.md)
distinguish live coding outcomes from source-output diagnostics and document
the mismatch between some upstream grading assertions and the symptom-only
task prompts. Neither inspection upgrades these task inputs into general
evidence of tool efficacy or a literature novelty claim.

The subsequent [test-runner amendment](../experiments/dependency_memory/results/context_controller_v2_2026-11-06/runtime_correction/AMENDMENT.md)
is supported by a bounded November 6 reading of the official Python 3.12
multiprocessing documentation: spawn semantics and safe main-module imports
[@python312-multiprocessing]. An original/corrected local sandbox fixture and
the public loguru multiprocessing module provide the execution evidence. This
standard entry-point correction is separate from the controller and from model
performance; one original timeout and its missing usage remain in the study.

### November 6 decision-tool continuation

Rechecked Hay et al. (2012), introductory metalevel formulation and the
myopic-policy stopping discussion (definition 6), for the finite probe planner.
The bounded model and exact expectations are an engineering application, not
a novelty claim or calibrated code-repair probability. Other sections are not
newly reviewed. The official non-interactive Codex page, now redirecting to
learn.chatgpt.com/docs/non-interactive-mode, was rechecked only for JSON event
output and ephemeral client session files; it does not establish hidden server
state or timeout accounting. The [development protocol](../experiments/dependency_memory/decision_tools/PROTOCOL.md)
records these scopes and requires binding the installed client before launch.

### November 18 bounded receipts and failing test IDs

- Kuzuoka, Kimura and Uyematsu (2008), introduction and Section II setup in
  arXiv v1. One common code and complementary decoder side information
  establish the background for reversible pair messages. The local theorem
  adds a delayed pair cue, intermittent disclosure and selectable paid
  reads. [Original paper](https://arxiv.org/pdf/0802.1567)
- Revisited the introduction and action/observation setup of the
  side-information vending-machine paper for priced acquisition. The
  citation register retains the 2009 preprint key. Reviewed the published
  version for the model description. [Journal version](https://web.stanford.edu/~tsachy/pdf_files/Source%20Coding%20with%20a%20Side%20Information%20Vending%20Machine.pdf)
- Dorfman (1943), the pooling procedure and equations (1)–(3). A negative
  pooled test clears its constituents. Recording this fact after a fully
  observed run has a different cost model from performing a pooled assay.
  [Original article](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf)
- Cover (1973), abstract, indexing proposition and inverse procedure. The
  rank of a fixed-weight set supplies the sparse-list coding precedent.
  The paper is cited for enumeration, with a separate elementary counting
  argument for the present overflow requirement. [Original article](https://isl.stanford.edu/~cover/papers/transIT/0073cove.pdf)
- Liu and Pikhurko (2025), v2 abstract and opening of Section 1. A family
  of small sets contained in every larger set defines the finite Turán
  parameter used in the overflow reduction. We reviewed the definition
  and complement identity. [Authors' paper](https://arxiv.org/html/2501.15457v2)
- Zhao's Fall 2017 MIT course, Lecture 2 notes by Chen, §2.1. Reviewed
  Mantel's finite bound, the degree-sum proof and the extremal balanced
  bipartite graph used for two failing IDs. [Course notes](https://yufeizhao.com/gtac/fa17/gtac17.pdf)

### November 23 public repair observation

Read the original posting and reporter's later clarification on TOMLKit
issue #675. The original gave an input and a bulk-update exception. The
clarification described an unrelated table entry disappearing even when
the output serialized. The [development check](../research/REPAIR_HANDOFF_DIRECTION_2026-11-23.md)
keeps these two sources of expected behavior distinct. [Original issue and discussion](https://github.com/python-poetry/tomlkit/issues/675)

### November 23 late-reference comparison

Hamming's parity-check construction corrects one error, with extended parity
detecting doubles. Heden and Güzeltepe §2.1 describe the established
construction of mixed single-symbol codes by summing elements of disjoint
subspaces. These supply the coding precedents for the block construction.
[Hamming, original paper](https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf)
and [Heden and Güzeltepe, §2.1](https://hrcak.srce.hr/en/file/207090).

Gál and Miltersen define systematic representations and charge access
to stored bits. Lenz et al. define protection of a function under
corruption of a systematic word. Our receiver instead has a clean
summary, a later reference, and a choice of initial coordinates to
reread. Carter and Wegman define pairwise collisions for a random choice
of a hash function. Reviewed the BRICS abstract, the function-correcting
paper's setup and definition, and the hashing paper's collision criterion.
[Gál and Miltersen](https://www.brics.dk/RS/03/44/index.html),
[Lenz et al.](https://yaakobi.net.technion.ac.il/files/2024/02/80_FCC_IT23.pdf)
and [Carter and Wegman](https://research.ibm.com/publications/universal-classes-of-hash-functions--1).

Dass and Madan's introduction and definitions identify an affected
sub-block under a specified low-density burst model, extending the
Wolf–Elspas error-location tradition. Their restriction on admissible
patterns matters for comparison with arbitrary within-group verdicts.
[Original study](https://www.kurims.kyoto-u.ac.jp/EMIS/journals/AUA/acta33/Paper14-Acta33-13.pdf).

## Test selection and retry decisions, November 26, 2026

Kim and Porter studied test selection from earlier test sessions under a fixed budget. Their work establishes prior art for using history to prioritize a test. Durieux and colleagues studied human-initiated restarts on Travis CI. Ge and Zhang studied changed outcomes on rerun GitHub Actions builds across Java projects. These results motivate separate measurements for choosing a test, rerunning an unchanged check, and commissioning another code edit. [Kim and Porter](https://www.cs.umd.edu/users/aporter/Docs/icse2002.pdf) · [Durieux et al.](https://arxiv.org/abs/2003.11772) · [Ge and Zhang](https://arxiv.org/abs/2602.02307)

We inspected the pinned Exercism statements and tests, four shards of the SWE-rebench trajectory release, and both workflow tables in the replication archive accompanying Shah et al. The latter paper reports a filtered analytic cohort. Our run-ID reconstruction uses the shipped tables, whose denominators and recorded event types differ. The trajectory release supplies benchmark tool receipts. GitHub documents the trigger SHA and ref retained when rerunning an Actions workflow. [Exercism snapshot](https://github.com/exercism/python/tree/479f11b44b02337b0413e805b948491c2179615a) · [Trajectory release](https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard-trajectories) · [Shah et al.](https://arxiv.org/abs/2604.18334) · [Replication archive](https://doi.org/10.5281/zenodo.17867301) · [GitHub rerun semantics](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs)

## Historical review handoffs, November 24, 2026

The SWE-bench Verified report gives a worked warning-string example. The issue supplies a behavioral problem and the test also requires particular prose. Song et al.'s abstract and publisher summary describe a system that retrieves passages from developer conversations for code refinement. Nujhat's repository abstract describes historical snapshot resets and execution-based review grades. The thesis PDF is under embargo until September 30, 2028. The comparison uses the public abstract and does not establish what other controls the full thesis includes. [SWE-bench Verified](https://openai.com/index/introducing-swe-bench-verified/) · [Conidfine](https://doi.org/10.1016/j.neunet.2026.108650) · [TU Delft thesis record](https://repository.tudelft.nl/record/uuid:26ae7d55-b89c-4498-8472-1f5491832bd5)

The Click maintainer decided how single choices should appear on June 30, 2023. SymPy's reviewer requested the unevaluated power on December 8, 2025. The separate integer-conversion issue supplies an earlier diagnostic. The research package records the publication and edit timestamps, original source revisions and changed tests. [Click decision](https://github.com/pallets/click/pull/2365#issuecomment-1614987153) · [SymPy review](https://github.com/sympy/sympy/pull/28696#discussion_r2598421170) · [SymPy integer issue](https://github.com/sympy/sympy/issues/28221)

## Conditional repair and multiple acceptable outputs, November 26, 2026

Chandra and colleagues use expression-value substitution to identify possible repairs. Nopol collects branch outcomes and program values to synthesize Java conditions. Lin and colleagues describe the origin and scope of the 40-program QuixBugs release. Claessen and Hughes describe executable properties and generated tests. The resulting comparison around agent retry costs is recorded in the [study report](../experiments/dependency_memory/results/repair_feasibility_2026-11-26/REPORT.md). [Angelic Debugging](https://homes.cs.washington.edu/~bodik/ucb/Files/2011/icse11.pdf) · [Nopol](https://arxiv.org/abs/1811.04211) · [QuixBugs](https://jkoppel.github.io/QuixBugs/quixbugs.pdf) · [QuickCheck](https://research.chalmers.se/en/publication/?id=237427)
