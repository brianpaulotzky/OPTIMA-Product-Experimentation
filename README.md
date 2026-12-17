# OPTIMA — Product Experimentation Platform

**[Launch OPTIMA — Live GitHub Pages Dashboard](https://brianpaulotzky.github.io/OPTIMA-Product-Experimentation/)**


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
- V2.1: uncertainty-aware and cost-sensitive policy evaluation (implemented; benchmark verification pending)
- V3.0: production deployment

## V1.1 advanced methods
- Beta(1,1) Bayesian conversion posterior with seeded Monte Carlo draws.
- CUPED-style regression adjustment with HC3 uncertainty using pre-treatment covariates.
- Bonferroni sequential testing for a prespecified number of cumulative looks.
- One-sided Welch guardrail bound for adverse continuous metrics; the demo margin is illustrative.

## Validation
Run `python -m pytest -q` and `python validation.py`. The benchmark simulates 10,000 null and 10,000 alternative experiments, 10,000 sequential null experiments and 200 CUPED experiments. Synthetic calibration is not external validation; see the separate Criteo research benchmark below. No production rollout is claimed.

## V1.2 uplift modeling
A two-model random forest T-learner estimates conditional average treatment effects from pre-treatment features. A held-out randomized sample evaluates targeting with inverse propensity weighting using known assignment probability. The demo compares targeted treatment, treat-all and treat-none policies. This is not an honest causal forest or identification of individual counterfactual outcomes. See the external research benchmark and V2.1 validation status below. Production deployment remains future work.

## V2.0 alpha API
Run `uvicorn api:app --reload` locally and visit http://localhost:8000/docs for interactive OpenAPI documentation. Endpoints: GET /health, POST /experiments/plan, POST /experiments/analyze. Docker: `docker build -t optima .` then `docker run --rm -p 127.0.0.1:8000:8000 optima`. The API is stateless and unauthenticated; do not expose it publicly or upload sensitive data. Persistence, authentication, rate limiting, frontend integration and deployment are not implemented.

## Verified statistical calibration
[CI run 19](https://github.com/brianpaulotzky/OPTIMA-Product-Experimentation/actions/runs/49625235740): 14 tests passed in 3.53 seconds; 10,000 null experiments FPR 5.05%; 10,000 alternative experiments power 79.62%; 10,000 sequential null experiments FPR 3.01%; 200 CUPED simulations mean estimated variance reduction 79.8724%. Synthetic results only.

## External uplift benchmark
Obtain the Criteo uplift dataset from its publisher (https://ailab.criteo.com/criteo-uplift-prediction-dataset/). Run `python benchmark_criteo.py PATH_TO_CSV --propensity DOCUMENTED_PROBABILITY` replacing the placeholder with the documented assignment probability applicable to the exact dataset and sampling design. Do not substitute exposure for assignment. Default sample cap is 200,000 rows. Compare logistic and random forest T-learners on a shared held-out sample using IPW gain AUUC, area above random (Qini convention), decile calibration MAE, policy value and incremental conversions. Constant propensity must be justified for the released dataset; otherwise adapt the estimator before interpreting results. The corrected Criteo v2.1 benchmark passed on GitHub Actions ([run and JSON artifact](https://github.com/brianpaulotzky/OPTIMA-Product-Experimentation/actions/runs/49662460099)): 500,000 sampled rows, 150,000 held out.

| Policy | Selected | Estimated conversions / 1,000 eligible | Increment / 1,000 vs. none |
| --- | ---: | ---: | ---: |
| Treat none | 0% | 1.7333 | 0.0000 |
| Treat all | 100% | 3.2235 | +1.4902 |
| Logistic T-learner | 93.32% | 3.1765 | +1.4431 |
| Random forest T-learner | 24.51% | 3.0092 | +1.2758 |

Logistic AUUC 0.00143235, Qini 0.00068725, decile calibration MAE 0.05012 pp; forest AUUC 0.00125712, Qini 0.00051202, decile calibration MAE 0.11852 pp. Neither targeting policy beats treat-all on estimated conversions alone. Exploratory inverse-probability-weighted point estimates under an assumed constant 85% treatment-assignment probability for this public research sample. No uncertainty intervals were computed for this completed benchmark run. These are not measured production effects or revenue.


## Benchmark interpretation — product decision and business impact

OPTIMA integrates frequentist and Bayesian A/B testing, CUPED variance reduction, sequential testing and causal uplift modeling in a reproducible product experimentation workflow.

The Criteo benchmark illustrates a trade-off between maximizing estimated conversions and minimizing treatment volume. Treat-all achieved the highest estimated incremental conversions per 1,000 eligible users (1.4902). Logistic targeting achieved 1.4431 and had stronger AUUC, Qini and decile calibration metrics than the random forest. Random forest targeting achieved 1.2758 while selecting only 24.51% of eligible users.

- **Treatment efficiency:** The random forest retained approximately 85.6% of treat-all incremental conversions with 75.49% fewer assigned treatments, equivalent to approximately 3.49x estimated incremental conversions per assigned treatment.
- **Business implication:** Selective targeting may be economically preferable when treatment has a meaningful marginal cost, even if it produces fewer total conversions.
- **Illustrative economics:** Assuming $100 per incremental conversion and a constant cost per assigned treatment, the point-estimate break-even cost between treat-all and random forest is approximately $0.0284 per treatment. Above approximately $0.5205, treat-none is preferable to the forest. Across the four evaluated policies, treat-all, forest and treat-none respectively maximize estimated net value over these three cost ranges (ties at boundaries). These are scenario calculations, not measured revenue or statistically established thresholds.

### Limitations

The reported results are exploratory IPW point estimates from a public advertising research dataset, not measured production effects. The published 85% marginal treatment ratio does not establish constant conditional assignment propensity, particularly given nonuniform source subsampling. Rare conversion outcomes, sampling variation, model fitting variability and domain transfer limit interpretation. No statistically significant superiority, causal individual-level effects, or realized ROI is claimed. Synthetic statistical calibration is separate from external benchmark validation.

### V2.1 — next validation step

The enhanced benchmark code and GitHub Actions workflow implement 2,000 paired held-out bootstrap replications, 95% percentile intervals for incremental conversions versus treat-none and differences versus treat-all, propensity stress tests (80%, 82.5%, 85%, 87.5%, 90%), seven illustrative treatment-cost scenarios, and five model seeds (42–46).

Bootstrap intervals are conditional on fitted policies and the assumed propensity. The five seeds reuse the same sampled dataset with different train/test splits; they are not independent external replications. Propensity stress tests do not establish the true assignment mechanism.

**Verification pending:** Review the new workflow results and intervals, assess stability across seeds, and establish the applicable assignment mechanism before making stronger causal or economic claims. The table above remains the previously completed benchmark, not a V2.1 result.

[Monitor validation runs](https://github.com/brianpaulotzky/OPTIMA-Product-Experimentation/actions/workflows/criteo.yml)
