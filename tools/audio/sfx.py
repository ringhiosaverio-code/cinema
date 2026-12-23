"""SFX – every noise of the series is synthesised here. fx(id, dur, rate, seed, voices) returns a stereo (or mono) sound; dur is used by the sounds that last."""
from dsp import *

G = {}
def sound(gain=0.0):
    """registers a sound with its natural level (dB of its peak)"""
    def w(f): G[f.__name__.strip('_')] = (f, gain); return f
    return w


# ---- bodies
def thump(f0=95, f1=48, d=0.22, click=0.25, seed=0):
    y = tone(d, curve(d, [(0, f0), (d * 0.5, f1), (d, f1 * 0.9)]), d * 0.9); c = bp(noise(0.03, seed), 900, 4200) * np.exp(-tt(0.03) * 160); y[:len(c)] += norm(c) * click; return y
def tick(f=2600, d=0.02, seed=0): return norm(bp(noise(d, seed), f * 0.6, f * 1.7) * np.exp(-tt(d) * 6 / d))
def pings(d, count, lo, hi, dec, seed, dens=1.6):
    """shower of glass: many small resonances, denser at the start"""
    g = rng(seed); out = np.zeros((n(d + 1), 2))
    for _ in range(count):
        f = lo * (hi / lo) ** g.random(); q = dec * (0.4 + g.random()); y = tone(q, f, q) + 0.5 * tone(q, f * 2.71, q * 0.5); put(out, stereo(y, g.uniform(-0.8, 0.8)), d * g.random() ** dens, g.random() ** 1.5 * 0.5)
    return out
def metal(d, base, parts, seed=0, beat=0.7):
    g = rng(seed); y = np.zeros(n(d))
    for i, r in enumerate(parts): f = base * r; q = d * (0.9 if i < 3 else 0.5) * (0.6 + 0.4 * g.random()); y += (tone(d, f, q) + 0.6 * tone(d, f + beat * (0.5 + g.random()), q)) / (1 + 0.35 * i)
    return y
def steps(d, gap, heavy=0.6, seed=0, bright=1.0):
    g = rng(seed); out = np.zeros((n(d + 0.3), 2)); t = 0.02; i = 0
    while t < d: v = 0.75 + 0.35 * g.random(); y = thump(120 * (1 + 0.1 * g.random()), 62, 0.13, 0, seed + i) * heavy; s = bp(noise(0.075, seed + i * 3), 700, 4200 * bright) * np.exp(-tt(0.075) * 58); y[:len(s)] += norm(s) * 0.55; put(out, stereo(y, 0.18 * (-1) ** i), t, v); t += gap * (0.96 + 0.08 * g.random()); i += 1
    return out


