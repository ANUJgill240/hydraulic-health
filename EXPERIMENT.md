# Which sensors matter on held-out cycles?

Each sensor contributes 14 features. I permuted these together ten times inside each held-out fold. A larger drop in macro F1 means the model relied more on that sensor.

| Measure | Value |
|---|---:|
| PS2 mean F1 drop | 0.4399 |
| PS2 fold standard deviation | 0.0690 |
| PS1 mean F1 drop | 0.1152 |
| PS1 fold standard deviation | 0.0349 |
| FS2 mean F1 drop | 0.0512 |
| FS2 fold standard deviation | 0.0362 |
| FS1 mean F1 drop | 0.0463 |
| FS1 fold standard deviation | 0.0135 |
| VS1 mean F1 drop | 0.0057 |
| VS1 fold standard deviation | 0.0076 |

Correlated sensors can substitute for each other. This measures predictive reliance on one rig, not the physical cause of a fault.

Reproduce from the repository root with Python 3.12. Install requirements.txt and experiment-requirements.txt, then run `python experiment.py` in a clean checkout. The original API remains available.
