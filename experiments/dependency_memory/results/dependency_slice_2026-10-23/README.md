# Superseded pre-live source-context bundle

The [manifest](manifest.json) froze 144 tasks and a conditional 288-call ceiling.
**Zero model admissions occurred.** Before generation, isolated reference
execution found that 71 full test suites exceeded the inherited 131072-byte
input cap (maximum 143122; maximum single case 7290).

This bundle remains unchanged. The [replacement](../dependency_slice_v2_2026-10-23/README.md)
uses the exact same `tasks_sha256`, adds a bounded contiguous test-group wrapper
and explicitly declares fresh container state per group. Every check remains.
This was a pre-live engineering correction, not an observed model result or
outcome-based cohort change. See [development evidence](../dependency_slice_development_2026-10-23/README.md).
