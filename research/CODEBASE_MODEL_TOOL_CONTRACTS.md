# Tool contracts derived from the codebase model

Design version 0.1, November 14, 2026. These contracts instantiate the
[central model](CODEBASE_MODEL.md); they do not add commands to the current
[agent-tool menu](../docs/AGENT_TOOLS.md). The
[walkthroughs](CODEBASE_MODEL_WALKTHROUGHS.md) supply source-grounded uses.
The finite reference package checks a subset of the query semantics, not a
production implementation of these interfaces.

## Common request and response

Every request binds a revision and analysis profile. A seed is a declared
entity, a source anchor, or a search phrase; a phrase must pass through seed
discovery rather than silently identify a unique declaration. An operation
also declares the relation family, participant roles/direction, context policy,
query limits and output budget. A finite depth bound limits the requested
query; failure to finish even that query is a separate truncation condition.

Every response uses this logical envelope. A transport may use different
field names but must preserve the distinctions.

| Field | Required meaning |
|---|---|
| `revision`, `scope`, `profile` | Artifact bindings, included domain, extractor/rule/abstraction versions |
| `query` | Resolved seeds, relation expression, context policy and declared bounds |
| `answers` | Typed tuples/entity IDs and whether they are source facts, analysis candidates, certified consequences or observations |
| `support` | Assertion IDs, alternative/conjunctive premises, conditions and fine witnesses behind coarse answers |
| `source_handles` | Revision-bound artifact and source ranges; source availability separate from identity |
| `coverage` | Domain examined, unsupported features, unresolved targets and completeness warrants if any |
| `selection` | Which answers were ranked, omitted or not evaluated because of budget; scores are not truth values |
| `continuation` | Cursor bound to the same query, revision and index; terminal page distinct from semantic completeness |
| `cost` | Actually measured work/bytes/latency where available, with units and unknown components |

A source handle must not silently read a newer revision. An implementation may
reject stale handles or explicitly return both the old and new binding and
require reseeding. A source slice must identify omitted surrounding scope.
Hash equality is a content binding under the chosen hash assumptions; it is
not evidence that the extractor's interpretation is correct.

Use separate status dimensions rather than a single `confidence`:

- **Warrant:** what supports the assertion.
- **Analysis coverage:** what domain/features were processed.
- **Answer enumeration:** whether the requested query was fully evaluated.
- **Output selection:** whether all computed answers were delivered.
- **Behavioral scope:** lexical association, possible execution, or one observed run.

An empty page cannot collapse these into a claim that no relationship exists.
An unsupported analysis returns an explicit boundary, not an empty success.

## 1 Locate and read

`locate(text, scope, entity_sorts, budget)` ranks candidate seeds using a
declared search method. It returns match evidence and disambiguating paths,
owners and revisions. Text relevance is useful evidence for choosing where
to look, not a semantic relation to the task's correct answer.

`read(handles, granularity, budget)` returns literal source plus its content
binding, enclosing scope and continuation. A complete function body may still
need module bindings, decorators, generated wrappers or a governing class.
The request should be able to ask for those roles explicitly.

**Allowed inference:** the returned literal source occurs at the bound revision.
**Not established:** that the selected seed is the right one, that the body is
all relevant evidence, or that the agent has retained it after delivery.

## 2 Neighborhood and implementation queries

`neighbors(seeds, relations, participant_roles, context, depth, budget)` uses
typed relations. “Incoming” must specify a participant role for n-ary facts;
it is not well-defined as a single direction for every relation.

For example, source consumers of declaration d can be requested through
`binds(reference, d, lexical_scope)` and `owns(callable, reference)`.
Implementation discovery can combine `implements`, `overrides`, resolved
call candidates and `registers`. It must retain which mechanism produced an
answer. An implementation of an interface need not be selected at a given
call; a registered handler may be inactive under the requested configuration.

For `registers(site, registry, key, handler, condition)`, filtering by key
must happen within the same tuple/assertion identity. A tool must not join
all keys of a registry with all its handlers. The finite core contains this
counterexample.

**Allowed inference:** the stated source/analysis relation under its profile.
**Next useful action:** inspect bindings or activation conditions.
**Not established:** a feasible end-to-end execution from a flat candidate path.

## 3 State users and invariant neighborhoods

`state_users(seed, modes, resource_abstraction, context, budget)` returns
access sites, their executable owners and the abstract resources that connect
them. Conceptually, one useful query is

\[
\operatorname{owns}(f,s)\land\operatorname{access}(s,\ell,m,c)
\land\operatorname{access}(t,\ell,m',c')\land\operatorname{owns}(g,t).
\]

