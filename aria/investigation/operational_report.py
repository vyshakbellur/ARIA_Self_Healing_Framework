"""Prospective local-journey report contract; not a correctness or repair oracle."""
import re
from jsonschema import Draft202012Validator

ACTIONS = ('rollback_code', 'restore_configuration', 'repair_data',
           'roll_forward', 'restart', 'no_action', 'investigate')


def report_schema(services):
    if not services or len(set(services)) != len(services) or any(
            not isinstance(s, str) or not s.strip() for s in services):
        raise ValueError('A nonempty unique visible service inventory is required')
    text = {'type': 'string', 'minLength': 1}
    service = {'type': 'string', 'enum': list(services)}
    fields = {
        'cause_kind': {'type': 'string', 'enum': ['code', 'configuration', 'data', 'dependency', 'unknown']},
        'origin_service': {'type': ['string', 'null'], 'enum': [*services, None]},
        'responsible_commit': {'type': ['string', 'null']},
        'affected_services': {'type': 'array', 'items': service, 'uniqueItems': True},
        'impact_explanation': text,
        'action_category': {'type': 'string', 'enum': list(ACTIONS)},
        'action_target': {'type': ['string', 'null'], 'enum': [*services, None]},
        'proposed_action': text,
        'evidence': {'type': 'array', 'items': text, 'minItems': 1, 'uniqueItems': True},
        'counterevidence': text,
        'uncertainty': text,
        'verification': text,
    }
    return {'type': 'object', 'properties': fields, 'required': list(fields), 'additionalProperties': False}


def validate_report(report, services):
    Draft202012Validator(report_schema(services)).validate(report)
    commit = report['responsible_commit']
    if commit is not None and not re.fullmatch(r'[0-9a-fA-F]{40}', commit):
        raise ValueError('Commit must be a full SHA or null; null does not assert no change')
    if report['cause_kind'] == 'unknown' and commit is not None:
        raise ValueError('Unknown cause cannot assert a responsible commit')
    if report['action_category'] not in ('investigate', 'no_action') and report['action_target'] is None:
        raise ValueError('A proposed intervention needs a service target')
    # No requirement that affected_services include the origin: an origin may be
    # unhealthy internally without an observed failing user operation at that service.
    # A well-formed report can still be factually wrong. No execution is authorized.
    return report
