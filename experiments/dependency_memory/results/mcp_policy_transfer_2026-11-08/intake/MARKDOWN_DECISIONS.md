# Ordered Markdown decisions

The first query returned 20 candidates. Four qualified candidates are retained
in order: **#1678, #1677, #1671, #1669**. This is a candidate pool, not the final
eight-task cohort or a model outcome. No selector was used for intake.

| Position | PR | Decision and evidence |
|---|---|---|
| 1 | #1691 | Exclude: original expected emphasis renderings conflict with the repair. The fourth control fails the old assertion on repaired production. Ten newly added functions are nested inside another test and are not collected. |
| 2 | #1678 | Qualify as a mixed performance/behavior change: original suite passes; three added behavioral assertions fail on base; repaired production passes the augmented suite. See the semantic caveat below. |
| 3 | #1677 | Qualify: empty glossary definitions are ignored in element text but incorrectly expanded in tails. One added rendering regression fails base and passes reference. |
| 4 | #1675 | Exclude feature expansion: broadens automatic links beyond the previously supported HTTP/FTP schemes. Its tests primarily define the newly accepted schemes, including userinfo. |
| 5 | #1674 | Exclude under original-case preservation: three legacy fixture inputs and their expected output lines are removed/replaced with new semantics. No controls run. |
| 6 | #1673 | Exclude performance-only target plus new optional cache API: the added API test requires a new third argument, while the long rendering test asserts preserved output. No behavioral-output regression for the existing interface is provided. No controls run. |
| 7 | #1672 | Exclude performance-only target: the long hash-header test asserts preserved output, without a behavioral failure criterion. No controls run. |
| 8 | #1671 | Qualify: quoted angle brackets corrupt TOC labels/IDs. Three new parent tests (nine subcases) fail base and pass reference. |
| 9 | #1669 | Qualify: an unmatched longer backtick run drops text. One of two added rendering cases fails base; reference passes both and all original cases. |

Metadata/patches for #1659, #1656, #1653 and #1652 were read while the fourth
qualification was pending. #1652's two archives were also acquired. None received
a local grade or entered the retained pool after the four-candidate cap was met.
The observations remain saved: #1659 removes punctuation inputs, #1656 targets
regex performance, #1653 adds a documentation playground, and #1652 is an
unqualified text-loss fix. The remaining query results were not inspected further.

All four retained tasks preserve every original collected ID and existing test
function AST; changed test files add cases only. Non-Python fixtures are unchanged.
There are no duplicate IDs or collection errors. Each control has 111 upstream
skips: eight explicit legacy exclusions, 39 unavailable Tidylib cases, four known
parser differences, and 60 cases gated by an unset PYGMENTS_VERSION. No targeted
regression is skipped. These are qualification results with declared optional
coverage, not an all-platform correctness claim. The
[saved audit](markdown-controls-audit.json) gives all names and counts.

## Mixed-change caveat for #1678

The PR description says output is unchanged and that trailing definitions can
still be claimed by setext/code processors. The merged implementation and tests
do change those outputs. On the pinned parent, two consecutive references before
a setext underline turn the last definition into a heading; an indented later
definition at tab_length=2 becomes code; the analogous footnote case becomes a
heading outside the footnote. The merged tests explicitly expect all definitions
to be registered, with the underline/tail handled by their respective new
expectations. Those three assertions fail on base and pass on reference.

The accepted task behavior must state those concrete upstream-test expectations.
It must not claim that this is an output-preserving speed optimization, impose an
unstated timing threshold, or infer intended semantics from the contradictory PR
prose. Original public assertions are unchanged and pass. The base augmented
suite takes 132.13 seconds; the reference takes 5.30 seconds. These are local test
times, not coding-agent efficiency observations.

## Dependency classification before model results

- #1678: yes. ReferenceProcessor.run and FootnoteBlockProcessor.run consume a
  shared block sequence; BlockParser.parseBlocks re-offers leftovers to competing
  header/code processors. The three regressions depend on that continuation and
  processor ordering. Relevant files: markdown/blockprocessors.py,
  markdown/blockparser.py, markdown/extensions/footnotes.py.
- #1677: no for the quota. The failing tail branch and working text branch are
  both visible inside AbbrTreeprocessor.iter_element. Extension initialization and
  recursive traversal exist, but a cross-definition relationship need not be
  reconciled to make this repair.
- #1671: yes. TOC strip_tags feeds both generated IDs and labels through
  TocTreeprocessor.run; the accepted behavior must agree with inline HTML quoting
  and custom labels supplied by attr_list. The upstream repair reuses HTML_RE from
  markdown/inlinepatterns.py. This classification does not require that solution.
- #1669: yes. BacktickInlineProcessor.find_code_spans communicates offsets and a
  missing-close outcome to handleMatch, which controls the enclosing inline
  processor's cursor. Confusing the two contracts drops source text.

These are source-based relationships, not evidence that the frozen selector can
discover them or that broader context will improve an agent's repair.
