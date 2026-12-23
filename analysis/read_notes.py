"""Step 2: Astra's reading. Keep the real note heads, sort them into lines of music, fit a sloped staff to each line
so the heads fall on lines and spaces, and read the pitch with C on the second line (bottom line = A3)."""
import json, numpy as np
pts = json.load(open('pts.json'))
H = [(x - 280, y - 250, a) for x, y, a in pts if a > 900 and 120 <= x - 280 <= 940 and -200 <= y - 250 <= 520]
# heads in the crowded lower-right cluster, picked out separately (they merge into each other in the paint)
_P = [(135,140),(165,100),(228,165),(300,160),(315,132),(395,140),(430,125),(397,255),(455,282),(490,233),(590,180),(625,205),(588,232),(645,255),(712,207),(737,182),(715,265),(625,320),(473,328),(793,184)]
H += [(x / 1.6 + 250, y / 1.6 + 360, 1000) for x, y in _P]
SL = 0.22
groups = [[], [], [], [], [], []]
for p in H:
    yp = p[1] - SL * p[0]
    groups[0 if yp < -200 else 1 if yp < -60 else 2 if yp < 100 else 3 if yp < 250 else 4 if yp < 400 else 5].append(p)
NAMES = ['A3', 'B3', 'C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5', 'D5']
MIDI = [57, 59, 60, 62, 64, 65, 67, 69, 71, 72, 74]
res = []; STAFF = []
for gi, st in enumerate(groups):
    st = sorted(st, key=lambda p: p[0]); X = np.array([p[0] for p in st], float); Y = np.array([p[1] for p in st], float)
    best = None
    for s in (28.5,):
        half = s / 2
        for b in (0.265,):
            r = Y - b * X
            ph = np.angle(np.exp(2j * np.pi * r / half).mean()) / (2 * np.pi) * half
            q = (r - ph) / half; e = np.mean((q - np.round(q)) ** 2)
            if best is None or e < best[0]: best = (e, s, b, ph)
    e, s, b, ph = best
    lev = -np.round((Y - b * X - ph) / (s / 2)).astype(int)
    med = int(np.round(np.median(lev))); lev = lev - med + 4          # centre the line on the middle staff line (E4)
    STAFF.append(dict(line=gi + 1, s=float(s), b=float(b), ph=float(ph), med=med, x0=float(X.min()), x1=float(X.max())))
    lev = np.clip(lev, 0, len(NAMES) - 1)
    for x, y, l in zip(X, Y, lev):
        res.append(dict(line=gi + 1, x=float(x), y=float(y), level=int(l), pitch=NAMES[l], midi=MIDI[l]))
    print(f'line {gi + 1}: {len(st)} notes, spacing {s:.1f}px, slope {b:.3f}, fit error {e:.4f}  ->', ' '.join(NAMES[l] for l in lev))
json.dump(dict(notes=res, staves=STAFF), open('reading.json', 'w'), indent=1)
