import pytest
from scripts.cycle4_data_capture import mutation_sql, changed_snapshot, restoration_needed

ORIGINAL = 'L9ECAV7KIM|USD|21|950000000\nOLJCESPC7Z|USD|101|960000000\n'


@pytest.mark.parametrize('before,after', [(101, 10100), (10100, 101)])
def test_guarded_transaction(before, after):
    sql = mutation_sql(before, after)
    assert 'GET DIAGNOSTICS n = ROW_COUNT' in sql
    assert "IF n <> 1 THEN RAISE EXCEPTION" in sql
    assert "id='OLJCESPC7Z'" in sql
    assert f'price_units={before} AND price_nanos=960000000' in sql


@pytest.mark.parametrize('before,after', [(True, 10100), (101, 0), ('101', 10100)])
def test_reject_other_mutations(before, after):
    with pytest.raises(ValueError):
        mutation_sql(before, after)


def test_restore_and_already_restored():
    assert restoration_needed(changed_snapshot(ORIGINAL), ORIGINAL)
    assert not restoration_needed(ORIGINAL, ORIGINAL)
    with pytest.raises(ValueError):
        restoration_needed(ORIGINAL.replace('|21|', '|22|'), ORIGINAL)


@pytest.mark.parametrize('snapshot', ['', ORIGINAL + 'OLJCESPC7Z|USD|101|960000000\n', ORIGINAL.replace('|USD|101|', '|USD|102|')])
def test_reject_wrong_initial_state(snapshot):
    with pytest.raises(ValueError):
        changed_snapshot(snapshot)
