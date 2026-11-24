# Re-execute the six skipped backend configurations

The standard-library replay of the unchanged pathspec regression recorded
four failing inner comparisons on the original code, four passing inner
comparisons on each repair, and six skipped backend configurations on
every version. This extension fixes the recovery before enabling either
missing backend. The inputs are the original code, accepted upstream
repair and all three primary candidate production snapshots for PR 147.

Use Windows x64 CPython 3.12, the official binary wheels for
`hyperscan==0.7.26` and `google-re2==1.1.20251105`, and a project-local
dependency directory. The upstream declares hyperscan >=0.7 and google-re2
>=1.1. Pin and record both wheel hashes. Execute the *same upstream test
method* under the same recorder on all five variants, first on the same
3.12 interpreter with site packages disabled and then with only the two
specified backend wheels exposed. Keep separate counts of inner
comparisons and enclosing configuration events. Report any skip, loading
failure or assertion failure in full. All results concern this regression
and these pinned backends. Previous reports retain their historical rows.
