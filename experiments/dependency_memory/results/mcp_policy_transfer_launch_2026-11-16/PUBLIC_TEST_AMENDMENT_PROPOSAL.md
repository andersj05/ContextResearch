# Proposed public-test compatibility amendment

November 16, 2026. **Prepared and checked; not adopted. Zero efficacy admissions.**

The frozen [design](../../mcp_policy_transfer/design_2026-11-16/PROTOCOL.md)
requires the selected tasks' existing tests/exclusions/materializations and
qualification of public tests through actual actor profiles. Windows socketpair
blocks in that profile. The original and unsuccessful narrower exclusion checks
remain retained. No changes are made to success criteria or trusted grading.

## Concrete proposed change

Only for the two Boltons tasks, add `-k "not socketutils and not test_wraps_async"`
to the actor's existing public-test command. This deselects exactly **12 public
cases per task**: 11 socket cases and one asyncio case requiring Windows socketpair.
All original test files remain present. Every arm and repetition receives the same
public wrapper and disclosure. No network access is enabled.

The actor prompt adds: "The public wrapper omits 12 socket/asyncio cases that cannot
run under this network-disabled Windows sandbox. Trusted evaluation still runs
the full unchanged suite."

The checked candidate runs under the original actor access profile:

| Task | Available public cases | Result | Full trusted grade |
|---|---:|---|---:|
| boltons-475 | 647 of 659 | All pass; exact retained outcomes match | All 663 cases retained |
| boltons-474 | 637 of 649 | All pass; exact retained outcomes match | All 653 cases retained |

See [exact candidate evidence](unadopted-public-subset-v2/summary.json).
Full public/base/reference suites already match the saved controls in the trusted
evaluator, including the omitted actor-only cases. Grading and independent replay
will continue to execute every fixed trusted case, including those 12.

## Scientific scope and adoption steps

This reduces available in-episode public feedback for the two Boltons tasks. It
does not preserve the originally frozen public-test contract verbatim, which is
why this is a separately reviewable proposal. Task population, source policies,
model/effort, 64 identities, 600-second limits, order, grades and success thresholds
remain unchanged. No efficacy results informed the proposed exclusion.

If adopted, record the decision before admission, update all 16 Boltons actor
wrappers/prompts and source hashes, qualify the affected public-test contracts,
retain full evaluator controls, recheck affected boundaries, update the prompt
review and freeze the final executable manifest. A passing authored smoke remains
required. Do not mark evaluator-only controls as actor qualification.
