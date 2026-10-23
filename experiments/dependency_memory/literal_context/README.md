# Literal source-context refinement

The first real-function test repairs32/32 in both conditions but misses its
15% total-token target with a12.99% reduction. This refinement removes unused
uppercase literal assignments; imports, other initialization and their local
dependencies remain. Declared uncertainty falls back to the full file.

The [protocol](PROTOCOL.md) describes a separately frozen **development retest
of the same32-function benchmark**, with distinct calls and all previous
outcomes retained. It is not a fresh-task confirmation or a novelty claim.

```powershell
python scripts/literal_source_context.py experiments/dependency_memory/transfer_interface.py job_keys
```

This emits context, source hash, byte counts, retained/omitted literal names
and fallback metadata. It reads the full file and does not retrieve imported
implementations or prove Python semantic preservation. Public verification
and full-source escalation are part of the tested repair policy.
