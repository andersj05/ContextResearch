"""Supplemental regression for the symptom documented in upstream PR 2061.

The upstream test covers explicit overrides but omits the failing implicit
inheritance case, noted in its review. This supplement preserves public tests.
"""
import pytest
from jinja2 import Environment


@pytest.mark.parametrize('enabled', [False, True])
def test_overlay_inherits_async_setting_when_omitted(enabled):
    parent = Environment(enable_async=enabled)
    child = parent.overlay()
    assert child.is_async is enabled
    assert child.overlay().is_async is enabled
    assert parent.is_async is enabled


@pytest.mark.parametrize('enabled', [False, True])
def test_overlay_explicit_async_override_preserves_parent(enabled):
    parent = Environment(enable_async=enabled)
    child = parent.overlay(enable_async=not enabled)
    assert child.is_async is not enabled
    assert parent.is_async is enabled
