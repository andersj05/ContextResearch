# Literal-constant context refinement — offline only

The [profile](profile.json) uses the same 1,790 roots/386 implementation files
and source hashes as the earlier byte audit. Removing unused uppercase literal
assignments increases contexts with >=30% source-byte reduction from 556 to
568. On the 32-function benchmark, selected source falls from 83,169 to 75,263
bytes, out of 181,271 full-source bytes. Seven focused invariants pass.

These are **zero-model-call byte diagnostics**, without a token, quality,
debit or novelty claim. All other initialization and its local dependencies
remain; declared uncertainty returns the full source. The standalone
[192-call development retest protocol](../../literal_context/PROTOCOL.md) and
derived controller are unperformed; no allocation or model request exists.
The small byte-only improvement motivates considering grouped independent
repairs as a separate, explicitly frozen policy comparison.
