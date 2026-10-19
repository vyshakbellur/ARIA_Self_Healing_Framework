"""Delivered-evidence audit, separate from semantic correctness and native score."""
import json
import re
from pathlib import Path
from scripts.cycle4_external_expansion import OUT, CASES
from scripts.cycle4_external_hosted import DATA, PROMPT


def exact_chunk(raw, start, end, text):
    # Match adapter byte decoding: read_text would normalize CRLF and shift offsets.
    return raw.decode('utf-8')[start:end] == text


def main():
    reports=[]
    for case in CASES:
        rows=[json.loads(x) for x in (OUT/case/'trajectory.jsonl').read_text().splitlines()]
        calls=[r for r in rows if 'request_id' in r]
        result=json.loads((OUT/case/'result.json').read_text())
        first=calls[0]['payload']['input'][0]['content']
        initial=json.loads(first[len(PROMPT):])
        evidence=[initial['alert']]+[r['tool_result'] for r in rows if 'tool_result' in r]
        intervals={}; exact=True
        for value in evidence:
            if not value.get('ok') or 'file' not in value: continue
            name=value['file']; raw=(DATA/'visible'/case/name).read_bytes()
            chunks=([dict(start=value['offset'],end=value['next_offset'],text=value['text'])]
                    if 'text' in value else value.get('matches',[]))
            for chunk in chunks:
                exact &= exact_chunk(raw,chunk['start'],chunk['end'],chunk['text'])
                intervals.setdefault(name,[]).append((chunk['start'],chunk['end']))
        citations=[]
        for cite in (result.get('answer') or {}).get('evidence',[]):
            for m in re.finditer(r'([\w/.-]+\.(?:json|ndjson|csv))\s+(?:chars|offsets)\s+(\d+)[–-](\d+)',cite):
                file,lo,hi=m[1],int(m[2]),int(m[3]); cursor=lo
                for a,b in sorted(intervals.get(file,[])):
                    if a<=cursor<b: cursor=b
                citations.append(dict(file=file,start=lo,end=hi,delivered=cursor>=hi))
        requested=[x for r in calls for x in r['response']['output'] if x['type']=='function_call']
        reports.append(dict(case=case,status=result['status'],attempts=len(calls),
            requested_tool_calls=len(requested),executed_tool_calls=result['tool_calls'],
            exact_returned_text=bool(exact),explicit_file_citation_ranges=citations,
            estimated_micro_usd=sum(r.get('estimated_micro_usd',0) for r in calls),
            api_seconds=round(sum(r['elapsed_seconds'] for r in calls),3),
            final_tools_available='tools' in calls[-1]['payload']))
    with (OUT/'delivery-audit-v2.json').open('x') as stream: json.dump(reports,stream,indent=2)
    with (OUT/'delivery-audit-source-v2.py').open('x') as stream: stream.write(Path(__file__).read_text())
    print(json.dumps(reports,indent=2))


if __name__=='__main__': main()
