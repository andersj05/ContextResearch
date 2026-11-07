# Raw committed-source continuation

November 7, 2026. The first [retrospective replay](REPLAY_PLAN.md) stopped during
preparation of its first identity, before any paired pytest execution. Its
byte-preservation assertion found that Git archive had converted 25 Jinja source
files from LF to CRLF under the local Git configuration. No actor test was graded
by the witness tool in that attempt. The initial manifest, preparation records,
failed attempt and original tool/adapter remain unchanged.

The new `raw_witness.py` version uses `raw_git.py` to enumerate committed regular
blobs and read their exact contents with `git cat-file --batch`. Tree-declared
sizes bound the requested payload before reading it; framing, object identity,
size and path checks remain explicit. Archive export substitutions, ignored
exports and checkout line-ending transformations do not affect these bytes.
Symlinks remain unsupported. Gitlinks are listed explicitly, and a production
root overlapping a gitlink is rejected rather than treated as available source.

Run all 17 original tool checks against this version and four independent raw-Git
checks, including a real repository whose archive changes or excludes source.
Retain the original 17-check result separately. Freeze this version, all checked
dependencies, the runtime and the complete unchanged 32-identity schedule in
`fresh_replay_raw` before executing that continuation. Require the original
archive-versus-baseline byte assertion again on every task.

The new adapter preserves all other choices in the original plan: every saved
identity, every present modified Python test file, identical test/support input,
original/current production roots, source-origin checks, both costs, missing
tests, inconclusive case identities and retained output. It uses the original
grading runtime outside the parent workspace sandbox. This is local offline
diagnosis after native collection, with no model call or changed native score.
It does not establish that an agent would have acted differently or that a
failure-to-pass witness implies full repair correctness.
