import pytest
from jsonschema import ValidationError
from aria.investigation.operational_report import validate_report, report_schema


def answer():
    return dict(cause_kind='configuration', origin_service='frontend', responsible_commit=None,
                affected_services=['frontend'], impact_explanation='EUR requests fail; USD control succeeds.',
                action_category='restore_configuration', action_target='frontend',
                proposed_action='Restore the prior endpoint, then verify both currencies.',
                evidence=['runtime/frontend'], counterevidence='Currency service remains healthy.',
                uncertainty='Source-to-image revision is not attested.', verification='Compare EUR and USD requests.')


def test_config_can_have_a_responsible_commit_without_being_code_fault():
    value = answer()
    value['responsible_commit'] = 'a' * 40
    assert validate_report(value, ['frontend', 'currency']) == value


@pytest.mark.parametrize('field,value', [
    ('affected_services', ['frontend: user requests fail']),
    ('affected_services', ['frontend', 'frontend']),
    ('action_category', 'restore endpoint or rollback'),
    ('action_target', None), ('responsible_commit', 'abc123'), ('evidence', []),
])
def test_bad_reports(field, value):
    report = answer(); report[field] = value
    with pytest.raises((ValueError, ValidationError)):
        validate_report(report, ['frontend', 'currency'])


def test_unknown_not_conflated_with_noncode():
    report = answer(); report.update(cause_kind='unknown', action_category='investigate', action_target=None)
    validate_report(report, ['frontend', 'currency'])
    report['responsible_commit'] = 'b' * 40
    with pytest.raises(ValueError): validate_report(report, ['frontend', 'currency'])


def test_schema_does_not_prove_diagnosis():
    report = answer(); report['origin_service'] = 'currency'
    validate_report(report, ['frontend', 'currency'])


@pytest.mark.parametrize('services', [[], ['frontend', 'frontend'], ['']])
def test_invalid_inventory(services):
    with pytest.raises(ValueError): report_schema(services)
