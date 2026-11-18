# Sources for the codebase evidence model

November 13, 2026. Bounded source review supporting
[foundation version 0.1](../research/CODEBASE_EVIDENCE_MODEL_2026-11-13.md).
This review adds no benchmark execution or independent certification of the
foundation's proofs. Existing archive review labels are unchanged.

## Mathematical foundations

| Source | Material read | What it supports and what remains separate |
|---|---|---|
| [Buhrman and de Wolf, Complexity Measures and Decision Tree Complexity](https://homepages.cwi.nl/~rdewolf/publ/qc/dectree.pdf) | Introduction, the address-function example in Section 2.1, certificate definition in Section 4.1 and sensitivity definition in Section 4.2. The older author-hosted 1999 version was also inspected for readable definitions. | Decision-tree and certificate complexity are established. The marked-record promise problem and routing-tree arguments in the foundation have their own explicit assumptions and written proofs. No comprehensive theorem audit or priority claim. Key: buhrman2002decisiontrees. |
| [Rubinfeld, Tamir, Vardi and Xie, Fast Local Computation Algorithms](https://arxiv.org/html/1104.1377v1) | Abstract, Introduction, Section 2.1 and Definitions 2.1-2.5; metadata from arXiv v1. | Access to parts of a consistent output, with time, memory and error guarantees, is an established model. It does not prove that repository tasks have local solutions. Key: rubinfeld2011local. |
| [Vitter, Algorithms and Data Structures for External Memory](https://www.ittc.ku.edu/~jsv/Papers/Vit.IO_book.pdf) | Abstract, Section 2.1 parameters and resource measures, and Chapter 3's distinction between search and output cost. | Separate input size, memory, transfer size, queries, output, storage and computation. This is an analogy for accounting, not an assertion that LLM context obeys a disk model. Preferred citation gives 2006; the hosted volume has 2008 copyright/front matter. Key: vitter2006external. |
| [Cousot and Cousot, Abstract interpretation](https://www.di.ens.fr/~cousot/COUSOTpapers/POPL77.shtml) | Authors' summary and bibliographic entry. | Mathematical relations between semantic abstractions have established foundations. No full proof review or certification of a code graph extractor. Key: cousot1977abstract. |
| [Reps, Horwitz and Sagiv, Precise Interprocedural Dataflow Analysis Via Graph Reachability](https://research.cs.wisc.edu/wpis/abstracts/popl95.abs.html) | Authors' abstract. | The stated polynomial precise analysis applies to finite dataflow facts and distributive transfer functions. This is not a theorem for unrestricted program behavior or the CodeGraph resolver. Key: reps1995reachability. |

The existing focused readings of Hay et al., Tishby et al., Golovin and Krause,
and Doshi et al. retain the scopes recorded in the
[reading guide](READING_GUIDE.md). They supply sequential decision, compression,
conditional greedy, and functional-compression background, respectively.
[@hay2012computations; @tishby2000bottleneck; @golovin2017adaptive;
@functionalcoloring2010]

## CodeGraph implementation mapping

Repository: [colbymchenry/codegraph](https://github.com/colbymchenry/codegraph).
All implementation statements here refer to commit
`f72c9d2efb14454ff4f9fd7b8460abd82f19a287`, not an unpinned current release.
The following ranges were inspected through GitHub file reads. Blob IDs identify
the complete upstream files; a listed range is the bounded review scope, not a
claim that every line of the file was audited. Key: codegraph-f72c9d2.

| Source and inspected lines | Git blob SHA | Model connection |
|---|---|---|
| [src/types.ts, 1-135](https://github.com/colbymchenry/codegraph/blob/f72c9d2efb14454ff4f9fd7b8460abd82f19a287/src/types.ts#L1) | `b16f55c9edfe68c7588b5700a39c1360c546dd33` | Explicit node and relationship kinds support a typed graph model. Their names alone do not establish semantic completeness. |
| [src/db/schema.sql, 150-185](https://github.com/colbymchenry/codegraph/blob/f72c9d2efb14454ff4f9fd7b8460abd82f19a287/src/db/schema.sql#L150) | `944e5ffc89f6c8b69791223548646131a836321c` | Edge identity includes source, target, kind and call-site coordinates; distinct sites can produce parallel edges. |
| [src/resolution/index.ts, 1927-2095](https://github.com/colbymchenry/codegraph/blob/f72c9d2efb14454ff4f9fd7b8460abd82f19a287/src/resolution/index.ts#L1927) | `8ab2d3ad3af5ad05c0a198059b8ed562fa38aea3` | Framework/import/name strategies, early returns, visibility guards and maximum-confidence selection are explicit operational rules. The inspected coordinator supplies no probability calibration or global soundness proof. |
| [src/mcp/tools.ts, 4327-4395](https://github.com/colbymchenry/codegraph/blob/f72c9d2efb14454ff4f9fd7b8460abd82f19a287/src/mcp/tools.ts#L4327) | `26291008cb48b30ab1510652d3601a62e1990165` | Restart ranking uses selected edges in both directions, alpha 0.25 and exactly 25 iterations; dangling vertices retain mass. Repeated adjacency entries preserve edge multiplicity. The code, rather than the comment saying convergence, fixes the iteration count. |
| [src/mcp/tools.ts, 5208-5370](https://github.com/colbymchenry/codegraph/blob/f72c9d2efb14454ff4f9fd7b8460abd82f19a287/src/mcp/tools.ts#L5208) | `26291008cb48b30ab1510652d3601a62e1990165` | File aggregation, penalties, seed filtering, named-target protection and lexical corroboration make the complete selector more than a top-k vertex rule. |
| [docs/design/explore-budget-allocation.md, 193-249](https://github.com/colbymchenry/codegraph/blob/f72c9d2efb14454ff4f9fd7b8460abd82f19a287/docs/design/explore-budget-allocation.md#L193) | `83b6b1a523a98d46c617a7e649e5ead3fc1530ee` | The design specifies score-based weights, admission thresholds, floors and caps. These are concrete engineering constraints, not a demonstrated optimum for coding-task loss. |

The foundation's restart-walk task law is our hypothetical analysis model. It is
not a measured task distribution or a claim made by the implementation. Its
single-evidence, equal-cost optimum does not extend automatically to file
budgets, multiple required records, missing edges or an LLM decoder.

No files from CodeGraph were installed or executed for this foundation. This
source note does not assess its benchmark claims, runtime performance or security.

## Relation to local research

The [finite inspection model](../experiments/dependency_memory/codebase_policy/MODEL.md)
already declares known worlds, deterministic observation tables, terminal repairs
and Bellman optimization. The [collision auditor](../research/COMPACTION_COLLISION_AUDIT_2026-09-21.md)
already requires a common acceptable action across a whole ambiguity class.
The new foundation consolidates those principles and makes graph extraction and
evidence discovery explicit. Its proposed extensions remain unperformed.
