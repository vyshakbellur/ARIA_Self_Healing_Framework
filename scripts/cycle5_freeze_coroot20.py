"""Freeze admitted pre-repair development evidence; no provider access."""
import json
from pathlib import Path
from aria.investigation.coroot_observation import build

ROOT = Path(__file__).resolve().parents[1]
CAPTURE = ROOT/'experiments/runs/cycle5-iteration19-coroot-v1'
SOURCE = ROOT/'experiments/external/coroot-cycle5-candidate-v1'
OUT = ROOT/'experiments/runs/cycle5-iteration20-bundle-v2'


def main():
    phases = json.loads((CAPTURE/'phases.json').read_text())
    library, observation = build(CAPTURE,SOURCE,phases[0]['start'],phases[1]['end'])
    # Exercise every page using the same bounded interface the model receives.
    pages = 0
    for document in library.catalog():
        cursor = 1
        while cursor is not None:
            page = library.retrieve('read',document,cursor,'')
            cursor = page['next_line']
            pages += 1
    OUT.mkdir(exist_ok=False)
    for name,value in [('library',library._docs),('catalog',library.catalog()),('observation',observation)]:
        (OUT/f'{name}.json').write_text(json.dumps(value,indent=2)+'\n')
    report = dict(documents=len(library.catalog()),retrieval_pages=pages,
                  counts={k:len(observation[k]) for k in ('requests','spans','logs','metrics','database_snapshots')})
    (OUT/'admission.json').write_text(json.dumps(report,indent=2)+'\n')
    (OUT/'builder.py').write_bytes((ROOT/'aria/investigation/coroot_observation.py').read_bytes())
    print(json.dumps(report))


if __name__=='__main__':
    main()
