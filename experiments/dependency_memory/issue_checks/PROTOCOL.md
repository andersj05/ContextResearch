# Can an issue report supply a second acceptance check?

Freeze the checks and this protocol before retrieving intermediate pull-request
revisions, generating partial fixes or executing any new verdict. The unit of
transfer is an issue. A revision contributes a paired observation within it.

## Questions and information

Use all nine issues from the [trace study](../trace_repair/PROTOCOL.md).
The NetworkX traversal and SymPy diagonal examples informed this question.
Replay their published post-grade assertions as calibration. The primary
seven are the other issues. For each, the current research agent gets the
original title, body and previously qualified public example. Write one
short, executable behavioral check per issue in one pass. Prefer another
explicit expectation in the report, then a neighboring input or a property
the operation should preserve. The check may contain several input cases.
Record where each expectation came from. Freeze even checks that turn out
to reject accepted code. The author has read the earlier draft and aggregate
grades. The new intermediate sources, constructed variants, fix code and
private test contents are outside the check-writing input. This is a
retrospective issue cohort with a prospective freeze for these comparisons.

## Candidate frame

1. Request the ordered commit IDs for each public PR (maximum 100, report
   overflow). Read only the selected module at the first commit's first parent
   and each listed commit. Require the parent module to equal the study base
   and the final PR module to equal the accepted module, byte for byte.
   Keep the first twelve distinct intermediate module contents in order,
   excluding the base and accepted contents. Record every exclusion,
   duplicate and source pin. Replay each on the original base. The observation
   concerns a historical module version in a common checkout.
2. Separately compare constructed partial fixes on the same nine issues.
   Use Python difflib.SequenceMatcher with autojunk disabled on byte lines
   with terminators. An edit is one maximal non-equal opcode. In source
   order, omit just that edit from the accepted changes, then include just
   that edit in the base. Deduplicate identical bytes within issue and
   discard both endpoints. Record syntax failures. Run the first twelve
   distinct compilable variants in that order. These are controls for
   sensitivity to partial repairs and do not count toward the historical
   endpoint. Preserve cross-frame duplicates as such.
3. Run the base and accepted source of every issue as controls. Keep the
   two published motivating submissions as calibration controls. Stop after
   this fixed frame even if it contains few informative candidates.

## Comparisons

For every admitted source run the original public example, the frozen second
check, the base version of the upstream-selected test file(s), and the same
independent upstream test scope used for the original grade. Use the pinned
local runtime and run each check in a fresh process. The old-suite comparator
rejects on loss of any named base pass. An incomplete run or a technical
error with no interpretable verdict is missing. Retain skips, errors, counts,
content identities and elapsed execution time. Time each invocation including
process startup. Charge local runs separately from check authoring. There is
no model allocation, new editor, or estimate of API cost.

Measure how many **original-example passes that fail the independent grade**
the extra check rejects. Also count wrong patches still accepted, grade-passing
patches rejected, and accepted controls rejected. Report the incremental catches
after the old-suite comparator. It has the benefit of grader-selected file
locations. Keep the seven primary issues separate from the two calibration
issues and historical revisions separate from constructed sources. Report
per-issue denominators even where zero. Record concrete mismatches on accepted
code as disagreements with this scoped grade. A failing assertion alone cannot
establish that upstream code is wrong.

For a recommendation to spend editor time on this check-writing procedure,
require additional catches beyond the original example and old suite on
historical revisions of two primary issues, with zero rejected grade-passing
historical revisions and zero rejected accepted controls on the seven.
Otherwise report the constraint the data identify. No inference about
independent agent repair success or a population effect follows from variant
counts. Repeat all primary historical disagreements and any accepted-control
disagreement on a freshly reconstructed checkout.
