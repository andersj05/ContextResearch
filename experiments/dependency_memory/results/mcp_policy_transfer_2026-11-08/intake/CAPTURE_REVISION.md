# Pre-admission unittest capture correction

After the first ten local controls (#1691, #1678, #1677), review found that a
skipped subtest following a failed subtest could overwrite its parent's recorded
status. Native unittest still reports failure and returns a nonzero exit code,
but that wrapper's named counts could be wrong. None of those ten controls has a
skipped subtest; all recorded skips are whole tests. The original driver and
results are retained; they are not rerun or rewritten.

The next driver retains skipped subtests separately and gives each run its own
record list. Four focused fixtures check failure/skip ordering, error precedence,
separate invocations, and complete discovery including expected/unexpected
outcomes. This corrects intake capture before any model admission and changes
neither source policies nor population/grade rules. Future controls bind the
new driver hash.
