"""Join F&F 24 table rows to georeferenced map codes: name match within khan, then code order."""
import json, re, sys
from difflib import SequenceMatcher

D = sys.argv[1]
rows = json.load(open(f"{D}/threats.json"))
leg = json.load(open(f"{D}/legend.json"))
# Map labels predate the 2013 khan split: CA## is drawn as MC##, CC## as RSK##.
names = {}
for k, v in leg.items():
    names[re.sub(r"^CA", "MC", re.sub(r"^CC", "RSK", k))] = v
# Legend typos the parser misses: "DK39 ;Roluos", "RSk56 :Toul Sang Ke".
names.update({"DK39": "Roluos", "RSK56": "Toul Sang Ke"})
PREFIX = {"7 Makara": [], "Chamkarmon": ["CMN"], "Dangkor": ["DK"], "Doun Penh": ["DP"], "Meanchey": ["MC"],
          "Chbar Ampov": ["MC"], "Porsenchey": ["PC"], "Russey Keo": ["RSK"], "Chraoy Changvar": ["RSK"],
          "Sensok": ["SS"], "Toul Kork": ["TK"]}


def norm(s):
    s = re.sub(r"\b(phum|pum|phoum)\s?", "", s.lower()).replace("plove", "plov").replace("boeung", "boeng")
    return re.sub(r"[^a-z0-9]", "", s)


def key(code):
    m = re.match(r"([A-Z]+)(\d+)", code)
    return m.group(1), int(m.group(2))


out = []
for status in ("formal", "informal"):
    pts = json.load(open(f"{D}/tp_{status}.json"))
    rs = [r for r in rows if r["status"] == status]
    free = set(pts)
    pairs = []
    for i, r in enumerate(rs):
        for c in pts:
            if key(c)[0] in PREFIX[r["khan"]] and c in names:
                a, b = norm(r["name"]), norm(names[c])
                score = SequenceMatcher(None, a, b).ratio()
                if len(b) > 4 and (b in a or a in b):
                    score = max(score, 0.8)
                pairs.append((score, i, c))
    done = {}
    # Hand match: table "O' Andong, Chomreun Aphiwat" is map MC101 "Phum Ou Andong".
    for i, r in enumerate(rs):
        if r["name"].startswith("O' Andong") and "MC101" in free:
            done[i] = "MC101"; free.discard("MC101")
    for s, i, c in sorted(pairs, reverse=True):
        if s < 0.6 or i in done or c not in free:
            continue
        done[i] = c; free.discard(c)
    # Leftovers: unnamed codes take unmatched rows in table order, within the same prefix.
    for i, r in enumerate(rs):
        if i in done:
            continue
        cands = sorted((c for c in free if key(c)[0] in PREFIX[r["khan"]] and c not in names), key=lambda c: key(c)[1])
        if cands:
            done[i] = cands[0]; free.discard(cands[0])
    for i, r in enumerate(rs):
        c = done.get(i)
        out.append(dict(r, code=c, lat=pts[c]["lat"] if c else None, lon=pts[c]["lon"] if c else None,
                        map_name=names.get(c, "") if c else ""))
    print(status, len(rs), "rows", len(done), "placed; unplaced:", [r["name"] + "/" + r["khan"] for i, r in enumerate(rs) if i not in done],
          "free codes:", sorted(free), file=sys.stderr)
json.dump(out, open(f"{D}/threats_placed.json", "w"), indent=0)
for o in out:
    if o["code"] and o["map_name"] and SequenceMatcher(None, norm(o["name"]), norm(o["map_name"])).ratio() < 0.75:
        print("check", o["name"], "|", o["map_name"], o["code"], file=sys.stderr)
    if o["code"] and not o["map_name"]:
        print("by order", o["name"], o["khan"], o["code"], file=sys.stderr)