# ---- movement
@sound(-15)
def run(d=1.5, rate=1, seed=0, vo=None): return steps(d, 0.262 / rate, 0.55, seed)
@sound(-10)
def step(d=0, rate=1, seed=0, vo=None): y = np.zeros((n(1.3), 2)); put(y, thump(78, 38, 0.5, 0.35, seed), 0.02); put(y, hp(noise(0.3, seed) * np.exp(-tt(0.3) * 14), 1200) * 0.12, 0.03); return y
@sound(-11)
def whoosh(d=0.5, rate=1, seed=0, vo=None): d = 0.52 / rate; y = swept(d, curve(d, [(0, 320), (d * 0.45, 1900), (d, 420)], True), 0.7, seed) * bell(d, 0.45, 1.6); p = np.linspace(-0.6, 0.6, len(y)); a = (p + 1) * np.pi / 4; return np.stack([y * np.cos(a), y * np.sin(a)], 1)
@sound(-12)
def swing(d=0, rate=1, seed=0, vo=None): d = 0.3 / rate; y = swept(d, curve(d, [(0, 700), (d * 0.5, 4200), (d, 1300)], True), 0.45, seed) * bell(d, 0.55, 2.2); return y + 0.35 * tone(d, 2900) * bell(d, 0.6, 4)
@sound(-14)
def jump(d=0, rate=1, seed=0, vo=None): y = np.zeros(n(0.45)); a = swept(0.3, curve(0.3, [(0, 500), (0.3, 1700)], True), 0.6, seed) * bell(0.3, 0.3); y[:len(a)] += a; s = thump(130, 70, 0.1, 0.5, seed); y[:len(s)] += s * 0.5; return y
@sound(-9)
def land(d=0, rate=1, seed=0, vo=None): y = np.zeros((n(0.9), 2)); put(y, thump(110 * rate, 44, 0.32, 0.5, seed), 0); put(y, lp(noise(0.2, seed) * np.exp(-tt(0.2) * 26), 2600) * 0.16, 0); put(y, pings(0.35, 10, 1800, 5200, 0.05, seed) * 0.12, 0.05); return y
@sound(-9)
def grab(d=0, rate=1, seed=0, vo=None): y = np.zeros(n(0.4)); s = bp(noise(0.09, seed), 500, 3600) * np.exp(-tt(0.09) * 60); y[:len(s)] += norm(s); q = thump(150, 80, 0.12, 0, seed); y[n(0.004):n(0.004) + len(q)] += q * 0.7; c = swept(0.22, curve(0.22, [(0, 900), (0.22, 400)], True), 0.7, seed + 1) * bell(0.22, 0.2); y[n(0.05):n(0.05) + len(c)] += c * 0.35; return y
@sound(-16)
def cloth(d=0, rate=1, seed=0, vo=None): return swept(0.6, curve(0.6, [(0, 500), (0.25, 1100), (0.6, 380)], True), 0.8, seed) * bell(0.6, 0.35, 1.4)
@sound(-10)
def flap(d=1.2, rate=1, seed=0, vo=None):
    out = np.zeros((n(d + 0.4), 2)); t = 0; i = 0
    while t < d: a = lp(noise(0.2, seed + i), 900) * bell(0.2, 0.3, 1.5); put(out, stereo(norm(a), 0.2 * (-1) ** i), t); put(out, tick(3400, 0.018, i) * 0.16, t + 0.012); put(out, tick(2300, 0.02, i + 9) * 0.12, t + 0.1); t += 0.205; i += 1
    return out
@sound(-9)
def swoop(d=0, rate=1, seed=0, vo=None): d = 0.95; f = curve(d, [(0, 300), (0.4, 1500), (0.5, 1250), (d, 260)], True); y = swept(d, f, 0.65, seed) * bell(d, 0.45, 1.8); p = np.interp(tt(d), [0, 0.3, 0.6, d], [-0.9, -0.5, 0.5, 0.9]); a = (p + 1) * np.pi / 4; return np.stack([y * np.cos(a), y * np.sin(a)], 1)
@sound(-12)
def fall(d=1.3, rate=1, seed=0, vo=None): d = max(d, 0.6); return swept(d, curve(d, [(0, 1500), (d, 380)], True), 0.5, seed) * np.interp(tt(d), [0, 0.1, d * 0.9, d], [0, 0.5, 1, 0]) + 0.16 * tone(d, curve(d, [(0, 1250), (d, 420)], True)) * np.interp(tt(d), [0, 0.1, d], [0, 1, 0])
@sound(-7)
def snap(d=0, rate=1, seed=0, vo=None):
    y = np.zeros((n(1.2), 2)); c = hp(noise(0.05, seed) * np.exp(-tt(0.05) * 150), 1500); put(y, norm(c), 0); N = n(1 / 92); buf = rng(seed).uniform(-1, 1, N); s = np.empty(n(0.9)); 
    for i in range(0, len(s), N): m = min(N, len(s) - i); s[i:i + m] = buf[:m]; buf = 0.5 * (buf + np.roll(buf, 1)) * 0.985
    put(y, s * 0.55, 0.004); put(y, swept(0.3, curve(0.3, [(0, 5200), (0.3, 900)], True), 0.5, seed) * bell(0.3, 0.1) * 0.5, 0.02); return y
