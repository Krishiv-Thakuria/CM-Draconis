"""Spike sensitivity for the second S56 crossing and paired control contrasts."""

import csv, numpy as np


def read(f):
    with open(f) as h:
        return list(csv.DictReader(h))


d = [r for r in read("../cmreviewdata.csv") if r["sector"] == "56" and r["part"] == "2"]
t, y, m = (np.array([float(r[k]) for r in d]) for k in ["time", "ppm", "forward"])
x = (t - 2849.614747469083) * 1440
peak = x[np.argmax(y)]
print("Highest point relative to second crossing (min)", peak)
for mask in (0, 5, 10, 20, 30, 40, 60):
    keep = (abs(x - peak) > mask) if mask else np.ones(len(x), bool)
    base = (m < 1) & (abs(x) > 41) & keep
    # Ordinary least squares on both shoulders, without outlier rejection.
    trend = np.polyval(np.polyfit(x[base], y[base], 1), x)
    use = keep & (m > 800)
    print(
        "mask",
        mask,
        "baseline",
        sum(base & (x < 0)),
        sum(base & (x > 0)),
        "in",
        use.sum(),
        "depth ppm",
        round(np.mean((trend - y)[use])),
    )
rows = read("deblend.csv")
for order in (1, 3):
    sub = [r for r in rows if int(r["order"]) == order]
    for field in ["binary", "wd", "faint"]:
        rng = np.random.default_rng(529)
        visits = []
        control = []
        for s in sorted(set(r["sector"] for r in sub)):
            r = [z for z in sub if z["sector"] == s]
            pairs = []
            for k in range(-22, 23):
                d = [float(z[field]) for z in r if int(z["shift"]) == k]
                if len(d) != 2:
                    continue
                if k:
                    pairs.append(np.mean(d))
                else:
                    visits.append(np.mean(d))
            control.append(rng.choice(pairs, 50000))
        assert len(visits) == 8
        null = np.mean(control, axis=0)
        print(
            field,
            order,
            "pair means",
            np.round(visits).astype(int),
            "avg",
            round(np.mean(visits)),
            "control percentiles",
            np.round(np.percentile(null, [2.5, 50, 97.5])).astype(int),
        )

# Intersect the flare screen and the source separation on identical dates.
joint = []
activity = read("activity.csv")
for order in (1, 3):
    index = {
        (r["sector"], r["shift"], r["slot"]): r
        for r in rows
        if int(r["order"]) == order
    }
    for sector in sorted(set(r["sector"] for r in activity)):
        scores = {}
        for k in range(-22, 23):
            keys = [
                (r["sector"], r["shift"], r["slot"])
                for r in activity
                if r["sector"] == sector
                and int(r["shift"]) == k
                and float(r["peak"]) < 5
                and float(r["adjacent"]) < 3
            ]
            if len(keys) != 2 or not all(q in index for q in keys):
                continue
            scores[k] = {
                name: min(float(index[q][name]) for q in keys)
                for name in ["binary", "wd"]
            }
        if 0 not in scores:
            continue
        for field in ["binary", "wd"]:
            rank = 1 + sum(q[field] > scores[0][field] for q in scores.values())
            joint.append(
                dict(
                    sector=sector,
                    order=order,
                    source=field,
                    shallower_ppm=scores[0][field],
                    rank=rank,
                    dates=len(scores),
                )
            )
with open("joint.csv", "w") as h:
    w = csv.DictWriter(h, joint[0])
    w.writeheader()
    w.writerows(joint)
