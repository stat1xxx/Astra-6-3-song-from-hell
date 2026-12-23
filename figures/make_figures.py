"""Figures from the reading. Needs ../analysis/upright.png and region.jpg from find_heads.py (or the copies in media/)."""
import os, csv, json, numpy as np, cv2, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
R = json.load(open(os.path.join(ROOT, 'analysis', 'reading.json')))
LC = ['#d0342c', '#e08a00', '#2e8b57', '#0a8fb0', '#6a3db8', '#b03a7e']
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'figure.dpi': 150})
# 1. where it is
pan = cv2.cvtColor(cv2.imread(os.path.join(ROOT, 'media', 'hell-panel.jpg')), cv2.COLOR_BGR2RGB)
fig, ax = plt.subplots(figsize=(4, 9)); ax.imshow(pan); ax.axis('off')
sx = pan.shape[1] / 9160; bx, by = (31530 - 29977) * sx, 16210 * sx
ax.add_patch(plt.Rectangle((bx - 60 * sx * 10, by - 60 * sx * 10), 1200 * sx, 1200 * sx, fill=False, ec='#00c8ff', lw=2))
ax.set_title('Hell panel · the music is in the box', fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(HERE, '01-where.png')); plt.close(fig)
# 2. heads and fitted staves on the skin
up = cv2.cvtColor(cv2.imread(os.path.join(ROOT, 'media', 'skin-upright.jpg')), cv2.COLOR_BGR2RGB)[50:1000, 280:1320]
fig, ax = plt.subplots(figsize=(9, 6.6)); ax.imshow(up); ax.axis('off')
for st in R['staves']:
    c = LC[st['line'] - 1]
    for L in (0, 2, 4, 6, 8):
        xs = np.linspace(st['x0'] - 40, st['x1'] + 40, 30); raw = L + st['med'] - 4
        ax.plot(xs, 200 + st['b'] * xs + st['ph'] - raw * st['s'] / 2, color=c, lw=2.2 if L == 2 else 0.9, alpha=0.8)
for n in R['notes']:
    ax.add_patch(plt.Circle((n['x'], 200 + n['y']), 11, fill=False, ec=LC[n['line'] - 1], lw=1.8))
ax.set_title('49 note heads, 6 lines of music, fitted staves (thick line = C)', fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(HERE, '02-staves-on-skin.png')); plt.close(fig)
# 3. melody
rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'notes.csv'))))
order = ['B3', 'C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4']
fig, ax = plt.subplots(figsize=(11, 3.6))
for r in rows:
    s, d = float(r['start_s']), float(r['length_eighths']) * 0.21
    ax.add_patch(plt.Rectangle((s, order.index(r['pitch']) - 0.35), d - 0.03, 0.7, color=LC[int(r['line']) - 1]))
ax.set_yticks(range(len(order)), order); ax.set_xlim(0, 17.5); ax.set_ylim(-0.8, 7.8); ax.set_xlabel('seconds (6/8, eighth = 0.21 s)')
ax.grid(axis='x', color='#ddd'); ax.spines[['top', 'right']].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(HERE, '03-melody.png')); plt.close(fig)
print('ok')
