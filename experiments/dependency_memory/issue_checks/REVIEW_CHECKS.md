# Frozen interpretation of the NetworkX discussion

On December 1, 2024, a reviewer asked that converting an ordinary directed
graph retain caller-supplied attributes named `cw` and `ccw`. The removal
was meant for planar embeddings. Use one directed edge to avoid the issue's
ambiguity about conflicting values on opposite half-edges.
[Reviewer request](https://github.com/networkx/networkx/pull/7750#issuecomment-2509756625)

The next non-author inline message suggested consolidating existing tests.
The following review requested continued support for both `as_view` and
`reciprocal`. Take `as_view`, the first named interface behavior, as the
second check. Request a view, add an isolated node to the embedding, and
require that node to appear through the undirected view. Whether the view
filters rotation attributes was left open. Later reviewers considered
raising an exception acceptable. This check represents the December 4
request at its linked commit, not a final specification. The other option
falls outside the two-request limit. [Anchored review](https://github.com/networkx/networkx/pull/7750#pullrequestreview-2479991421)

## Check the module boundary

The first request concerns another class. The primary frame transplants
only the final changed module. Conduct a separate scope control before
inspecting the planar grading outcomes. On complete pinned source trees,
run the public example, frozen issue check, both review checks and the
unchanged final upstream test scope. Use the PR first parent, the last PR
commit by committer timestamp before the December 1 comment, the next PR
commit, the commit explicitly anchored by the December 4 review, and the
accepted merge. Deduplicate equal commit IDs. Report the timestamps as
commit metadata. The December 1 conversation has no commit attachment.

If the pre-comment revision changed `networkx/classes/digraph.py`, also
restore only that module from the PR first parent and repeat all five
observations. List all production Python files that differ between that
parent and the pre-comment revision. Record the bytes that identify each
tree and compare the initial and accepted public observations with the
single-module replay. Repeat the complete-tree observations on newly
extracted trees. All of these comparisons are descriptive and separate
from the frozen seven-issue endpoint.
