# Actor prompt template

The placeholders below are replaced only with the qualified task's behavior and
runtime instructions. Freeze exact instantiated prompts before admission.

```text
Repair the following behavior in this Python repository:

{symptom_and_acceptance_behavior}

Use this checkout and installed local tools. Preserve unrelated behavior.
Run public tests with: {public_test_command}
The trusted evaluation applies production changes to pristine source with fixed
public and regression tests. You may add tests; changing evaluator-facing test
or wrapper files cannot weaken the trusted grade. Do not commit.

{helper_announcement_or_empty}

Do not use the network, other repositories, saved sessions or other agents.
Finish with a brief repair and test summary.
```

For each of reader, cost and bundle, use this same helper announcement:

```text
Optional source_navigation MCP tools are available: code_map locates Python
definitions and code_read returns bounded source for their identifiers, with
supporting definitions when selected. You may use ordinary search and reads too.
Inspect source-view and continuation labels and request more source when needed.
```

For native, the helper announcement is empty. No initial tool call is required.
