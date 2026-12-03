#!/usr/bin/env python3
import argparse
import csv
from collections import Counter
from datetime import timedelta
from decimal import Context, ROUND_HALF_UP
from operator import itemgetter

from sor.common import PeriodRange
from sor.db import EventResultSelector
from sor.params import ENFORCEMENT_OUTPUT_FILE, PLATFORM, WORLD_ENFORCEMENTS, WORLD_OUTPUT_FILE

D_VALUES = [1, 30, 30* 2, 30 * 3]


def sublist_counts(rows, s, D):
    """Count fraud authenticated on or before s and revoked in [s-1, s+D-1).

    Return {k: lambda_prime}, where k is the number of days from authentication
    to s, including authentication on s itself (k=0).
    """
    before = s - timedelta(days=1)
    after = s + timedelta(days=D - 1)
    lambda_D_k = Counter()
    for revoke, auth, count in rows:
        if before <= revoke < after and auth <= s:
            k = (s - auth).days
            lambda_D_k[k] += count
    return lambda_D_k


def eu_statistics(rows, period, D):
    """Estimate EU probabilities, mean ΔL and mean T over revocation windows.

    a_Dk counts update dates s for which lambda_prime > 0. Return
    ({k: a_Dk / n_D}, mean ΔL, mean T), omitting zero probabilities.
    """
    windows = list(period.credential_windows(D))
    n_D = len(windows)
    a_D_k = Counter()
    delta_l = 0
    for s, _ in windows:
        lambda_D_k = sublist_counts(rows, s, D)
        delta_l += sum(lambda_D_k.values())
        for k, count in lambda_D_k.items():
            if count > 0:
                a_D_k[k] += 1

    q_D_k = {}
    for k, a in a_D_k.items():
        q_D_k[k] = a / n_D
    return q_D_k, delta_l / n_D, sum(a_D_k.values()) / n_D


def world_probabilities(q_D_k, E):
    """Compute world probabilities for E independent regions with EU behavior.

    Return {k: Q_Dk}, where Q_Dk = 1 - (1 - q_Dk) ** E.
    """
    Q_D_k = {}
    for k, q in q_D_k.items():
        Q_D_k[k] = 1 - (1 - q) ** E
    return Q_D_k


def expected_t(Q_D_k):
    """Compute expected T_D by summing world probabilities Q_Dk over k."""
    t = 0.0
    for Q in Q_D_k.values():
        t += Q
    return t


def main() -> None:
    """Read daily_counts and write T and ΔL for each (D, E) in ascending E order."""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--baseline-only",
        action="store_true",
        help="Write only E=1 and the baseline expansion, excluding 2E and 4E.",
    )
    args = parser.parse_args()

    period = PeriodRange()
    counts = EventResultSelector()
    with open(ENFORCEMENT_OUTPUT_FILE, encoding="utf-8", newline="") as f:
        eu_enforcements = int(next(csv.DictReader(f))["count"])
    base_e = WORLD_ENFORCEMENTS[PLATFORM] / eu_enforcements
    rounding = Context(prec=3, rounding=ROUND_HALF_UP)
    e_values = (1, base_e) if args.baseline_only else (1, base_e, base_e * 2, base_e * 3)
    e_values = [
        float(rounding.create_decimal(str(e))) for e in e_values
    ]
    results = []

    for D in D_VALUES:
        q_D_k, delta_l, eu_t = eu_statistics(counts.rows, period, D)
        for E in e_values:
            t = eu_t if E == 1 else expected_t(world_probabilities(q_D_k, E))
            results.append([D, E, int(t + 0.5), int(E * delta_l + 0.5)])

    results.sort(key=itemgetter(1))

    with open(WORLD_OUTPUT_FILE, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["service", "D", "E", "T", "ΔL"])
        writer.writerows([PLATFORM, *row] for row in results)

    print(f"baseline E: {e_values[1]:.3g}")
    print(f"wrote: {WORLD_OUTPUT_FILE}")


if __name__ == "__main__":
    main()
