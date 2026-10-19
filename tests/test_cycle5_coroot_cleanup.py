import pytest
from scripts.cycle5_capture_coroot import termination_sql


def test_owned_session_fingerprint():
    sql=termination_sql(42,'aria-c5-'+'a'*32,'2026-09-30 20:00:00+00')
    assert 'pid=42' in sql and "backend_start='2026-09-30 20:00:00+00'" in sql
    assert "datname='products'" in sql and 'pid<>pg_backend_pid()' in sql


@pytest.mark.parametrize('pid,name,started',[(0,'aria-c5-'+'a'*32,'2026-01-01'),
    (True,'aria-c5-'+'a'*32,'2026-01-01'),(42,'other','2026-01-01'),
    (42,'aria-c5-'+'a'*32,"x'; DELETE"),(42,'aria-c5-'+'a'*32,None)])
def test_reject_unbound_or_injectable_session(pid,name,started):
    with pytest.raises(ValueError):termination_sql(pid,name,started)
