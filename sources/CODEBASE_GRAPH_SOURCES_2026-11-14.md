# Sources for the codebase graph specification

November 14, 2026. Bounded documentation review for
[graph specification draft 0.2](../research/CODEBASE_GRAPH_CONTRACT_2026-11-14.md).
This supplements the [November 13 review](CODEBASE_MODEL_SOURCES_2026-11-13.md)
without changing its pinned implementation observations or source-review status.

| Primary source | Material read | Scope |
|---|---|---|
| [Joern Code Property Graph Specification 1.1](https://cpg.joern.io/) | Overview; METHOD, MEMBER, CALL node; AST; CallGraph CALL and RECEIVER; REF; external/unknown entity descriptions | Precedent for typed layered graphs, separate site/method identities and source anchoring. Living page checked November 14, 2026; no frontend implementation, resolver soundness or completeness audit. Key: joern-cpg-spec11. |
| [CodeQL: Analyzing control flow in Python](https://codeql.github.com/docs/codeql-language-guides/analyzing-control-flow-in-python/) | About analyzing control flow; ControlFlowNode and its try/finally example; BasicBlock and mutually exclusive block examples | Syntax/flow identity and scope distinctions. Living page checked November 14, 2026. No query execution, library-version pin or verification of all reachability semantics. Key: codeql-python-control-flow. |

The dispatch, shared-map and file-projection examples are authored here. They
are not examples reported by these systems, extractor measurements or a
literature-wide novelty comparison. The declared tiny language is narrower
than unrestricted Python. No new CodeGraph version was inspected or executed.

## Agent-navigation audit addendum

The subsequent [design audit](../research/CODEBASE_NAVIGATION_MODEL_AUDIT_2026-11-14.md)
adds the following bounded readings on the same date. No implementation was
installed or executed, and no reported benchmark was replicated.

| Primary source | Material read | Scope |
|---|---|---|
| [CodeGraph types at f72c9d2](https://github.com/colbymchenry/codegraph/blob/f72c9d2efb14454ff4f9fd7b8460abd82f19a287/src/types.ts#L1) | Lines 1–135 re-read; node and edge kind declarations | Existing implementation pin retained. Blob `b16f55c9edfe68c7588b5700a39c1360c546dd33`. Declared relationships, not a coverage guarantee. Key: codegraph-f72c9d2. |
| [Aider repository map](https://aider.chat/docs/repomap.html) | Using a repo map and Optimizing the map, re-read | Precedent for dependency-ranked context and subsequent source inspection. Living documentation, not an independently measured benefit. Existing key: aider-repomap2026. |
| [Ouyang et al., RepoGraph, arXiv v2](https://arxiv.org/html/2410.14684v2) | Abstract/metadata; Sections 3.1–3.2; setup and metrics in 4.1; error categories in 5.4 | Representation-to-agent-action precedent. No full proof, code, benchmark or result-table audit; no quantitative performance claim imported here. Key: ouyang2025repograph. |
| [Jinja Environment.overlay](https://github.com/pallets/jinja/blob/48b0687e05a5466a91cd5812d604fa37ad0943b4/src/jinja2/environment.py#L386) | Lines 386–452 at the existing b1 base commit | Source interpretation for the retained async-overlay question. Blob `f062e40740d44098aa5b1dcfeab1cde04c173cc6`; commit `48b0687e05a5466a91cd5812d604fa37ad0943b4`. This audit does not import or execute Jinja, inspect a new task population, or measure a counterfactual agent outcome. |

The local source and saved-record paths are enumerated in the audit. Existing
frozen manifests and archive-audit results remain the authority for those past
observations; a new reading does not rerun or upgrade them.
