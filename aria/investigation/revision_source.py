"""Read-only, host-scoped Git snapshot export. Not a secret scanner.

The host must review public_paths before export. Only request() is agent-facing.
No HEAD/worktree fallback, shell commands, automatic fetch, or recursive submodules.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess


class RevisionSource:
    def __init__(self, repo, revisions, public_paths, *, max_calls=32, max_bytes=131072):
        self._repo = Path(repo).resolve(strict=True)
        self._env = {k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
        self._env.update(GIT_NO_REPLACE_OBJECTS='1', GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0')
        if type(max_calls) is not int or type(max_bytes) is not int or min(max_calls,max_bytes)<1:
            raise ValueError('Invalid budget')
        if Path(self._git('rev-parse','--show-toplevel').decode().strip()).resolve()!=self._repo:
            raise ValueError('Repository root required')
        if not isinstance(revisions,(list,tuple)) or not 1 <= len(revisions) <= 32:
            raise ValueError('Explicit revision list required')
        if len(set(revisions))!=len(revisions):
            raise ValueError('Duplicate revisions')
        if not isinstance(public_paths,(list,tuple,set)) or not public_paths:
            raise ValueError('Reviewed public paths required')
        for p in public_paths: self._path(p)
        self._paths=frozenset(public_paths)
        self._trees={}
        for revision in revisions:
            if not isinstance(revision,str) or not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}',revision):
                raise ValueError('Full revision required')
            if self._git('cat-file','-t',revision).strip()!=b'commit':
                raise ValueError('Commit required')
            raw=self._git('ls-tree','-r','-z',revision)
            if len(raw)>2_000_000: raise ValueError('Tree exceeds admission bound')
            entries={}
            for record in raw.split(b'\0'):
                if not record: continue
                meta,name=record.split(b'\t',1)
                name=name.decode('utf-8',errors='strict')
                if name not in self._paths: continue
                mode,kind,oid=meta.decode('ascii').split()
                entries[name]=dict(path=name,mode=mode,kind=kind,oid=oid,
                                   readable=kind=='blob' and mode in ('100644','100755'))
            self._trees[revision]=entries
        self.calls=self.bytes_returned=0
        self.max_calls,self.max_bytes=max_calls,max_bytes
        self.audit=[]

    def _git(self,*args):
        try:
            return subprocess.run(['git','--no-pager','-C',str(self._repo),*args],env=self._env,
                check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15).stdout
        except (subprocess.SubprocessError,OSError):
            raise ValueError('Git object unavailable') from None

    @staticmethod
    def _path(path):
        if (not isinstance(path,str) or not path or path.startswith('/') or '\\' in path
                or any(p in ('','..','.') for p in path.split('/')) or '\0' in path):
            raise ValueError('Invalid source path')

    def request(self,action):
        if self.calls>=self.max_calls: raise RuntimeError('Call budget exhausted')
        self.calls+=1
        saved=None
        try:
            encoded=json.dumps(action,allow_nan=False)
            if len(encoded)>8192: raise ValueError('Action too large')
            saved=json.loads(encoded)
            if not isinstance(action,dict): raise ValueError('Object required')
            op=action.get('operation')
            fields={'revisions':{'operation'},'tree':{'operation','revision','offset','limit'},
                    'read':{'operation','revision','path','offset','length'}}
            if not isinstance(op,str) or op not in fields or set(action)-fields[op]:
                raise ValueError('Unsupported operation/fields')
            if op=='revisions':
                result=dict(revisions=list(self._trees),scope='host_approved_revisions_only',
                            complete_history=False)
            else:
                rev=action.get('revision')
                if not isinstance(rev,str) or rev not in self._trees: raise ValueError('Revision not allowed')
                offset=action.get('offset',0)
                if type(offset) is not int or offset<0: raise ValueError('Invalid offset')
                result=dict(revision=rev)
                if op=='tree':
                    rows=[self._trees[rev][p] for p in sorted(self._trees[rev])]
                    limit=action.get('limit',20)
                    if type(limit) is not int or not 1<=limit<=20 or offset>len(rows):
                        raise ValueError('Invalid page')
                    end=min(len(rows),offset+limit)
                    result.update(entries=rows[offset:end],next_offset=end if end<len(rows) else None,
                                  scope='reviewed_paths_only',total=len(rows))
                else:
                    path=action.get('path'); self._path(path)
                    item=self._trees[rev].get(path)
                    if not item or not item['readable']: raise ValueError('File not exportable at revision')
                    length=action.get('length',4096)
                    if type(length) is not int or not 1<=length<=4096: raise ValueError('Invalid length')
                    size=int(self._git('cat-file','-s',item['oid']))
                    if size>262144: raise ValueError('Blob exceeds export size bound')
                    raw=self._git('cat-file','blob',item['oid'])
                    if len(raw)!=size or b'\0' in raw: raise ValueError('Binary or changed blob')
                    source=raw.decode('utf-8',errors='strict')
                    if offset>len(source): raise ValueError('Offset past end')
                    end=min(len(source),offset+length)
                    result.update(path=path,blob_oid=item['oid'],sha256=hashlib.sha256(raw).hexdigest(),
                        offset_unit='unicode_character',start=offset,end=end,text=source[offset:end],
                        truncated=end<len(source),next_offset=end)
            response=dict(ok=True,**result)
            if len(json.dumps(response).encode())>32768: raise ValueError('Response too large')
        except (ValueError,TypeError,UnicodeError,RecursionError):
            response=dict(ok=False,error='Invalid request or unavailable export; no worktree fallback')
        output=json.dumps(response,sort_keys=True)
        size=len(output.encode())
        if self.bytes_returned+size>self.max_bytes:
            self.audit.append(dict(call=self.calls,bytes=0,outcome='byte_budget_exhausted'))
            raise RuntimeError('Byte budget exhausted')
        self.bytes_returned+=size
        self.audit.append(dict(call=self.calls,bytes=size,action=saved,ok=response['ok'],
                              sha256=hashlib.sha256(output.encode()).hexdigest()))
        return output
