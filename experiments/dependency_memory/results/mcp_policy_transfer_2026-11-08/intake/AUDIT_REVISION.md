# Independent audit name conversion correction

November 8, 2026. The first invocation of `audit_intake` stopped before writing
`control-audit-01.json`. On `boltons-458-base` it interpreted `::` inside an IPv6
URL parameter as a test-class separator. Native pytest JUnit and the captured
node IDs retained the correct complete parameter. No grade or case record was
changed, and this was not a regression-test failure.

Retain the original auditor as [audit-intake-v1.py.txt](audit-intake-v1.py.txt).
The corrected conversion splits only the location preceding the parameter's
opening bracket. Focused tests cover IPv6, class methods and source doctests.
The completed audit will use a new `control-audit-02.json` path and compare the
same saved cases, including all failed qualification attempts, without rerunning
any project suite. Qualification results remain immutable.
