# Windows fixture materialization continuation

November 8, 2026, before any model admission. All twelve first Boltons controls
are retained. Each failed `test_reverse_iter_lines` because the archived binary
fixture uses LF while the test reconstructs it with Windows `os.linesep` (CRLF).
The original public controls have no other failures. This is not the candidate
repair. The previously declared local runtime remains Python 3.12.4 on Windows.

For #475, #474, #462 and #458, repeat all three controls once in new
`windows-eol-02` directories. Materialize only `tests/newlines_test_data.txt` as
CRLF, the same Windows adaptation already used in the earlier
`codex_workflow/acquire.py` runtime setup. Its original 38 bytes have SHA-256
`ec5ff35d69ce2c804c09975171cedfa5fc6fcb70d324f5d7b20f4dece4591861`.
Require that exact original hash and record both hashes, sizes and line counts.
Converting the result back to canonical LF must recover the original bytes.
Preserve every assertion, test identity, source function and existing first
attempt. The same transformation applies to public, augmented-base and reference.

This is an opt-in compatibility correction allowed by the frozen protocol,
not a change to the source policy, candidate ordering, population criteria or
repair objective. The original generic driver is retained as
[qualify-pytest-v1.py.txt](qualify-pytest-v1.py.txt). These trusted local controls
still run outside the workspace sandbox for their loopback socket tests; this
does not qualify the future restricted actor or authorize any model traffic.
