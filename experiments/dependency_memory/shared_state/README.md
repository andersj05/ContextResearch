# Shared-state source view

This separate development prototype finds methods that directly refer to the
same instance fields. It exposes candidate relationships that need not appear
as calls: a mutator and a serializer may share state without calling each other.

```powershell
python scripts/inspect_shared_state.py --root PATH 'path.py:Class.method'
```

Obtain an exact identifier from the existing navigation map. Output includes
literal access lines, method identifiers, hashes, mutation-name candidates and
unresolved base/external operations. Follow a method identifier with the normal
reader for its complete body. Use `--offset` to page relationships and
`--expected-snapshot` to reject stale source. The entire JSON response is bounded.

This is syntactic analysis within one lexical Python class. It does not resolve
general aliases, inheritance, subclasses, descriptors, dynamic attributes,
concurrent behavior or reachability. A familiar mutator name is not proof of
a write. Absence of an edge is not independence. Source is never imported.

The [development design](../../../research/NATIVE_TOOL_TRANSFER_DESIGN_2026-11-08.md)
connects this proposal to decision-relevant relationships. The tool is excluded
from the frozen 64-identity transfer study. Native benefit is untested.