@sound(-9)
def chain(d=0.9, rate=1, seed=0, vo=None):
    g = rng(seed + 5); out = np.zeros((n(d + 0.5), 2)); t = 0
    while t < d: put(out, stereo(metal(0.22, 1300 + 1500 * g.random(), (1, 1.52, 2.31, 3.7), seed + int(t * 100), 4), g.uniform(-0.4, 0.4)), t, 0.25 + 0.5 * g.random()); t += 0.03 + 0.07 * g.random()
    return out


# ---- blows and stone
CLANG = (1, 1.48, 2.21, 2.94, 3.87, 5.13, 6.9, 8.6)
@sound(-6)
def clang(d=0, rate=1, seed=0, vo=None): y = np.zeros((n(1.6), 2)); put(y, norm(metal(1.5, 286 * rate, CLANG, seed, 2.4)), 0, 0.8); put(y, thump(170, 70, 0.16, 0.9, seed), 0, 0.7); put(y, tick(5200, 0.03, seed), 0, 0.5); return y
@sound(-5)
def shatter(d=0, rate=1, seed=0, vo=None): y = np.zeros((n(2.4), 2)); put(y, norm(hp(noise(0.35, seed) * np.exp(-tt(0.35) * 17), 2300)), 0, 0.55); put(y, thump(140 * rate, 50, 0.3, 0.6, seed), 0, 0.7); p = pings(1.1, 95, 1900 * rate, 9000 * rate, 0.16, seed, 2.3); put(y, p / np.abs(p).max(), 0.01, 0.8); return y
@sound(-4)
def boom(d=0, rate=1, seed=0, vo=None): y = np.zeros((n(3.2), 2)); f = curve(2.8, [(0, 74), (0.18, 46), (2.8, 31)]); put(y, np.tanh(1.8 * tone(2.8, f, 2.5)), 0, 0.85); put(y, norm(lp(noise(1.2, seed) * np.exp(-tt(1.2) * 5.5), 420)), 0, 0.5); put(y, tick(1900, 0.05, seed), 0, 0.3); return y
@sound(-5)
def title(d=0, rate=1, seed=0, vo=None): y = np.zeros((n(3.4), 2)); put(y, boom(seed=seed), 0, 0.8); put(y, norm(metal(3.2, 440, (1, 2.0, 2.76, 5.4, 8.93), 3, 0.8)), 0, 0.24); put(y, norm(hp(noise(2.2, 8) * np.exp(-tt(2.2) * 2.2), 4500)), 0, 0.2); return y
@sound(-6)
def thunder(d=0, rate=1, seed=0, vo=None): d = 2.8; g = rng(seed); a = np.interp(tt(d), np.linspace(0, d, 15), g.uniform(0.25, 1, 15)) * np.exp(-tt(d) * 1.1); y = np.zeros((n(d + 0.1), 2)); put(y, norm(lp(noise(d, seed), 210) * a), 0, 0.95); put(y, norm(bp(noise(0.5, seed + 1), 600, 5200) * np.exp(-tt(0.5) * 11)), 0, 0.5); put(y, norm(pings(0.8, 40, 1500, 6000, 0.2, 4)), 0.03, 0.18); return y
@sound(-8)
def mask(d=0, rate=1, seed=0, vo=None): y = np.zeros((n(1.8), 2)); put(y, tick(2600, 0.025, 1), 0, 0.6); put(y, norm(metal(0.9, 190, CLANG, 2, 1.6)), 0.09, 0.65); put(y, thump(120, 46, 0.4, 0.5, 2), 0.09, 0.8); return y
@sound(-8)
def knock(d=0, rate=1, seed=0, vo=None):
    y = np.zeros(n(0.7)); k = tone(0.16, curve(0.16, [(0, 210), (0.16, 165)]), 0.13) + 0.5 * tone(0.16, 402, 0.07) + 0.25 * norm(bp(noise(0.16, 3), 300, 1500) * np.exp(-tt(0.16) * 55))
    for t, v in ((0, 1), (0.17, 0.85)): i = n(t); y[i:i + len(k)] += k * v
    return y
