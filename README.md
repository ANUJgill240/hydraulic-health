# Which valve faults are easy to miss?

I used pressure, flow and vibration readings from a hydraulic test rig to classify four valve settings.

[Inspect the confusion matrix by setting](https://anujgill240.github.io/hydraulic-health/) · [Training code](train.py) · [API tests](test_api.py)

The score I’d put under the most scrutiny is **0.961 macro F1**. It looks strong overall, but one particular mistake matters for maintenance.

At the 90% setting, the model got 310 of 360 cycles right. It classified **49 of the remaining 50 as 100%**. If a maintenance team used that prediction to skip an inspection, those are the cases I’d want to investigate first.

## How I tested it

I summarized each sensor trace across a full cycle and ten shorter intervals. An Extra Trees classifier used those 70 features to distinguish the four settings. I grouped neighboring cycles in blocks of 50 and kept each block together across five validation folds. A majority-class baseline scored 0.169 macro F1.

All 2,205 cycles came from the same ZeMA rig. I’d need data from another machine to test transfer. The model estimates the current valve setting. It can’t tell you how long a valve will last.

[![ML checks](https://github.com/ANUJgill240/hydraulic-health/actions/workflows/tests.yml/badge.svg)](https://github.com/ANUJgill240/hydraulic-health/actions/workflows/tests.yml)

## Reproduce the experiment

Use Python 3.12 in a fresh virtual environment. Run these commands from the repository root.

```sh
python -m pip install -r requirements.txt
python train.py
python check.py
python -m http.server 8000 --directory docs
```

Open http://localhost:8000. The training script checks downloaded data against recorded SHA-256 hashes. If a source changes or the download fails, place the matching file in the repository root using the filename in train.py. The browser explores precomputed results locally. No inference service is required.

## Local inference

Provide 14 features per sensor in PS1, PS2, FS1, FS2, VS1 order. Use mean, population standard deviation, minimum, maximum and ten equal-time segment means. Serving refits on all cycles. The monitor checks training ranges.

Use a trusted checkout. Joblib models can execute Python when loaded. Only use the supplied artifact from a source you trust or regenerate it with train.py. Install requirements as above. Retraining is optional.

```sh
python -m unittest -v test_api
python -m uvicorn api:app --host 127.0.0.1 --port 8103
```

Open [Swagger UI](http://127.0.0.1:8103/docs) and try POST /predict with [sample.json](sample.json). The GitHub Pages site is a separate static explorer.

## Monitoring

GET /health reports readiness. GET /metrics reports status counts, p95 latency over the last 500 requests and a warning rate over the last 100 successful predictions. An alert appears at 20% warnings with at least 20 predictions. These are demonstration thresholds. Counters are per process and reset on restart. No request bodies are stored by the monitor. Input warnings cannot establish accuracy loss without outcome labels.

GitHub Actions validates the saved evaluation results, API responses, rejection handling and alert threshold on pushes and pull requests.

## Data and attribution

- [Hydraulic test rig data (ZIP)](https://archive.ics.uci.edu/static/public/447/condition+monitoring+of+hydraulic+systems.zip)

[UCI Machine Learning Repository](https://archive.ics.uci.edu/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Anuj · Developed with assistance from OpenAI Codex.

## Further analysis

[Which sensors matter on held-out cycles?](EXPERIMENT.md) · [Reproduce the experiment](experiment.py)
