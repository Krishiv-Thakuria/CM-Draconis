"""Compare fixed difference-image shapes for the original 14 test windows."""

import numpy as np
from scipy.optimize import nnls
import csv

data = np.genfromtxt("cmimages.csv", delimiter=",", names=True)
out = []
for sector in np.unique(data["sector"]):
    for slot in [1, 2]:
        d = data[(data["sector"] == sector) & (data["star"] == slot)]
        for kind in ["weighted", "uniform", "drop_peak", "background"]:
            err = d["error"] if kind != "uniform" else np.ones(len(d))
            use = (
                d["binary"] < d["binary"].max()
                if kind == "drop_peak"
                else np.ones(len(d), bool)
            )

            def transform(z):
                x = (z / err)[use]
                if kind == "background":
                    v = (1 / err)[use]
                    x = x - v * (v @ x) / (v @ v)
                return x

            y = transform(d["drop"])
            X = np.column_stack([transform(d[k]) for k in ["binary", "wd", "faint"]])
            residuals = [nnls(X[:, j : j + 1], y)[1] ** 2 for j in range(3)]
            mix = nnls(X, y)[0]
            out.append(
                dict(
                    sector=int(sector),
                    slot=slot,
                    method=kind,
                    binary=residuals[0],
                    white_dwarf=residuals[1],
                    neighbor=residuals[2],
                    binary_ppm=mix[0],
                    wd_ppm=mix[1],
                    neighbor_ppm=mix[2],
                )
            )
with open("sources.csv", "w") as f:
    w = csv.DictWriter(f, out[0])
    w.writeheader()
    w.writerows(out)
for kind in ["weighted", "uniform", "drop_peak", "background"]:
    a = [r for r in out if r["method"] == kind]
    print(
        kind,
        "wins vs WD",
        sum(r["binary"] < r["white_dwarf"] for r in a),
        "ties",
        sum(r["binary"] == r["white_dwarf"] for r in a),
        "vs neighbor",
        sum(r["binary"] < r["neighbor"] for r in a),
    )
    if kind == "weighted":
        for r in a:
            print(
                r["sector"],
                r["slot"],
                round(r["white_dwarf"] - r["binary"], 1),
                round(r["binary_ppm"]),
                round(r["wd_ppm"]),
            )