@sound(-10)
def door(d=0, rate=1, seed=0, vo=None):
    y = np.zeros((n(1.6), 2)); put(y, tick(1900, 0.03, 1), 0, 0.5); put(y, tick(1400, 0.03, 2), 0.07, 0.4); f = curve(0.7, [(0, 260), (0.3, 420), (0.7, 300)]); c = np.sign(tone(0.7, f)) * (0.5 + 0.5 * np.sign(tone(0.7, 37))); put(y, norm(bp(c, 500, 2400)) * bell(0.7, 0.5), 0.1, 0.1); put(y, thump(105, 50, 0.35, 0.3, 4), 0.86, 0.8); return y
@sound(-13)
def glassstep(d=2.2, rate=1, seed=0, vo=None):
    out = np.zeros((n(d + 0.6), 2)); t = 0; i = 0
    while t < d: put(out, tick(2900, 0.03, i), t, 0.8); put(out, thump(190, 120, 0.06, 0, i), t, 0.5); p = pings(0.12, 9, 3000, 9000, 0.05, i); put(out, p / np.abs(p).max(), t + 0.01, 0.45); t += 0.46; i += 1
    return out


# ---- notes and memories
@sound(-13)
def ting(d=0, rate=1, seed=0, vo=None): return tone(1.3, 2637 * rate, 1.1) + 0.6 * tone(1.3, 3951 * rate, 0.8) + 0.4 * tone(1.3, 5274.6 * rate, 0.5)
@sound(-11)
def fork(d=3.4, rate=1, seed=0, vo=None):
    f = 440 * rate; t = tt(3.4); y = np.zeros((n(3.4), 2))
    for c, o in ((0, 0.35), (1, -0.35)): y[:, c] = np.sin(2 * np.pi * (f + o) * t) * np.exp(-t * 1.05) * (1 + 0.06 * np.sin(2 * np.pi * 4.4 * t)) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 2.4) + 0.4 * np.sin(2 * np.pi * 6.27 * f * t) * np.exp(-t * 11)
    put(y, tick(4200, 0.012, 1), 0, 0.25); return fade(y, 0.001, 0.4)
@sound(-3)
def bigfork(d=0, rate=1, seed=0, vo=None):
    y = np.zeros((n(8), 2)); t = tt(8)
    for f, a, k in ((55, 0.7, 0.7), (110, 0.8, 0.45), (220, 0.6, 0.4), (440, 0.5, 0.42), (880, 0.2, 0.7), (1379, 0.16, 1.6), (2758, 0.1, 3)):
        for c, o in ((0, 0.3), (1, -0.3)): y[:, c] += a * np.sin(2 * np.pi * (f + o) * t) * np.exp(-t * k)
    put(y, boom(seed=2), 0, 1.1); put(y, tick(3000, 0.03, 2), 0, 0.6); return fade(y, 0.001, 1.5)
@sound(-15)
def memory(d=0, rate=1, seed=0, vo=None):
    d = 2.6; out = np.zeros((n(d + 1), 2)); g = rng(seed + 2)
    for f in (698.5, 880, 1046.5, 1318.5, 1568): e = np.interp(tt(d), [0, 0.5 + 0.5 * g.random(), d], [0, 1, 0]); put(out, stereo(tone(d, f * rate * (1 + 0.002 * g.standard_normal())) * e * (1 + 0.3 * tone(d, 5 + g.random())), g.uniform(-0.7, 0.7)), 0, 0.2)
    p = pings(1.8, 30, 2093, 6272, 0.3, seed, 1.0); put(out, p / np.abs(p).max(), 0.1, 0.28); return out
