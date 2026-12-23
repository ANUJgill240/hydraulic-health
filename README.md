# Hydraulic health

[![ML checks](https://github.com/ANUJgill240/hydraulic-health/actions/workflows/tests.yml/badge.svg)](https://github.com/ANUJgill240/hydraulic-health/actions/workflows/tests.yml)

**Can pressure and flow patterns identify a degraded valve?**

[Explore results](https://anujgill240.github.io/hydraulic-health/) · [Training code](train.py) · [Validation checks](check.py)

Use the ZeMA hydraulic rig from UCI. Summarize pressure, flow and vibration measurements per cycle. Hold out contiguous groups of 50 cycles via five-fold GroupKFold. Compare macro F1 against a majority-class predictor.

## Results

| Measure | Result |
| --- | ---: |
| Macro F1 | 0.961 |
| Baseline F1 | 0.169 |
| Cycles | 2205 |



## Limits

This detects current valve condition on a single rig. It does not estimate time to failure or establish transfer to another machine.

## Reproduce the experiment

Use Python 3.12 in a fresh virtual environment. Run these commands from the repository root.

```sh
python -m pip install -r requirements.txt
python train.py
python check.py
python -m http.server 8000 --directory docs
```

Open http://localhost:8000. The training script checks downloaded data against recorded SHA-256 hashes. If a source changes or the download fails, place the matching file in the repository root using the filename in train.py. The browser explores precomputed results locally. No inference service is required.

## Data and attribution

- [hydraulic](https://archive.ics.uci.edu/static/public/447/condition+monitoring+of+hydraulic+systems.zip)

[UCI Machine Learning Repository](https://archive.ics.uci.edu/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Anuj · Developed with assistance from OpenAI Codex.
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
