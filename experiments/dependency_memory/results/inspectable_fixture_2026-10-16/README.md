# Replay walkthrough — synthetic software fixture

Six short tasks and eighteen scripted responses exercise the task list,
replay, feedback, keep/remove comparison, saved-input inspection and exact
grader. **Zero model calls were made.** Answers deliberately produce two keep
wins, two remove wins and two successful ties; these are software test cases,
not measured model behavior or evidence of a rollback effect.

The [manifest](manifest.json) marks `evidence_kind=fixture`; the UI carries this
label on the overview and replay pages. [Verification](verification.json)
reconciles all eighteen receipts and regrades every response offline.
The separate [GPT-5.5 allocation](../inspectable_gpt55_2026-10-16/README.md)
stopped without receiving an answer. Never pool these fixture results with it.
