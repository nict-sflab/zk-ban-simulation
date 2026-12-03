#!/usr/bin/env python3
import argparse
import csv
from math import sqrt
from random import Random

import numpy as np

from sor.params import PLATFORM
from sor.sublists import sample_sublists, world_sublist_parameters


def simulate_sync(counts, syncs, rng):
    """Use independent uniform times and initially up-to-date cached proofs."""
    sync_times = rng.random(syncs)
    auth = rng.random()
    last_sync = max(sync_times[sync_times < auth], default=0.0)
    # Counting uniform revocations in this shared gap is exactly equivalent
    # to replaying events; it also preserves dependence between partitions.
    pending = rng.binomial(counts, auth - last_sync)
    return np.count_nonzero(pending), pending.sum()


def main():
    parser = argparse.ArgumentParser(
        description="Resample expanded sublists at fixed T and total ΔL each trial."
    )
    parser.add_argument("--syncs", type=int, default=24, help="Syncs per period (A).")
    parser.add_argument("--trials", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output", default=f"{PLATFORM}_sync_simulation.csv")
    args = parser.parse_args()
    if args.syncs < 0 or args.trials < 1:
        parser.error("--syncs must be nonnegative and --trials must be positive")

    e, t, total_delta_l, probabilities, weights = world_sublist_parameters()
    sublist_rng = Random(args.seed)
    event_rng = np.random.default_rng(args.seed)
    samples = np.empty((args.trials, 2), dtype=np.int64)
    analytic_sync_mean = 0.0
    for i in range(args.trials):
        counts = np.array(list(sample_sublists(
            probabilities, weights, t, total_delta_l, sublist_rng
        ).values()), dtype=np.int64)
        samples[i] = simulate_sync(counts, args.syncs, event_rng)
        analytic_sync_mean += np.sum(counts / (args.syncs + counts + 1)) / args.trials

    analytic_zero = (args.syncs + 1) / (args.syncs + total_delta_l + 1)
    result = {
        "service": PLATFORM,
        "D": 1,
        "E": e,
        "T": t,
        "total_delta_L": total_delta_l,
        "A": args.syncs,
        "trials": args.trials,
        "seed": args.seed,
        "sync_mean": samples[:, 0].mean(),
        "sync_std": samples[:, 0].std(),
        "sync_zero_probability": np.mean(samples[:, 0] == 0),
        "sync_analytic_mean": analytic_sync_mean,
        "delta_L_mean": samples[:, 1].mean(),
        "delta_L_std": samples[:, 1].std(),
        "delta_L_zero_probability": np.mean(samples[:, 1] == 0),
        "delta_L_analytic_mean": total_delta_l / (args.syncs + 2),
        "delta_L_analytic_std": sqrt(
            total_delta_l * (args.syncs + 1) * (args.syncs + 2 + total_delta_l)
            / ((args.syncs + 2) ** 2 * (args.syncs + 3))
        ),
        "analytic_zero_probability": analytic_zero,
    }
    with open(args.output, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(result))
        writer.writeheader()
        writer.writerow(result)

    print(f"{PLATFORM}: D=1, E={e:.3g}, T={t}, total ΔL={total_delta_l}, "
          f"A={args.syncs}, trials={args.trials}, seed={args.seed}")
    for prefix in ("sync", "delta_L"):
        print(f"{prefix}: mean={result[f'{prefix}_mean']:.6f}, "
              f"std={result[f'{prefix}_std']:.6f}, "
              f"P(0)={result[f'{prefix}_zero_probability']:.6%}, "
              f"analytic mean={result[f'{prefix}_analytic_mean']:.6f}")
    print(f"analytic ΔL std={result['delta_L_analytic_std']:.6f}, "
          f"analytic P(0)={analytic_zero:.6%}")
    print(f"wrote: {args.output}")


if __name__ == "__main__":
    main()
