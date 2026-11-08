# Trusted grading timeout before admission

The first cattrs public-base suite passes 1060 cases with 37 skips in
228.154612 seconds under the original 240-second grading allowance. Before any
native admission, subsequent grader invocations use 360 seconds for every task
to provide runtime headroom. The already-running initial qualification process
retains its loaded 240-second code, saved as `initial_grade.py.txt`; all of its
results and any failures will remain. This changes trusted offline grading
headroom only. The 600-second native episode allowance is unchanged.
