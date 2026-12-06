import argparse
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy.stats import chisquare, fisher_exact, norm, ttest_ind_from_stats

OUT = Path("outputs")


def wilson(success, total):
    rate = success / total
    z = norm.ppf(.9875)
    center = rate + z*z/(2*total)
    radius = z * np.sqrt(rate*(1-rate)/total + z*z/(4*total**2))
    denominator = 1 + z*z/total
    return (center-radius)/denominator, (center+radius)/denominator


def analyze(customers, metrics):
    groups = customers.groupby("arm")
    counts = groups.conversion.agg(["size", "sum"])
    np.testing.assert_array_equal(
        counts.values, metrics.set_index("arm").loc[counts.index, ["customers", "conversions"]].values
    )
    np.testing.assert_array_equal(
        groups.spend_cents.sum().values, metrics.set_index("arm").loc[counts.index, "revenue_cents"].values
    )
    control = customers.loc[customers.arm == "Control"]
    rows = []
    for arm in ("Mens", "Womens"):
        treatment = customers.loc[customers.arm == arm]
        a, b = int(treatment.conversion.sum()), int(control.conversion.sum())
        n, m = len(treatment), len(control)
        p, q = a/n, b/m
        tl, th = wilson(a, n)
        cl, ch = wilson(b, m)
        spend, baseline = treatment.spend_cents / 100, control.spend_cents / 100
        rows.append(dict(
            arm=arm, lift_pp=100*(p-q), lower_pp=100*(p-q-np.hypot(p-tl,ch-q)),
            upper_pp=100*(p-q+np.hypot(th-p,q-cl)),
            raw_p=fisher_exact([[a,n-a],[b,m-b]]).pvalue,
            adjusted_p=min(1, 2*fisher_exact([[a,n-a],[b,m-b]]).pvalue),
            incremental_revenue_per_customer=spend.mean()-baseline.mean(),
            revenue_p_exploratory=ttest_ind_from_stats(
                spend.mean(),spend.std(),n,baseline.mean(),baseline.std(),m,equal_var=False
            ).pvalue,
        ))
    return pd.DataFrame(rows), float(chisquare(counts["size"]).pvalue)


def main(target):
    if target == "local":
        with duckdb.connect("experimentiq.duckdb", read_only=True) as db:
            customers, metrics, channels = [
                db.table("main." + table).df()
                for table in ("customers", "arm_metrics", "channel_metrics")
            ]
    else:
        import os
        from google.cloud import bigquery
        project = os.environ["EXPERIMENTIQ_GCP_PROJECT"]
        client = bigquery.Client(project=project, location="US")
        customers, metrics, channels = [
            pd.DataFrame([dict(row) for row in client.query(
                f"select * from `{project}.experimentiq.{table}`",
                job_config=bigquery.QueryJobConfig(maximum_bytes_billed=100000000)
            ).result()])
            for table in ("customers", "arm_metrics", "channel_metrics")
        ]
    results, srm = analyze(customers, metrics)
    OUT.mkdir(exist_ok=True)
    for name, frame in (("arms",metrics),("channels",channels),("effects",results)):
        frame.sort_values(list(frame.columns[:2])).to_csv(OUT / f"{name}.csv", index=False)
    (OUT/"quality.json").write_text(json.dumps({"sample_ratio_mismatch_p":srm}, indent=2)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", choices=["local","bigquery"], default="local")
    main(parser.parse_args().target)
