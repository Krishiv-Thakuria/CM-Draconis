"""Recreate both README figures from the archived trajectory and TESS measurements."""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from cmrevieworbit import np, read, solve_ivp, motion, epoch, stars, radii, incl
from cmreview import local

out = Path(__file__).resolve().parents[1] / "figures"
out.mkdir(exist_ok=True)
bg, white, muted, teal, gold = "#0b1523", "#f6f7ff", "#a4b7cd", "#50e0d0", "#ffb15b"
plt.rcParams.update(
    {
        "figure.facecolor": bg,
        "axes.facecolor": bg,
        "text.color": white,
        "xtick.color": muted,
        "ytick.color": muted,
        "axes.edgecolor": bg,
        "font.size": 12,
    }
)
row = next(r for r in read("cmshape.csv") if r["key"] == "sap" and r["way"] == "1")
fit = solve_ivp(
    motion,
    (0, -30),
    [float(row[k]) for k in "x y z vx vy vz".split()],
    method="DOP853",
    rtol=2e-12,
    atol=2e-14,
    max_step=0.05,
    dense_output=True,
)
assert fit.success
fig = plt.figure(figsize=(12, 6.6))
fig.text(
    0.05, 0.92, "CM Draconis   /   Two predicted crossings", fontsize=22, weight="bold"
)
fig.text(
    0.05,
    0.86,
    "TESS  ·  Sector 56                                 8 hours 38 minutes apart",
    color=muted,
    fontsize=14,
)
for i, j in enumerate([1, 0]):
    left = 0.085 + i * 0.48
    rows = [
        r
        for r in read("cmreviewdata.csv")
        if r["sector"] == "56" and int(r["part"]) == i + 1
    ]
    t, y, m = [
        np.array([float(r[k]) for r in rows]) for k in ("time", "ppm", "forward")
    ]
    x, dy = local(t, y, m, i + 1)
    mid = t[0] - x[0] / 1440
    dt = mid - epoch
    d = (fit.sol(dt)[:3] - stars(dt)[j]) * 3.7612 / radii[j]
    pos = (d[0], d[1] * np.sin(incl) + d[2] * np.cos(incl))
    a = fig.add_axes([left, 0.575, 0.145, 0.255], aspect="equal")
    a.set(xlim=(-1.14, 1.14), ylim=(-1.14, 1.14))
    a.axis("off")
    for r in np.linspace(1, 0.01, 150):
        a.add_patch(
            Circle(
                (0, 0),
                r,
                color=np.array([1, 0.66, 0.34]) * (0.55 + 0.45 * np.sqrt(1 - r * r)),
            )
        )
    a.add_patch(Circle(pos, float(row["earth"]) * 0.009158 / radii[j], color=bg))
    fig.text(left + 0.16, 0.747, f"Star {j + 1}   /   model", color=gold, fontsize=14)
    fig.text(
        left + 0.16,
        0.685,
        f"{-dy[m > 800].mean() / 1e4:.3f}% dimmer",
        weight="bold",
        fontsize=17,
    )
    fig.text(left + 0.16, 0.634, "Measured mean loss", color=muted)
    ax = fig.add_axes([left, 0.18, 0.391, 0.36])
    ax.axhline(0, color=muted, alpha=0.35)
    ax.scatter(x, dy / 1e4, s=14, c=muted, alpha=0.57, linewidths=0)
    edges = np.arange(-85, 86, 10)
    for lo, hi in zip(edges, edges[1:]):
        sel = (x >= lo) & (x < hi)
        if sel.any():
            ax.scatter(x[sel].mean(), dy[sel].mean() / 1e4, c=white, s=37, zorder=4)
    ax.plot(x, -m / 1e4, color=teal, lw=2.7)
    ax.set(
        xlim=(-85, 85),
        ylim=(-0.55, 0.8),
        xticks=[-80, -40, 0, 40, 80],
        yticks=[-0.4, -0.2, 0, 0.2, 0.4, 0.6],
    )
    ax.set_xlabel("Minutes from predicted center", color=muted)
    if not i:
        ax.set_ylabel("Light change (%)", color=muted)

fig.text(0.14, 0.038, "●   Two-minute samples", color=muted)
fig.text(0.413, 0.038, "●   Ten-minute averages")
fig.text(0.698, 0.038, "━   Predicted loss", color=teal)
fig.savefig(out / "crossings.png", dpi=170)
fig = plt.figure(figsize=(12, 4.6))
fig.text(
    0.05, 0.87, "Sector 26   /   The missing crossings", fontsize=21, weight="bold"
)
fig.text(
    0.05,
    0.78,
    "Each dot represents one of six orbit fits made without this sector.",
    color=muted,
    fontsize=14,
)
ax = fig.add_axes([0.31, 0.21, 0.645, 0.51])
ax.axvline(0, color=white, lw=1)
for y, (part, cut) in enumerate([(1, 40), (1, 20), (1, 0), (0, 0)]):
    g = sorted(
        float(r["gain"])
        for r in read("cmreviewmask.csv")
        if int(r["cut"]) == cut and int(r["part"]) == part
    )
    ax.scatter(
        g,
        y + np.linspace(-0.14, 0.14, 6),
        s=66,
        color=[gold if v < 0 else teal for v in g],
        edgecolors=bg,
    )
ax.set(
    yticks=range(4),
    yticklabels=[
        "Later, excluding ±40 min",
        "Later, excluding ±20 min",
        "Later crossing",
        "Earlier crossing",
    ],
    xlim=(-22, 6),
    ylim=(-0.5, 3.5),
)
ax.tick_params(axis="y", length=0, pad=15, labelsize=13)
fig.text(0.33, 0.056, "←  Favors no transit", color=gold)
fig.text(0.60, 0.056, "Fit score", color=muted)
fig.text(0.797, 0.056, "Favors transit  →", color=teal)
fig.savefig(out / "miss.png", dpi=170)
