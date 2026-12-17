"""Retest complete pairs on the same binary phase after whole-window flare vetoes."""

from pathlib import Path
import os, csv, hashlib
from urllib.request import urlopen
import numpy as np
from scipy.stats import median_abs_deviation as mad
from astropy.io import fits


def read(f):
    with open(f) as h:
        return list(csv.DictReader(h))


def save(f, rows):
    with open(f, "w") as h:
        w = csv.DictWriter(h, rows[0])
        w.writeheader()
        w.writerows(rows)


def measure(t, y, c, width):
    x = (t - c) * 1440
    # Exclude stellar eclipses, independent of the candidate model.
    sep = abs((t - 1738.66065 + pb / 4) % (pb / 2) - pb / 4)
    sel = (abs(x) <= 120) & (sep > 0.048)
    x, y = x[sel], y[sel]
    inside = abs(x) < width / 2
    left = x < -(width / 2 + 10)
    right = x > width / 2 + 10
    if min(left.sum(), right.sum()) < 5 or inside.sum() < 0.8 * width / 2:
        return None
    # Robust baseline through the two sideband medians.
    xl, xr = np.median(x[left]), np.median(x[right])
    yl, yr = np.median(y[left]), np.median(y[right])
    z = y - yl - (yr - yl) * (x - xl) / (xr - xl)
    # High frequency scatter estimated outside the predicted event.
    diff = np.diff(z)[
        (np.diff(x) < 3) & ((right[:-1] & right[1:]) | (left[:-1] & left[1:]))
    ]
    sig = mad(diff, scale="normal") / np.sqrt(2)
    pair = np.diff(x) < 3
    # Short impulse and slower sustained brightening diagnostics.
    high = z.max() / sig
    sustained = ((z[:-1] + z[1:]) / 2)[pair].max() / sig
    return dict(
        depth=-np.median(z[inside]),
        mean_depth=-z[inside].mean(),
        peak=high,
        adjacent=sustained,
        left=left.sum(),
        right=right.sum(),
        n=inside.sum(),
    )


pb = 1.268390011
windows = {}
for r in read("cmwindow.csv"):
    if r["phase"] == "test":
        windows.setdefault(int(r["sector"]), []).append(
            (float(r["center"]), float(r["minutes"]))
        )
windows[56] = [
    (
        (float(r["start"]) + float(r["end"])) / 2,
        1440 * (float(r["end"]) - float(r["start"])),
    )
    for r in read("../cmreviewhits.csv")
    if r["sector"] == "56"
]
rows = []
files = []
for r in read("cmdra_files.csv"):
    s = int(r["sector"])
    if s not in windows:
        continue
    f = Path(os.getenv("TESS_DIR", ".")) / r["name"]
    url = f"https://stpubdata.s3.amazonaws.com/tess/public/tid/s{s:04}/0000/0001/9957/4208/{f.name}"
    if not f.exists():
        with urlopen(url, timeout=100) as h:
            f.write_bytes(h.read())
    sha = hashlib.sha256(f.read_bytes()).hexdigest()
    files.append(dict(sector=s, url=url, sha256=sha))
    with fits.open(f) as h:
        assert h[0].header["TICID"] == 199574208 and h[0].header["SECTOR"] == s
        a = h[1].data
        good = (a["QUALITY"] == 0) & np.isfinite(a["TIME"]) & np.isfinite(a["SAP_FLUX"])
        t = a["TIME"][good].astype(float)
        y = a["SAP_FLUX"][good].astype(float)
        y = (y / np.median(y) - 1) * 1e6
    for shift in range(-22, 23):
        for slot, (c, width) in enumerate(windows[s], 1):
            m = measure(t, y, c + shift * pb, width)
            if m:
                rows.append(
                    dict(
                        sector=s,
                        shift=shift,
                        slot=slot,
                        center=c + shift * pb,
                        minutes=width,
                        **m,
                    )
                )
if Path("archives.csv").exists():
    assert [r["sha256"] for r in read("archives.csv")] == [r["sha256"] for r in files]
save("archives.csv", files)
save("activity.csv", rows)
summary = []
for single, pair in [(1e6, 1e6), (5, 3), (4, 2.5), (6, 4)]:
    kept = [r for r in rows if r["peak"] < single and r["adjacent"] < pair]
    obs = [r for r in kept if r["shift"] == 0]
    print(
        single,
        "kept",
        len(obs),
        "positive",
        sum(r["depth"] > 0 for r in obs),
        "mean positive",
        sum(r["mean_depth"] > 0 for r in obs),
    )
    for s in sorted(windows):
        scores = {}
        for k in range(-22, 23):
            depths = [r["depth"] for r in kept if r["shift"] == k and r["sector"] == s]
            if len(depths) == 2:
                scores[k] = min(depths)
        if 0 not in scores:
            continue
        rank = 1 + sum(q > scores[0] for q in scores.values())
        print(s, round(scores[0]), rank, len(scores))
        summary.append(
            dict(
                single=single,
                adjacent=pair,
                sector=s,
                shallower_ppm=scores[0],
                rank=rank,
                dates=len(scores),
            )
        )
save("pairs.csv", summary)
for r in rows:
    if r["shift"] == 0:
        print(
            r["sector"],
            r["slot"],
            round(r["depth"]),
            round(r["peak"], 1),
            round(r["adjacent"], 1),
        )
