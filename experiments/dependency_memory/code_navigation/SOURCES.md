# Sources and design precedents

Bounded primary-source review on November 5, 2026. These sources motivate
engineering choices; they do not establish that this prototype is novel or that
it improves Codex outcomes.

- [Aider repository map](https://aider.chat/docs/repomap.html): read the repository
  map and optimization sections. Aider already supplies selected signatures and
  uses a dependency graph to rank repository context. Our simple lexical Python
  map is a narrower implementation, not an advance over that system.
- [Microsoft Language Server Protocol call hierarchy](https://github.com/microsoft/language-server-protocol/blob/gh-pages/_specifications/lsp/3.17/language/callHierarchy.md):
  read the prepare, incoming-call and outgoing-call definitions. Existing language
  servers expose this class of navigation. The prototype uses a small AST index;
  integrating established language servers is the stronger multilingual direction.
- [Python ast documentation](https://docs.python.org/3/library/ast.html): read the
  overview and node grammar for parsing Python without importing repository code.
  Parsing does not supply complete runtime name or type resolution. The installed
  interpreter's grammar limits which source can be indexed.
- [pytest invocation guide](https://docs.pytest.org/en/stable/how-to/usage.html):
  read collection-argument and collection-output selection. Candidate test node
  IDs can be checked through pytest collection, but the prototype does not execute
  collection itself or infer test coverage from a textual match.

Local evidence: the [completed Codex pilot](../results/codex_workflow_dev_2026-11-05/README.md)
records optional-helper nonuse, two full-file fallbacks, and no grouping command
invocations. The new [offline examples](../results/code_navigation_2026-11-05/README.md)
are development checks, not fresh agent outcomes.
