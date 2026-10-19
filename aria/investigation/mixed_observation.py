"""Public-lab observation projection; no evaluator artifact access or causal labels."""
from datetime import datetime
import json

RESOURCE_KEYS = {'service.name','service.namespace','service.version','service.instance.id','container.id','host.name'}


def request_view(rows):
    return [{k:r[k] for k in ('trace_id','product','at','status','body') if k in r} for r in rows]


def resource_view(group):
    return {a['key']:a['value'].get('stringValue') for a in group.get('resource',{}).get('attributes',[])
            if a['key'] in RESOURCE_KEYS}


def build_observation(root, *, max_bytes=262144):
    def read(name):
        return json.loads((root/name).read_text())
    requests=request_view(read('requests.json'))
    ids={r['trace_id'] for r in requests}
    start,end=[int(datetime.fromisoformat(read(f'window-{p}.json')['at']).timestamp()*1e9) for p in ('start','end')]
    runtime=[{k:r[k] for k in ('container_id','hostname','image_id','started_at')}
             for r in read('runtime-before.json').values()]
    hosts={r['hostname'] for r in runtime}
    spans=[]
    for line in (root/'traces.jsonl').read_text().splitlines():
        for group in json.loads(line).get('resourceSpans',[]):
            for scope in group.get('scopeSpans',[]):
                for span in scope.get('spans',[]):
                    if span['traceId'] in ids:
                        spans.append({'resource':resource_view(group),'span':{k:span[k] for k in
                            ('traceId','spanId','parentSpanId','name','kind','startTimeUnixNano','endTimeUnixNano','status','attributes') if k in span}})
    spanids={(r['span']['traceId'],r['span']['spanId']) for r in spans}
    logs=[]
    metrics=[]
    for signal,outer,scopes in [('logs','resourceLogs','scopeLogs'),('metrics','resourceMetrics','scopeMetrics')]:
        with (root/f'{signal}.jsonl').open() as stream:
            for line in stream:
                for group in json.loads(line).get(outer,[]):
                    attrs=resource_view(group)
                    for scope in group.get(scopes,[]):
                        if signal=='logs':
                            for r in scope.get('logRecords',[]):
                                if start<=int(r.get('timeUnixNano',0))<=end and (r.get('traceId'),r.get('spanId')) in spanids:
                                    logs.append({'resource':attrs,'record':{k:r[k] for k in
                                        ('timeUnixNano','severityText','body','attributes','traceId','spanId') if k in r}})
                        elif attrs.get('host.name') in hosts:
                            for m in scope.get('metrics',[]):
                                for typ in ('gauge','sum','histogram','exponentialHistogram','summary'):
                                    data=m.get(typ,{})
                                    points=[p for p in data.get('dataPoints',[]) if start<=int(p.get('timeUnixNano',0))<=end]
                                    if points:
                                        metrics.append({'resource':attrs,'name':m['name'],'unit':m.get('unit'),
                                            'type':typ,'aggregationTemporality':data.get('aggregationTemporality'),
                                            'isMonotonic':data.get('isMonotonic'),'dataPoints':points})
    result={'schema':'aria.mixed-observation/v1','requests':requests,'runtime':runtime,
            'spans':spans,'logs':logs,'metrics':metrics,
            'database_before':read('database-before.json'),'database_after':read('database-after.json'),
            'feature_flags':read('feature-flags.json'),
            'window':{'start':read('window-start.json')['at'],'end':read('window-end.json')['at']},
            'limitations':['Selected request sample, not all traffic.','Hostname association is local observation, not signed attestation.',
                           'No positive causal attribution supplied.','No source/Git evidence included yet.',
                           'Metrics are observations, not independently scored anomalies.']}
    if len(json.dumps(result).encode())>max_bytes:
        raise ValueError('Observation exceeds bound; no silent truncation')
    return result
