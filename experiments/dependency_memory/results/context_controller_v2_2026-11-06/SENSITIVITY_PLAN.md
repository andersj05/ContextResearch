# Exploratory error-message sensitivity check

Recorded after coding collection began, motivated by inspection of
`new8--r1--reader`. This is post hoc, not part of the frozen primary analysis.
It does not change the controller, task prompts, trusted primary tests,
allocation, primary scores or practical-gain thresholds. No extra model calls.

The first inspected candidate raises `BadTimeSignature` for the supplied
out-of-range timestamp, but the upstream added regression fails because the
message lacks the word `Malformed`. The symptom-only task prompt asks for the
expected exception, retained payload and unset `date_signed`; it does not
explicitly require that literal word. Existing public malformed-timestamp tests
provide a precedent for it. The strict upstream result remains a legitimate
reported test outcome, but may be more specific than the requested crash repair.

After primary collection, make a separate copy of the new8 evaluator inputs.
Only in the added `test_malformed_future_timestamp`, replace the assertion
requiring `Malformed` in the message with an assertion that the exception payload
is `b"value"`. Retain the exception-type and `date_signed is None` checks, every
other trusted test, the exact archive, runtime, seed and grading limit. Preserve
both the original and transformed test hashes and verify that exactly that one
assertion is replaced. Do not edit any primary evidence file.

Run the original base and upstream production reference against this secondary
suite; require the base to fail and the reference to pass. Then apply all four
new8 episode production patches, including whichever ones passed the strict
suite. Report strict and secondary outcomes side by side. This can diagnose an
error-message-sensitive disagreement; it cannot replace the primary gate or
establish a new preplanned quality metric. Any broader judgment about repair
quality still requires explicit examination of the behavior and task contract.
