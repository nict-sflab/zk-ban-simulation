#!/usr/bin/env python3
import csv
from random import Random

from sor.params import PLATFORM
from sor.sublists import sample_sublists, world_sublist_parameters


def main():
    e, t, delta_l, probabilities, weights = world_sublist_parameters()
    counts = sample_sublists(probabilities, weights, t, delta_l, Random(0))

    if len(counts) != t or sum(counts.values()) != delta_l:
        raise ValueError("Sample does not match T and ΔL")

    output = f"{PLATFORM}_world_sublists.csv"
    with open(output, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["service", "D", "E", "sample_id", "k", "count"])
        for k, count in counts.items():
            writer.writerow([PLATFORM, 1, e, 1, k, count])

    print(f"E={e:.3g}, T={t}, ΔL={delta_l}")
    print(f"wrote: {output}")


if __name__ == "__main__":
    main()
