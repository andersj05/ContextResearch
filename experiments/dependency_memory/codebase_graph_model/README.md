# Finite codebase graph model

This is an offline reference semantics for the
[central codebase model](../../../research/CODEBASE_MODEL_DRAFT_0_3_2026-11-14.md). It covers typed
ground facts, n-ary incidence encoding, positive conjunctive queries with
Boolean lineage, finite possible-world answers and witnessed path projection.
It does not extract code, run repository code or expose new agent tools.

The [protocol](PROTOCOL.md) fixes the finite domains and independent reference
formulations. Focused tests include information-loss and incompleteness cases.

```powershell
python -m unittest experiments.dependency_memory.codebase_graph_model.test_model -v
python -m experiments.dependency_memory.codebase_graph_model.checks
```

The report destination is
`../results/codebase_graph_model_2026-11-14/verification.json`. Verification status
must be read from the generated report and corresponding research checkpoint;
the existence of this package is not a successful run or an agent-benefit result.

## Small executable example

Two authored registrations share a router but pair different keys and handlers.
The query below keeps each key with its own handler. Run from the repository
root; it uses no third-party packages and does not inspect a real repository.

```python
from experiments.dependency_memory.codebase_graph_model.model import (
    Atom, Fact, Query, Schema, evaluate, query_lineage,
)

schema = Schema(
    {'router': 'registry', 'key_a': 'key', 'key_b': 'key',
     'handler_a': 'handler', 'handler_b': 'handler'},
    {'registers': ('registry', 'key', 'handler')},
)
facts = (
    Fact('registration_a', 'registers', ('router', 'key_a', 'handler_a')),
    Fact('registration_b', 'registers', ('router', 'key_b', 'handler_b')),
)
query = Query((Atom('registers', ('router', 'key_a', '?handler')),), ('?handler',))
print(sorted(evaluate(schema, facts, query)))
print(query_lineage(schema, facts, query)[('handler_a',)])
```

The answer is `handler_a`, supported by `registration_a`. A representation
that discards the key/handler pairing could incorrectly suggest `handler_b`.
Lineage retains alternative premise conjunctions; it is not a probability,
a canonical minimal explanation, or evidence that a registration executes.
The schema here supplies ground facts directly. Source extraction, conditions
and agent-facing response metadata belong to the broader model/contracts.
