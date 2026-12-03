import csv
from collections import Counter, defaultdict
from datetime import timedelta

from sor.common import PeriodRange
from sor.db import EventResultSelector
from sor.params import WORLD_OUTPUT_FILE


def world_sublist_parameters():
    target = None
    with open(WORLD_OUTPUT_FILE, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if int(row["D"]) != 1 or float(row["E"]) <= 1:
                continue
            if target is None or float(row["E"]) < float(target["E"]):
                target = row

    e = float(target["E"])
    t = int(target["T"])
    delta_l = int(target["ΔL"])
    period = PeriodRange()
    days = (period.end - period.start).days + 1

    totals = Counter()
    active_dates = defaultdict(set)
    for revoke, auth, count in EventResultSelector().rows:
        update = revoke + timedelta(days=1)
        if period.contains(revoke) and auth <= update and count > 0:
            k = (update - auth).days
            totals[k] += count
            active_dates[k].add(revoke)

    probabilities = {}
    weights = {}
    mandatory = 0
    for k in sorted(totals):
        q = len(active_dates[k]) / days
        p = 1 - (1 - q) ** e
        probabilities[k] = p
        weights[k] = max(e * totals[k] / days / p - 1, 0)
        if p == 1:
            mandatory += 1
    if not mandatory <= t <= len(probabilities):
        raise ValueError("T is incompatible with the observed data")
    return e, t, delta_l, probabilities, weights


def sample_sublists(probabilities, weights, t, delta_l, rng):
    selected = []
    while len(selected) != t:
        selected = []
        for k, p in probabilities.items():
            if rng.random() < p:
                selected.append(k)

    total_weight = sum(weights[k] for k in selected)
    counts = {}
    remainders = []
    for k in selected:
        quota = (delta_l - t) * weights[k] / total_weight
        counts[k] = 1 + int(quota)
        remainders.append((quota - int(quota), k))

    remainders.sort(reverse=True)
    remaining = delta_l - sum(counts.values())
    for i in range(remaining):
        k = remainders[i][1]
        counts[k] += 1
    return counts
