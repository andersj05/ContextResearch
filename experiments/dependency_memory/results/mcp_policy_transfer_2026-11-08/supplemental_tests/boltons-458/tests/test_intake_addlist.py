"""Declared before controls: both public multi-dict implementations keep consistent views."""
import importlib
import pytest


@pytest.mark.parametrize('module_name', ['boltons.dictutils', 'boltons.urlutils'])
@pytest.mark.parametrize('values', [[], [1], [1, 2, 3]])
def test_iterator_addition_keeps_views_consistent(module_name, values):
    cls = importlib.import_module(module_name).OrderedMultiDict
    mapping = cls([('old', 0), ('a', -1)])
    mapping.addlist('a', (v for v in values))
    assert mapping.getlist('a') == [-1] + values
    assert mapping.get('a') == (values[-1] if values else -1)
    assert mapping.items(multi=True) == [('old', 0), ('a', -1)] + [('a', v) for v in values]


@pytest.mark.parametrize('module_name', ['boltons.dictutils', 'boltons.urlutils'])
def test_empty_iterator_cannot_create_a_phantom_key(module_name):
    cls = importlib.import_module(module_name).OrderedMultiDict
    mapping = cls()
    mapping.addlist('missing', iter([]))
    assert len(mapping) == 0
    assert mapping.keys() == []
    assert mapping.get('missing') is None
