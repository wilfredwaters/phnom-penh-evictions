"""Build data.js for the Phnom Penh evictions map.

Inputs (data/):
  points_raw.json  points georeferenced from STT Facts & Figures 23 maps
                   (tools/georef.py); keys = map label numbers
  events.csv       one row per FF23 table entry; origin = V#/U# map point,
                   dest = R# relocation site(s), "R28:85" gives a family count

  threats.csv      STT Facts & Figures 24 (Dec 2014) settlements under threat of
                   eviction, placed on its maps (tools/georef24.py, join24.py)

Output: data.js with SITES, EVENTS and THREATS for index.html.
"""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Labels 17 and 36 on FF23 p12 are not extractable text; their markers are the
# two unmatched ones, told apart by geography (Block Tanpa is north, in Doun
# Penh; Sambok Chap is south, on Tonle Bassac).
EXTRA_V = {"17": (11.56633, 104.92177), "36": (11.55136, 104.93501)}

# Relocation sites off STT's maps. R55: Monorom 1, the village built for evictees
# on the Mong Reththy oil palm plantation (Choeung Kor commune, Prey Nob, Preah
# Sihanouk; RSPO filing). Point = the plantation in OpenStreetMap, approximate.
# R56-R58: destinations FF23 names but STT's maps don't show, placed at the named
# landmark in OpenStreetMap (approximate): Wat Kob Srov on the Kob Srov dike road;
# Wat Chhouk Va pagoda (Kok Roka); Chaom Chao village (Por Senchey).
EXTRA_R = {"55": (10.83886, 103.78980), "56": (11.61901, 104.82134), "57": (11.58898, 104.81425),
           "58": (11.52814, 104.84319),
           # R59-R63: vaguer destinations, placed at the area or distance the record gives.
           "59": (11.5971, 104.8115),   # Aphiwat Thmey 2: beside Aphiwat Thmey I and III, Kork Roka
           "60": (11.5313, 104.9180),   # KKKHRDA site: placeholder 5 km south of Wat Phnom
           "61": (11.5120, 104.8580),   # Wat Moharmontrey's sites: placeholder 10 km south-west
           "62": (11.4687, 104.9451),   # plots in Kandal province: Ta Khmao, the provincial capital
           "63": (11.5058, 104.8914)}   # a plot in Dangkor: centre of Dangkor khan

# Every site outside STT's own maps is approximate.
APPROX = [f"R{n}" for n in EXTRA_R]

# Relocation site names, from the FF23 p14 legend (STT, Dec 2014).
R_NAMES = {
    1: "Mlop Por II", 2: "Phum Andong / Sambok Chap", 3: "Mlop Por", 4: "Anlong Kong Thmey",
    5: "Sampor / Chambok Thom", 6: "Kork Roka / Aphiwat Thmey III", 7: "Damnak Trayoeung / Borei Santepheap II",
    8: "Khmer Leu / Aphiwat Thmey I", 9: "Aphiwat Korb Srouv Thom", 10: "Kork Banhchhan",
    11: "Kraing Angkrang I", 12: "Kraing Angkrang II", 13: "Monivong AB",
    14: "Toul Pich / Aphiwat Thmey Prey Langor", 15: "Prey Moul / Aphiwat Thmey IV", 16: "Prey Sala",
    17: "Trapeang Anhchanh (Railway)", 18: "Samaki I", 19: "Samaki II", 20: "Samaki III", 21: "Samaki IV",
    22: "Samaki V", 23: "Samaki VI / Phum Veal", 24: "Svay Chek Thmey", 25: "Thrach Thom I / II",
    26: "Toul Rokar Koh / Prey Ti Tuy", 27: "Toul Sambo Chhas", 28: "Toul Sambo Thmey", 29: "Trapeang Krasang",
    30: "Aphiwat Meanchey (Veng Sreng)", 31: "Tnaut Chrom III", 32: "Tnaut Chrom IV", 33: "Prek Tal / Tnaut Chrom V",
    34: "Chivit Thmey", 35: "Samathor Naikdei Sangkhoem", 36: "Tang Khiev", 37: "Toul Sen Chey", 38: "Lor Kambor",
    39: "Chhoeun Loeun", 40: "Kork Kleang I", 41: "Kork Kleang II", 42: "Kork Kleang III", 43: "Kork Kleang Thmey",
    44: "Sen Sok / Anlong Kngan", 45: "Trapeang Reang Thmey", 46: "Koh Pich / Kroboa 1", 47: "Ponleu Pich / Kroboa 2",
    48: "Samrong Meanchey Thmey", 49: "Borei Keila (Phnom Bat)", 50: "Peap Nhonhum Nei Kuma Center",
    51: "GK Rafaela", 52: "Roung Damrei", 53: "Samrong Khang Lech", 54: "Chey Chhomnas",
    55: "Monorom 1, Mong Reththy plantation, Preah Sihanouk (approximate)",
    56: "Kob Srov dike site (approximate)", 57: "Wat Chuk Va plots (approximate)",
    58: "Chaom Chao, site not named (approximate)",
    59: "Aphiwat Thmey 2 (approximate)", 60: "KKKHRDA site (placeholder: only '5 km from the city' is known)",
    61: "Wat Moharmontrey evictees' sites (placeholder: only 'some 10 km from the city' is known)",
    62: "Plots in Kandal province (approximate: Ta Khmao)", 63: "Plot in Dangkor (approximate: khan centre)",
}


