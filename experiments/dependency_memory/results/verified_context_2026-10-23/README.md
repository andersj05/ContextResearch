# Frozen public-verifier recovery probe

The [manifest](manifest.json) binds all 32 observed source-context calibration
trajectories and the eight public failures eligible for recovery. The
[parent result](../dependency_slice_v2_2026-10-23/README.md) remains a failed
calibration; none of its 256 reserved requests can run under this probe.

The separately frozen [protocol](../../verified_context/PROTOCOL.md) allows
two additional full-current-source attempts per public failure, at most
**16 new admissions**. All 32 prefix costs and all 16 paired tasks stay in
whole-policy totals. This allocation is posthoc exploratory development,
without an inferential passing gate or practical-usefulness claim.

Seven offline tests verify public/private action separation, partial-artifact
retention, feedback masking, full-prefix cost accounting and no resend after
unknowns or phase restart. The first pre-live invocation could not access Docker
from the workspace sandbox; an outside-sandbox check confirms the existing
engine is healthy. No model admission occurred during preparation or validation.
The pinned grader remains the only execution path for generated code.


## Completed exploratory recovery

All eight public failures recover in **nine new calls** (nine replies, zero
unknowns/invalids). Including the 32 observed prefix calls, both policies finish
**16/16**. Full-first uses **188,914 total tokens**, slice-first **150,434**:
**20.37% fewer** including every recovery. Uncached input plus output is 175,858
versus 130,850 (**25.59% fewer**). Median paired total-token ratio is 0.73587.
See [all trajectories and accounting](recovery/analysis.json) and
[independent isolated replay of all nine patches](recovery/independent_replay.json).
This remains posthoc development; the parent gate stays failed, its 256 calls
stay unperformed, and practical usefulness requires a fresh repository test.
