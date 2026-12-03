import sys
sys.path.insert(0, "")

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from sor.params import ANALYSIS_SUMMARY_FILE, PLATFORM


plt.rcParams["text.usetex"] = False

csv_path = Path(ANALYSIS_SUMMARY_FILE)

out_dir = Path("plots")
out_dir.mkdir(exist_ok=True)

df = pd.read_csv(csv_path, encoding="utf-8-sig")
df.columns = df.columns.str.strip()

x_col = "period-period′"

numeric_cols = [
    "ΔL(zk-BAN)",
    "T(zk-BAN)",
    "ΔL_diff(related-work)",
    "T_diff(related-work)",
    "T_reduction(%)",
]


for col in numeric_cols:
    for stat in ("mean", "min", "max"):
        name = f"{col}_{stat}"
        df[name] = pd.to_numeric(df[name], errors="coerce")

df[x_col] = pd.to_numeric(df[x_col])

df = df.sort_values(x_col)


def plot_lines(series, title, ylabel, filename):
    plt.figure(figsize=(12, 6))

    for y_col, label in series:
        line, = plt.plot(
            df[x_col],
            df[f"{y_col}_mean"],
            marker="o",
            markersize=2,
            linewidth=1.5,
            label=f"{label} (mean)",
        )
        plt.fill_between(
            df[x_col],
            df[f"{y_col}_min"],
            df[f"{y_col}_max"],
            color=line.get_color(),
            alpha=0.15,
            label=f"{label} (min–max)",
        )

    service_name = {"twitch": "Twitch", "tiktok": "TikTok"}.get(PLATFORM, PLATFORM)
    plt.title(f"{title} ({service_name})", fontsize=30)
    plt.xlabel("period - period′ (days)", fontsize=20)
    plt.ylabel(ylabel, fontsize=20)

    plt.grid(True, alpha=0.3)
    plt.legend(fontsize=20)

    plt.xticks(rotation=45, fontsize=20)
    plt.yticks(fontsize=20)

    plt.tight_layout()

    save_path = out_dir / f"{PLATFORM}_{filename}"
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.show()
    plt.close()

    print(f"saved: {save_path}")


# delta_L
plot_lines(
    series=[
        ("ΔL(zk-BAN)", r"$\delta_L$(zk-BAN)"),
        ("ΔL_diff(related-work)", r"$\delta_L$(classic)"),
    ],
    title=r"$\delta_L$ reduction in zk-BAN",
    ylabel=r"$\delta_L$",
    filename="01_delta_L_comparison.png",
)

# T
plot_lines(
    series=[
        ("T(zk-BAN)", r"$T$(zk-BAN)"),
        ("T_diff(related-work)", r"$T$(classic)"),
    ],
    title=r"$T$ reduction in zk-BAN",
    ylabel=r"$T$",
    filename="02_T_comparison.png",
)

plot_lines(
    series=[("T_reduction(%)", r"$T$ reduction")],
    title=r"$T$ reduction rate in zk-BAN",
    ylabel="Reduction (%)",
    filename="03_T_reduction.png",
)
