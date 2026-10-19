"""Offline native and strict grading only after both predictions are frozen."""
import json
import hashlib
from scripts.cycle4_external_hosted import OUT, DATA, valid_answer
from scripts.replicate_rootcausebench_baselines import AUDIT, load_native, native_grade
from aria.investigation.external_pilot import native_answer


def main(out=OUT, cases=None):
    cases = ['case-001','case-002'] if cases is None else cases
    wire=(out/'predictions.json').read_bytes()
    freeze=json.loads((out/'prediction-freeze.json').read_text())
    if hashlib.sha256(wire).hexdigest()!=freeze['sha256']:
        raise ValueError('Prediction freeze changed')
    predictions=json.loads(wire)
    if [p['case'] for p in predictions]!=cases:
        raise ValueError('Incomplete prediction set')
    hashes={r['path']:r['sha256'] for r in json.loads((DATA/'input-freeze.json').read_text())['files']}
    grader,source=load_native(AUDIT,'datasets/rootcausebench/ai-agent-registration-missing/tests/test_outputs.py')
    results=[]
    for row in predictions:
        relative=f"evaluator/{row['case']}/ground_truth.json"
        raw=(DATA/relative).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=hashes[relative]:
            raise ValueError('Evaluator input changed')
        truth=json.loads(raw)
        answer=row.get('answer')
        translated=native_answer(answer) if row['status']=='final_report' and valid_answer(answer) else None
        native=native_grade(grader,translated,truth) if translated is not None else None
        pred_radius=set(translated['blast_radius']) if translated else set()
        true_radius=set(truth['blast_radius'])
        results.append(dict(case=row['case'],status=row['status'],native=native,
            exact_commit=bool(translated and translated['root_cause_commit']==truth['root_cause_commit']),
            service_correct=bool(translated and translated['first_failing_service']==truth['first_failing_service']),
            remediation_match=bool(translated and translated['remediation']==truth['remediation']),
            blast_radius_jaccard=len(pred_radius & true_radius)/len(pred_radius | true_radius) if pred_radius | true_radius else 1,
            evidence_support='requires_manual_review',repair='not_executed'))
    with (out/'scores.json').open('x') as stream:
        json.dump(results,stream,indent=2)
    with (out/'native-grader.py').open('x') as stream:
        stream.write(source.read_text())
    print(json.dumps(results,indent=2))


if __name__=='__main__':
    main()
