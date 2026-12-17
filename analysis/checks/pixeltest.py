"""Direct replay on target pixels, independent of saved difference images."""

from pathlib import Path
import os, csv, hashlib
from urllib.request import urlopen
from astropy.io import fits
from astropy.wcs import WCS
import numpy as np
from scipy.ndimage import shift


def read(f):
    with open(f) as h:
        return list(csv.DictReader(h))


def save(f, rows):
    with open(f, "w") as h:
        w = csv.DictWriter(h, rows[0])
        w.writeheader()
        w.writerows(rows)


def position(g, year):
    dec = float(g["dec"])
    dt = (year - float(g["ref_epoch"])) / 3600000
    return [
        float(g["ra"]) + float(g["pmra"]) * dt / np.cos(np.deg2rad(dec)),
        dec + float(g["pmdec"]) * dt,
    ]


pb = 1.268390011
rows = []
cat = {r["source_id"]: r for r in read("gaia.csv")}
for r in read("pixels.csv"):
    s = int(r["sector"])
    f = Path(os.getenv("TESS_DIR", ".")) / r["name"]
    if not f.exists():
        url = f"https://stpubdata.s3.amazonaws.com/tess/public/tid/s{s:04}/0000/0001/9957/4208/{f.name}"
        with urlopen(url, timeout=120) as h:
            f.write_bytes(h.read())
    assert hashlib.sha256(f.read_bytes()).hexdigest() == r["sha"]
    with fits.open(f) as h:
        wcs = WCS(h[2].header)
        a = h[1].data
        ok = (a["QUALITY"] == 0) & np.isfinite(
            a["TIME"] + a["POS_CORR1"] + a["POS_CORR2"]
        )
        t = a["TIME"][ok].astype(float)
        flux = a["FLUX"][ok].astype(float)
        p = np.column_stack([a[k][ok] for k in ("POS_CORR1", "POS_CORR2")])
        err = a["FLUX_ERR"][ok].astype(float)
    year = 2000 + (np.median(t) + 5455) / 365.25
    xy = wcs.all_world2pix(
        [
            position(cat[k], year)
            for k in [
                "1431176943768690816",
                "1431176943768691328",
                "1431176943768690560",
            ]
        ],
        0,
    )
    y, x = np.indices(flux.shape[1:])
    keep = np.hypot(x - xy[0, 0], y - xy[0, 1]) < 3.2
    good = np.isfinite(flux[:, keep] + err[:, keep]).all(1)
    phase = abs((t - 1738.66065 + pb / 2) % pb - pb / 2)
    away = np.minimum(phase, pb / 2 - phase)
    template = np.nanmedian(flux[good & (away > 0.07)], axis=0) - np.nanmedian(
        flux[good & (phase < 0.008)], axis=0
    )
    template = np.nan_to_num(template)
    template /= template.sum()
    norm = np.median(flux[good & (away > 0.07)][:, keep].sum(1))
    intervals = [
        (float(z["center"]), float(z["minutes"]))
        for z in read("cmwindow.csv")
        if int(z["sector"]) == s
    ]
    if s == 56:
        intervals = [
            (
                (float(z["start"]) + float(z["end"])) / 2,
                1440 * (float(z["end"]) - float(z["start"])),
            )
            for z in read("../cmreviewhits.csv")
            if z["sector"] == "56"
        ]
    for order in (1, 3):
        src = np.stack(
            [shift(template, (dy, dx), order=order)[keep] for dx, dy in xy - xy[0]],
            axis=1,
        )
        for k in range(-22, 23):
            for slot, (center, width) in enumerate(intervals, 1):
                dt = (t - center - k * pb) * 1440
                use = (
                    good
                    & (away > 0.048)
                    & (abs(dt) < 120)
                    & ((abs(dt) < width / 2) | (abs(dt) > width / 2 + 10))
                )
                z = dt[use]
                core = abs(z) < width / 2
                if core.sum() < 0.8 * width / 2 or (~core).sum() < 25:
                    continue
                X = np.column_stack(
                    [np.ones(len(z)), z / 120, p[use], -core.astype(float)]
                )
                weights = np.linalg.pinv(X)[-1]
                if weights @ weights > 0.32:
                    continue
                drop = weights @ flux[use][:, keep]
                noise = np.sqrt((weights**2) @ (err[use][:, keep] ** 2))
                # Joint fit allows signed changes to all sources plus a spatially flat background.
                design = np.column_stack([src, np.ones(len(drop))]) / noise[:, None]
                beta = np.linalg.lstsq(design, drop / noise, rcond=None)[0] * 1e6 / norm
                rows.append(
                    dict(
                        sector=s,
                        slot=slot,
                        order=order,
                        shift=k,
                        binary=beta[0],
                        wd=beta[1],
                        faint=beta[2],
                        sky=beta[3],
                    )
                )
save("deblend.csv", rows)
for order in (1, 3):
    for field in ["binary", "wd", "faint"]:
        d = [r for r in rows if r["order"] == order]
        obs = [r[field] for r in d if not r["shift"]]
        print(
            order,
            field,
            len(obs),
            round(np.mean(obs)),
            round(np.median(obs)),
            sum(z > 0 for z in obs),
        )
        for s in sorted(set(r["sector"] for r in d)):
            scores = {}
            for k in range(-22, 23):
                vals = [r[field] for r in d if r["sector"] == s and r["shift"] == k]
                if len(vals) == 2:
                    scores[k] = min(vals)
            if order == 1 and field != "faint" and 0 in scores:
                print(
                    s,
                    round(scores[0]),
                    1 + sum(v > scores[0] for v in scores.values()),
                    len(scores),
                )