def points():
    """{'V1': (lat, lon), 'U1': ..., 'R1': ...} from the georeferenced maps."""
    raw = json.loads((DATA / "points_raw.json").read_text())
    pts = {}
    for prefix, key in (("V", "evicted_verified"), ("U", "evicted_unverified"), ("R", "relocation")):
        for n, p in raw[key].items():
            pts[f"{prefix}{n}"] = (p["lat"], p["lon"])
    for n, ll in EXTRA_V.items():
        pts[f"V{n}"] = ll
    for n, ll in EXTRA_R.items():
        pts[f"R{n}"] = ll
    return pts


def dests(cell, families):
    """'R18;R19;R20' -> equal split; 'R28:85;R49:135' -> given counts."""
    if not cell:
        return []
    parts = [p.split(":") for p in cell.split(";")]
    if all(len(p) == 2 for p in parts):
        return [[p[0], int(p[1])] for p in parts]
    share = round((families or 0) / len(parts))
    return [[p[0], share] for p in parts]


def main():
    pts = points()
    events, names = [], {}

    for r in csv.DictReader(open(DATA / "events.csv", newline="")):
        fam = int(r["families"]) if r["families"] else None
        d = dests(r["dest"], fam)
        for sid in [r["origin"]] + [x[0] for x in d]:
            if sid and sid not in pts:
                raise SystemExit(f"no point for {sid} ({r['settlement']})")

        if r["origin"]:
            names.setdefault(r["origin"], [r["settlement"], r["khan"]])
        events.append([int(r["year"]) if r["year"] else None, r["settlement"], r["khan"], fam,
                       r["origin"], d, r["dest_note"], r["source"], r["status"][0]])

    sites = {}
    for sid, (lat, lon) in pts.items():
        if sid[0] == "R":
            nm = [R_NAMES[int(sid[1:])], ""]
        else:
            nm = names.get(sid, ["", ""])
        sites[sid] = [lat, lon] + nm

    threats = []
    for r in csv.DictReader(open(DATA / "threats.csv", newline="")):
        if not r["lat"]:
            continue
        threats.append([float(r["lat"]), float(r["lon"]), r["name"], r["khan"], int(r["families"]),
                        int(r["notified"]) if r["notified"] else None, r["status"][0], r["notice"], r["reason"],
                        int(r["settled"])])

    js = ("// Generated by tools/build.py from STT Facts & Figures 23 (Dec 2014). Do not edit.\n"
          "// SITES: id -> [lat, lon, name, khan]. V = evicted (verified), U = evicted\n"
          "// (unverified), R = relocation site.\n"
          "// EVENTS: [year, settlement, khan, families, origin, [[dest, families]], note,\n"
          "//          source, status v|u]\n"
          f"var SITES = {json.dumps(sites, separators=(',', ':'))};\n"
          f"var EVENTS = {json.dumps(events, separators=(',', ':'), ensure_ascii=False)};\n"
          "// THREATS (F&F 24): [lat, lon, name, khan, families, year notified or null,\n"
          "//          f|i formal or informal threat, notice, reason, year settled]\n"
          f"var THREATS = {json.dumps(threats, separators=(',', ':'), ensure_ascii=False)};\n"
          f"var APPROX = {json.dumps(APPROX)};  // sites placed approximately\n")
    (ROOT / "data.js").write_text(js)

    placed = sum(1 for e in events if e[4] or e[5])
    print(f"{len(sites)} sites, {len(events)} events, {placed} with a map location, {len(threats)} threats")


if __name__ == "__main__":
    main()
