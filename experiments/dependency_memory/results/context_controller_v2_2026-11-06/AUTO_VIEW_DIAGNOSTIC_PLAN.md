# Post hoc automatic-view diagnostic

November 6, 2026, during primary collection. The first six inspected coding
episodes all explicitly requested full source. These requests take the same
branch in both policies and bypass the revised automatic objective.

After the frozen primary collection and literal-request replay finish, inspect
what the unchanged automatic selector would return for the eligible initial
requests. Keep the original source snapshot, requested roots, question, byte
budget and recorded prior helper state. Change only the detail option to
`auto`; exclude continuation requests. Evaluate reader, quality and cost-only
policies on these fixed inputs. Check exact source fidelity, actual serialized
byte limits, selected source differences and view types. Retain every eligible
request, not just examples showing a difference.

This is an exploratory source-selection diagnostic motivated by observed tool
use. It is not a new live arm, fresh task evaluation, repair-quality estimate or
causal explanation of the primary result. The coding agents will not see these
outputs. The primary outcomes, controller, protocol and practical-gain gate are
unchanged, and no further model calls are allocated.

Implementation: [diagnostic script](../../../../scripts/diagnose_controller_v2_auto_views.py).
Outputs will be saved as `auto_view_diagnostic.json` alongside the primary
records. The script records input and implementation hashes.
