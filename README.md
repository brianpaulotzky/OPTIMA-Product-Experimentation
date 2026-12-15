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

## V1.1 advanced methods
- Beta(1,1) Bayesian conversion posterior with seeded Monte Carlo draws.
- CUPED-style regression adjustment with HC3 uncertainty using pre-treatment covariates.
- Bonferroni sequential testing for a prespecified number of cumulative looks.
- One-sided Welch guardrail bound for adverse continuous metrics; the demo margin is illustrative.

## Validation
Run `python -m pytest -q` and `python validation.py`. The benchmark simulates 10,000 null and 10,000 alternative experiments, 10,000 sequential null experiments and 200 CUPED experiments. Synthetic calibration is not external validation. No real-world dataset or production rollout is claimed.

## V1.2 uplift modeling
A two-model random forest T-learner estimates conditional average treatment effects from pre-treatment features. A held-out randomized sample evaluates targeting with inverse propensity weighting using known assignment probability. The demo compares targeted treatment, treat-all and treat-none policies. This is not an honest causal forest or identification of individual counterfactual outcomes. Policy uncertainty, cost-aware targeting, real-data validation and production deployment remain future work.

## V2.0 alpha API
Run `uvicorn api:app --reload` locally and visit http://localhost:8000/docs for interactive OpenAPI documentation. Endpoints: GET /health, POST /experiments/plan, POST /experiments/analyze. Docker: `docker build -t optima .` then `docker run --rm -p 127.0.0.1:8000:8000 optima`. The API is stateless and unauthenticated; do not expose it publicly or upload sensitive data. Persistence, authentication, rate limiting, frontend integration and deployment are not implemented.
