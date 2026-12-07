# ExperimentIQ
[View the interactive dashboard on Tableau Public](https://public.tableau.com/app/profile/joshua.praveen/viz/ExperimentIQ/ExperimentIQEmailCampaignABTest)
ExperimentIQ audits a randomized retail email campaign from customer assignment through purchase lift and a rollout contribution model.

| Two-week outcome | Control | Men's email | Women's email |
| --- | ---: | ---: | ---: |
| Assigned customers | 21,306 | 21,307 | 21,387 |
| Customers who purchased | 122 | 267 | 189 |
| Purchase rate | 0.573% | 1.253% | 0.884% |
| Conversion lift vs. control | — | +0.681 pp | +0.311 pp |
| 97.5% interval per contrast | — | +0.476 to +0.891 pp | +0.127 to +0.499 pp |
| Bonferroni-adjusted p-value | — | 2.33e-13 | 0.000330 |
| Incremental revenue per assigned customer | — | $0.770 | $0.424 |

Assignment size was consistent with equal allocation (chi-square p = 0.904). In the illustrative base case of 100,000 assigned customers, 40% margin, $0.05 per email, and $2,000 fixed cost, modeled contribution is approximately $23,793 for men's email or $9,976 for women's email. These are separate alternatives. The observed campaign outcomes cover two weeks. Assumed costs and future campaign volumes come from the scenario model.

## Review the results

- [Browser dashboard](dashboard/index.html) and [aggregate data](outputs/).
- [Excel scenario model](outputs/impact.xlsx).
- [Tableau Public build specification](docs/tableau.md).
- [Résumé bullets and interview walkthrough](docs/interview.md).

## Reproduce locally

Python 3.12. No cloud credentials or paid tools needed.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python prepare.py
dbt build --profiles-dir . --target local
python analyze.py
python build_artifacts.py
python verify.py
```

The pipeline checks a SHA-256-pinned public download, normalizes campaign assignments, and creates an arm mart and a historical channel mart using window functions to join each group to its relevant control rate. Python independently reconciles arm counts and revenue to SQL output. The dbt tests check the population and outcome consistency. The verification script checks key results and Excel formula caches. GitHub Actions defines the same local run.

## BigQuery

The BigQuery dbt profile uses Application Default Credentials, the US location and a 100 MB query cap. With an authorized GCP project with BigQuery enabled and permissions to create jobs and write the experimentiq dataset, install dbt-bigquery, authenticate using `gcloud auth application-default login`, set `EXPERIMENTIQ_GCP_PROJECT`, then run `dbt build --profiles-dir . --target bigquery` and `python analyze.py --target bigquery`. The target was parsed locally and still needs a live warehouse run. Review project quotas and costs before execution. The verified analysis used DuckDB.

## Data and methods

Kevin Hillstrom's [MineThatData email challenge](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html) describes the randomized assignment of 64,000 existing customers to men's email, women's email, or no email. The source mirror is pinned in prepare.py. One extract row represents one customer. There is no public customer key or event log. Historical channel describes how customers purchased before the experiment. Visit, conversion and spend are customer-level outcomes over the two-week follow-up.

The primary metric is purchase conversion across all assigned customers. This retrospective analysis uses two two-sided Fisher exact tests versus control, Bonferroni adjustment and 97.5% Newcombe difference-of-proportions intervals per contrast. Mean revenue includes customers with zero spend. Revenue Welch tests and channel breakdowns are exploratory. The spreadsheet uses incremental revenue per assigned customer × volume × contribution margin, less email and fixed costs. The model assumes the observed revenue lift transfers to rollout. It does not estimate unsubscribes, longer-term retention or annualized profits.
