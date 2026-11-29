"""Parse STT F&F 24 settlement tables (pdftotext -layout, pages 3-8) to JSON rows."""
import json, re, sys

REASONS = ["Building construction", "Existing road", "Canal improvement", "New bridge/road", "City beautification",
           "Green space", "River bank", "Lake filling", "City (public)", "Other/Unclear", "Other, Road", "Other"]
REASON_FULL = {"Existing road": "Existing road extension/widening", "New bridge/road": "New bridge/road construction",
               "Green space": "Green space improvement", "River bank": "River bank improvement",
               "City (public)": "City (public) development", "Other, Road": "Other, road improvement"}
NOTICES = [("formal written", "Formal written notice"), ("Verbal eviction", "Verbal eviction notice"),
           ("Verbal relocation", "Verbal relocation proposal"), ("Through", "Rumor or hearsay"),
           ("Formal meeting", "Formal meeting"), ("Other", "Other")]
KHANS = ["7 Makara", "Chamkarmon", "Dangkor", "Doun Penh", "Meanchey", "Chbar Ampov", "Porsenchey", "Russey Keo",
         "Chraoy Changvar", "Sensok", "Saensokh", "Toul Kork", "Toul kork"]
ROW = re.compile(r"^\s?(\S.*?)\s{2,}(\d{4})\s{2,}(\d+)\s{2,}(.*)$")

lines = open(sys.argv[1]).read().splitlines()
rows, status = [], "informal"
for ln in lines:
    if "Formal ToE by Khan" in ln:
        status = "formal"
    if "Source acknowledgements" in ln:
        break
    m = ROW.match(ln)
    if m and not re.match(r"\s*\d+ settlements?", ln):
        rows.append(dict(name=m.group(1).strip(), settled=int(m.group(2)), families=int(m.group(3)),
                         rest=m.group(4), status=status))
        continue
    if not rows or not ln.strip() or re.search(r"settlements?\s+[\d,]+\s*$", ln):
        continue
    first = re.match(r"^\s?(\S.*?)(\s{2,}|$)", ln)
    if first and ln[:2].strip() and not ln.strip().startswith(("Name", "settled", "families", "Comprehensive")):
        rows[-1]["name"] += " " + first.group(1).strip()
        rows[-1]["rest"] += " " + ln[len(first.group(0)):]
    else:
        rows[-1]["rest"] += " " + ln.strip()

out = []
for r in rows:
    rest = re.sub(r"\s+", " ", r["rest"])
    yr = re.search(r"\b(19\d\d|20[01]\d|N/A|Unclear|Details)\b", rest)
    reason = next((REASON_FULL.get(x, x) for x in REASONS if x in rest), "")
    notice = next((v for k, v in NOTICES if k in rest), "")
    name = re.sub(r"\s+", " ", r["name"]).replace(" ,", ",")
    khan = next((k for k in KHANS if name.endswith(k)), "")
    name = name[: -len(khan)].rstrip(", ") if khan else name
    khan = {"Saensokh": "Sensok", "Toul kork": "Toul Kork"}.get(khan, khan)
    out.append(dict(name=name, khan=khan, settled=r["settled"], families=r["families"], status=r["status"],
                    notified=int(yr.group(1)) if yr and yr.group(1).isdigit() else None, notice=notice, reason=reason))
json.dump(out, sys.stdout, indent=0)
print(f"{len(out)} rows, formal {sum(o['status']=='formal' for o in out)}, families {sum(o['families'] for o in out)}, "
      f"no khan {[o['name'] for o in out if not o['khan']]}", file=sys.stderr)
