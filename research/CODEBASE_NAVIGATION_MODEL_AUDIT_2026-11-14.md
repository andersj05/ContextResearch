# Audit: code relationships for agent navigation

November 14, 2026. The user clarifies the purpose: model relationships in a
codebase so an agent can use tools to understand, navigate and change it.
This is a bounded design and source audit, including interpretation of existing
saved records. It is not a new experiment, benchmark, extractor implementation
or proof of practical gain. C79–C81 and their limitations remain unchanged.

The resulting [central model draft 0.3](CODEBASE_MODEL.md),
[tool contracts](CODEBASE_MODEL_TOOL_CONTRACTS.md) and
[worked questions](CODEBASE_MODEL_WALKTHROUGHS.md) address this audit's design
gaps. Its historical source and packet interpretations retain their scope.

## Finding and correction

The [v0.2 graph draft](CODEBASE_GRAPH_CONTRACT_2026-11-14.md) supplies useful
identity, provenance and semantic distinctions. Its emphasis is premature for
the immediate design question: which relationships help an agent decide what
to inspect next? It leaves the relationship inventory and agent operations too
implicit. The [v0.1 foundation](CODEBASE_EVIDENCE_MODEL_2026-11-13.md) already
models tasks, observations and costs; the missing work is connecting that model
to concrete navigation questions, rather than adding another abstract tuple.

Retain the semantic distinctions, but organize the next iteration around
**agent question → relationship query → source evidence → next decision**.
A candidate navigation link can be useful without certifying an executable
path. An exact structural link can also be irrelevant to the current task.
Fidelity, relevance, usability and downstream benefit need separate assessment.

## Audit findings

| Gap | Evidence inspected | Consequence for the model |
|---|---|---|
| Relationship coverage is too narrow in the worked draft | v0.2 works through calls, storage and containment. Pinned CodeGraph types also declare exports, inheritance, implementations, types, construction, overrides, decorators and navigation routes. | Define a task-oriented relationship inventory before choosing one universal traversal or score. A declaration in a schema does not establish extraction accuracy. |
| The step from graph to tool is underdefined | Local `nav.py` already implements incoming/outgoing candidate walks, source reads and test suggestions with distinct evidence labels. | Specify query inputs, returned witnesses, source ranges, omissions, continuation and the next available action. Conceptual query names are not new MCP endpoints. |
| Graph correctness is being asked to do too much | v0.2 correctly shows that a file path need not lift to a callable path. That does not prevent the file path from being useful for orientation. | Keep coarse navigation views; require finer evidence when making a stronger behavioral assertion. Granularity is a tool choice with a cost. |
| More discovered edges need not answer the question | The saved Jinja state view below identifies cache/extension connections for an async-setting request. | Judge which observations help the task, including cases where reading the target body is sufficient. Graph expansion must have a stopping condition. |
| Availability is not agent use | The closed C80 allocation has zero recorded helper calls in its 19 helper-enabled admissions. Its accounting gap also prevents a complete-cost comparison. | Measure access, adoption, useful evidence and accepted outcomes separately. Do not infer that a graph helped because it was installed. |

These are gaps in the current research framing, not findings of vulnerabilities
or newly demonstrated implementation defects. The local tools already disclose
many of their limitations; the model should incorporate those contracts.

## A relationship inventory tied to questions

The following is a proposed inventory, not a claim that every relation is
implemented. For each relation, the registry must eventually specify endpoint
types, direction, extraction rule, meaning, source witness, scope and omissions.

| Agent question | Relationships worth representing | Useful returned evidence | Current position |
|---|---|---|---|
| Where is this behavior implemented? | Names/terms to candidate symbols; declarations to files/modules; imports and exports | Ranked entry points, signatures, matching source and exact IDs | Local lexical map and source reader exist; relevance remains heuristic |
| What uses this API, and what does it use? | Reference sites and candidate calls in both navigation directions | Call/reference sites with containing definitions and unresolved targets | Local impact tool exists; not complete runtime impact analysis |
| Which implementation supplies this behavior? | Declared types, inheritance, implementations, overrides and construction | Declaration and implementation anchors; unresolved receiver/context conditions | CodeGraph declares several such types; local resolver coverage is narrower |
| What else reads or changes this state? | Access sites, abstract resources, alias candidates and module state | Readers/writers or syntactic access candidates, with the storage abstraction named | Local shared-state view covers direct fields in one lexical class only |
| How is this handler reached or configured? | Registration sites, route/event keys, callbacks, configuration bindings and dependency injection | Registration/configuration source joined to candidate handlers | Requires framework-specific contracts; a generic call edge is insufficient |
| Which tests can help validate this change? | Test mentions, static references, fixture links, observed execution and regression witnesses as separate relations | Candidate test source and why it was selected; execution results only when actually available | Local test finder separates reference paths from lexical matches; it does not establish coverage |
| What else might need coordinated changes? | API/type consumers, shared state, contracts, build/configuration dependencies | Affected candidates with reasons and open boundaries | Advisory impact and batching exist; no independence guarantee |

Documentation, historical co-change and similarity can supply additional search
evidence. They should retain their distinct provenance rather than becoming
unlabeled causal dependencies. A test relation must likewise say whether it
means a name match, an inferred reference, observed execution, or a test that
distinguishes the old and corrected behavior.

## Concrete source audit: Jinja overlay

