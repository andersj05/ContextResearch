# Ordered humanize decisions

The first query returned 20 candidates. Retain **#471, #465, #461** in that
order. Three qualify, so the frozen fewer-than-two fallback queries are not used.
This remains a candidate pool with zero model admissions.

| Query position | PR(s) | Decision |
|---|---|---|
| 1–3 | #499, #494, #482 | CI/docs dependency updates; no project behavioral repair. |
| 4 | #471 | Qualify Bengali catalog corrections: public 869 pass/2 skip; augmented base 869 pass/10 failures/2 skip; reference 879 pass/2 skip. |
| 5 | #465 | Qualify Turkish numeric separators: public 889 pass/2 skip; augmented base 888 pass/3 failures/2 skip; reference 891 pass/2 skip. |
| 6 | #461 | Qualify Persian future wording: public 884 pass/2 skip; augmented base 887 pass/2 failures/2 skip; reference 889 pass/2 skip. |
| 7–11 | #435, #422, #421, #410, #402 | Test-setup docs, docs/CI dependencies, README example, and doctest text correction respectively; no production behavioral repair. |
| 12 | #392 | Exclude: original public source doctest fails, and the same unrelated failure remains in reference. The two added overflow regressions fail base and pass reference, but the complete frozen suite does not pass. |
| 13 | #391 | Exclude: its target requires the unavailable GNU gettext extraction/update toolchain, and the PR also explicitly records the unrelated source-doctest failure. Existing compiled catalogs cannot test catalog-update correctness. No local grade run. |
| 14–15 | #388, #387 | CI/docs dependency updates. |
| 16 | #378 | Exclude: replaces 26 French expectations and changes an original numeric-string input, conflicting with original-case preservation. No local grade run. |
| 17–18 | #370, #368 | CI/docs dependency updates. |
| 19 | #359 | Exclude: original public control has 850 passes and the unrelated source-doctest failure. No augmented/reference controls after that failed gate. |
| 20 | #354 | Exclude: original public control has 803 passes and the same source-doctest failure. No augmented/reference controls after that failed gate. |

The failed naturaldelta doctest contains an assert statement followed by a literal
expected `True` and closing Markdown fence; the assert emits no output. This is
not a target arithmetic/overflow failure. The source example was not edited and
doctests were not dropped to admit these candidates. Every attempted control is
retained under qualification.

For the three retained candidates, all original case IDs remain, augmented/base
and reference collection agree, all original assertions/parameter entries remain
in the reviewed upstream test diff, and no target case skips. Native JUnit outcome
counts independently agree with captured pytest phase counts. Both skipped cases
are the declared German/French catalog-update toolchain checks; locale behavior
tests execute against newly compiled source catalogs.

## Dependency classification before model results

- #471: no for the quota. Several APIs consume the Bengali catalog, but the
  prescribed repair is a set of direct catalog-string corrections. It does not
  require reconciling distinct Python definitions to satisfy the new cases.
- #465: yes. i18n.activate selects locale state, decimal_separator and
  thousands_separator expose its two mappings, and number.intcomma/intword
  consume them for both parsing localized input and rendering output. Updating
  only output formatting would miss the input-string regressions.
- #461: no for the quota. Changing the Persian future-message template fixes the
  demonstrated behavior; past/present cases are preservation controls. The
  gettext consumer relationship exists, but cross-definition reconciliation is
  unnecessary for this catalog-only task.

The locale edits intentionally remain eligible even though Python source
selection may contribute little. Linguistic correctness follows the upstream
accepted expectations and is not independently established here. The three
candidate PRs are different regressions within a common localization family.
