import json
import subprocess
import pytest
from aria.investigation.revision_source import RevisionSource


def git(p,*args):
    return subprocess.check_output(['git','-C',str(p),*args],stderr=subprocess.DEVNULL).decode().strip()


@pytest.fixture
def repo(tmp_path):
    git(tmp_path,'init'); git(tmp_path,'config','user.name','Test');git(tmp_path,'config','user.email','test@example.invalid')
    (tmp_path/'a.txt').write_text('old é😀')
    (tmp_path/'binary').write_bytes(b'\0bad')
    (tmp_path/'large').write_bytes(b'a'*262145)
    (tmp_path/'link').symlink_to('/etc/passwd')
    (tmp_path/'private').write_text('not approved')
    git(tmp_path,'add','.');git(tmp_path,'commit','-qm','initial')
    first=git(tmp_path,'rev-parse','HEAD')
    git(tmp_path,'update-index','--add','--cacheinfo',f'160000,{first},module')
    (tmp_path/'a.txt').write_text('new');git(tmp_path,'add','a.txt');git(tmp_path,'commit','-qm','second')
    second=git(tmp_path,'rev-parse','HEAD')
    (tmp_path/'a.txt').write_text('dirty')
    return tmp_path,first,second


def session(repo,**kw):
    p,a,b=repo
    return RevisionSource(p,[a,b],['a.txt','binary','large','link','module'],**kw)


def test_revision_read_and_tree(repo):
    s=session(repo); p,a,b=repo
    def read(r): return json.loads(s.request(dict(operation='read',revision=r,path='a.txt')))
    assert read(a)['text']=='old é😀' and read(b)['text']=='new'
    rows=json.loads(s.request(dict(operation='tree',revision=b)))['entries']
    assert 'private' not in [r['path'] for r in rows]
    assert all(not r['readable'] for r in rows if r['path'] in ('module','link'))
    assert s.bytes_returned==sum(x['bytes'] for x in s.audit)


@pytest.mark.parametrize('path',['../private','/etc/passwd','a.txt/../private','private','link','module','binary','large'])
def test_reject_file(repo,path):
    s=session(repo)
    assert not json.loads(s.request(dict(operation='read',revision=repo[2],path=path)))['ok']


def test_unknown_revision_and_budget(repo):
    s=session(repo,max_calls=1)
    assert not json.loads(s.request(dict(operation='tree',revision='HEAD')))['ok']
    with pytest.raises(RuntimeError): s.request(dict(operation='revisions'))
    s=session(repo,max_bytes=1)
    with pytest.raises(RuntimeError): s.request(dict(operation='revisions'))
    assert s.bytes_returned==0


def test_missing_commit(repo):
    with pytest.raises(ValueError): RevisionSource(repo[0],['f'*40],['a.txt'])


def test_pagination_and_truncation(repo):
    s=session(repo)
    first=json.loads(s.request(dict(operation='tree',revision=repo[2],limit=1)))
    assert first['next_offset']==1
    r=json.loads(s.request(dict(operation='read',revision=repo[1],path='a.txt',offset=4,length=1)))
    assert r['text']=='é' and r['truncated'] and r['next_offset']==5