@sound(-11)
def drain(d=0, rate=1, seed=0, vo=None):
    d = 1.7; e = np.interp(tt(d), [0, d * 0.8, d], [0.05, 1, 0]) ** 1.5; y = np.zeros((n(d + 0.1), 2))
    for i, f in enumerate((1318, 1046, 880, 659)): put(y, stereo(tone(d, curve(d, [(0, f), (d * 0.5, f * 0.94), (d, f * 0.5)], True)) * e, 0.6 * (-1) ** i), 0, 0.24)
    put(y, swept(d, curve(d, [(0, 3000), (d, 350)], True), 0.5, seed) * e, 0, 0.6); return y
@sound(-12)
def seam(d=0, rate=1, seed=0, vo=None): y = np.zeros((n(2), 2)); put(y, norm(lp(noise(1.6, seed), 160)) * bell(1.6, 0.3), 0, 0.7); p = pings(1.2, 45, 1200, 5200, 0.12, seed, 1.0); put(y, p / np.abs(p).max(), 0, 0.45); return y
@sound(-9)
def gather(d=3.0, rate=1, seed=0, vo=None): d = max(d, 1); e = (tt(d) / d) ** 2.2; y = swept(d, curve(d, [(0, 220), (d, 3400)], True), 0.55, seed) * e * 0.8; t = tone(d, curve(d, [(0, 110), (d, 440)], True)) + 0.6 * tone(d, curve(d, [(0, 165), (d, 660)], True)); return fade(y + 0.3 * t * e, 0.02, 0.03)
@sound(-10)
def grip(d=3.0, rate=1, seed=0, vo=None):
    e = np.interp(tt(d), [0, 0.4, d * 0.9, d], [0, 0.7, 1, 0]); m = 0.6 + 0.4 * tone(d, curve(d, [(0, 5), (d, 11)])); y = bp(np.sign(tone(d, curve(d, [(0, 62), (d, 78)]))) + 0.4 * noise(d, seed), 60, 900) * m; return norm(y) * e * 0.8 + 0.14 * tone(d, curve(d, [(0, 740), (d, 990)])) * e * m


# ---- air and places (they last)
def slow(d, seed, k=0.7): g = rng(seed); p = np.arange(0, d + 1 / k, 1 / k); return np.interp(tt(d), p, g.uniform(0.35, 1, len(p)))
@sound(-19)
def wind(d=4, rate=1, seed=0, vo=None): L = swept(d, 300 + 520 * slow(d, seed, 0.6), 0.6, seed) * slow(d, seed + 1); R = swept(d, 320 + 500 * slow(d, seed + 2, 0.6), 0.6, seed + 3) * slow(d, seed + 4); return fade(np.stack([L, R], 1), 0.25, 0.35)
@sound(-24)
def hall(d=8, rate=1, seed=0, vo=None): y = np.stack([lp(noise(d, seed + i), 240) for i in range(2)], 1); return fade(y / np.abs(y).max() + 0.12 * stereo(tone(d, 65.4) + 0.5 * tone(d, 98)), 0.4, 0.5)
@sound(-11)
def drone(d=4, rate=1, seed=0, vo=None): y = sum(tone(d, f) * a for f, a in ((32.7, 1), (49, 0.6), (65.4, 0.7), (77.8, 0.35))) + 0.4 * norm(lp(noise(d, 3), 180)); return norm(y) * bell(d, 0.3, 1.3)
@sound(-17)
def rift(d=6, rate=1, seed=0, vo=None):
    y = np.zeros((n(d), 2))
    for i, f in enumerate((220, 329.6, 440.8, 659.3, 1318.5)): y += stereo(tone(d, f * (1 + 0.003 * slow(d, i + 3, 1.3))) * slow(d, i, 1.1), 0.7 * (-1) ** i) * 0.16
    y += np.stack([swept(d, 1600 + 1400 * slow(d, 11 + c, 1.5), 0.4, c) * slow(d, 21 + c, 2) for c in range(2)], 1) * 0.35; return fade(y, 0.4, 0.5)
