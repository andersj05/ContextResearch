# MCP policy transfer preparation

November 8, 2026. New public-task intake under the
[prospective protocol](../../mcp_policy_transfer/PROTOCOL.md). No coding model
has been invoked for this study. The blocked authored smoke remains a separate
identity and has not been retried.

The initial freeze binds 17 inputs before candidate discovery. Four ordered public
queries yield a pool of 13 qualified candidates. The first feasible combination
is saved in [cohort-selection.json](intake/cohort-selection.json): eight tasks,
four repositories, two repositories absent from the earlier cohorts and five
dependency-bearing tasks. All 37 previously used/selected PRs are excluded.

| Selected task | Prompted behavior | Dependency-bearing |
|---|---|---|
| Markdown #1678 | Consecutive reference/footnote definitions and following blocks | Yes |
| Markdown #1677 | Empty abbreviation definitions in element tails | No |
| Humanize #471 | Bengali localized number, duration and byte wording | No |
| Humanize #465 | Turkish numeric grouping, decimal parsing and rendering | Yes |
| Boltons #475 | Unicode line splitting and indentation | Yes |
| Boltons #474 | IndexedSet updates with multiple iterables | No |
| Cachetools #445 | Calls on autospec mocks of cached methods | Yes |
| Cachetools #441 | Usable cache state after TTL arithmetic failure | Yes |

The [Markdown](intake/MARKDOWN_DECISIONS.md),
[Humanize](intake/HUMANIZE_DECISIONS.md),
[Boltons](intake/BOLTONS_DECISIONS.md) and
[Cachetools](intake/CACHETOOLS_DECISIONS.md) decisions preserve every exclusion,
failed qualification and compatibility continuation. Each selected original
public suite passes; added behavioral regressions fail the base and pass the
upstream production repair. No selector or coding model screened candidates.
The search stops before Tomli/Mistune under the frozen stop rule.

These are public historical fixes, fresh only relative to this project's task
inventory. Cachetools #445 shares a descriptor family with earlier #436.
Markdown #1678 combines performance work with three actual output changes;
accepted tests, rather than contradictory output-preservation prose, define its
behavior. Bengali catalog corrections remain eligible even though Python source
views may help little. Optional tooling coverage and local platform changes are
declared in each repository's qualification note.

The [case auditor](../../mcp_policy_transfer/audit_intake.py) reconciles captured
cases against independent pytest JUnit records and verifies original case IDs.
The [source auditor](../../mcp_policy_transfer/audit_sources.py) compares archived
files with control checkouts and checks that original test ASTs survive additions.
This structural check accompanies manual diff review; it is not a semantic proof.
Saved audits and verification records report their own coverage and bindings.
Reproduction commands are in [OPERATIONS.md](../../mcp_policy_transfer/OPERATIONS.md).
The [verification summary](VERIFICATION.md) accounts for all 1,455 offline test
IDs, the declared eight-test environment recheck, 266 passing scientific check
categories and both unchanged freezes.

No practical gain, adoption or separate quality-term benefit is measured here.
The proposed 64 model identities remain unadmitted. A successful separately
approved authored smoke, real-project actor/runtime qualification, exact final
prompts/access/analysis freeze and explicit finalized payload approval remain
gates. The unconfined Boltons controls do not establish that an actor with
network disabled can execute its loopback tests.
