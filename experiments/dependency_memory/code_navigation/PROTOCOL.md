# Code navigation prototype checks

November 5, 2026. This is an offline engineering exercise authorized by the
request to build five candidate navigation tools and explain them in a document.
It does not reopen any model allocation or change the frozen Codex pilot.

## Scope

Implement five commands over a shared Python source index: repository map,
bounded context, impact tracing, test finding, and change batching. Read source
as text without importing it. All commands are read-only. Record skipped files,
unresolved references, output truncation and source hashes. Treat the reference
graph as incomplete static evidence, never a guarantee of behavioral independence.

## Development checks

1. Test meaningful invariants on authored fixtures: relative and aliased imports,
   re-exports, cycles, shadowed names, conditional definitions, class methods,
   ambiguity, changed source, paths outside the root, Unicode byte budgets,
   pagination, direct and indirect test links, and dependent edit groups.
2. Exercise all five commands on a small readable multi-file example.
3. Run the same commands offline against the five pinned base archives already
   saved in `codex_workflow_dev_2026-11-05/source_archives`. Verify their original
   provenance hashes. Use only base source, never reference patches or hidden
   regression files, for indexing. These are development examples, not held-out
   tests or new model episodes.
4. Save commands, outputs, implementation/input hashes, elapsed local time and
   serialized UTF-8 response bytes. Source bytes and JSON response bytes are
   separate measures; neither is a provider token count or dollar cost.
5. Run the repository's required offline checks and render the showcase document.

No network requests or model requests are made by the tools or development check.
Web documentation review is separate authoring research. No ranking is a measured
efficacy result. A future agent evaluation needs a separate frozen contract with
matched tasks, adoption measurement, total usage, correctness and all failures.
