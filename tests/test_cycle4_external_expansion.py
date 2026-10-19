import json
import sqlite3
import pytest
from scripts.cycle4_external_expansion import exposure_check
from scripts.audit_cycle4_external_expansion import exact_chunk


def test_audit_preserves_crlf_and_unicode_offsets():
    raw='a\r\néclair'.encode()
    assert exact_chunk(raw,1,4,'\r\né')
    assert not exact_chunk(raw,1,4,'\né')
    assert exact_chunk(raw,3,5,'éc')


def ledger(path, request_id):
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE requests (id TEXT)')
        db.execute('INSERT INTO requests VALUES (?)',(request_id,))


def test_exposure_detects_prior_trajectory(tmp_path):
    runs=tmp_path/'runs'; runs.mkdir(); db=tmp_path/'ledger'; ledger(db,'other')
    (runs/'trajectory.jsonl').write_text(json.dumps({'case':'case-007'})+'\n')
    with pytest.raises(ValueError): exposure_check(runs,db)


def test_exposure_detects_unfinished_ledger_call(tmp_path):
    runs=tmp_path/'runs'; runs.mkdir(); db=tmp_path/'ledger'; ledger(db,'cycle4-i20-case-010-v1-1')
    with pytest.raises(ValueError): exposure_check(runs,db)


def test_exposure_records_examined_files(tmp_path):
    runs=tmp_path/'runs'; runs.mkdir(); db=tmp_path/'ledger'; ledger(db,'case-001')
    (runs/'trajectory.jsonl').write_text('{}\n')
    result=exposure_check(runs,db)
    assert len(result['examined'])==1 and result['ledger_requests_checked']==1
    assert not result['matches']
