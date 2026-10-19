"""One preserved development retry; predictions freeze before separate grading."""
import hashlib
import json
from pathlib import Path
import re

from scripts.cycle4_external_hosted import ROOT, DATA, PROMPT, SCHEMA, TOOL, run_case
from scripts.cycle3_agent_pilot import BUDGET
from aria.experiments.paid_budget import summary
from aria.investigation.external_evidence import ExternalEvidence

OUT = ROOT / 'experiments/runs/cycle4-iteration22-recovery-v1'


def main():
    catalog = json.loads(ExternalEvidence(DATA, 'case-010').request({'operation': 'catalog'}))
    original = ROOT / 'experiments/runs/cycle4-iteration20-external-v1/case-010/result.json'
    prior = original.read_bytes()
    if json.loads(prior)['status'] != 'tool_cap':
        raise ValueError('Unexpected original outcome')
    OUT.mkdir(exist_ok=False)
    spec = dict(cases=['case-010'], mode='exposed development retry; not independent evaluation',
                hypothesis='Explicit rejection permits bounded replanning without extra evidence access',
                acceptance='If excessive batch occurs, zero rejected reads and a valid final report within unchanged limits',
                inconclusive='If no excessive batch occurs, recovery mechanism was not exercised',
                recover_excess_tools=True, prompt=PROMPT, schema=SCHEMA, tool=TOOL, catalog=catalog,
                original_result_sha256=hashlib.sha256(prior).hexdigest(), budget_before=summary(BUDGET),
                case_cap_micro_usd=750000, remaining_floor_micro_usd=2000000)
    (OUT / 'spec.json').write_text(json.dumps(spec, indent=2)+'\n')
    for source in (Path(__file__), ROOT/'scripts/cycle4_external_hosted.py',
                   ROOT/'aria/investigation/external_evidence.py', ROOT/'aria/experiments/paid_budget.py',
                   ROOT/'scripts/cycle3_agent_pilot.py'):
        (OUT / source.name).write_bytes(source.read_bytes())
    key = None
    for line in Path('/Users/vyshakathreya/Documents/Infinitus/.env').read_text().splitlines():
        match = re.match(r'^\s*(?:export\s+)?OPENAI_API_KEY\s*=\s*(.*?)\s*$', line)
        if match:
            key = match[1].strip('\"\x27')
    if not key:
        raise RuntimeError('Credential unavailable')
    result = run_case('case-010', key, OUT/'case-010', request_prefix='cycle4-i22', recover_excess_tools=True)
    (OUT/'predictions.json').write_text(json.dumps([result], indent=2)+'\n')
    (OUT/'prediction-freeze.json').write_text(json.dumps(dict(
        sha256=hashlib.sha256((OUT/'predictions.json').read_bytes()).hexdigest(), case_truth_parsed=False)))
    print(json.dumps(dict(status=result['status'], budget=summary(BUDGET))))


if __name__ == '__main__':
    main()
