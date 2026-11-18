# Sources for the general relational codebase model

November 14, 2026. These bounded readings support the
[central model](../research/CODEBASE_MODEL.md). Earlier
[graph/navigation sources](CODEBASE_GRAPH_SOURCES_2026-11-14.md) and
[foundation sources](CODEBASE_MODEL_SOURCES_2026-11-13.md) retain their scope.

| Source | Material read | Use and boundary |
|---|---|---|
| [Green, Karvounarakis and Tannen, Provenance Semirings](https://web.cs.ucdavis.edu/~green/papers/pods07.pdf) | Author-hosted paper: abstract, Introduction, Sections 2–3, including Definitions 3.1–3.2 and the positive Boolean interpretation. Author publication page confirms PODS 2007. | Established provenance algebra for alternatives versus joint premises. Our finite evaluator uses Boolean premise sets for positive conjunctions; no general recursive-provenance implementation or probability calibration is claimed. Key: green2007provenance. |
| [Libkin, Certain Answers as Objects and Knowledge](https://homepages.inf.ed.ac.uk/libkin/papers/kr14.pdf) | Author-hosted paper: abstract, Introduction and initial relational-instance definitions in Section 2. | Ground-answer intersections need not capture all known conditional/existential information; certainty depends on semantics and answer representation. Our restricted ground-tuple bounds are explicitly not the whole knowledge state. No full theorem review. Key: libkin2014certain. |

The first attempted course-hosted provenance PDF redirected to a login page;
the author-hosted PDF above was the source actually read. No authentication
attempt or access bypass was used.

Typed graphs, relational signatures, incidence encodings, positive-query
monotonicity, query provenance and possible-world semantics are established
ingredients. P6–P8 are elementary arguments stated for this model. The proposed
integration with code relationships, evidence contracts and agent operations
still needs a wider prior-work comparison before any novelty statement.

## Pinned source walkthrough material

The existing C79 manifest supplies the task IDs and pinned base commits; these
are reused historical examples, not newly sampled tasks. Source archives remain
at their original paths. Only source is inspected; target code is not imported.

| Source | Pin and review scope |
|---|---|
| attrs configuration | `python-attrs/attrs`, commit `ab7f8b2f4c0f747d5b1575247ce35e5adaad182e`; `src/attr/_config.py`, all 31 lines, and `src/attr/validators.py`, lines 1–150. Git blob IDs `4b257726fb1e8b95583ecc3eee8d153336dc4089` and `837e003b6c2e5ce485d0b1cd19bfa398f18a8d18`. Read through the GitHub connector, with configuration/selected validator ranges also checked in the retained archive. |
| attrs test source | Same commit, retained `b4.tar.gz`; archive hash `d35b1078bc4855be78c90d98e1d541664d10504640d5211300faa790dde0662b` checked against the frozen manifest. `tests/test_validators.py`, imports and `TestDisableValidators`, lines 1–98. Candidate tests and an autouse fixture are visible; collection and execution are separate. |
| TOMLKit proxy source | `python-poetry/tomlkit`, commit `eddd27e43a62fe58707c311bfad2f52e72493f53`; retained `b8.tar.gz`, SHA-256 `d6298ec2da780af9f31b23047d08847717f4c4f1e9e717c4633316f5f6564b0b` checked against the frozen manifest. `tomlkit/container.py`, lines 1161–1185 and 1220–1332, with method ranges in the walkthrough. The source is parsed with the standard library to locate definitions, without running it. |

The local [manifest](../experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/manifest.json)
and source links in the [walkthrough](../research/CODEBASE_MODEL_WALKTHROUGHS.md)
retain task, archive and revision identities.
No new historical-fix outcome or causal explanation of an agent's behavior is
inferred from these source inspections.
