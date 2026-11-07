# Frozen task prompts and regression contracts

Prepared before any fresh native admission. All tasks are unused in prior project coding cohorts. Public historical tasks may appear in model training. Five tasks have an explicit cross-definition relationship; three provide simpler local comparisons.

## b1: fix default for `Environment.overlay(enable_async)`

[Upstream PR](https://github.com/pallets/jinja/pull/2061). Base `48b0687e05a5466a91cd5812d604fa37ad0943b4`; head `e45bc745a76b7aa573e68888bf49ecef70001815`.

Actor issue: An overlay of an asynchronous Jinja environment unexpectedly becomes synchronous when enable_async is omitted. Overlays should inherit the parent async setting unless the caller explicitly supplies True or False. Support repeated overlays, preserve explicit overrides and keep the parent unchanged. Preserve other overlay behavior and add regression tests.

Trusted regression contract:

- Omitted enable_async preserves both synchronous and asynchronous parent settings through repeated overlays.
- Explicit True/False overrides affect the child without changing the parent.

Relationship: Environment.overlay setting inheritance; a deliberately simple local comparison case.

## b2: Fix pickle/copy support for the `missing` singleton

[Upstream PR](https://github.com/pallets/jinja/pull/2029). Base `ba8847a466d0f3ad622502f86e819737a4b9fdc7`; head `7232b8246200155226adb672db8b3ef305cf29da`.

Actor issue: Copying or pickling Jinja's internal missing-value sentinel creates a different object or fails. Preserve the singleton identity across copy.copy and pickle round trips for every supported pickle protocol. Keep its existing representation and missing-value behavior. Add regression tests.

Trusted regression contract:

- copy.copy(missing) is missing.
- Every supported pickle protocol round-trips to the original sentinel.

Relationship: Singleton representation and Python copy/pickle protocol; a local comparison case.

## b3: Fix ClassVar forward reference detection

[Upstream PR](https://github.com/python-attrs/attrs/pull/1593). Base `6851ab593cd25f3c14393e9355d57d22bec2a074`; head `2e082f1c1efb019885fbdb601b32f8464dbe5d47`.

Actor issue: Class-variable annotation classification does not recognize typing.ForwardRef('ClassVar[str]') as a class variable. Recognize class-variable annotations represented by ForwardRef while preserving existing string, quoted-string, typing-qualified and alias-qualified forms, and ordinary instance annotations. Preserve class construction behavior and add regression tests.

Trusted regression contract:

- The existing annotation classifier accepts typing.ForwardRef("ClassVar[str]").
- Existing supported annotation forms and runtime class tests remain passing; Python 3.14-only integration cases retain their platform skip.

Relationship: Direct ForwardRef classification executes on Python 3.12; deferred-annotation integration requires Python 3.14 and is outside this runtime.

## b4: Fix validators.disabled() to save/restore state on nesting

[Upstream PR](https://github.com/python-attrs/attrs/pull/1513). Base `ab7f8b2f4c0f747d5b1575247ce35e5adaad182e`; head `91f3695fe70a6d58c95660addd5ef8d46bfebd61`.

Actor issue: Nested attrs.validators.disabled() contexts re-enable validation too early when the inner context exits. Each context must restore the validator-enabled state it received, including when validation was already disabled and when the body raises. Validation must remain disabled throughout an enclosing disabled context. Preserve ordinary validator behavior and add regression tests.

Trusted regression contract:

- Nested disabled contexts leave the outer context disabled until its exit.
- Existing normal and exceptional context-exit cases remain passing.

Relationship: validators.disabled must coordinate the shared state accessed through attr._config.get_run_validators/set_run_validators and validator execution.

## b5: Fix Pluck handling of empty data_key

[Upstream PR](https://github.com/marshmallow-code/marshmallow/pull/3082). Base `d08471b17880c62b789971ada638707a11d3f8d4`; head `488ffb5d288d0e9a1e8028becd7e2d4ff7417b3a`.

Actor issue: A Marshmallow Pluck field fails when the selected child field uses the empty string as data_key. Treat an explicitly empty data_key as a valid serialized key, including both single-value and many=True Pluck load/dump round trips. Omitted data_key should keep the usual field-name behavior. Preserve normal Nested/Pluck validation and add regression tests.

Trusted regression contract:

- Single and many Pluck loading use the explicitly empty child data_key.
- Dumping returns the corresponding scalar/list and normal schemas remain unchanged.

Relationship: Pluck._field_data_key feeds Pluck serialization/deserialization through the child Schema and Nested field contracts.

## b6: Fix nested partial to use attr_name instead of data_key for prefix

[Upstream PR](https://github.com/marshmallow-code/marshmallow/pull/2903). Base `65374df0c31cdc45acc4435741779298201306a2`; head `7f8ac62da6150191f465ed44ae00043a4dcb611c`.

Actor issue: Partial loading of a nested Marshmallow schema fails when the parent Nested field has a different data_key. Dotted partial paths use the declared attribute name, such as address.zip_code, while incoming data uses the external key such as homeAddress. Allow only the specified missing nested fields, preserve supplied sibling data, and keep normal required-field validation when partial is absent. Errors should still use external serialized keys. Add regression tests.

Trusted regression contract:

- The dotted partial path uses the declared attribute name even when input uses a different data_key.
- A supplied nested sibling is retained and the omitted partial field is absent.
- Without partial, the required-field error remains under the external data_key.

Relationship: Schema._deserialize must translate the declared attribute prefix before passing partial requirements through Nested._deserialize into its child schema.

Declared exclusion: `tests/test_utils.py::test_from_timestamp_with_overflow_value`. Pre-existing Windows/Python 3.12 overflow-message mismatch on unmodified source and reference; unrelated to nested partial loading.

## b7: Fix out-of-order super-table ordering when separated by AoT

[Upstream PR](https://github.com/python-poetry/tomlkit/pull/702). Base `d7def7dbcc59b3b2d11cc73114c31d1f616523a8`; head `cdcdf19118a815b115d079c9f7584b0e088cec54`.

Actor issue: Parsing and reserializing a TOML document reorders out-of-order subtables when an array of tables appears between them. A document with [tool.poetry], then [[plugins]], then [tool.other] should serialize byte-for-byte in its original order, including blank lines and contents. Preserve normal table and array-of-tables ordering and document meaning. Add regression tests.

Trusted regression contract:

- The regression document serializes exactly as parsed, including an intervening array of tables and blank lines.
- The full public parser and TOML conformance suite remains passing.

Relationship: Container._raw_append records table ordering consumed by Container.append and related insertion logic; Table and AoT must obey compatible ordering contracts.

## b8: Fix sibling data loss when updating out-of-order tables

[Upstream PR](https://github.com/python-poetry/tomlkit/pull/677). Base `eddd27e43a62fe58707c311bfad2f52e72493f53`; head `9cfbeba6fb5f18a8d133e20043c51f39d9205899`.

Actor issue: Updating an out-of-order TOML table can discard unrelated sibling values or raise IndexError. Preserve siblings when replacing a nested value with a table, an array of tables, or a scalar, both with and without first removing an existing nested subtable and in either update order. An already retained table/proxy, the whole document, and a parse of its serialized output must agree and retain untouched values. Add regression tests.

Trusted regression contract:

- All 12 upstream combinations of replacement type, prior removal and update order preserve untouched sibling values.
- The retained proxy, document unwrap and serialization round trip agree.

Relationship: OutOfOrderTableProxy.__setitem__ updates fragments and _tables_map; _remove_table changes shared indexes consumed by later updates and unwrap/serialization.

The b1 supplement adds the omitted implicit-inheritance case documented in the upstream review; it does not replace public tests. Upstream changed test files are additive at the verified merge bases. Qualification separately checks that all original executed public case IDs are retained. The b3 Python 3.14 integration cases remain explicit skips on Python 3.12.
