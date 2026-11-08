"""Additive behavioral regressions; all original public cases remain present."""
import pytest
from jsonschema import Draft202012Validator


@pytest.mark.parametrize('keyword', ['additionalProperties', 'unevaluatedProperties'])
@pytest.mark.parametrize('via_ref', [False, True])
@pytest.mark.parametrize('value,expected', [('accepted', True), (17, False)])
def test_successfully_validated_property_is_evaluated(keyword, via_ref, value, expected):
    inner = {keyword: {'type': 'string'}}
    schema = {'allOf': [inner], 'unevaluatedProperties': False}
    if via_ref:
        schema = {'$defs': {'inner': inner}, 'allOf': [{'$ref': '#/$defs/inner'}],
                  'unevaluatedProperties': False}
    assert Draft202012Validator(schema).is_valid({'unlisted': value}) is expected


@pytest.mark.parametrize('instance,expected', [({}, True), ({'a': 'yes'}, True),
    ({'a': 1}, False), ({'type': 1}, False), ([], True), ('text', True)])
def test_schema_values_are_schemas_not_property_name_maps(instance, expected):
    schema = {'allOf': [{'additionalProperties': {'type': 'string'}}],
              'unevaluatedProperties': False}
    assert Draft202012Validator(schema).is_valid(instance) is expected


@pytest.mark.parametrize('extra,expected', [({}, True), ({'extra': 'ok'}, True),
                                         ({'extra': 1}, False)])
def test_named_pattern_and_additional_properties_keep_their_contracts(extra, expected):
    schema = {'allOf': [{'properties': {'fixed': {'type': 'integer'}},
                        'patternProperties': {'^n_': {'type': 'number'}},
                        'additionalProperties': {'type': 'string'}}],
              'unevaluatedProperties': False}
    assert Draft202012Validator(schema).is_valid({'fixed': 2, 'n_count': 3, **extra}) is expected
