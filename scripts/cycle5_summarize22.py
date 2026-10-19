"""Generate descriptive trajectory accounting, not pooled benchmark accuracy."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
RUNS=ROOT/'experiments/runs'
OUT=RUNS/'cycle5-iteration22-synthesis-v1'
CASES=[('local-code','cycle5-iteration12-ordinary-v1/case-01'),
       ('local-data','cycle5-iteration12-ordinary-v1/case-02'),
       ('external-lock','cycle5-iteration21-ordinary-v1/case-03')]


def summarize(label,folder):
    result=json.loads((folder/'result.json').read_text())
    rows=[json.loads(line) for line in (folder/'trajectory.jsonl').read_text().splitlines()]
    calls=[r for r in rows if 'request_id' in r]
    intents=[r['request_intent'] for r in rows if 'request_intent' in r]
    tools=[r for r in rows if 'tool_call' in r]
    assert len(calls)==len(intents)==result['attempts']
    assert len(tools)==result['tool_calls']
    documents=sorted({r['tool_result']['document'] for r in tools if 'document' in r['tool_result']})
    return dict(case=label,source=str(folder.relative_to(ROOT)),status=result['status'],
        model_calls=len(calls),tool_calls=len(tools),
        estimated_micro_usd=sum(r.get('estimated_micro_usd',0) for r in calls),
        api_elapsed_seconds=round(sum(r['elapsed_seconds'] for r in calls),3),
        final_forced=bool(intents[-1]['final_requested']),
        final_request_bytes=len(json.dumps(intents[-1]['payload']).encode()),
        source_documents_retrieved=[d for d in documents if d.startswith('source/')],
        metric_document_retrieved='observation/metrics' in documents,
        documents_retrieved=documents,service_field=result['answer']['first_failing_service'],
        cause_kind=result['answer']['cause_kind'],commit=result['answer']['root_cause_commit'],
        executed_agent_repair=False,
        input_sha256={name:hashlib.sha256((folder/name).read_bytes()).hexdigest()
                      for name in ('result.json','trajectory.jsonl','library.json')})


def main():
    records=[summarize(label,RUNS/path) for label,path in CASES]
    assert sum(r['model_calls'] for r in records)==17
    OUT.mkdir(exist_ok=False)
    (OUT/'summary.json').write_text(json.dumps(dict(
        interpretation='Selected exposed development investigations; no pooled accuracy or treatment effect.',
        records=records),indent=2)+'\n')
    lines=['# Frozen trajectory accounting','',
        'Descriptive only: different prompts/tool sets, exposed cases, two application codebases. No pooled accuracy.', '',
        '| Case | Model calls | Tool calls | Estimated USD | API seconds | Forced final | Source retrieved | Metrics retrieved |',
        '|---|---:|---:|---:|---:|---|---|---|']
    for r in records:
        lines.append(f"| {r['case']} | {r['model_calls']} | {r['tool_calls']} | {r['estimated_micro_usd']/1e6:.6f} | {r['api_elapsed_seconds']} | {r['final_forced']} | {bool(r['source_documents_retrieved'])} | {r['metric_document_retrieved']} |")
    lines+=['','Costs are conservative usage estimates, not invoices. API seconds are not human time saved.',
            'Source retrieval is not a causal estimate of source usefulness. No agent repairs were executed.']
    (OUT/'table.md').write_text('\n'.join(lines)+'\n')
    print('\n'.join(lines))


if __name__=='__main__':main()
