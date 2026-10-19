import pytest
from scripts.cycle4_flag_capture import configured_flags, validate_flag_mount


def test_only_flag_default_changes_without_mutating_source():
    original = {'flags': {'productCatalogFailure': {'variants': {'on': True, 'off': False}, 'defaultVariant': 'off'}, 'other': {'value': 1}}}
    changed = configured_flags(original, True)
    assert original['flags']['productCatalogFailure']['defaultVariant'] == 'off'
    assert changed['flags']['productCatalogFailure']['defaultVariant'] == 'on'
    assert configured_flags(changed, False) == original


def test_targeting_rejected():
    with pytest.raises(ValueError):
        configured_flags({'flags': {'productCatalogFailure': {'targeting': {'if': []}}}}, True)


def test_vm_share_boundary(tmp_path):
    shared = tmp_path / 'shared'
    shared.mkdir()
    validate_flag_mount(shared / 'case', shared)
    with pytest.raises(ValueError):
        validate_flag_mount(tmp_path / 'runs' / 'case', shared)
    with pytest.raises(ValueError):
        validate_flag_mount(shared / '..' / 'outside', shared)
