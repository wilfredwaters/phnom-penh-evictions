# Phnom Penh Evictions

Animated map of evictions from Phnom Penh's informal settlements, 1990–2012,
the relocation sites families were sent to, and settlements under threat of
eviction by 2014. Lines run from each evicted settlement to its relocation
site, in the year of the eviction. Colors follow Wil's 2012 STT animations
(two 2012 videos, kept locally, not in this repo).

Open `index.html` in a browser. `index.html#2006` opens at 2006.

## Data

All from Sahmakum Teang Tnaut (STT):

- *Facts & Figures 23: Phnom Penh's history of displacement, 1990–2014*
  (Dec 2014): the eviction table (year, settlement, families, destination,
  source) and three maps of evicted settlements and relocation sites.
  https://data.opendevelopmentmekong.net/dataset/32c30dbb-6f70-4ad2-bac7-e456621da006
- *Resettling Phnom Penh: 54 and counting?* (F&F 21, Dec 2012): the 54
  relocation sites.
  https://data.opendevelopmentmekong.net/dataset/d4a7c0de-ff22-4552-9bd5-185b11105bca

`data/events.csv` transcribes the F&F 23 table, one row per entry. Yearly
totals match STT's chart (29,715 verified families). `origin` and `dest` are
the label numbers on STT's maps (V = verified eviction, U = unverified,
R = relocation site); `R28:85` gives the families sent to that site.

`data/threats.csv` is the *Facts & Figures 24* table (Dec 2014; 132
settlements, 12,133 families under threat, with year notified), placed on its
two maps by `tools/parse24.py`, `georef24.py` and `join24.py`; 126 placed.
https://data.opendevelopmentmekong.net/dataset/5d99d328-e39f-4143-bb5e-9f1f4ad223f9

`data/points_raw.json` holds the map points, georeferenced by
`tools/georef.py` from the PDF's UTM 48N grid ticks (accurate to a few
hundred meters).

## Build

    python3 tools/build.py      # data/ -> data.js

`tools/georef.py` needs the F&F 23 PDF's map pages as `pdftotext -bbox`
output (pages 12–14), plus numpy, scipy and pyproj.
