# OPTIMA — Product Experimentation Platform

[![Tests](https://github.com/brianpaulotzky/OPTIMA-Product-Experimentation/actions/workflows/ci.yml/badge.svg)](https://github.com/brianpaulotzky/OPTIMA-Product-Experimentation/actions/workflows/ci.yml)

V1.0 is a fixed-horizon product experimentation portfolio project. Synthetic checkout conversion data by default; optional CSV with unique user_id, arm (control/treatment), converted (0/1).

## Run locally
```sh
pip install -r requirements.txt
python -m pytest -q
streamlit run app.py
```
## Methods
Two-sided pooled proportion z-test, approximate unpooled Wald confidence interval, 50/50 sample ratio mismatch chi-square check, normal approximation power planning, illustrative revenue impact. Assumes independent randomized users, predeclared endpoint and fixed horizon. Wald intervals are unsuitable for sparse outcomes; use exact or score methods in those cases. No causal claim is justified for arbitrary uploaded observational data. Revenue estimates assume constant revenue per conversion and are not forecasts. Guardrails are not implemented; positive results require review before rollout.

## Roadmap
- V1.1: Bayesian testing, CUPED, sequential testing
- V1.2: causal forests and uplift modeling
- V2.0: API and advanced dashboard
- V3.0: production deployment
