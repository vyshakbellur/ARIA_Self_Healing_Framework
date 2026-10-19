"""Frozen ordinary/checklist development pair under shared canonical semantics."""
import hashlib
import json
from pathlib import Path
import re
from scripts import cycle4_external_expansion as selection
from scripts.cycle4_external_hosted import ROOT, DATA, PROMPT, SCHEMA, TOOL, run_case
from scripts.cycle3_agent_pilot import BUDGET
from aria.experiments.paid_budget import summary
from aria.investigation.external_evidence import ExternalEvidence

CASES = ['case-011', 'case-012']
OUT = ROOT/'experiments/runs/cycle4-iteration23-matched-v1'
CONTRACT = (
    'Report contract: first_failing_service must be one exact service identifier from evidence, '
    'not a prose description of an external causal dependency. Discuss causal origin separately in explanation. '
    'blast_radius must contain only exact downstream service identifiers, without annotations and excluding '
    'the first failing service. remediation must be a short action category such as rollback, roll-forward, '
    'config-revert, scale, failover, rotate-cert, feature-flag-disable, escalate-upstream, or investigate; '
    'put action details and prerequisites in explanation/next_verification. Unknown is distinct from no_code. '
    'Treat this as a frozen incident-window diagnosis, not necessarily information available at alert time. ')
CHECKLIST = (
    'Before finalizing, check symptom versus expected behavior; request-to-service identity; whether a '
    'suspect change applies to affected requests; healthy observations; alternative data/config/dependency '
    'causes; unsupported claims and scope of any recommended action. Abstain from unsupported attribution. ')


def arm_prompt(arm):
    if arm not in ('ordinary', 'checklist'):
        raise ValueError('Unknown arm')
    return CONTRACT + (CHECKLIST if arm == 'checklist' else '') + PROMPT


def paired_order(cases):
    if not cases or len(set(cases)) != len(cases):
        raise ValueError('Nonempty unique case selection required')
    return [[case, arm] for index, case in enumerate(cases)
            for arm in (('ordinary','checklist') if index % 2 == 0 else ('checklist','ordinary'))]


def main(*, cases=CASES, out=OUT, request_prefix='cycle4-i23'):
    order = paired_order(cases)
    if not re.fullmatch(r'cycle4-i[0-9]+', request_prefix):
        raise ValueError('Invalid experiment request prefix')
    selection.CASES = cases
    exposure = selection.exposure_check(ROOT/'experiments/runs', BUDGET)
    catalogs = {case: json.loads(ExternalEvidence(DATA, case).request({'operation':'catalog'})) for case in cases}
    out.mkdir(exist_ok=False)
    spec = dict(cases=cases, exposure=exposure, catalogs=catalogs, request_prefix=request_prefix,
                prompts={arm: arm_prompt(arm) for arm in ('ordinary','checklist')}, schema=SCHEMA, tool=TOOL,
                hypothesis='Checklist improves supported attribution beyond ordinary with equal access',
                endpoints=['exact_commit', 'service_correct', 'blast_radius_jaccard', 'remediation_match',
                           'manual_evidence_support', 'abstention', 'incomplete_runs', 'cost'],
                interpretation=f'{len(cases)} exposed clusters; descriptive only; no significance or pristine holdout claim',
                order=order,
                recover_excess_tools=True, budget_before=summary(BUDGET), case_cap_micro_usd=750000,
                remaining_floor_micro_usd=2000000)
    (out/'spec.json').write_text(json.dumps(spec,indent=2)+'\n')
    for source in (Path(__file__),ROOT/'scripts/cycle4_external_hosted.py',ROOT/'scripts/cycle4_external_expansion.py',
                   ROOT/'aria/investigation/external_evidence.py',ROOT/'aria/experiments/paid_budget.py',
                   ROOT/'scripts/cycle3_agent_pilot.py'):
        (out/source.name).write_bytes(source.read_bytes())
    key = None
    for line in Path('/Users/vyshakathreya/Documents/Infinitus/.env').read_text().splitlines():
        match=re.match(r'^\s*(?:export\s+)?OPENAI_API_KEY\s*=\s*(.*?)\s*$',line)
        if match: key=match[1].strip('\"\x27')
    if not key: raise RuntimeError('Credential unavailable')
    predictions={arm: [] for arm in ('ordinary','checklist')}
    for arm in predictions: (out/arm).mkdir()
    for case,arm in spec['order']:
        if summary(BUDGET)['remaining_micro_usd']-350000 < 2000000: break
        result=run_case(case,key,out/arm/case,request_prefix=request_prefix,request_tag=arm,
                        recover_excess_tools=True,prompt=arm_prompt(arm))
        predictions[arm].append(result)
        (out/arm/'predictions.json').write_text(json.dumps(predictions[arm],indent=2)+'\n')
        if result['status'] in ('provider_or_accounting_failure','budget_bound'): break
    for arm,rows in predictions.items():
        path=out/arm/'predictions.json'
        path.write_text(json.dumps(sorted(rows,key=lambda x:x['case']),indent=2)+'\n')
        (out/arm/'prediction-freeze.json').write_text(json.dumps(dict(
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),case_truth_parsed=False)))
    print(json.dumps(dict(status='both_arms_frozen_ungraded',budget=summary(BUDGET))))


if __name__ == '__main__': main()
