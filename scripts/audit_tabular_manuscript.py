"""Independent diagnostic audit, NOT a reproduction of the missing notebook.

Reads the publisher's v1 ZIP without extracting arbitrary archive paths.
Writes a report; never changes the supplied dataset or manuscript.
"""
import argparse
import hashlib
import json
import platform
from pathlib import Path
from zipfile import ZipFile

import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier, export_text


def run(archive):
    with ZipFile(archive) as z:
        members = z.namelist()
        expected = 'distributed_system_architecture_stress_dataset.csv'
        if members != [expected]:
            raise ValueError('Unexpected dataset archive contents')
        raw = z.read(expected)
    import io
    df = pd.read_csv(io.BytesIO(raw))
    if 'root_cause' not in df or df.root_cause.isna().any():
        raise ValueError('Missing target')
    train, test = train_test_split(df.index, test_size=.2, random_state=42,
                                   stratify=df.root_cause)
    labels = sorted(df.root_cause.unique())
    report = dict(source='niladriroy0/distributed-system-architecture-stress-and-failure',
                  dataset_version=1, provenance='Publisher describes synthetic telemetry',
                  license='CC BY-SA 4.0', csv_sha256=hashlib.sha256(raw).hexdigest(),
                  shape=list(df.shape), columns={k:str(v) for k,v in df.dtypes.items()},
                  missing=int(df.isna().sum().sum()), duplicate_rows=int(df.duplicated().sum()),
                  labels=labels, counts=df.root_cause.value_counts().to_dict(),
                  test_counts=df.loc[test,'root_cause'].value_counts().to_dict(),
                  python=platform.python_version(), sklearn=sklearn.__version__,
                  pandas=pd.__version__, experiments=[])
    flags = ['retry_storm_detected','circuit_breaker_open','db_connection_pool_exhausted']
    for name, columns in [('all_inputs', list(df.drop(columns='root_cause'))),
                          ('without_fault_flags',[c for c in df if c != 'root_cause' and c not in flags]),
                          ('without_flags_or_state',[c for c in df if c not in ['root_cause','system_state',*flags]])]:
        X = df[columns]
        categorical = list(X.select_dtypes(include=['object','category']).columns)
        numeric = [c for c in columns if c not in categorical]
        for depth in [1,3,5]:
            prep = ColumnTransformer([('num','passthrough',numeric),
                ('cat',OneHotEncoder(handle_unknown='ignore',sparse_output=False),categorical)])
            model = make_pipeline(prep, DecisionTreeClassifier(max_depth=depth, random_state=42))
            model.fit(X.loc[train],df.loc[train,'root_cause'])
            pred = model.predict(X.loc[test]); truth=df.loc[test,'root_cause']
            report['experiments'].append(dict(features=name, columns=columns, depth=depth,
                correct=int((pred==truth).sum()), total=len(test),
                accuracy=accuracy_score(truth,pred), macro_f1=f1_score(truth,pred,labels=labels,average='macro'),
                confusion_matrix=confusion_matrix(truth,pred,labels=labels).tolist(),
                tree=export_text(model[-1],feature_names=list(prep.get_feature_names_out()))))
    return report


if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('archive',type=Path); p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.output.exists():
        raise FileExistsError('Refusing to overwrite a previous audit')
    report=run(a.archive)
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='experiments'},indent=2))
    for row in report['experiments']:
        print(row['features'],row['depth'],row['correct'],row['total'],row['macro_f1'])
