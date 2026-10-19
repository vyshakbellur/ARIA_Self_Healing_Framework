"""Bounded pinned public source/artifact snapshot for provider-free reproduction."""
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import zipfile
import requests

PIN='fdfbca65c87c36c6b06bddfa6d611544f13bfa34'
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'experiments/external/agent-rca-bench-cycle5-pinned'
LIMIT=150000000


def main():
    if OUT.exists():raise FileExistsError(OUT)
    response=requests.get(f'https://codeload.github.com/GreptimeTeam/agent-rca-bench/zip/{PIN}',stream=True,timeout=60)
    response.raise_for_status()
    content=bytearray()
    for chunk in response.iter_content(65536):
        content.extend(chunk)
        if len(content)>LIMIT:raise ValueError('Download cap')
    archive=zipfile.ZipFile(io.BytesIO(content))
    members=archive.infolist()
    if sum(m.file_size for m in members)>LIMIT:raise ValueError('Expansion cap')
    prefix=f'agent-rca-bench-{PIN}'
    for m in members:
        p=PurePosixPath(m.filename)
        if p.is_absolute() or '..' in p.parts or p.parts[0]!=prefix:raise ValueError('Unsafe archive path')
        mode=m.external_attr>>16
        if p.parts[1:]==('CLAUDE.md',) and (mode & 0o170000)==0o120000 and archive.read(m)==b'AGENTS.md':
            continue
        if (mode & 0o170000) not in (0,0o100000,0o040000):raise ValueError('Nonregular archive member')
    OUT.mkdir()
    count=0
    for m in members:
        rel=PurePosixPath(m.filename).parts[1:]
        if rel==('CLAUDE.md',):continue
        if not rel or m.is_dir():continue
        path=OUT.joinpath(*rel);path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(archive.read(m));count+=1
    manifest=dict(pin=PIN,archive_sha256=hashlib.sha256(content).hexdigest(),
                  download_bytes=len(content),expanded_bytes=sum(m.file_size for m in members),files=count,
                  omitted_symlink={'CLAUDE.md':'AGENTS.md'})
    (OUT.parent/'agent-rca-bench-cycle5-download.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(manifest))


if __name__=='__main__':main()
