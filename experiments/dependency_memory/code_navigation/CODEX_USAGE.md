# Optional navigation tools for a coding episode

Copy `nav.py` from this package into the target checkout as `.code-nav/nav.py`.
Use the same ordinary read/edit/test tools in every experimental arm. Add only
the relevant command's instructions in a single-tool comparison; do not enable
all five and then attribute a change to one tool.

Suggested agent prompt addition:

> Read-only Python navigation tools are available at `.code-nav/nav.py`. If the
> relevant code is unknown, use `python .code-nav/nav.py map --query "issue terms"`.
> Use the returned symbol IDs with `context`, `impact`, or `tests` as needed.
> For several requested edits, `batch ID ID ...` proposes review groups and shared
> context. Outputs contain source hashes and original lines. Inspect uncertainty,
> omissions and continuation fields; use ordinary reads to fill gaps. Test links
> are candidates, and grouping is advisory. These tools do not edit or run tests.

Examples from inside a target checkout:

```powershell
python .code-nav/nav.py map --query constrained_batches
python .code-nav/nav.py context more_itertools/more.py:constrained_batches --max-bytes 12000
python .code-nav/nav.py impact more_itertools/more.py:constrained_batches
python .code-nav/nav.py tests more_itertools/more.py:constrained_batches
```

No changes to the model or Codex internals are required for this CLI integration.
Only the requested tool file and prompt addition belong in an actor checkout;
keep demonstration outputs, historical grades and evaluator material outside it.
The normal environment permissions still apply. Do not use this guide to restart
any closed allocation or retry an already admitted episode.
