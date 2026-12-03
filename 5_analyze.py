#!/usr/bin/env python3
import csv
from collections import defaultdict
from statistics import mean

from sor.db import EventResultSelector
from sor.common import PeriodRange
from sor.params import ANALYSIS_OUTPUT_FILE, ANALYSIS_SUMMARY_FILE

K = 5

ratio = lambda a, b: "" if b == 0 else round(a / b, 4)


def main() -> None:
    period = PeriodRange()

    counts = EventResultSelector()

    results = defaultdict(list)

    with open(ANALYSIS_OUTPUT_FILE, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "period′", "period", "period-period′",
            "ΔL(zk-BAN)", "T(zk-BAN)",
            "ΔL_diff(related-work)", "T_diff(related-work)",
            "Innovation1(ΔL_diff/ΔL)",
            "Innovation2(ΔL/(T*K))",
            "Total(ΔL_diff/(T*K))",
            "T_diff/T", "T_reduction(%)",
        ])

        for before, after in period.credential_windows():
            days = (after - before).days

            delta_l, t = counts.select_zkban_params(before, after)
            delta_l_rw, t_rw = counts.select_normal_params(before, after)
            t_reduction = 100 * (t_rw - t) / t_rw if t_rw else None
            results[days].append((delta_l, t, delta_l_rw, t_rw, t_reduction))

            w.writerow([
                before, after, days,
                delta_l, t,
                delta_l_rw, t_rw,
                ratio(delta_l_rw, delta_l),
                ratio(delta_l, t * K),
                ratio(delta_l_rw, t * K),
                ratio(t_rw, t),
                round(t_reduction, 4) if t_reduction is not None else "",
            ])

    metrics = [
        "ΔL(zk-BAN)", "T(zk-BAN)",
        "ΔL_diff(related-work)", "T_diff(related-work)",
        "T_reduction(%)",
    ]
    with open(ANALYSIS_SUMMARY_FILE, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "period-period′", "samples", "T_reduction_samples",
            *(f"{metric}_{stat}" for metric in metrics for stat in ("mean", "min", "max")),
        ])
        for days, rows in sorted(results.items()):
            summary = [days, len(rows), sum(row[-1] is not None for row in rows)]
            for values in zip(*rows):
                values = [value for value in values if value is not None]
                summary.extend(
                    [round(mean(values), 4), min(values), max(values)]
                    if values else ["", "", ""]
                )
            w.writerow(summary)

    print(f"revocation range (inclusive): {period.start} - {period.end}")
    print(f"wrote: {ANALYSIS_OUTPUT_FILE}")
    print(f"wrote: {ANALYSIS_SUMMARY_FILE}")


if __name__ == "__main__":
    main()
