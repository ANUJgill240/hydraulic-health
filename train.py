from pathlib import Path
import csv
import hashlib
import json
import urllib.request
import zipfile

import numpy as np

out = Path('docs')
out.mkdir(exist_ok=True)
rng = np.random.default_rng(42)


def download(name, url, digest):
    path = Path(name)
    if not path.exists():
        urllib.request.urlretrieve(url, path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected version of {name}')
    return path

download('hydraulic', 'https://archive.ics.uci.edu/static/public/447/condition+monitoring+of+hydraulic+systems.zip', '24128aad2ee45eea7e6b63ebbd9992cdf25d0483a2cebefbfc13bc69079af1f2')


from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.metrics import f1_score, confusion_matrix
from sklearn.dummy import DummyClassifier

with zipfile.ZipFile("hydraulic") as z:
    y = np.loadtxt(z.open("profile.txt"))[:, 1].astype(int)
    features = []
    for sensor in ["PS1", "PS2", "FS1", "FS2", "VS1"]:
        a = np.loadtxt(z.open(sensor+".txt"))
        features.extend([a.mean(1), a.std(1), a.min(1), a.max(1)])
        features.extend(a.reshape(len(y), 10, -1).mean(2).T)
x = np.column_stack(features)
folds = list(GroupKFold(5).split(x, y, np.arange(len(y))//50))
pred = cross_val_predict(ExtraTreesClassifier(n_estimators=80, random_state=42), x, y, cv=folds)
base = cross_val_predict(DummyClassifier(strategy="most_frequent"), x, y, cv=folds)
metrics = {"Macro F1": round(f1_score(y, pred, average="macro"), 3),
           "Baseline F1": round(f1_score(y, base, average="macro"), 3), "Cycles": len(y)}
options = []
for label, row in zip(np.unique(y), confusion_matrix(y, pred)):
    hit = (pred[y == label] == label).mean()
    options.append([f"Valve setting {label}%", f"{hit:.1%} recall",
                    "Predicted settings · " + " / ".join(f"{i}%: {n}" for i,n in zip(np.unique(y),row))])

assert len(options) >= 2 and all(len(row) == 3 for row in options)
assert all(np.isfinite(float(v)) for v in metrics.values())
payload = dict(metrics=metrics, options=options)
(out / 'results.js').write_text('const results = ' + json.dumps(payload, allow_nan=False, default=float) + ';', encoding='utf8')
print(metrics)

# Serving artifact
import joblib
model = ExtraTreesClassifier(n_estimators=80, random_state=42).fit(x,y)
bundle = (model, np.quantile(x,[0,1],axis=0))
example = dict(features=np.median(x,axis=0).round(5).tolist())
joblib.dump(bundle, "model.joblib", compress=3)
Path("sample.json").write_text(json.dumps(example, indent=2), encoding="utf8")
