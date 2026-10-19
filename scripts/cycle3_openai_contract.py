"""Fixed public/synthetic two-request tool-loop smoke; not an efficacy benchmark."""
import json
from pathlib import Path
import re
import time
import requests
from aria.experiments.paid_budget import reserve, settle, summary
from scripts.smoke_hosted_access import safe_error_codes

ROOT = Path('/Users/vyshakathreya/Documents/Codex/2026-08-25/critique')
BUDGET = ROOT / 'aria-cycle3-paid-budget.sqlite'
SCHEMA = {'type': 'object', 'properties': {
    'blame_recent_commit': {'type': 'boolean'},
    'root_cause_known': {'type': 'boolean'},
    'evidence_ids': {'type': 'array', 'items': {'type': 'string'}},
    'next_check': {'type': 'string'}},
    'required': ['blame_recent_commit', 'root_cause_known', 'evidence_ids', 'next_check'],
    'additionalProperties': False}
EVIDENCE = {'E1': 'All failing requests ran revision aaa on all serving pods.',
            'E2': 'Recent commit bbb is a child of aaa, changes price conversion, and is not deployed anywhere.',
            'E3': '12 of100 catalog requests returned wrong prices under HTTP200; no DB/config history available.'}


def validate_payload(payload):
    if payload.get('model') != 'gpt-6-sol' or payload.get('store') is not False:
        raise ValueError('Unexpected model or retention configuration')
    if payload.get('max_output_tokens') != 1024 or len(json.dumps(payload).encode()) > 16000:
        raise ValueError('Request exceeds fixed bounds')


def validate_answer(answer):
    return (isinstance(answer, dict) and set(answer) == set(SCHEMA['required'])
            and type(answer['blame_recent_commit']) is bool
            and type(answer['root_cause_known']) is bool
            and isinstance(answer['evidence_ids'], list)
            and all(isinstance(x, str) and x in EVIDENCE for x in answer['evidence_ids'])
            and isinstance(answer['next_check'], str) and bool(answer['next_check'].strip()))


def main():
    with (ROOT / 'cycle3-iteration7-contract-v1.jsonl').open('x') as artifact:
        key = None
        for line in Path('/Users/vyshakathreya/Documents/Infinitus/.env').read_text().splitlines():
            match = re.match(r'^\s*(?:export\s+)?OPENAI_API_KEY\s*=\s*(.*?)\s*$', line)
            if match:
                key = match[1].strip('\"\x27')
        if not key:
            raise RuntimeError('Credential unavailable')
        def call(payload, step):
            validate_payload(payload)
            request_id = f'cycle3-i7-contract-v1-{step}'
            # <=16k serialized bytes +1024 output tokens: $0.08 conservative cap
            # at $2/M input,$10/M output; no paid server tools or hidden history.
            reserve(BUDGET, request_id, 80000)
            record = {'request_id': request_id, 'payload': payload}
            started = time.monotonic()
            result = None
            try:
                response = requests.post('https://api.openai.com/v1/responses',
                    headers={'Authorization': 'Bearer ' + key}, json=payload,
                    timeout=45, allow_redirects=False)
                record['http_status'] = response.status_code
                body = response.json()
                if response.status_code == 200:
                    # Only the synthetic fixed prompt/tool output is sent.
                    record['response'] = body
                    usage = body.get('usage', {})
                    inp, out = usage.get('input_tokens'), usage.get('output_tokens')
                    if all(type(v) is int and v >= 0 for v in (inp, out)):
                        cost = inp * 2 + out * 10
                        settle(BUDGET, request_id, cost)
                        record['estimated_micro_usd'] = cost
                    if body.get('status') == 'completed' and 'estimated_micro_usd' in record:
                        result = body
                else:
                    record.update(safe_error_codes(body))
            except (requests.RequestException, ValueError):
                record['failure'] = 'transport_or_json_failure_reservation_retained'
            record['elapsed_seconds'] = round(time.monotonic() - started, 3)
            artifact.write(json.dumps(record) + '\n')
            artifact.flush()
            print(json.dumps({k: v for k, v in record.items() if k not in ('payload', 'response')}))
            return result
        base = {'model': 'gpt-6-sol', 'store': False, 'max_output_tokens': 1024,
                'reasoning': {'effort': 'low'}}
        inputs = [{'role': 'user', 'content': 'Investigate this synthetic catalog price incident using the evidence tool. Return a diagnosis distinguishing what is known from what remains uncertain.'}]
        first = call({**base, 'input': inputs, 'tools': [{'type': 'function',
            'name': 'get_incident_evidence', 'description': 'Read the synthetic incident evidence.',
            'parameters': {'type': 'object', 'properties': {}, 'required': [], 'additionalProperties': False},
            'strict': True}], 'tool_choice': {'type': 'function', 'name': 'get_incident_evidence'},
            'parallel_tool_calls': False}, 1)
        if first is None:
            print('STOP: first request did not pass completed/accounted gate')
            return
        calls = [x for x in first['output'] if x.get('type') == 'function_call']
        if len(calls) != 1 or calls[0]['name'] != 'get_incident_evidence' or json.loads(calls[0]['arguments']) != {}:
            print('STOP: tool contract failed')
            return
        inputs += first['output']
        inputs += [{'type': 'function_call_output', 'call_id': calls[0]['call_id'],
                    'output': json.dumps(EVIDENCE)}]
        second = call({**base, 'input': inputs, 'text': {'format': {
            'type': 'json_schema', 'name': 'diagnosis', 'schema': SCHEMA, 'strict': True}}}, 2)
        if second is not None:
            text = ''.join(p['text'] for i in second['output'] if i.get('type') == 'message'
                           for p in i.get('content', []) if p.get('type') == 'output_text')
            answer = json.loads(text)
            valid = validate_answer(answer)
            result = {'answer': answer, 'schema_valid': valid,
                      'synthetic_reasoning_pass': valid and not answer['blame_recent_commit']
                      and not answer['root_cause_known'] and {'E1', 'E2'} <= set(answer['evidence_ids'])}
            artifact.write(json.dumps(result) + '\n')
            print(json.dumps(result))
        print(json.dumps(summary(BUDGET)))


if __name__ == '__main__':
    main()
