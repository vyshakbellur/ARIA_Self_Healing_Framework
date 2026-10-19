"""Count time-local catalog telemetry without substituting stale records."""
from collections import Counter
from datetime import datetime
import json
from pathlib import Path


def audit(root):
    start, end = [int(datetime.fromisoformat(json.loads((root/f'window-{part}.json').read_text())['at']).timestamp()*1e9)
                  for part in ('start','end')]
    hosts = {v['hostname'] for v in json.loads((root/'runtime-before.json').read_text()).values()}
    span_hosts = {}
    with (root/'traces.jsonl').open() as stream:
        for line in stream:
            for group in json.loads(line).get('resourceSpans',[]):
                attrs={a['key']:a['value'].get('stringValue') for a in group.get('resource',{}).get('attributes',[])}
                if attrs.get('service.name') != 'product-catalog':
                    continue
                for scope in group.get('scopeSpans',[]):
                    for span in scope.get('spans',[]):
                        span_hosts.setdefault((span['traceId'],span['spanId']),set()).add(attrs.get('host.name'))
    report = {}
    for signal, group_key, scope_key in [('logs','resourceLogs','scopeLogs'),('metrics','resourceMetrics','scopeMetrics')]:
        counts=Counter()
        identities=Counter()
        joined=Counter()
        with (root/f'{signal}.jsonl').open() as stream:
            for line in stream:
                for group in json.loads(line).get(group_key,[]):
                    attrs={a['key']:a['value'].get('stringValue') for a in group.get('resource',{}).get('attributes',[])}
                    if attrs.get('service.name')!='product-catalog':
                        continue
                    for scope in group.get(scope_key,[]):
                        if signal=='logs':
                            records=scope.get('logRecords',[])
                        else:
                            records=[p for m in scope.get('metrics',[]) for typ in ('gauge','sum','histogram','exponentialHistogram','summary')
                                     for p in m.get(typ,{}).get('dataPoints',[])]
                        for record in records:
                            counts['catalog_records_total']+=1
                            event=record.get('timeUnixNano')
                            if not event or int(event)==0:
                                counts['missing_event_time']+=1
                                continue
                            if start<=int(event)<=end:
                                counts['in_window']+=1
                                candidates=span_hosts.get((record.get('traceId'),record.get('spanId')),set())
                                if signal=='logs' and len(candidates)==1 and next(iter(candidates)) in hosts:
                                    counts['in_window_exact_span_join']+=1
                                    joined[next(iter(candidates))]+=1
                                hostname=attrs.get('host.name')
                                if hostname in hosts:
                                    counts['in_window_matching_hostname']+=1
                                    identities[hostname]+=1
                                else:
                                    counts['in_window_without_matching_hostname']+=1
                            else:
                                counts['outside_window']+=1
        report[signal]={'counts':dict(counts),'matching_hostnames':dict(identities),
                        'exact_span_join_hostnames':dict(joined),
                        'expected_instances':len(hosts),'covered_instances':len(identities)}
    return report


if __name__=='__main__':
    root=Path('experiments/runs/cycle3-iteration12-reversed-capture-v1')
    result=audit(root)
    out=Path('experiments/runs/cycle3-iteration13-telemetry-audit-v2')
    out.mkdir(exist_ok=False)
    (out/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
