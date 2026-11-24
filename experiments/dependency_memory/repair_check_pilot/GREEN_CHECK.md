# How often would a green check approve an incomplete first edit?

This supplementary analysis was specified after the reader and ordinary
review calls, before opening any first-editor or final-editor private grade.
The primary three-arm comparison and the admission rule remain as frozen.
Use exactly one genuine first candidate per issue.

Compare three observed decisions. The ordinary decision is green when the
import/compile smoke and the original public suite both pass, with at least
one executed public test. The reader decision is green when its public
check reaches an assertion and completes. The combined decision requires
both greens. None uses accepted code, held-out test names or private grades
when deciding. For each, count green checks, greens on independently failing
candidates, and the independently passing candidates among the other cases.
Keep an omitted or invalid reader check identifiable as unavailable.

Also show the cases where ordinary tests were green and the reader actually
triggered an assertion failure on the first candidate. Record whether that
assertion passes on accepted code as a separate evaluator-only sensitivity
measure. Applying these checks to textual hunk omissions supplies a separate
controlled diagnostic. A stopped warning, green approval, and corrected next
submission are three different outcomes.