Use the existing C79 task `b1`, whose prompt concerns an omitted async setting
being lost when creating an overlay. Its frozen
[manifest](../experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/manifest.json)
identifies `pallets/jinja` base commit
`48b0687e05a5466a91cd5812d604fa37ad0943b4`. The original task is explicitly
classified as a simple local case. This audit uses it as a worked relevance
example, not as a representative sample or a fresh task.

The retained
[state-view packet](../experiments/dependency_memory/results/shared_state_development_2026-11-08/views/b1--r1--bundle--read1--root0.json)
is a later offline diagnostic on an old request, not a packet delivered in a
new native episode. It reports these shared-field candidates:

```text
Environment.overlay ── cache ────── Environment._load_template
                    └─ extensions ─ Environment.add_extension
                                   Environment.iter_extensions
```

This is an undirected schematic of navigation associations, not an execution
or dataflow diagram. The packet also includes initialization, source lines,
field-alias warnings and explicit scope. Its target field list is `__class__`,
`__dict__`, `cache`, `extensions`. It does not include `is_async`.

I read the pinned upstream
[overlay body, lines 386–452](https://github.com/pallets/jinja/blob/48b0687e05a5466a91cd5812d604fa37ad0943b4/src/jinja2/environment.py#L386).
The async parameter defaults to false, while the later branch checks whether
the argument differs from the missing-value sentinel before assigning the
child's async state. That combination is directly relevant to the supplied
omission-versus-explicit-override question. The method also copies the parent's
attribute dictionary and constructs the child in local variable `rv`.

The inspected [state extractor](../experiments/dependency_memory/shared_state/inspect.py)
collects attributes directly on the method's first parameter. Its contract
explicitly excludes general alias analysis; it does not follow the child
object through `rv` as a resolved state object. Thus the returned same-class
associations are a different abstraction from the state transition at issue.
This is within the documented limit, not evidence of a violated guarantee.

The design lesson is a source-based judgment: keep full target-source access and
condition expansion on the question. The extra cache/extension neighbors do
not themselves explain the async default. We have not measured how an agent
would use this packet, whether it would distract the agent, or whether another
graph query would improve the repair. The saved source audit and prior model
outcomes remain separate evidence.

## The minimal agent interface to specify next

Let \(q\) be the current question, \(h\) the visible investigation history,
\(\widehat G\) the extracted relation graph, and \(\beta\) a declared response
budget. A navigation operation should return

\[
\operatorname{Nav}(q,h,\widehat G,\beta)
  =(\mathcal W,\mathcal U,\kappa),
\]

where \(\mathcal W\) contains candidate entities, relation witnesses and source
anchors; \(\mathcal U\) identifies omissions and unresolved questions; and
\(\kappa\) supplies continuation/read handles. Query execution and delivery
costs are recorded separately. This is a proposed interface specification,
not a new optimizer, endpoint or theorem.

An initial implementation should support a small vocabulary: locate entry
points; inspect callers/callees; inspect implementations; inspect state users;
find candidate tests; and read the supporting source. Each expansion should
give a reason the candidate was returned. Seeds must come from the question,
search or prior observations; a theorem cannot give them free when the agent
has to discover them.

The backend may know a large graph while the agent sees only a bounded packet.
A graph derived from the same source primarily changes access and computation;
it need not supply additional facts beyond what the source contains. External
documentation and traces can add information, but their access and costs must
then be included. The information-theoretic question concerns retained or
exposed task-relevant distinctions, with a specified task/world distribution.
Repository size or graph entropy alone does not quantify understanding.

## Existing work and the next comparison

Aider's official guide describes a dependency-ranked repository map used to
choose context and subsequent files to inspect. RepoGraph explicitly connects
repository relations to an agent search action and returned graph context.
These are direct precedents for the user's intended goal. The bounded reading
does not certify either system's claims or establish our design's novelty.
[@aider-repomap2026; @ouyang2025repograph]

Before another speedup proof or model launch, produce three worked questions
on pinned existing repositories: API consumers, shared state/configuration,
and test selection. For each, record the initial clue, source-supported
relationships, tool output, unresolved links and stopping decision. Include
a local case where graph expansion adds little. Use these walkthroughs to
freeze a minimal relation/query contract; authored examples then test its
conformance. No new model allocation is launched by this audit.

The later evaluation should distinguish extraction fidelity, discovery of
useful evidence, voluntary tool use, and accepted task outcomes. Compare with
ordinary search/source reading and relevant language-server navigation, then
ablate relation families and context selection under the same agent and budgets.
Charge construction, updates, backend work and delivered context. For scaling,
vary task distance, candidate fan-out and missing edges as well as repository
size. These are design requirements, not completed comparisons.

## Bounded audit scope

- Current v0.1/v0.2 notes and agent-tool catalog/setup; no tool interface changed.
- Local `code_navigation/nav.py`, reference resolution/extraction and impact/test
  query sections; `shared_state/inspect.py`, event extraction and packet assembly.
  Both match the working-tree versions at Git HEAD
  `96931e2c9f2d3f0e7f84778f2d1efe3247f1bbba` for the inspected files.
- Existing shared-state diagnostic protocol, summary, selected packet and saved
  archive-audit summary; no diagnostic rerun or new efficacy measurement.
- C80 protocol, finding, closure and stopped-analysis summaries; no reopening
  of its frozen allocation or reinterpretation as a completed gain comparison.
- Pinned CodeGraph type declarations and pinned Jinja source; new primary-source
  reading scopes are recorded in the
  [source addendum](../sources/CODEBASE_GRAPH_SOURCES_2026-11-14.md).
