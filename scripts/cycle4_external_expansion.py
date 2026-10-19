"""Prospectively selected external development cases, no evaluator access."""
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from scripts.cycle4_external_hosted import ROOT, DATA, PROMPT, SCHEMA, TOOL, run_case
from scripts.cycle3_agent_pilot import BUDGET
from aria.experiments.paid_budget import summary
from aria.investigation.external_evidence import ExternalEvidence

CASES = ['case-007','case-008','case-009','case-010']
OUT = ROOT/'experiments/runs/cycle4-iteration20-external-v1'


def exposure_check(runs, budget):
    files=set(runs.rglob('*trajectory*.jsonl'))
    files.update(p for p in runs.glob('rootcausebench-*/predictions.json'))
    files.update(p for p in runs.glob('rootcausebench-*/calls.json'))
    examined=[]; matches=[]
    for file in sorted(files):
        data=file.read_bytes()
        found=[case for case in CASES if case.encode() in data]
        examined.append(dict(path=str(file.relative_to(runs)),sha256=hashlib.sha256(data).hexdigest()))
        if found: matches.append(dict(path=str(file),cases=found))
    with sqlite3.connect(budget.resolve().as_uri()+'?mode=ro',uri=True) as db:
        ids=[r[0] for r in db.execute('SELECT id FROM requests')]
    ledger_matches=[i for i in ids if any(case in i for case in CASES)]
    if matches or ledger_matches: raise ValueError('Prior target exposure found; do not substitute cases')
    return dict(examined=examined,ledger_requests_checked=len(ids),matches=matches,ledger_matches=ledger_matches,
                limitation='Repository-recorded attempts only; all cases have previous developer/deterministic exposure.')


def main():
    exposure=exposure_check(ROOT/'experiments/runs',BUDGET)
    catalogs={case:json.loads(ExternalEvidence(DATA,case).request({'operation':'catalog'})) for case in CASES}
    OUT.mkdir(exist_ok=False)
    spec=dict(cases=CASES,exposure=exposure,catalogs=catalogs,prompt=PROMPT,schema=SCHEMA,tool=TOOL,
              budget_before=summary(BUDGET),mode='ordinary external development expansion',
              no_pristine_holdout_claim=True,case_cap_micro_usd=750000,remaining_floor_micro_usd=2000000)
    (OUT/'spec.json').write_text(json.dumps(spec,indent=2)+'\n')
    for path in (Path(__file__),ROOT/'scripts/cycle4_external_hosted.py',ROOT/'aria/investigation/external_evidence.py',
                 ROOT/'aria/experiments/paid_budget.py',ROOT/'scripts/cycle3_agent_pilot.py'):
        (OUT/path.name).write_bytes(path.read_bytes())
    key=None
    for line in Path('/Users/vyshakathreya/Documents/Infinitus/.env').read_text().splitlines():
        match=re.match(r'^\s*(?:export\s+)?OPENAI_API_KEY\s*=\s*(.*?)\s*$',line)
        if match: key=match[1].strip('\"\x27')
    if not key: raise RuntimeError('Credential unavailable')
    predictions=[]
    for case in CASES:
        if summary(BUDGET)['remaining_micro_usd']-350000 < 2000000: break
        result=run_case(case,key,OUT/case,request_prefix='cycle4-i20')
        predictions.append(result)
        (OUT/'predictions.json').write_text(json.dumps(predictions,indent=2)+'\n')
        if result['status'] in ('provider_or_accounting_failure','budget_bound'): break
    if not predictions:
        (OUT/'predictions.json').write_text('[]\n')
    (OUT/'prediction-freeze.json').write_text(json.dumps(dict(
        sha256=hashlib.sha256((OUT/'predictions.json').read_bytes()).hexdigest(),case_truth_parsed=False,
        planned_cases=CASES,completed_cases=[r['case'] for r in predictions]),indent=2)+'\n')
    print(json.dumps(dict(status='predictions_frozen_ungraded',cases=len(predictions),budget=summary(BUDGET))),flush=True)


if __name__=='__main__': main()
