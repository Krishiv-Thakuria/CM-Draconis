"""Display the source split for every window, including unsuccessful cases."""

import csv
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def read(f):
    with open(f) as h:
        return list(csv.DictReader(h))


rows = read("deblend.csv")
a = read("activity.csv")
fig, axes = plt.subplots(1, 2, figsize=(11, 5.7), sharey=True)
sectors = sorted(set(int(r["sector"]) for r in rows))
for ax, field, title, color in zip(
    axes, ["binary", "wd"], ["Red dwarf pair", "White dwarf"], ["#126366", "#914020"]
):
    ax.axvline(0, lw=1, color="#646464")
    for i, s in enumerate(sectors):
        if s == 84:
            ax.axhspan(i - 0.44, i + 0.44, color="#fff0cd", zorder=-1)
        for j, slot in enumerate(["1", "2"]):
            q = [
                r
                for r in rows
                if int(r["sector"]) == s and r["slot"] == slot and r["order"] == "1"
            ]
            v = [float(r[field]) for r in q if r["shift"] != "0"]
            y = i + (j - 0.5) * 0.32
            ax.plot(np.percentile(v, [10, 90]), [y, y], color="#bfc5ca", lw=2.7)
            obs = next(float(r[field]) for r in q if r["shift"] == "0")
            ok = any(
                int(r["sector"]) == s
                and r["slot"] == slot
                and r["shift"] == "0"
                and float(r["peak"]) < 5
                and float(r["adjacent"]) < 3
                for r in a
            )
            ax.scatter(
                obs,
                y,
                edgecolor=color,
                facecolor=color if ok else "white",
                linewidth=1.6,
                s=48,
                zorder=4,
            )
    ax.set_title(title, fontsize=16, color=color, pad=15)
    ax.set_xlim(-1600, 2600)
    ax.set_xticks([-1000, 0, 1000, 2000])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, labelsize=11)
    ax.set_xlabel("Estimated light loss (ppm)", labelpad=10, fontsize=11)
axes[0].set_yticks(range(8), [f"Sector {i}" for i in sectors])
axes[0].invert_yaxis()
fig.subplots_adjust(left=0.13, right=0.99, bottom=0.21, top=0.9, wspace=0.06)
fig.text(
    0.5,
    0.064,
    "Each row shows two windows. Open circles failed coverage or spike checks.",
    ha="center",
    fontsize=11,
)
fig.text(
    0.5,
    0.021,
    "Gray lines span the middle 80% of comparison dates at the same binary phase.",
    ha="center",
    fontsize=11,
)
fig.savefig("sources.png", dpi=160)
