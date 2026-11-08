# Selected task behavior contracts

November 8, 2026. These are pre-admission specifications for the selected cohort,
derived from the reviewed upstream behavior and qualified tests. They are not
final actor prompts: the public-test command, runtime/access instructions and
exact instantiated prompt bytes must still be qualified and frozen. Do not
expose this evaluator document, PR identifiers, reference patches or hidden test
names to an actor. Only the symptom/acceptance prose below belongs in its prompt.

## Markdown: consecutive definitions

Consecutive link-reference and footnote definitions can leave the last definition
to be interpreted as ordinary content. Correct the handling of such sequences
while preserving ordinary Markdown blocks around them. Consecutive references
followed by `===` should register every reference and render the underline as a
paragraph. With tab length two, a reference indented two spaces directly after
another reference should still register as a reference. For consecutive footnotes,
a following setext underline belongs to the last footnote's body, so any heading
rendered from that body stays inside the footnote. Preserve multiline definitions,
titles, duplicate-reference behavior, intervening text, trailing headers/rules/
quotes/code and footnote backlinks. Long sequences should remain valid inputs.

Evaluator note: this explicitly follows the accepted semantic tests. It does not
promise unchanged output or impose a new speed threshold. The baseline already
passes the added preservation cases; three semantic cases fail.

## Markdown: empty abbreviation definitions

An abbreviation glossary entry with an empty definition should leave that word
as plain text everywhere. Currently this works before inline markup but can emit
an abbreviation element after inline markup. Make the behavior consistent across
the paragraph, while still expanding glossary entries with nonempty definitions
and preserving emphasis and other inline elements.

## Humanize: Bengali localization

With Bengali Bangladesh (`bn_BD`) active, several number, duration and byte-size
outputs fall back to English or use incorrect wording/spacing. Use `মিলিয়ন`,
`ননিলিয়ন`, `ডেসিলিয়ন` and `গুগল` for million, nonillion, decillion and googol;
use `বাইট` for both singular and plural byte units. Preserve the numeric value
in year-plus-day/month durations using Arabic digits: for example `1 বছর, 5 দিন`,
`1 বছর, 1 মাস` and `1 বছর, 2 মাস`, with `এক বছর` for exactly one year. Join
precise-duration parts with one space on each side of `আর`. Preserve working
relative-time wording such as `3 সেকেন্ড সময় আগে`, other locales and existing
rounding behavior. The agreed spellings for zero, moment and hour are `শূন্য`,
`মুহূর্ত` and `ঘণ্টা` respectively.

Evaluator note: upstream accepted expectations define the language contract;
linguistic correctness is not independently adjudicated. The original regression
suite does not separately assert every spelling-only catalog edit, so do not
claim exhaustive localization validation. Source catalogs must be recompiled
from the submitted repair before trusted evaluation.

## Humanize: Turkish numeric separators

With Turkish (`tr_TR`) active, numeric output should use a dot for thousands
grouping and a comma for the decimal separator. `intcomma` must handle both
numbers and Turkish-formatted strings consistently, including strings that
already contain grouping separators. `intword` should use the same decimal
convention with the existing Turkish scale words. Preserve other locales and
existing rounding behavior.

## Boltons: line splitting and indentation

`iter_splitlines` does not recognize Unicode LINE SEPARATOR (U+2028) and PARAGRAPH
SEPARATOR (U+2029) correctly. It can also split ordinary text containing a space
followed by 28 or 29, corrupting the text. Correct these cases and the corresponding
behavior of `indent`. Preserve existing handling of leading/trailing separators,
ordinary line endings, mixed endings and empty input.

## Boltons: updating an IndexedSet

Updating an `IndexedSet` with multiple iterables can treat each iterable as a
single element or raise an unhashable-type error. The update should add each
iterable's elements in their encountered order, maintaining uniqueness and the
existing items' order. Preserve the behavior of zero arguments, one iterable,
empty iterables and already-present values.

## Cachetools: cached-method autospec calls

An instance autospec mock of a class with a `cachedmethod` can be created, but
calling its mocked method can raise a missing-argument TypeError. Restore usable
positional and keyword calls on the mock. Preserve real instance calls, calls
through the class with an explicitly supplied instance, inherited behavior,
wrapper identity and inspection metadata. A real class call without an instance
should still raise TypeError. Exact argument validation on autospec mocks is not
required; preserve the previously permissive mocked-call behavior.

Evaluator note: this is a different failure in the same descriptor family as a
prior cohort task. It is not evidence of wholly unseen-family transfer.

## Cachetools: failed TTL arithmetic

When computing an item's expiry raises an arithmetic error, a rejected insertion
can leave a TTL cache in an unusable state. For example, a datetime timer near
its maximum plus a positive timedelta can overflow. Propagate the original error
while leaving the rejected item absent and the cache usable for membership,
length, size, iteration and expiration checks. Preserve normal TTL behavior and
cache eviction semantics.

Evaluator note: the upstream added case exercises rejection on an empty cache.
The retained original suite supplies ordinary cache preservation coverage; this
does not prove correctness for all user-defined timers or every failure point.
