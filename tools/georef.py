"""Georeference numbered points on STT F&F 23 map pages (UTM 48N grid ticks)."""
import json, re, sys
import numpy as np
from scipy.optimize import linear_sum_assignment
from pyproj import Transformer

SRC = sys.argv[1]
T = Transformer.from_crs(32648, 4326, always_xy=True)
W = re.compile(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)<')


def words(page):
    out = []
    for m in W.finditer(open(f"{SRC}/p{page}.html").read()):
        x0, y0, x1, y1 = map(float, m.groups()[:4])
        out.append((x0, y0, x1, y1, m.group(5)))
    return out


def georef(page, n_expected):
    ws = words(page)
    stop = min(w[1] for w in ws if w[4] == "TOTAL")
    xt = [((w[0] + w[2]) / 2, int(w[4])) for w in ws if re.fullmatch(r"4\d{5}", w[4]) and w[1] < 30]
    yt = sorted({(round((w[1] + w[3]) / 2, 1), int(w[4])) for w in ws if re.fullmatch(r"12\d{5}|13\d{5}", w[4])})
    ax = np.polyfit([a for a, _ in xt], [b for _, b in xt], 1)
    ay = np.polyfit([a for a, _ in yt], [b for _, b in yt], 1)
    marks, labels = [], []
    for x0, y0, x1, y1, t in ws:
        if y0 < 30 or y1 > stop or x0 < 45 or x1 > 815:
            continue
        if re.fullmatch(r"!+", t):
            w = (x1 - x0) / len(t)
            for i in range(len(t)):
                marks.append((x0 + w * (i + .5), (y0 + y1) / 2))
        elif t == "4746":
            mid = (x0 + x1) / 2
            labels += [(47, (x0 + mid) / 2, (y0 + y1) / 2), (46, (mid + x1) / 2, (y0 + y1) / 2)]
        elif re.fullmatch(r"\d{1,2}", t) and 1 <= int(t) <= n_expected:
            labels.append((int(t), (x0 + x1) / 2, (y0 + y1) / 2))
    nums = sorted(l[0] for l in labels)
    missing = sorted(set(range(1, n_expected + 1)) - set(nums))
    dup = sorted({n for n in nums if nums.count(n) > 1})
    L = np.array([[l[1], l[2]] for l in labels])
    M = np.array(marks)
    cost = np.linalg.norm(L[:, None, :] - M[None, :, :], axis=2)
    r, c = linear_sum_assignment(cost)
    pts = {}
    for i, j in zip(r, c):
        x, y = M[j]
        e, nn = np.polyval(ax, x), np.polyval(ay, y)
        lon, lat = T.transform(e, nn)
        pts[labels[i][0]] = dict(lon=round(lon, 5), lat=round(lat, 5), d_pt=round(float(cost[i, j]), 1))
    d = [p["d_pt"] for p in pts.values()]
    print(f"p{page}: {len(labels)} labels, {len(marks)} marks, missing {missing}, dup {dup}, "
          f"match dist median {np.median(d):.1f} max {max(d):.1f} pt; "
          f"m/pt {ax[0]:.1f} {ay[0]:.1f}", file=sys.stderr)
    return pts


out = {"evicted_verified": georef(12, 61), "evicted_unverified": georef(13, 28), "relocation": georef(14, 54)}
json.dump(out, open(f"{SRC}/points.json", "w"), indent=1)

