# Worked navigation questions for the codebase model

November 14, 2026. Companion to the [central model](CODEBASE_MODEL.md) and
[proposed tool contracts](CODEBASE_MODEL_TOOL_CONTRACTS.md). These are source
inspections and authored query designs, not outputs of a new extractor, model
episodes or measurements of tool benefit. Historical tasks and archives come
from the unchanged [C79 manifest](../experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/manifest.json).

The source review and archive identities are recorded in the
[source addendum](../sources/CODEBASE_RELATIONAL_MODEL_SOURCES_2026-11-14.md).
All symbol names below are readable labels for revision-bound entities. Lines
refer to the pinned base, not the repository's current branch.

## 1 Nested state: what else matters when changing a context manager?

**Question.** Why can leaving an inner `validators.disabled()` context enable
validation while an outer context is still active? What evidence should an
agent inspect before changing restoration behavior?

**Source.** attrs at `ab7f8b2f4c0f747d5b1575247ce35e5adaad182e`:
[`disabled`, lines 72–88](https://github.com/python-attrs/attrs/blob/ab7f8b2f4c0f747d5b1575247ce35e5adaad182e/src/attr/validators.py#L72),
[`set_disabled` and `get_disabled`, lines 42–69](https://github.com/python-attrs/attrs/blob/ab7f8b2f4c0f747d5b1575247ce35e5adaad182e/src/attr/validators.py#L42),
and [`_config`, lines 5–31](https://github.com/python-attrs/attrs/blob/ab7f8b2f4c0f747d5b1575247ce35e5adaad182e/src/attr/_config.py#L5).

Start with the named context-manager declaration. Inspect its calls to
`set_run_validators`, resolve that imported binding, and follow the setter's
write to the module-level `_run_validators` resource. Reverse access queries
then connect the getter and other writers. This is a task-directed expansion;
not every function in `validators.py` belongs in the initial packet.

```mermaid
flowchart LR
    D["disabled()"] -->|"calls at entry and exit"| S["set_run_validators(run)"]
    API["set_disabled(flag)"] -->|calls| S
    S -->|writes| R[("_config._run_validators")]
    G["get_run_validators()"] -->|reads| R
    Q["get_disabled()"] -->|calls| G
```

The diagram collapses source occurrences for readability. The underlying
representation keeps the entry and `finally` call sites distinct. It also
distinguishes two runtime activations of the same `disabled` declaration.

**Query shape.** From a declaration, join `owns(decl, site)` with resolved
calls; from an access site, join its resource with other reads/writes. Return
the source spans and the binding derivation for each proposed connection.
This source slice supplies direct module binding evidence; it is not an
inventory of every reader or writer in attrs or its clients.

**What source explains.** The reviewed body writes `False` before yielding and
`True` in `finally`. Under ordinary sequential execution with no intervening
external writes, the following is a deduction from those statements:

| Event | Flag afterward | Still-active contexts |
|---|---|---|
| Initially enabled | True | None |
| Enter outer | False | Outer |
| Enter inner | False | Outer, inner |
| Leave inner | True | Outer |

This is an authored execution explanation, not a newly recorded runtime trace.
The historical task asks to restore the state present at each entry; that
requirement supplies the desired invariant. The call graph alone contains
neither that requirement nor the assignment values and suspension order.

**Useful stopping point.** The agent has identified the shared cell, entry/exit
logic and the state-restoration requirement. Next inspect relevant tests and
validate a proposed change. Expanding arbitrary validator classes adds no
obvious evidence for this particular restoration question.

**Assumptions exposed.** Module instance identity, ordinary sequential nesting,
generator-context-manager lifecycle and absence of outside writes. The source
explicitly warns that this context manager is not thread-safe. Restoring an
entry value is not automatically a concurrency solution. No repair is made here.

## 2 Coupled representations: which state must agree after a mutation?

**Question.** Before changing TOMLKit's out-of-order table removal, which
representations and readers should an agent inspect?

**Source.** TOMLKit at `eddd27e43a62fe58707c311bfad2f52e72493f53`,
[`OutOfOrderTableProxy.__init__`, lines 1161–1185](https://github.com/python-poetry/tomlkit/blob/eddd27e43a62fe58707c311bfad2f52e72493f53/tomlkit/container.py#L1161),
[`unwrap` and `value`, lines 1220–1225](https://github.com/python-poetry/tomlkit/blob/eddd27e43a62fe58707c311bfad2f52e72493f53/tomlkit/container.py#L1220),
[`__getitem__`, lines 1242–1246](https://github.com/python-poetry/tomlkit/blob/eddd27e43a62fe58707c311bfad2f52e72493f53/tomlkit/container.py#L1242),
[`__setitem__`, lines 1248–1297](https://github.com/python-poetry/tomlkit/blob/eddd27e43a62fe58707c311bfad2f52e72493f53/tomlkit/container.py#L1248),
and [`_remove_table` / `__delitem__`, lines 1299–1321](https://github.com/python-poetry/tomlkit/blob/eddd27e43a62fe58707c311bfad2f52e72493f53/tomlkit/container.py#L1299).

The initializer builds a list of table fragments, a key-to-list-indices map,
an internal container, and the proxy's inherited dictionary contents. It keeps
a reference to the parent container. Removal changes the table list and the
parent body. Assignment and deletion also touch other representations, while
lookup and `unwrap` read the internal container.

```mermaid
flowchart LR
    W["__setitem__ / __delitem__"] -->|"uses key-to-index mapping"| M[("_tables_map")]
    W -->|"calls in selected branches"| RM["_remove_table"]
    RM -->|mutates| T[("_tables list")]
    RM -->|"removes parent entry"| P[("parent container")]
    W -->|updates| I[("_internal_container")]
    RD["__getitem__ / unwrap"] -->|reads| I
    W -->|updates| D[("proxy dictionary")]
```

These resource nodes are abstractions of fields and objects associated with
one proxy. The picture is a navigation view, not an execution graph or a claim
that every branch touches every node.

**Query shape.** Seed `_remove_table`; inspect the resources it mutates and
their users; refine the `_tables_map` accesses by key and index roles. Keep
container membership and alias evidence: `map_indices` is assigned from a
dictionary lookup before its list is mutated. A direct assignment to
`self.field` is only one way a method can affect reachable state.

**Evidence worth returning.** The initializer explains where stored indices
come from. The mutation methods show how those indices are consumed. The
lookup and unwrap methods identify an observable view. All are useful source
candidates even though lookup need not call `_remove_table`.

**What remains an interpretation.** From the reviewed code, an agent can
formulate obligations such as: surviving indices must refer to the intended
fragments, and observable mappings must remain consistent after mutation.
The historical task additionally requires agreement after serialization and
reparsing. The source slices alone do not establish those invariants, identify
every affected reader, or prove a particular repair. Serialization must be
followed into its own code and tested before making that stronger claim.

**Useful stopping point.** The query has found a small set of representations,
constructors and consumers for focused inspection. The next action is to
express concrete invariant checks over mutation sequences, not to assume that
all methods sharing a field require edits.

**Assumptions exposed.** Receiver identity, aliasing through containers,
key sensitivity, list-position stability, branch conditions and multiple
observable representations. An extractor limited to syntactic `self` field
accesses can offer candidates but cannot certify these relationships completely.

## 3 Test navigation: which tests exercise a relationship, and how?

**Question.** Which existing attrs tests should be inspected for the nesting
change in walkthrough 1, and what do those tests actually check?

**Source.** Same attrs pin,
[`tests/test_validators.py`, imports and fixture, lines 11–45](https://github.com/python-attrs/attrs/blob/ab7f8b2f4c0f747d5b1575247ce35e5adaad182e/tests/test_validators.py#L11),
and [`TestDisableValidators`, lines 47–98](https://github.com/python-attrs/attrs/blob/ab7f8b2f4c0f747d5b1575247ce35e5adaad182e/tests/test_validators.py#L47).

The test file imports `attr.validators as validator_module`. Resolving that
alias connects the test call occurrences to the intended API. An autouse
fixture resets `_config._run_validators` after each test in the reviewed class.
That relationship is supplied by pytest's fixture convention, not by an
ordinary explicit call from the test body to the fixture.

| Source candidate | Visible evidence | What it does not establish |
|---|---|---|
| `test_disabled_ctx`, 75–85 | Enters the context, checks the flag inside and after | Nested restoration or already-disabled entry |
| `test_disabled_ctx_with_errors`, 87–98 | Raises within the context and checks restoration after the exception | All exit paths or concurrent interference |
| Parametrized setter/getter tests, 53–73 | Check the public flag interfaces for the listed Boolean cases | Context nesting |
| `_reset_default`, 39–45 | Restores global state during fixture teardown | Behavior inside the test or absence of cross-test effects under every runner configuration |

**Query shape.** Follow source bindings into test-owned reference occurrences;
keep fixture activation as a separately justified framework relation; then read
the candidate bodies and their assertions. A name match alone has a different
warrant from a resolved call, which differs again from a recorded execution.

**Expected design response.** Return these source test declarations as
candidates with literal source handles, a distinct fixture connection, and
`collection_verified: false`, `execution_coverage: unknown`,
`regression_detection: unknown`. These are proposed response values, not a
newly executed tool packet. Parametrized source declarations are not concrete
collected test IDs until collection is observed under a runner profile.

**Useful stopping point.** The reviewed range supplies ordinary and exception
restoration checks but no nested context case. That justifies adding a nesting
requirement to the validation plan; it does not prove that no other test in
the repository covers it. Test selection must retain its coverage boundary.

**Assumptions exposed.** Imported aliases, framework activation, fixture
scope, parameterization, test oracles and the distinction between execution
and detection of a regression. Test relevance is a relationship with several
participants, not a single unlabeled `tests → function` edge.

## 4 Local evidence: when should expansion stop?

The existing [Jinja navigation audit](CODEBASE_NAVIGATION_MODEL_AUDIT_2026-11-14.md)
compares a historical shared-state packet with `Environment.overlay` at commit
`48b0687e05a5466a91cd5812d604fa37ad0943b4`. It identifies cache and extension
neighbors, while the task concerns the local handling of `enable_async` and
the copied object's `is_async` state. The packet's syntactic `self` abstraction
does not resolve that copied receiver.

This is a source-based relevance judgment, not a counterfactual agent trial.
It supplies a necessary negative case for tool design: structurally plausible
neighbors can consume output while the requested body's local control and
assignment evidence is more directly useful. A tool should permit a complete
local read and stop without requiring expansion.

## What these examples change in the model

The examples require source occurrences, storage abstractions, runtime
activation/context, alias and membership roles, framework relations, source
provenance and explicit unknowns. They also require retaining the source text
or an adequate semantic interpretation: a graph of names and edges does not
by itself encode an invariant, assignment value, lifecycle ordering or test
oracle. Those are either additional predicates/evidence or obligations to
inspect and validate.

They support the choice of relation families and tool inputs. They establish
neither extractor coverage nor lower agent cost. The next implementation can
be tested against these contracts without changing the historical repairs,
scores, packets or source archives.