@sound(-18)
def crowd(d=5, rate=1, seed=0, vo=None):
    """hundreds of people: many recorded voices of the cast laid over one another, far away"""
    g = rng(seed + 31); out = np.zeros((n(d + 4), 2)); V = [v for v in (vo or []) if len(v) > SR * 0.8]
    if V:
        for i in range(int(d * 16)): v = resample(V[g.integers(len(V))], g.uniform(0.82, 1.22)); v = v[::-1] if i % 3 == 0 else v; put(out, stereo(v, g.uniform(-0.95, 0.95)), g.uniform(-1.5, d), g.uniform(0.2, 1))
    out = bp(out, 220, 2300); return fade(out[:n(d)] / (np.abs(out).max() + 1e-9), 0.05, 0.4)
@sound(-14)
def gasp(d=0, rate=1, seed=0, vo=None):
    out = np.zeros((n(0.9), 2)); g = rng(seed)
    for i in range(26): q = 0.34 + 0.16 * g.random(); f = 900 + 900 * g.random(); y = swept(q, curve(q, [(0, f), (q, f * 1.5)], True), 0.35, i) * bell(q, 0.7, 1.4); put(out, stereo(y, g.uniform(-0.9, 0.9)), 0.12 * g.random(), 0.3)
    return out
@sound(-17)
def hush(d=0, rate=1, seed=0, vo=None): d = 1.6; return np.stack([swept(d, curve(d, [(0, 900), (d, 200)], True), 0.8, seed + c) * np.interp(tt(d), [0, 0.12, d], [0, 1, 0]) for c in range(2)], 1)
@sound(-9)
def cheer(d=2.4, rate=1, seed=0, vo=None):
    d = max(d, 1.2); c = crowd(d, 1, seed + 3, [resample(v, 1.12) for v in (vo or [])]); y = np.stack([bp(noise(d, seed + k), 500, 3400) * slow(d, 5 + k, 9) for k in range(2)], 1); f = [stereo(swept(d, 760 + 160 * slow(d, 40 + k, 3), 0.28, k), (-1) ** k * 0.6) for k in range(4)]
    e = np.interp(tt(d), [0, 0.22, d * 0.6, d], [0, 1, 0.8, 0])[:, None]; m = c / (np.abs(c).max() + 1e-9) * 0.9 + y / np.abs(y).max() * 0.28 + sum(f) * 0.16; return m * e
@sound(-6)
def roar(d=0, rate=1, seed=0, vo=None):
    d = 1.15 / rate ** 0.5; f = curve(d, [(0, 82 * rate), (d * 0.3, 128 * rate), (d, 60 * rate)]); p = np.cumsum(f) / SR; saw = 2 * (p % 1) - 1; y = saw * (1 + 0.8 * lp(noise(d, seed), 60) / 0.05 * 0.02) + 0.5 * noise(d, seed + 1); y = peak(peak(lp(y, 2600), 520, 10, 2), 1250, 8, 2.5); y = np.tanh(norm(y) * 2.4) * bell(d, 0.25, 1.1); g = pings(d, 34, 1700, 6400, 0.14, seed, 0.9); out = np.zeros((n(d + 1), 2)); put(out, y, 0, 0.8); put(out, g / np.abs(g).max(), 0, 0.3); return out
@sound(-99)
def lullaby(d=0, rate=1, seed=0, vo=None): return np.zeros((8, 2))      # sung by the orchestra
@sound(-99)
def musicbox(d=0, rate=1, seed=0, vo=None): return np.zeros((8, 2))     # played by the orchestra


def fx(id, d=None, rate=1.0, seed=0, vo=None):
    f, g = G[id]; y = stereo(f(**({'d': d} if d else {}), rate=rate, seed=seed, vo=vo)); return y / (np.abs(y).max() + 1e-9) * db(g)
