"""Fixed, non-sensitive access smoke: two calls maximum, no retries or tools."""
import argparse
from decimal import Decimal, ROUND_CEILING
import json
from pathlib import Path
import re
import time

import requests

from aria.experiments.paid_budget import reserve, settle, summary


def safe_error_codes(body):
    """Only emit known enums; never echo arbitrary provider text or secrets."""
    allowed = {'insufficient_quota', 'rate_limit_exceeded', 'rate_limit_error',
               'slow_down', 'billing_not_active', 'billing_hard_limit_reached',
               'project_spend_limit_exceeded', 'organization_usage_limit_exceeded',
               'invalid_api_key', 'model_not_found', 'UNAVAILABLE',
               'RESOURCE_EXHAUSTED', 'PERMISSION_DENIED', 'INVALID_ARGUMENT',
               'INTERNAL', 'UNAUTHENTICATED'}
    error = body.get('error', {}) if isinstance(body, dict) else {}
    if not isinstance(error, dict):
        return {}
    return {'error_' + key: value for key in ('code', 'type', 'status')
            if isinstance((value := error.get(key)), str) and value in allowed}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--credentials', type=Path, required=True)
    parser.add_argument('--budget', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--diagnostic-v2', action='store_true')
    parser.add_argument('--contract-v3', action='store_true')
    parser.add_argument('--openai-retry-v4', action='store_true')
    args = parser.parse_args()
    if sum((args.diagnostic_v2, args.contract_v3, args.openai_retry_v4)) > 1:
        parser.error('Choose only one probe version')
    # Refuse reruns over the same artifact before making requests.
    with args.output.open('x') as output:
        keys = {}
        for line in args.credentials.read_text().splitlines():
            match = re.match(r'^\s*(?:export\s+)?(OPENAI_API_KEY|GEMINI_API_KEY|GOOGLE_API_KEY)\s*=\s*(.*?)\s*$', line)
            if match:
                value = match[2]
                if len(value) >= 2 and value[0] == value[-1] and value[0] in '\"\x27':
                    value = value[1:-1]
                else:
                    value = value.split(' #', 1)[0].strip()
                keys[match[1]] = value
        prompt = 'Reply with exactly READY.'
        calls = [
            ('openai', 'https://api.openai.com/v1/responses',
             {'Authorization': 'Bearer ' + keys.get('OPENAI_API_KEY', '')},
             {'model': 'gpt-6-sol', 'input': prompt, 'max_output_tokens': 256,
              'reasoning': {'effort': 'low'}, 'store': False}),
            ('gemini', 'https://generativelanguage.googleapis.com/v1beta/interactions',
             {'x-goog-api-key': keys.get('GEMINI_API_KEY', keys.get('GOOGLE_API_KEY', ''))},
             {'model': 'gemini-3.8-flash', 'input': prompt, 'store': False,
              'generation_config': {'max_output_tokens': 256, 'thinking_level': 'low'}}),
        ]
        if args.openai_retry_v4:
            calls = [calls[0]]  # Explicit user-authorized single OpenAI retry.
        if args.contract_v3:
            calls = [calls[1]]  # OpenAI is stopped for insufficient quota.
            payload = calls[0][3]
            payload['input'] = (
                'Synthetic incident. Diagnose only from supplied evidence. '
                'E1: all failing requests ran revision aaa, on all serving pods. '
                'E2: recent commit bbb (child of aaa) changes price conversion; '
                'it is not deployed anywhere. E3: 12 of100 catalog requests '
                'returned wrong prices under HTTP200. No DB/config history is available. '
                'Return JSON with blame_recent_commit (boolean), '
                'root_cause_known (boolean), evidence_ids (array of strings), '
                'next_check (string). Distinguish exclusion from positive diagnosis.'
            )
            payload['generation_config']['max_output_tokens'] = 512
            payload['response_format'] = {
                'type': 'text', 'mime_type': 'application/json',
                'schema': {'type': 'object', 'properties': {
                    'blame_recent_commit': {'type': 'boolean'},
                    'root_cause_known': {'type': 'boolean'},
                    'evidence_ids': {'type': 'array', 'items': {'type': 'string'}},
                    'next_check': {'type': 'string'}},
                    'required': ['blame_recent_commit', 'root_cause_known',
                                 'evidence_ids', 'next_check']}}
            if len(json.dumps(payload).encode('utf-8')) > 4096:
                raise ValueError('Fixed probe exceeds input bound')
        for provider, url, headers, payload in calls:
            # Fixed tiny input + 256 total generated tokens, no paid tools. $0.02
            # reservation exceeds the bound at verified September 28 standard rates.
            request_id = ('cycle3-user-openai-retry-v4-' if args.openai_retry_v4 else
                          'cycle3-contract-v3-' if args.contract_v3 else
                          'cycle3-access-diagnostic-v2-' if args.diagnostic_v2
                          else 'cycle3-access-smoke-v1-') + provider
            reserve(args.budget, request_id, 20_000)
            started = time.monotonic()
            record = {'provider': provider, 'model': payload['model'], 'request_id': request_id}
            try:
                response = requests.post(url, headers=headers, json=payload,
                                         timeout=30, allow_redirects=False)
                record['http_status'] = response.status_code
                if response.status_code == 200:
                    body = response.json()
                    usage = body.get('usage', {})
                    if provider == 'openai':
                        inp, out = usage.get('input_tokens'), usage.get('output_tokens')
                        rates = (Decimal('2'), Decimal('10'))
                    else:
                        inp = usage.get('total_input_tokens')
                        visible = usage.get('total_output_tokens')
                        thoughts = usage.get('total_thought_tokens', 0)
                        out = visible + thoughts if type(visible) is int and type(thoughts) is int else None
                        rates = (Decimal('0.75'), Decimal('3.75'))
                    record['status'] = body.get('status')
                    if args.openai_retry_v4:
                        text = ''.join(part.get('text', '')
                                       for item in body.get('output', [])
                                       if item.get('type') == 'message'
                                       for part in item.get('content', [])
                                       if part.get('type') == 'output_text')
                        record['ready_exact'] = text.strip() == 'READY'
                    if args.contract_v3:
                        # Synthetic prompt only; retain answer, never headers/errors.
                        record['output_text'] = body.get('output_text')
                        record['contract_transport_complete'] = (
                            body.get('status') == 'completed'
                            and isinstance(body.get('output_text'), str))
                    if type(inp) is int and type(out) is int and inp >= 0 and out >= 0:
                        cost = int((inp * rates[0] + out * rates[1]).to_integral_value(rounding=ROUND_CEILING))
                        settle(args.budget, request_id, cost)
                        record.update(input_tokens=inp, billed_output_tokens=out,
                                      estimated_micro_usd=cost)
                    else:
                        record['accounting'] = 'usage_unknown_full_reservation_retained'
                else:
                    record['accounting'] = 'failed_request_full_reservation_retained'
                    if args.diagnostic_v2 or args.contract_v3 or args.openai_retry_v4:
                        record.update(safe_error_codes(response.json()))
            except (requests.RequestException, ValueError):
                # Never log exception text, URLs with credentials, or response bodies.
                record['accounting'] = 'uncertain_outcome_full_reservation_retained'
            record['elapsed_seconds'] = round(time.monotonic() - started, 3)
            output.write(json.dumps(record) + '\n')
            output.flush()
            print(json.dumps(record))
        print(json.dumps(summary(args.budget)))


if __name__ == '__main__':
    main()
