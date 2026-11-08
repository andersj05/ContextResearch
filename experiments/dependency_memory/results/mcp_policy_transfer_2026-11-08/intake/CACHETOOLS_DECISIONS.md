# Ordered Cachetools decisions and intake stop

November 8, 2026. The first two candidates qualify and supply a feasible cohort
using the first four repositories. Stop intake here under the frozen rule.
No Tomli or Mistune query is made. No coding model or source selector ran.

| PR | Original public | Augmented base | Upstream repair |
|---|---:|---:|---:|
| #445 | 360 pass | 361 pass, 1 fail | 362 pass |
| #441 | 346 pass | 346 pass, 1 fail | 347 pass |

No skips or collection errors. All original test definitions/assertions are
preserved; added cases alone demonstrate the behavioral regressions. The unit
suite and source doctest coverage have the declared tooling limitations in
[CACHETOOLS_QUALIFICATION.md](CACHETOOLS_QUALIFICATION.md).

#445 is dependency-bearing: class access and instance descriptor binding must
preserve real calls and wrapper metadata while autospec can make positional and
keyword calls. #441 is dependency-bearing: a rejected TTL arithmetic operation
must leave base storage, expiration links and observable state consistent.
These classifications were declared before local controls.

#445 is in the same cached-method descriptor family as previously used #436,
whose repair is already in this candidate's base. It is a distinct regression,
not an independent repository or a wholly unseen repair family. This overlap
must remain visible when interpreting transfer. #431 explicitly discloses Codex
assistance; #431/#424 metadata and patches were read in the same initial batch
but neither was acquired, qualified or admitted. #436 remains excluded by the
prior-task inventory. The other returned candidates are not screened further.
