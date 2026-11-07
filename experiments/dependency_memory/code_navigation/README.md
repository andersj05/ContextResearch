# Five Python code navigation tools

This working prototype gives a coding agent five explicit questions it can ask
about a repository. It uses Python's standard library, reads current source on
each invocation, and does not execute repository code, edit files, call a model
or contact the network. Python 3.11 or newer is required.

The [offline development protocol](PROTOCOL.md) and
[saved demonstrations](../results/code_navigation_2026-11-05/README.md) separate
engineering checks from the unperformed agent evaluation. The earlier frozen
Codex helper and its model results remain unchanged.

## Recommended options

The order is an engineering recommendation, not a measured efficacy ranking.

| Priority | Tool | Question it answers | Main limitation |
|---|---|---|---|
| 1 | Bounded context reader (`context`) | What source should I read for this function or method? | Incomplete static dependencies; omitted code requires follow-up reads |
| 2 | Repository map (`map`) | Where should I start looking? | Lexical ranking, Python symbols only |
| 3 | Impact tracer (`impact`) | What calls or references this code, and what does it reference? | Dynamic dispatch and aliases can be unresolved |
| 4 | Test finder (`tests`) | Which existing tests are likely relevant? | Candidate links, not coverage or verified collection |
| 5 | Change batch planner (`batch`) | Which requested edits need coordination and can share context? | Advisory groups, not independence guarantees or an execution scheduler |

## Try the tools

From the repository root, these commands use the small authored shop example:

```powershell
python scripts/code_nav.py --root experiments/dependency_memory/code_navigation/example map --query total
python scripts/code_nav.py --root experiments/dependency_memory/code_navigation/example context total --max-bytes 6000
python scripts/code_nav.py --root experiments/dependency_memory/code_navigation/example impact total
python scripts/code_nav.py --root experiments/dependency_memory/code_navigation/example tests total
python scripts/code_nav.py --root experiments/dependency_memory/code_navigation/example batch total checkout preview validate_quantity
```

For another repository, change `--root`. `nav.py` is also a standalone script:
copy that single file to an agent-accessible directory and call it directly.
No installation or API key is needed. See [agent instructions](CODEX_USAGE.md).

Use an exact returned ID such as `shop/pricing.py:total@16` when names are
ambiguous. IDs include the definition's starting line, so refresh them after edits.
Each response includes a source snapshot hash; the optional top-level
`--expected-snapshot HASH` refuses stale snapshots.

## Reading the output

All five tools emit JSON. `response_bytes` measures the entire serialized UTF-8
response including its newline. `--max-bytes` bounds it; this is not a token
budget. The default is 12,000 bytes. Source snippets retain original line ranges
and file hashes. A long context excerpt returns `next_start_line`; request that
symbol again with `--start-line N`. Map results support `--offset` and
`next_offset`. Increase the budget if one source line cannot fit.

The index resolves a useful subset of relative imports, explicit re-exports,
import aliases, lexical definitions and same-class `self` references. Every edge
is labeled `static_candidate`. Conditional definitions remain visible and flagged;
they no longer trigger an automatic whole-file dump. The context reader includes
referenced module assignments, imports and class headers where available.

There is no persistent cache: changed files are reindexed. This avoids a stale
index but charges index time on each call. Files above 2 MB, a total above 50 MB,
or the default 2,000-file bound are disclosed. Syntax errors and inaccessible
files are reported. Hidden paths, symlinks and conventional generated/dependency
directories are excluded. Git roots honor tracked/nonignored file enumeration;
without Git, only the declared default exclusions apply. These are practical
read boundaries, not an operating-system sandbox or a complete secret detector.

The test finder distinguishes static reference paths from text-only matches. It
does not import tests or run pytest collection. Confirm candidate node IDs before
using them and retain the ordinary regression suite. Batch grouping preserves
known connected requested edits; source overlap estimates exclude prompt/tool
overhead and are never presented as measured token savings.

## Checks

```powershell
python -m unittest experiments.dependency_memory.code_navigation.test_navigation -v
python -m experiments.dependency_memory.code_navigation.showcase
```

The second command reads previously saved base archives and writes reproducible
development demonstrations. It makes no provider calls and uses no reference
patches. See [sources and design precedents](SOURCES.md) for existing approaches
and the [showcase document source](../../../scripts/build_code_navigation_showcase.py).
