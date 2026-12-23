from pathlib import Path
import numpy as np

report = []
def result(label, number):
    assert np.isfinite(number)
    report.append(f"| {label} | {number:.4f} |")


from train import x, y, folds
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import f1_score

rng = np.random.default_rng(42)
sensors = ["PS1", "PS2", "FS1", "FS2", "VS1"]
drops = {sensor: [] for sensor in sensors}
for train_idx, test_idx in folds:
    assert not set(train_idx//50).intersection(test_idx//50)
    model = ExtraTreesClassifier(n_estimators=80, random_state=42).fit(x[train_idx], y[train_idx])
    holdout = x[test_idx]
    def score(a):
        return f1_score(y[test_idx], model.predict(a), average="macro")
    reference = score(holdout)
    for i, sensor in enumerate(sensors):
        cols = slice(i*14, (i+1)*14)
        changes = []
        for _ in range(10):
            altered = holdout.copy()
            altered[:, cols] = holdout[rng.permutation(len(holdout)), cols]
            changes.append(reference-score(altered))
        drops[sensor].append(np.mean(changes))
for sensor, values in sorted(drops.items(), key=lambda kv: -np.mean(kv[1])):
    result(sensor+" mean F1 drop", np.mean(values))
    result(sensor+" fold standard deviation", np.std(values))
description = "Each sensor contributes 14 features. I permuted these together ten times inside each held-out fold. A larger drop in macro F1 means the model relied more on that sensor."
limits = "Correlated sensors can substitute for each other. This measures predictive reliance on one rig, not the physical cause of a fault."

assert len(report) >= 2
Path("EXPERIMENT.md").write_text(
    "# Which sensors matter on held-out cycles?\n\n" + description + "\n\n| Measure | Value |\n|---|---:|\n" +
    "\n".join(report) + "\n\n" + limits +
    "\n\nReproduce from the repository root with Python 3.12. Install requirements.txt and experiment-requirements.txt, then run `python experiment.py` in a clean checkout. The original API remains available.\n", encoding="utf8")
