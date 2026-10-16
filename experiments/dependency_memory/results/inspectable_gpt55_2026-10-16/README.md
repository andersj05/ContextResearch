# GPT-5.5 inspectable pilot — stopped October 16, 2026

The frozen 24-task allocation admitted **one request and received no usable
model answer**. The first request returned a provider/generation error; the
runner stopped and preserved the admission as unknown. The remaining 23
initial tasks and every correction were not sent. No accuracy, repair effect,
or model-saturation conclusion is available.

The October 16 signed-in subscription catalog omits GPT-5.5. An explicit
ephemeral session accepted the requested name with fallback disabled, but this
does not establish successful serving. The received error metadata does not
identify a more specific cause. No substitute model, API key, purchase or retry
was used. The old v5–v11 allocations remain unchanged.

The [manifest](manifest.json) freezes the task bytes, model, medium effort,
72-admission ceiling, [protocol](../../inspectable_repair/PROTOCOL.md), client
hash and transitive source snapshot. The six loopback cases in its preflight
passed without real model calls, including HTTP error, truncated stream,
missing usage, duplicate answer and tool rejection.

[Offline verification](verification.json) reconciles the one admission and
its unknown receipt, checks archived-source hashes and verifies the exact
actor request. It does not turn an unknown into a model observation.
The [dashboard view](run.json) includes all planned tasks and their explicit
not-run dispositions. Replay reads saved records and makes zero model calls.

Live GPT-5.5 testing needs a resolved access route and a separately documented
allocation/continuation. This stopped launch will never be silently retried.
