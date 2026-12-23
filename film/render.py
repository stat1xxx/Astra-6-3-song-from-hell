import sys, subprocess, math, json
import numpy as np, cv2, cairocffi as cairo
W, H, FPS, T = 1080, 1350, 30, 37.0
NF = int(T * FPS)
CY = (0.35, 0.85, 1.0); WHITE = (1, 1, 1); DIM = (0.6, 0.66, 0.74); GRN = (0.35, 1.0, 0.55); GOLD = (1, 0.8, 0.3); RED = (1, 0.38, 0.35)
MONO, SANS = 'JetBrains Mono', 'Chakra Petch'
def ss(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
# ---- image pyramid in giant-scan coordinates (39137 x 22279)
L0 = cv2.imread('L0.jpg'); S0 = L0.shape[1] / 39137; O0 = (0, 0)
L1 = cv2.imread('L1.jpg'); S1 = 0.25001916; O1 = (29000, 0)
L2 = cv2.imread('region.jpg'); S2 = 1.0; O2 = (29700, 11500)
# ---- the reading, mapped to giant coordinates
R = json.load(open('reading.json')); NOTES, STAVES = R['notes'], R['staves']
Minv = cv2.invertAffineTransform(cv2.getRotationMatrix2D((900, 900), 288, 1.0))
def det2g(x, y):
    u, v = x + 280 + 150, y + 250 + 300
    sx = Minv[0, 0] * u + Minv[0, 1] * v + Minv[0, 2]; sy = Minv[1, 0] * u + Minv[1, 1] * v + Minv[1, 2]
    return 29700 + 1600 + sx / 3, 11500 + 4450 + sy / 3
for n in NOTES: n['gx'], n['gy'] = det2g(n['x'], n['y'])
EIGHTH = 0.21
t0 = 0.0; pos = 0
for k, n in enumerate(NOTES):
    last = k == len(NOTES) - 1 or NOTES[k + 1]['line'] != n['line']
    if last:
        u = 3 - (pos % 3) if pos % 3 else 3          # finish the bar: phrase ends land on a dotted quarter
        u = max(u, 3) if k == len(NOTES) - 1 else u
    else:
        u = 2 if pos % 3 == 0 else 1                  # 6/8 lilt: long-short, long-short
    n['ts'] = t0; n['dur'] = EIGHTH * u; n['beat'] = (pos % 3 == 0); t0 += n['dur']; pos += u
    if k == len(NOTES) - 1: n['dur'] = EIGHTH * 6
SONG = t0
# staff line positions (det coords) for drawing
def staff_line(st, L, x):
    raw = L + st['med'] - 4
    return st['b'] * x + st['ph'] - raw * st['s'] / 2
# ---- camera keyframes: (time, cx, cy, zoom, rot_deg)
BUTT = det2g(560, 250)
WP = [(19568, 11140, math.log(1080 / 39137), 0.0),
      (34570, 11140, math.log(880 / 22279), 0.0),
      (32200, 15300, math.log(0.30), 0.0),
      (BUTT[0], BUTT[1], math.log(2.9), -72.0)]
Z0T, Z1T = 2.4, 10.8
def _cr(p0, p1, p2, p3, u):
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
def cam(t):
    u = ss(Z0T, Z1T, t)
    # spend time evenly in log-zoom so the dive never speeds up or stalls
    lz = WP[0][2] + (WP[-1][2] - WP[0][2]) * u
    zs = [w[2] for w in WP]; seg = max(0, min(2, int(np.searchsorted(zs, lz) - 1)))
    a, b = zs[seg], zs[seg + 1]; v = (lz - a) / (b - a) if b != a else 0
    P = [WP[max(0, seg - 1)], WP[seg], WP[seg + 1], WP[min(3, seg + 2)]]
    cx = _cr(*[p[0] for p in P], v); cy = _cr(*[p[1] for p in P], v)
    rot = -72.0 * ss(0.72, 1.0, u)
    z = math.exp(lz); hw, hh = 540 / z, 430 / z
    # keep the view inside the painting so it is never cut by the black border
    if hw < 39137 / 2: cx = min(max(cx, hw), 39137 - hw)
    if hh < 22279 / 2: cy = min(max(cy, hh), 22279 - hh)
    return (cx, cy, z, rot)
KEYS = [(0, 0, 0, 1080 / 39137, 0)]
AX, AY, MH = 540, 88 + 430, 860          # screen anchor and media height
def cam_matrix(c):
    cx, cy, z, rd = c; a = math.radians(rd)
    co, si = math.cos(a), math.sin(a)
    # cv2-style CCW rotation on screen
    return np.array([[z * co, z * si, AX - z * (co * cx + si * cy)], [-z * si, z * co, AY - z * (-si * cx + co * cy)]])
def to_screen(M, gx, gy): return M[0, 0] * gx + M[0, 1] * gy + M[0, 2], M[1, 0] * gx + M[1, 1] * gy + M[1, 2]
def _warp(src, S, O, M, z):
    A = M[:, :2] / S; bvec = M[:, :2] @ np.array(O) + M[:, 2]
    Mm = np.hstack([A, bvec[:, None]]).astype(np.float32)
    return cv2.warpAffine(src, Mm, (W, H), flags=cv2.INTER_AREA if z / S < 0.8 else cv2.INTER_CUBIC, borderValue=(8, 8, 10)), Mm
_MASKS = {}
def _mask(src, key):
    if key not in _MASKS:
        h, w = src.shape[:2]; m = np.zeros((h, w), np.float32); f = max(8, int(0.04 * min(h, w)))
        m[f:-f, f:-f] = 1; _MASKS[key] = cv2.GaussianBlur(m, (0, 0), f / 2)
    return _MASKS[key]
def media(t):
    c = cam(t); M = cam_matrix(c); z = c[2]
    img, _ = _warp(L0, S0, O0, M, z); img = img.astype(np.float32)
    for src, S, O, zmin, key in ((L1, S1, O1, 0.035, 1), (L2, S2, O2, 0.22, 2)):
        if z < zmin * 0.6: continue
        lay, Mm = _warp(src, S, O, M, z)
        m = cv2.warpAffine(_mask(src, key), Mm, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        m *= ss(zmin * 0.6, zmin, z)
        img = img * (1 - m[:, :, None]) + lay.astype(np.float32) * m[:, :, None]
    return np.clip(img, 0, 255).astype(np.uint8), M, c
D0, D1 = 10.8, 15.6            # decoding
P0 = 15.9                      # playback start
V0 = P0 + SONG + 0.6           # verdict

def compose(i):
    t = i / FPS
    img, M, c = media(t)
    if t > V0: img = (img * (1 - 0.78 * ss(V0, V0 + 0.6, t))).astype(np.uint8)
    frame = np.zeros((H, W, 4), np.uint8); frame[:, :, :3] = img; frame[:, :, 3] = 255
    surf = cairo.ImageSurface.create_for_data(memoryview(frame.reshape(-1)), cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    def T_(s, x, y, size, col=WHITE, a=1, font=MONO, bold=False, anchor='l', track=0.0):
        parts = []
        for k, seg in enumerate(s.split('✓')):
            if k: parts.append(('✓', 'DejaVu Sans'))
            if seg: parts.append((seg, font))
        def adv(tx_, f):
            cr.select_font_face(f, 0, 1 if bold else 0); cr.set_font_size(size); return cr.text_extents(tx_)[4] + track * size * len(tx_)
        wt = sum(adv(a_, f) for a_, f in parts); xc = x + {'l': 0, 'c': -wt / 2, 'r': -wt}[anchor]
        cr.set_source_rgba(*col, a)
        for tx_, f in parts:
            cr.select_font_face(f, 0, 1 if bold else 0); cr.set_font_size(size)
            for ch in (tx_ if track else [tx_]):
                cr.move_to(xc, y); cr.show_text(ch); xc += cr.text_extents(ch)[4] + (track * size if track else 0)
        return wt
    def cap(s, a, y=880, size=34):
        if a <= 0: return
        cr.select_font_face(SANS, 0, 1); cr.set_font_size(size); w = cr.text_extents(s)[4]
        cr.set_source_rgba(0, 0, 0, 0.62 * a); cr.rectangle(W / 2 - w / 2 - 24, y - size - 12, w + 48, size + 32); cr.fill()
        T_(s, W / 2, y, size, WHITE, a, font=SANS, bold=True, anchor='c')
    # header + bottom panel
    cr.set_source_rgba(0.02, 0.03, 0.05, 1); cr.rectangle(0, 0, W, 88); cr.fill()
    cr.set_source_rgba(*CY, 0.35); cr.set_line_width(1); cr.move_to(0, 87.5); cr.line_to(W, 87.5); cr.stroke()
    T_('ASTRA 6.3', 34, 56, 32, CY, font=SANS, bold=True, track=0.04)
    sec = 'SCANNING PAINTING' if t < D0 else 'READING NOTES' if t < P0 else 'PLAYING' if t < V0 else 'RESULT'
    T_(sec, 236, 54, 19, DIM, font=SANS, bold=True, track=0.12)
    T_('BOSCH · c. 1500', W - 34, 54, 15, DIM, font=SANS, bold=True, anchor='r', track=0.12)
    cr.set_source_rgba(0.03, 0.05, 0.08, 1); cr.rectangle(0, 88 + MH, W, H - 88 - MH); cr.fill()
    cr.set_source_rgba(*CY, 0.3); cr.move_to(0, 88 + MH + 0.5); cr.line_to(W, 88 + MH + 0.5); cr.stroke()
    # ---- intro captions & zoom HUD
    cap('Hidden in this 500-year-old painting is a song.', ss(0.3, 0.8, t) * (1 - ss(2.4, 2.8, t)), y=1060, size=30)
    if 2.4 < t < 5.4:
        a = ss(2.6, 3.0, t) * (1 - ss(5.0, 5.4, t)); T_('PANEL 3 · HELL', 60, 1040, 24, CY, a, font=SANS, bold=True, track=0.12)
    cap('Under the harp, a sinner has music on his skin.', ss(5.6, 6.0, t) * (1 - ss(8.6, 9.0, t)), y=1060, size=30)
    if 3.0 < t < D0:
        z = c[2]; T_(f'ZOOM ×{z / (1080 / 39137):,.0f}', W - 60, 1200, 26, GOLD, ss(3.0, 3.4, t), anchor='r', bold=True)
    if 9.2 < t < D0 + 0.5:
        bx, by = to_screen(M, *BUTT); a = ss(9.2, 9.6, t) * (1 - ss(D0, D0 + 0.5, t)); s_ = 330
        cr.set_source_rgba(*CY, a); cr.set_line_width(3)
        for ox, oy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            px, py = bx + ox * s_, by + oy * s_ * 0.8
            cr.move_to(px, py - oy * 34); cr.line_to(px, py); cr.line_to(px - ox * 34, py); cr.stroke()
        T_('MUSICAL NOTATION DETECTED', bx - s_, by - s_ * 0.8 - 14, 18, CY, a, font=SANS, bold=True, track=0.1)
    # ---- decoding: staff lines + heads
    if t >= D0 and t < V0 + 0.6:
        la = ss(D0, D0 + 0.8, t) * (1 - ss(V0, V0 + 0.5, t))
        cr.save(); cr.rectangle(0, 88, W, MH); cr.clip()
        for k, st in enumerate(STAVES):
            ka = la * ss(D0 + k * 0.4, D0 + 0.5 + k * 0.4, t)
            if ka <= 0: continue
            for L in (0, 2, 4, 6, 8):
                cr.set_source_rgba(*(GOLD if L == 2 else CY), 0.75 * ka); cr.set_line_width(2.2 if L == 2 else 1.4)
                for j, x in enumerate(np.linspace(st['x0'] - 40, st['x1'] + 40, 24)):
                    sx, sy = to_screen(M, *det2g(x, staff_line(st, L, x)))
                    (cr.move_to if j == 0 else cr.line_to)(sx, sy)
                cr.stroke()
            if ka > 0.5:
                sx, sy = to_screen(M, *det2g(st['x0'] - 60, staff_line(st, 2, st['x0'] - 60)))
                T_('C', sx - 26, sy + 8, 22, GOLD, ka, font=SANS, bold=True)
        tp = t - P0
        for k, n in enumerate(NOTES):
            appear = D0 + 1.4 + k * 0.07
            if t < appear: continue
            sx, sy = to_screen(M, n['gx'], n['gy'])
            on = 0 <= tp - n['ts'] < n['dur']
            r_ = 15 + (8 * (1 - ss(0, 0.25, tp - n['ts'])) if on else 0)
            cr.set_source_rgba(*(GOLD if on else CY), la); cr.set_line_width(3 if on else 2); cr.arc(sx, sy, r_, 0, 6.3); cr.stroke()
            if on or (t < P0):
                T_(n['pitch'], sx + 20, sy - 14, 18, GOLD if on else CY, la * (1 if on else 0.85), bold=True)
        cr.restore()
        if t < P0:
            cap('Astra rebuilds the staff and reads every note.', ss(D0 + 0.3, D0 + 0.7, t) * (1 - ss(P0 - 0.5, P0 - 0.1, t)), y=900, size=30)
    # ---- bottom notation strip
    if t >= D0 + 1.2 and t < V0 + 0.6:
        a = ss(D0 + 1.2, D0 + 1.8, t) * (1 - ss(V0, V0 + 0.5, t))
        y0 = 1180; gap = 14; x0, x1 = 60, 1020
        if t >= P0: pass
        T_('AS READ BY ASTRA', 60, 1000, 16, DIM, a, font=SANS, bold=True, track=0.12)
        T_(f'{len(NOTES)} NOTES · {len(STAVES)} LINES · C ON THE 2ND LINE', W - 60, 1000, 16, DIM, a, font=SANS, bold=True, anchor='r', track=0.08)
        for L in range(5):
            cr.set_source_rgba(1, 1, 1, 0.35 * a); cr.set_line_width(1.2); yy = y0 - L * gap * 2
            cr.move_to(x0, yy); cr.line_to(x1, yy); cr.stroke()
        tp = t - P0
        # scroll: playhead at 35% of width
        px_per_s = 150; ph = x0 + (x1 - x0) * 0.35
        off = max(0.0, tp) if t >= P0 else 0.0
        for k, n in enumerate(NOTES):
            appear = D0 + 1.4 + k * 0.07
            if t < appear: continue
            xx = ph + (n['ts'] - off) * px_per_s if t >= P0 else x0 + 30 + k * ((x1 - x0 - 60) / len(NOTES))
            if xx < x0 - 10 or xx > x1 + 10: continue
            lv = ['A3', 'B3', 'C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5', 'D5'].index(n['pitch'])
            yy = y0 - lv * gap
            on = t >= P0 and 0 <= tp - n['ts'] < n['dur']
            col = GOLD if on else (CY if t >= P0 and tp > n['ts'] else WHITE)
            cr.set_source_rgba(*col, a); cr.save(); cr.translate(xx, yy); cr.scale(1.35, 1); cr.arc(0, 0, 7, 0, 6.3); cr.restore(); cr.fill()
            cr.set_line_width(2); cr.move_to(xx + 9, yy); cr.line_to(xx + 9, yy - 44); cr.stroke()
            if lv == 0: cr.set_source_rgba(1, 1, 1, 0.35 * a); cr.move_to(xx - 16, yy); cr.line_to(xx + 16, yy); cr.stroke()
        if t >= P0:
            cr.set_source_rgba(*GOLD, a * 0.9); cr.set_line_width(2); cr.move_to(ph, y0 - 150); cr.line_to(ph, y0 + 40); cr.stroke()
            cur = next((n for n in NOTES if 0 <= tp - n['ts'] < n['dur']), None)
            T_(f'NOTE {sum(1 for n in NOTES if n["ts"] <= tp):2d} / {len(NOTES)}', 60, 1300, 20, CY, a, bold=True)
            if cur: T_(cur['pitch'], W - 60, 1300, 30, GOLD, a, bold=True, anchor='r')
    # ---- verdict
    if t >= V0:
        va = ss(V0 + 0.2, V0 + 0.8, t)
        T_('THE SONG FROM HELL', W / 2, 380, 66, WHITE, va, font=SANS, bold=True, anchor='c', track=0.03)
        T_('Painted on a sinner, c. 1500. Never decoded for sure.', W / 2, 450, 26, DIM, va, font=SANS, anchor='c')
        rows = [('NOTES FOUND', f'{len(NOTES)}'), ('LINES OF MUSIC', str(len(STAVES))), ('KEY', 'C on the 2nd line')]
        for k, (h, s) in enumerate(rows):
            ra = ss(V0 + 0.8 + k * 0.3, V0 + 1.2 + k * 0.3, t)
            T_(h, 250, 560 + k * 70, 22, CY, ra, font=SANS, bold=True, track=0.12)
            T_(s, 830, 560 + k * 70, 26, GOLD, ra, bold=True, anchor='r')
        fa = ss(V0 + 1.9, V0 + 2.5, t)
        T_('This is Astra’s reading.', W / 2, 850, 46, GOLD, fa, font=SANS, bold=True, anchor='c')
        T_('Hieronymus Bosch, The Garden of Earthly Delights · Museo del Prado · public domain', W / 2, 1310, 14, DIM, fa, anchor='c')
    surf.flush()
    return frame[:, :, :3].copy()

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for v in sys.argv[2:]: cv2.imwrite(f'st_{v}.jpg', compose(int(float(v) * FPS)))
        print('song', SONG, 'V0', V0)
    else:
        a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, NF)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', sys.argv[1]], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(compose(i).tobytes())
        p.stdin.close(); p.wait()