Here access modes distinguish a field read, field rebinding, mutation of a
referenced object, deletion and an unresolved mutating call. Resource identity
can be field-sensitive, allocation-sensitive or key-sensitive; state that
choice. Equal abstract resources do not automatically mean equal concrete
cells. Different abstractions can overlap through their concretizations.

Return key/receiver/container witnesses where available. Keep invariant
hypotheses or user requirements as attributed evidence, not extractor facts.
For TOMLKit, a map entry containing a list position and the referenced table
need role-preserving associations; simply saying “both touch `_tables`” loses
information needed to inspect the mutation.

**Allowed inference:** these accesses share or may overlap under the stated
abstraction. **Next useful action:** inspect initialization, mutation and
observable readers. **Not established:** simultaneous access, a data race,
invariant violation, or a requirement to edit all returned functions.

## 4 Explain a connection

`explain(a, b, allowed_relations, path_bound, context_policy, budget)` returns
an explicit relation expression and supporting tuples. Paths in a file/module
view retain fine endpoint witnesses. If a fine path cannot be lifted through
compatible endpoints, report a coarse association rather than a callable path.

Three answer modes are distinct:

1. Structural association under the extracted relation view.
2. A compatible fine path, still possibly context-insensitive.
3. A jointly feasible behavioral path under an analysis with that guarantee,
   or a path observed in a specific execution.

Mode 3 requires a feasibility warrant; finding mode 2 is insufficient.
Matching execution IDs alone also does not connect successive call activations
or value versions. A behavioral explanation must retain those identities and
ordering conditions when the claimed relationship depends on them.
The explanation can list alternative derivations. Exhaustive provenance can
be much larger than the answer, so a bounded witness must disclose whether
alternatives were omitted. “One witness returned” does not mean “unique cause.”

## 5 Candidate tests

`candidate_tests(seeds, relation_sources, context, budget)` separates lexical
matches, resolved references, fixture/parameter links, runtime coverage and
observed regression detection. A composed source query can use a test-owned
call to a helper that references a seed. That is a candidate association, not
proof that execution reaches it or that an assertion checks its behavior.

An answer identifies source test declarations first. Verified collected test
IDs require a collection observation with runner/configuration provenance.
Recorded coverage names the run, input and instrumentation. Regression-detection
evidence names the tested base/change and oracle outcomes; it is not a timeless
property of the test.

For attrs, the alias `validator_module` explains reference resolution, the
autouse fixture explains state reset, and the assertion bodies explain the
tested behavior. All three can matter without an explicit call path from each
test to the fixture. Return these distinct supports instead of one undifferentiated
test score.

## Indexing and bounded-cost obligations

The relation model permits forward and reverse indexes by predicate and role.
For a materialized binary relation in memory, an adjacency lookup under a
declared dictionary model can take expected constant lookup time plus time
proportional to the visited entries. A tree index has a different lookup term.
Without such an index, the same query may scan the relation. Joins can create
large intermediate/output sets even when each individual lookup is cheap.

Explicitly writing k answer records of total B bytes costs at least the work
to emit B bytes under a byte-output model. A small answer can have many
alternative witnesses; returning all of them has its own output lower bound.
Index construction, memory, updates and seed discovery are charged separately.
These elementary cost observations do not show an advantage over another
well-indexed representation.

A useful design is coarse discovery followed by selective fine refinement.
It is a policy choice: coarse answers may mislead, an unresolved seed may
dominate total work, and a local complete read may already suffice. Ranking
and expansion depth need a task distribution and acceptance criterion before
claiming expected savings.

## Mapping to current tools and remaining implementation work

| Existing capability | Fits this contract | Missing/generalization work |
|---|---|---|
| `code_map` | Seed discovery with bound identities | Broader entity kinds; schema/profile-wide coverage |
| `code_read` | Literal source, selected supporting definitions, explicit budgets | Common relation/provenance envelope and selective context refinement |
| Impact CLI | Candidate reference neighborhoods | Role-preserving n-ary facts and richer binding/context evidence |
| `code_state` | Syntactic instance-field neighborhoods | Module/global state, aliases, nested objects, keys and lifecycle contexts |
| Test finder CLI | Source candidates with reference/text distinctions | Explicit fixture/parameter semantics and optional collected/run evidence |
| Regression witness CLI | Concrete base/change oracle evidence | Link that evidence through the same revisioned relation schema |

The current implementations retain their documented limitations. This table
does not reclassify them as sound static analyses or add unsupported interfaces.
The first production step should implement the common response envelope and
one relation profile over existing source facts, with conformance checks for
missing, stale and truncated answers. Broader inference can then be added
without changing the meaning of old results.
