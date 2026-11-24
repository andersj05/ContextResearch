# Send the first byte of the evidence

Follow-up fixed November 24 after observing the two-bit dictionary miss
its charged-byte gate in both controller cohorts. At that point we knew
the ordinary lists were often only a few bytes. No prefix comparison had
been run. This is a response to the failed gate.

Keep an immutable, independently retrievable copy of the *encoded* failure
list and its stable test dictionary. Compare the whole scoped verdict
vector to a full late reference, allowing arbitrary changes. The sender
passes the first byte of its existing exact log. The receiver can answer
if that byte completes the log or differs from the first byte of its own
encoding. Otherwise fetch only the unseen suffix once and decode. No hash
collision, statistical drift assumption, future grade or fitted codebook
is allowed. A missing or ineligible grade remains unknown.

Prove or refute simultaneous weak dominance in **payload bytes** over
sending the whole ordinary log and sending a separate byte-sized green
flag with a full-log fallback. Price independent comparisons and one source
with multiple references and one cached suffix. Count retrievals, saved
bytes, and the maximum extra cost per retrieval that keeps this competitive
with eager logging. Include actual envelope costs of 0, 8, 32 and 128
additional bytes per retrieval as explicit sensitivity calculations. These
are hypothetical overheads, not measured network headers or wall time.

Use both ordinary lossless formats. The first is the exact draft 0.6
self-delimiting sparse-list/bitmap code, right-padded with zeros to bytes.
The second is a standard unsigned base-128 gap list: emit one positive
difference for each sorted failed test ID (imaginary previous ID -1),
then a zero terminator. The all-pass list has a complete one-byte encoding
in both. Each method uses the same format as its eager and green controls.
Verify that a full stream decodes to the original set, a complete first
byte is recognized from public syntax, and a recovered suffix is enough
to produce the exact answer. Test every small source, reference and
two-reference set with ordinary packet rounding. Include a long matching
prefix, a different first byte and a clean reference.

Use the two already inspected controller cohorts as development. Freeze a
separate application to all four draft 0.6 archive cohorts, November 7,
November 8, and both November 16 rounds. These cases were known from
earlier research. Their progressive results have not been measured. Use
the existing names, grade identities and validity masks, all ordered
within-issue pairs, and cache a suffix at most once per sender. Keep
issues, repeats, and prior inspection visible. The main endpoint is bytes
saved *and* number of suffix fetches against transmitting the matched
eager log once per candidate in each cohort. A latency or dollar gain
requires measurements beyond this study. No model or tests are rerun.
