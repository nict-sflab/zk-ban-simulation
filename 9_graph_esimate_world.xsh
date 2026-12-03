import sys
sys.path.insert(0, "")

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from sor.params import PLATFORM, WORLD_OUTPUT_FILE


df = pd.read_csv(WORLD_OUTPUT_FILE).sort_values("E")

out_dir = Path("plots")
out_dir.mkdir(exist_ok=True)

fig, ax = plt.subplots(figsize=(12, 6))

for D, rows in df.groupby("D"):
    line, = ax.plot(
        rows["ΔL"],
        rows["T"],
        marker="o",
        linewidth=1.5,
        label=f"period - period′ = {D}",
    )
    for E, delta_l, t in zip(rows["E"], rows["ΔL"], rows["T"]):
        ax.annotate(
            rf"$E = {E:.3g}$",
            (delta_l, t),
            xytext=(0, -12 if D == 30 else 8),
            textcoords="offset points",
            ha="center",
            fontsize=11,
            color=line.get_color(),
        )

service_name = {"twitch": "Twitch", "tiktok": "TikTok"}[PLATFORM]
ax.set_title(rf"World $T$ ({service_name})", fontsize=30)
ax.set_xlabel(r"$\delta_L$", fontsize=20)
ax.set_ylabel(r"$T$", fontsize=20)
ax.xaxis.set_major_formatter("{x:,.0f}")
ax.tick_params(axis="both", labelsize=16)
ax.margins(x=0.08, y=0.12)
ax.grid(True, alpha=0.3)
ax.legend(fontsize=16)
plt.tight_layout()

save_path = out_dir / f"{PLATFORM}_04_world_t.png"
plt.savefig(save_path, dpi=300, bbox_inches="tight")
plt.show()
plt.close()

print(f"saved: {save_path}")
