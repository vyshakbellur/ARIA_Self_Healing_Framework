import zipfile
import pandas as pd
import pytest
pytest.importorskip("sklearn", reason="tabular audit requires scikit-learn")
from scripts.audit_tabular_manuscript import run


def test_rejects_unexpected_archive(tmp_path):
    p=tmp_path/'data.zip'
    with zipfile.ZipFile(p,'w') as z:
        z.writestr('../outside.csv','root_cause\nnone\n')
    with pytest.raises(ValueError,match='Unexpected'):
        run(p)


def test_count_accounting_and_exclusion(tmp_path):
    rows=[dict(cpu_utilization_percent=i,system_state='healthy' if i<50 else 'fault',
               retry_storm_detected=int(i>=50),circuit_breaker_open=0,
               db_connection_pool_exhausted=0,root_cause='none' if i<50 else 'cpu_saturation')
          for i in range(100)]
    p=tmp_path/'data.zip'
    with zipfile.ZipFile(p,'w') as z:
        z.writestr('distributed_system_architecture_stress_dataset.csv',pd.DataFrame(rows).to_csv(index=False))
    r=run(p)
    assert r['shape']==[100,6]
    assert sum(r['test_counts'].values())==20
    assert len(r['experiments'])==9
    for e in r['experiments']:
        assert sum(map(sum,e['confusion_matrix']))==e['total']==20
        assert sum(e['confusion_matrix'][i][i] for i in range(2))==e['correct']
        assert 'root_cause' not in e['columns']
        if e['features']=='without_flags_or_state':
            assert e['columns']==['cpu_utilization_percent']
