"""Georeference coded points (e.g. RSK46) on STT F&F 24 map pages 9-10."""
import json, re, sys
import numpy as np
from scipy.optimize import linear_sum_assignment
from pyproj import Transformer

T = Transformer.from_crs(32648, 4326, always_xy=True)
W = re.compile(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)<')
CODE = re.compile(r"(MC|DP|RSK|CMN|TK|PC|CA|DK|SS|7M|CC|PSC|MM|CHC|CBA|SSK|DGK|CCV|PSE|M7)\d+")


def run(path):
    ws = [(*map(float, m.groups()[:4]), m.group(5)) for m in W.finditer(open(path).read())]
    stop = min(w[1] for w in ws if w[4] in ("MEANCHEY", "RUSSEY", "CHAMKARMON", "DANGKOR", "TOTAL") and w[1] > 600)
    xt = [((w[0] + w[2]) / 2, int(w[4])) for w in ws if re.fullmatch(r"4\d{5}", w[4]) and w[1] < 30]
    yt = sorted({(round((w[1] + w[3]) / 2, 1), int(w[4])) for w in ws if re.fullmatch(r"12\d{5}|13\d{5}", w[4])})
    ax = np.polyfit(*zip(*xt), 1); ay = np.polyfit(*zip(*yt), 1)
    marks, labels, legend = [], [], {}
    for x0, y0, x1, y1, t in ws:
        if y1 < stop and y0 > 30 and 45 < x0 and x1 < 815:
            if re.fullmatch(r"!+", t):
                w = (x1 - x0) / len(t)
                marks += [(x0 + w * (i + .5), (y0 + y1) / 2) for i in range(len(t))]
                continue
            for m in re.finditer(r"!|[A-Z0-9]+", t):
                pass
            core = t.strip("!")
            if re.fullmatch(r"[A-Z]{2,3}\d{1,3}", core):
                labels.append((core, (x0 + x1) / 2, (y0 + y1) / 2))
                if t.startswith("!"):
                    marks.append((x0 + 2, (y0 + y1) / 2))
                if t.endswith("!") and t != "!":
                    marks.append((x1 - 2, (y0 + y1) / 2))
    L = np.array([l[1:] for l in labels]); M = np.array(marks)
    cost = np.linalg.norm(L[:, None] - M[None], axis=2)
    r, c = linear_sum_assignment(cost)
    out = {}
    for i, j in zip(r, c):
        lon, lat = T.transform(np.polyval(ax, M[j][0]), np.polyval(ay, M[j][1]))
        out[labels[i][0]] = dict(lat=round(lat, 5), lon=round(lon, 5), d_pt=round(float(cost[i, j]), 1))
    d = [v["d_pt"] for v in out.values()]
    print(path, len(labels), "labels", len(marks), "marks", "median", np.median(d), "max", max(d),
          "dups", sorted({l[0] for l in labels if [x[0] for x in labels].count(l[0]) > 1}), file=sys.stderr)
    return out


res = {}
for p in sys.argv[1:]:
    res.update(run(p))
json.dump(res, sys.stdout, indent=0)
