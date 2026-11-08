# Ordered Boltons decisions

Retain **#475, #474, #462, #458**, the first four qualified candidates. Earlier
query positions are excluded for the reasons in
[the qualification declaration](BOLTONS_QUALIFICATION.md). Stop this repository
after the fourth qualified candidate; the remaining twelve results are not
screened further. No source selector or coding model was used.

The first twelve controls all contained the unrelated Windows fixture failure.
They remain unchanged. Following the dated
[EOL continuation](BOLTONS_EOL_CONTINUATION.md), the twelve `windows-eol-02`
controls have these results (no skips or collection errors):

| PR | Original public | Augmented base | Upstream repair |
|---|---:|---:|---:|
| #475 | 659 pass | 659 pass, 4 fail | 663 pass |
| #474 | 649 pass | 649 pass, 4 fail | 653 pass |
| #462 | 629 pass | 633 pass, 4 fail | 637 pass |
| #458 | 626 pass | 628 pass, 7 fail | 635 pass |

All original assertions remain. #458 includes the eight previously declared
supplemental cases. These are trusted public source controls outside the
workspace sandbox; future restricted-actor execution still needs qualification.

Dependency classification, made before model results:

- #475: yes. `strutils._line_ending_re` determines `iter_splitlines` boundaries,
  which `indent` consumes to reconstruct output. Ordinary text containing space
  followed by 28/29 and Unicode separators expose the shared contract. The
  repaired behavior must agree across both public operations.
- #474: no for the quota. `IndexedSet.update` chooses how to flatten its iterable
  arguments before the normal `add` call. Its failing multi-argument branch can
  be repaired locally without reconciling another definition's behavior.
- #462: no for the quota. `namedtuple` and `namedlist` duplicate validation but
  are independent factories. Both must reject empty names with ValueError, yet
  each defect is visible in its own validation block. Mirrored edits alone are
  insufficient evidence of a dependency-bearing task.
- #458: yes. `OrderedMultiDict.addlist` feeds `_insert`'s linked cells and the
  underlying dictionary's value list. `getlist`, scalar lookup and ordered items
  expose inconsistent state after a one-shot iterable is consumed twice. Both
  `dictutils` and `urlutils` implementations are in scope; the relationship among
  stored representations, rather than the duplicated files alone, supports the
  classification.

The #475 PR discloses prior Codex assistance. Public historical tasks can have
training or prior-model exposure; freshness here means unused in this project's
earlier allocations. Qualification does not measure a gain from our controller.
