# Preserved pre-admission archive failure

The first acquisition completed c1-c4, then rejected c5 during extraction:
`ValueError: Unsafe archive member`. Its downloaded archive and reference assets
are retained, as is the incomplete ignored `source/c5` folder. No tests or
native episodes ran. Inspection found the sole link to be the public corpus
directory alias `json/tests/latest -> draft2020-12`. The new extraction adapter
validates every entry before writing and materializes this exact declared
internal directory alias as a copy. All other links remain rejected.
Qualification uses a new `source/c5-expanded` destination and fresh grading
folders. This changes Windows representation of the public alias, not source
file bytes or test expectations. The source archive remains unchanged.
