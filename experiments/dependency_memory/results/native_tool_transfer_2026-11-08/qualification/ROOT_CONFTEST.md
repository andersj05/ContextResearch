# Preserve root conftest discovery before admission

The original native preflight passes both installations for c1-c7. The c9
native installation passes import origins, denials, Git, writing and spawn,
then its representative public file stops after 54 passes because fixture
`slots` is absent. Its raw command and output remain in
`../sandbox/qualification-c9--native.json`. No coding episode was admitted.

This older attrs checkout defines fixtures in repository-root `conftest.py`.
The copied configuration lives in `.context-tool/pytest.ini`; specifying a root
directory alone did not preserve the conftest search boundary. The guarded
wrapper now also passes explicit `--confcutdir` equal to the actor root. This
restores the public fixtures and excludes external ancestor conftest files.
A real pytest fixture check exercises this distinction. Fresh preflight
folders and records carry the `root-conftest` suffix; original evidence remains.

The already-running initial qualification retains its loaded original wrapper
and timeout. Its results are provisional, not the final launch qualification.
The corrected attrs contract is requalified before admission. Unaffected
completed checks may be retained with explicit record selection, while every
task receives final-wrapper native/helper preflight; see
[the final environment note](../ENVIRONMENT.md). The source policies and
optional-use prompt template remain frozen.
