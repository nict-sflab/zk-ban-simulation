#!/usr/bin/env python3
import csv
from decimal import Context, ROUND_HALF_UP

from sor.params import (
    ANALYSIS_SUMMARY_FILE, ENFORCEMENT_OUTPUT_FILE, PLATFORM, WORLD_ENFORCEMENTS,
)


def main() -> None:
    with open(ANALYSIS_SUMMARY_FILE, encoding="utf-8", newline="") as f:
        row = next(row for row in csv.DictReader(f) if int(row["period-period′"]) == 90)
    delta_l = float(row["ΔL_diff(related-work)_mean"])
    t = float(row["T_diff(related-work)_mean"])

    with open(ENFORCEMENT_OUTPUT_FILE, encoding="utf-8", newline="") as f:
        eu_enforcements = int(next(csv.DictReader(f))["count"])
    e = WORLD_ENFORCEMENTS[PLATFORM] / eu_enforcements
    e = float(Context(prec=3, rounding=ROUND_HALF_UP).create_decimal(str(e)))

    print(f"service: {PLATFORM}")
    print("period-period′: 90")
    print(f"ΔL_diff(related-work)_mean: {delta_l}")
    print(f"T_diff(related-work)_mean: {t}")
    print(f"world enforcements: {WORLD_ENFORCEMENTS[PLATFORM]}")
    print(f"local enforcements: {eu_enforcements}")
    print(f"E: {e:.3g}")
    print(f"world ΔL: {delta_l * e:.4f}")


if __name__ == "__main__":
    main()
