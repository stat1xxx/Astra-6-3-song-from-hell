import numpy as np, wave, json, sys
sys.argv = ['x']
import render as R
SR = 48000; T = R.T; N = int(SR * T); t = np.arange(N) / SR; rng = np.random.default_rng(13)
out = np.zeros(N)
def lp(x, k): ker = np.ones(k) / k; return np.convolve(x, ker, 'same')
def add(sig, st, g=1.0):
    i = int(st * SR); j = min(N, i + len(sig)); out[i:j] += sig[:j - i] * g
# dark drone
dr = sum(np.sin(2 * np.pi * f * t + p) * a for f, p, a in ((55, 0, 1), (82.4, 1, .6), (110, 2, .4), (58.3, .5, .3)))
out += dr * 0.05 * np.clip(t / 2, 0, 1) * np.clip((T - t) / 1.5, 0, 1) * (1 - 0.5 * ((t > R.P0) & (t < R.V0)))
out += lp(rng.standard_normal(N), 120) * 0.04
def bell(st, f=110, g=0.3, d=4.0):
    x = np.arange(int(SR * d)) / SR
    add(sum(np.sin(2 * np.pi * f * m * x) * np.exp(-x / (d / (1 + m))) * a for m, a in ((1, 1), (2.76, .5), (5.4, .25), (8.9, .1))), st, g)
def whoosh(st, d=1.2, g=0.25):
    x = np.arange(int(SR * d)) / SR; n = lp(rng.standard_normal(len(x)), 4); add(n * np.sin(np.pi * x / d) ** 2, st, g)
def tick(st, g=0.06, f=2400):
    x = np.arange(int(SR * 0.03)) / SR; add(np.sin(2 * np.pi * f * x) * np.exp(-x / 0.005), st, g)
bell(0.2, 82.4, 0.35, 5)
for k in (2.6, 5.2, 8.0): whoosh(k - 0.2, 1.6, 0.22)
bell(9.2, 220, 0.18, 2.5)
for k in range(len(R.NOTES)): tick(R.D0 + 1.4 + k * 0.07, 0.04, 2000 + 25 * k)
def pluck(f, dur):
    n = int(SR * (dur + 1.4)); p = int(SR / f); buf = rng.uniform(-1, 1, p); y = np.zeros(n)
    for i in range(n):
        y[i] = buf[i % p]; buf[i % p] = 0.994 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return y * np.exp(-np.arange(n) / (SR * 1.2))
def choir(f, dur):
    x = np.arange(int(SR * (dur + 0.25))) / SR; vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * x)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    s = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.15 * np.sin(4 * ph)
    env = np.clip(x / 0.06, 0, 1) * np.clip((dur + 0.25 - x) / 0.25, 0, 1)
    return s * env
for n in R.NOTES:
    f = 440 * 2 ** ((n['midi'] - 69) / 12); st = R.P0 + n['ts']
    add(pluck(f, n['dur']), st, 0.55)
    add(choir(f / 2, n['dur']), st, 0.10)
    add(choir(f, n['dur']), st, 0.05)
# frame drum on every dotted-quarter beat of the 6/8 song
def drum(st, g=0.5, f=70):
    x = np.arange(int(SR * 0.6)) / SR
    add(np.sin(2 * np.pi * (f * np.exp(-x * 6) + f * 0.6) * x) * np.exp(-x / 0.12) + lp(rng.standard_normal(len(x)), 6) * np.exp(-x / 0.03) * 0.3, st, g)
bt = 0.0
while bt < R.SONG - 0.1:
    drum(R.P0 + bt, 0.45 if int(round(bt / (3 * R.EIGHTH))) % 2 == 0 else 0.3); bt += 3 * R.EIGHTH
bell(R.V0 + 0.2, 55, 0.5, 5)
x = np.arange(int(SR * 3.5)) / SR
add(sum(np.sin(2 * np.pi * f * x) for f in (110, 130.8, 164.8)) * np.exp(-x / 1.5) * np.clip(x / 0.05, 0, 1), R.V0 + 1.9, 0.07)
ir_n = int(SR * 2.5); ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / (SR * 0.55)); ir[0] = 0
wet = np.fft.irfft(np.fft.rfft(out, 2 * N) * np.fft.rfft(ir, 2 * N))[:N]
out = out + wet / np.abs(wet).max() * np.abs(out).max() * 0.4
out = np.tanh(out * 1.3); out = out / np.abs(out).max() * 0.89
with wave.open('sound.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([out, out], 1) * 32767).astype('<i2').tobytes())
print('ok')
