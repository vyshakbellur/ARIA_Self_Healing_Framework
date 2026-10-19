"""Freeze two development inputs, excluding assignments, checks and recovery."""
import json
from pathlib import Path
from aria.investigation.mixed_observation import build_observation
from aria.investigation.reviewed_bundle import build_bundle, validate_window

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / 'experiments/runs'
OUT = RUNS / 'cycle5-iteration11-bundles-v1'


def main():
    observations = [build_observation(RUNS / 'cycle5-iteration09-mixed-v1'),
        json.loads((RUNS / 'cycle5-iteration10-data-view-v1/observation.json').read_text())]
    validate_window(observations[0])
    builds = json.loads((RUNS / 'cycle3-iteration19-git-images-v1/builds.json').read_text())
    bundles = [build_bundle(obs, RUNS / 'cycle5-iteration10-source-v2', builds) for obs in observations]
    OUT.mkdir(exist_ok=False)
    for number, (library, observation) in enumerate(bundles, 1):
        folder = OUT / f'case-{number:02d}'
        folder.mkdir()
        for name, value in [('library', library._docs), ('catalog', library.catalog()), ('observation', observation)]:
            (folder / (name + '.json')).write_text(json.dumps(value, indent=2) + '\n')
        print(json.dumps({'case': number, 'documents': len(library.catalog()),
            **{k: len(observation[k]) for k in ('requests', 'spans', 'logs', 'metrics')}}))
    (OUT / 'builder.py').write_bytes(Path(__file__).read_bytes())
    (OUT / 'reviewed_bundle.py').write_bytes((ROOT / 'aria/investigation/reviewed_bundle.py').read_bytes())


if __name__ == '__main__':
    main()
