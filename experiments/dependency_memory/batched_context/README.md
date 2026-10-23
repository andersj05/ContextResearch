# Grouped independent repairs

The [protocol](PROTOCOL.md) compares serial full-source repair, grouped full-
source repair and grouped selected-source repair on the same32 real-function
controlled benchmark. Twelve pairs and eight singletons give20 jobs, with216
maximum new admissions. This is deliberate development reuse, not a fresh-task
confirmation. All previous failures and calls remain visible.

The grouping rule rejects a pair when either function appears in the other's
local closure, including initialization dependencies. Pre-live execution also
checks that one repaired component passes its public cases while the other
remains defective. This is not a proof of independence for arbitrary Python.

```powershell
python scripts/batched_source_context.py path/to/module.py function_one function_two
```

The [CLI](../../../scripts/batched_source_context.py) emits conservative groups,
source context and explicit fallback metadata. Imports/other initialization
remain, unused uppercase literals can be omitted, full source stays stored and
read, and imported implementations are not retrieved. Public verification and
full-context escalation remain part of the evaluated method.


The [completed result](../results/batched_context_2026-10-23/README.md) passes
its frozen gate: all three policies pass 32/32 member suites and 20/20 whole
jobs; grouped selected context uses 45.13% fewer total tokens and 38.64% fewer
uncached-input-plus-output tokens than serial full source, including all repair
calls. Grouping with full source saves 35.97%; selected context adds 14.30%
relative to that control. All 76 calls and 60 final artifacts independently replay.
This is deliberately reused controlled-benchmark development, with no new-task
or deployed-native-harness claim.
