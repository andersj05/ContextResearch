# Literature for draft 0.4 evidence recovery

November 14, 2026. Bounded primary-source readings for the
[central model](../research/CODEBASE_MODEL.md). The earlier
[foundation](CODEBASE_MODEL_SOURCES_2026-11-13.md),
[graph](CODEBASE_GRAPH_SOURCES_2026-11-14.md) and
[relational](CODEBASE_RELATIONAL_MODEL_SOURCES_2026-11-14.md) readings retain
their recorded scope. No external implementation or benchmark was executed.

| Primary source | Material inspected | Use and limit |
|---|---|---|
| [Catay, Ozluk and Unluyurt, 2008](https://research.sabanciuniv.edu/id/eprint/10930/1/catay_ozluk_unluyurt.pdf) | Introduction, equation (1), independent series-system assumptions and the adjacent-order rule on page 1; institutional metadata page | Direct precedent for expected prefix-weighted probe cost and ordering by c/(1-p). The paper explicitly attributes this elementary rule to earlier work. We do not attribute its invention to this paper or claim a novel ordering theorem. Precedence-constrained ant-colony methods were not audited. Key: catay2008sequential. |
| [LocAgent, ACL 2025](https://aclanthology.org/2025.acl-long.426.pdf) | Sections 3.1-3.2, tool table, and Section 5.6/Table 6; official Anthology metadata | Entity search, typed traversal, source detail levels and indexing ablations are close precedents. No benchmark replication or general extraction guarantee. Bibliography follows current Anthology author metadata, which names Robert Tang; the inspected PDF title page uses Xiangru Tang. Page-range metadata is omitted because the retrieved PDF and landing metadata differ in apparent length. Key: chen2025locagent. |
| [CodexGraph, NAACL 2025](https://aclanthology.org/2025.naacl-long.7.pdf) | Introduction and Sections 3.1-3.2, including the Python schema, shallow indexing and graph-query interaction; official Anthology metadata | A shared code-graph schema and agent queries already exist. This research system is distinct from colbymchenry/CodeGraph in the earlier pinned implementation note. No semantic soundness or benchmark result imported. Key: liu2025codexgraph. |
| [GraphCoder, arXiv v1](https://arxiv.org/html/2406.07003v1) | Section 3's context graph and slicing definitions, overview of Section 4; arXiv title/author record | Structural context and coarse-to-fine retrieval precedent. The source inspected is v1, June 11, 2024; the landing page also lists a later v2, which is not the review target. No performance replication or placeholder DOI copied from v1. Key: liu2024graphcoder. |
| [CodePlan](https://arxiv.org/pdf/2309.12499) | Overview, Section 2.1 workflow and Section 2.2.1 dependency graph/update definitions; arXiv metadata | Prior dependency-guided editing, change propagation and incremental maintenance. No proof that every stated may-impact relationship is semantically complete; benchmark claims are not adopted. Key: bairi2023codeplan. |
| [Yamaguchi et al., Code Property Graphs](https://fabianyamaguchi.com/files/2014-ieeesp.pdf) | Abstract; Sections II-III and the opening definition/construction in IV; author publication list | Typed attributed multigraphs, composed traversals and combined program representations are established. No vulnerability benchmark or frontend audit. Key: yamaguchi2014cpg. |
| [Horwitz, Reps and Sagiv, Demand Interprocedural Dataflow Analysis](https://research.cs.wisc.edu/wpis/papers/fse95a.pdf) | Abstract and Introduction, including demand selection and update motivation | Selective analysis has established algorithmic foundations. No general theorem for Python extraction or agent inference is imported. Key: horwitz1995demand. |
| [Reps, Horwitz and Sagiv, IFDS](https://research.cs.wisc.edu/wpis/papers/popl95.pdf) | Abstract and introductory definition of valid interprocedural paths | Extends the earlier abstract-only reading to the call/return compatibility distinction. Valid analysis paths are not automatically fully feasible executions. No full proof audit. Existing key: reps1995reachability. |
| [Subramanian et al., Approximate Information State](https://jmlr.org/papers/v23/20-1165.html) | Official JMLR metadata and abstract only | Identifies the existing connection from retained history to reward, observation prediction and planning. No theorem or approximation constant is imported from the unreviewed full paper. Key: subramanian2022information. |

The provenance/possible-world sources already in the bibliography remain
applicable. Green et al.'s positive relational operations and Boolean annotation
definitions were revisited during the audit. Their algebra is not claimed as
new here. Decision-tree indistinguishability remains the background for the
all-required parity task, with the earlier Buhrman/de Wolf review scope intact.

## What the comparison changes

Draft 0.4 makes a narrower contribution claim: a fully specified finite
recovery problem, its elementary exact optimum, executable checks and explicit
failure cases. Its probe-order subproblem is an instance of series-system
testing. Graph construction, structured queries, dependency-guided navigation,
selective analysis and incremental editing are not proposed as new mechanisms.

The new formula uses reliable complete recovery at a fixed incremental price.
That price, the known evidence checklist, independent erasures and exact
returned values are modeling assumptions, not properties established by these
papers. Comparing real tools requires testing those assumptions and accounting
for stronger recovery/search interfaces. This is a bounded positioning review,
not a completed priority search for every recovery/stopping variant.
