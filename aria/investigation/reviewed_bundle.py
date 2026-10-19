"""Assemble reviewed public evidence, never evaluator files or repository discovery."""
import copy
from datetime import datetime
import hashlib
import json
from pathlib import PurePosixPath
import re

from .pilot_library import PilotLibrary


def validate_window(observation):
    """Fail closed for mixed captures; historical builder is left unchanged."""
    def ns(value):
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is None:
            raise ValueError('Timezone required')
        return int(dt.timestamp() * 1e9)
    start, end = (ns(observation['window'][key]) for key in ('start', 'end'))
    if start >= end:
        raise ValueError('Invalid window')
    ids = set()
    for row in observation['requests']:
        if not start <= ns(row['at']) <= end or row['trace_id'] in ids:
            raise ValueError('Invalid request time or duplicate identity')
        ids.add(row['trace_id'])
    for row in observation['spans']:
        span = row['span']
        if (span['traceId'] not in ids or not start <= int(span['startTimeUnixNano'])
                <= int(span['endTimeUnixNano']) <= end):
            raise ValueError('Span outside request window')


def build_bundle(observation, source_root, builds):
    """Input observation must already be an admitted pre-repair projection."""
    manifest = json.loads((source_root / 'manifest.json').read_text())
    documents = {}
    rows = []
    for row in manifest['files']:
        revision, name = row['revision'], row['path']
        if not re.fullmatch('[0-9a-f]{40}', revision):
            raise ValueError('Invalid revision')
        path = PurePosixPath(name)
        if path.is_absolute() or '..' in path.parts or not path.parts:
            raise ValueError('Invalid source path')
        artifact = f'source/{revision}/{name}'
        if row['artifact'] != artifact or artifact in documents:
            raise ValueError('Invalid or duplicate artifact')
        target = source_root / artifact
        if not target.resolve().is_relative_to(source_root.resolve()):
            raise ValueError('Source escapes export')
        raw = target.read_bytes()
        if len(raw) != row['bytes'] or hashlib.sha256(raw).hexdigest() != row['sha256']:
            raise ValueError('Source digest mismatch')
        documents[artifact] = raw.decode('utf-8', errors='strict')
        rows.append({k: row[k] for k in ('revision', 'path', 'role')})
    diff = (source_root / 'reviewed.diff').read_bytes()
    if hashlib.sha256(diff).hexdigest() != manifest['diff_sha256']:
        raise ValueError('Diff digest mismatch')
    documents['git/reviewed.diff'] = diff.decode('utf-8', errors='strict')
    documents['git/history'] = json.dumps([
        {k: row[k] for k in ('revision', 'parents', 'subject')} for row in manifest['history']], indent=2)
    # All builds retained; being built is not evidence of deployment or causality.
    provenance = []
    for build in builds:
        matching = [r for r in manifest['files'] if r['revision'] == build['revision']
                    and r['path'] == 'src/product-catalog/main.go']
        if len(matching) != 1 or matching[0]['sha256'] != build['source_hashes']['main.go']:
            raise ValueError('Catalog source/build mismatch')
        provenance.append({'revision': build['revision'], 'image_id': build['image_inspect']['Id']})
    documents['build_provenance'] = json.dumps(provenance, indent=2)
    documents['source_scope'] = json.dumps(rows, indent=2)
    obs = copy.deepcopy(observation)
    obs['limitations'] = [x for x in obs['limitations'] if x != 'No source/Git evidence included yet.']
    obs['limitations'] += [
        'Source access is eight reviewed paths across two revisions, not a full repository.',
        'Original authored synthetic commit subjects are visible, not blinded.',
        'Frontend files are reference source, not runtime-verified build inputs.',
        'Build-to-revision correlation alone establishes neither deployment nor causality.',
        'Per-item exporter arrival times were not recorded; event-time filtering is not proof of online availability.',
        'Cumulative metric intervals may precede observation windows; no phase-local frequency claim.']
    for key, value in obs.items():
        documents['observation/' + key] = json.dumps(value, indent=2, ensure_ascii=True)
    return PilotLibrary(documents), obs
