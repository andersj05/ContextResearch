# Windows test-entry-point correction after nine admissions

November 6, 2026. This is a disclosed infrastructure amendment under the frozen
protocol's stop-and-inspect rule. The original protocol, controller, allocation
manifest, episode records and reference grading inputs remain unchanged.

`new7--r1--reader` reached the 600-second coding limit during its full test run.
Its native process was terminated at 600.480497 seconds, with no completed turn
or terminal usage counter. The saved production patch independently passes the
trusted suite (1,578 passed, 71 skipped), but the coding episode did not complete.
Its token usage is permanently unknown in this study; zero is not imputed.

Inspection found that the test wrapper called `pytest.main` at module import.
Windows spawned workers reimport the script, recursively starting pytest. Both
earlier `new6` episodes returned from failed full-suite commands at the
multiprocessing module; those costs and outcomes remain unchanged too.

Three **local sandbox commands, with zero model calls**, test the correction:

- The original wrapper fails an independent spawned-worker fixture with the
  Python bootstrap RuntimeError (1.65 seconds, no timeout).
- Adding only `if __name__ == '__main__':` around the pytest import and call
  passes that fixture (0.30 seconds).
- The corrected wrapper runs the original loguru public multiprocessing module:
  7 passed, 21 upstream platform skips, 7.28 seconds.

All three associated boundary probes pass. These records and original/corrected
wrapper hashes are in [verification.json](verification.json). This is the
standard safe-entry-point requirement documented by
[Python 3.12 multiprocessing](https://docs.python.org/3.12/library/multiprocessing.html#safe-importing-of-main-module),
checked on November 6; it is not a new algorithmic result.

The separate [resume script](../../../../../scripts/resume_context_controller_v2.py)
installs the corrected wrapper only in the **23 never-admitted identities**.
It verifies the unchanged original 105 bindings, its own correction hash and
the saved diagnostic hashes. All original nine identities are skipped, never
rerun. The 32-episode cap, two-smoke cap, single worker, model, prompts,
controller, source views, objectives, byte budgets, 600-second episode limit,
trusted grader, test selection and seeds are unchanged. No extra model smoke
or replacement coding episode is authorized by this amendment.

The resumed part is a different infrastructure phase. In particular, the first
rotation pair straddles the correction, and one usage record is absent. The
original complete-accounting practical-gain gate therefore cannot pass.
Reports must show the gap and phase boundary, label observed token subtotals,
and avoid interpreting pooled timings or incomplete token totals as a clean
controller-efficiency comparison. Saved-patch correctness, source fidelity,
actual tool use and exploratory diagnostics remain useful development evidence.
