"""Versioned addition of reviewed frontend RPC gateways; original export preserved."""
from pathlib import Path
from scripts import cycle5_source_manifest as manifest


def main():
    manifest.OUT=manifest.ROOT/'experiments/runs/cycle5-iteration10-source-v2'
    manifest.PATHS=manifest.PATHS+[
        'src/frontend/gateways/rpc/ProductCatalog.gateway.ts',
        'src/frontend/gateways/rpc/Currency.gateway.ts']
    manifest.main()
    # Correct the descriptive scope inherited from the original version.
    import json
    path=manifest.OUT/'manifest.json'
    value=json.loads(path.read_text())
    value['source_scope']='eight reviewed files across catalog and frontend; generated protocol and library dependencies omitted'
    path.write_text(json.dumps(value,indent=2)+'\n')
    (manifest.OUT/'extension-source.py').write_bytes(Path(__file__).read_bytes())


if __name__=='__main__': main()
