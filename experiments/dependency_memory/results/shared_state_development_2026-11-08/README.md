# Shared-state source-view development

The [prototype](../../shared_state/README.md) exposes directly shared instance
fields and unresolved inherited-storage operations. It passes ten authored
checks. The [diagnostic](../../shared_state/DIAGNOSTIC.md) applies it to every
requested root in the old C79 study, without new model calls or selection on
the old repair outcomes.

[Saved results](summary.json) cover 42 root requests: 30 supported views and
12 unsupported scopes. Twenty-five views expose candidate methods absent from
the existing direct-call links. All 699 returned source lines pass exact-source
checks, and all responses fit their separate 12000-byte allowances. Total
response size is 236620 bytes. Indexing takes 14.54 seconds and view construction
0.43 seconds on this local diagnostic. These timings are not a native comparison.

The separate [archive audit](audit.json) independently checks all 42 requests,
30 responses and 699 literal source lines against pinned archive bytes. It also
verifies the recorded input/source bindings. The [focused test record](checks.json)
retains the ten authored checks; neither check creates model-use evidence.

Repeated roots, static candidates, omitted access lines and unsupported module
functions remain visible. Extra relationships do not establish relevance,
complete dataflow, correct interpretation or repair gains. This tool is not
part of the ongoing frozen optional-tool transfer allocation.
