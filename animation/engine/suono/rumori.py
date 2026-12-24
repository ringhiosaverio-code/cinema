"""The noises of the series, all synthesised. make(name, d, seed, **k) -> stereo sound at its natural level; what lasts takes d seconds.
Nothing here is a recording: stone, chain, sand, fire and crowd are built from blows, resonances and shaped noise; the people are takes of the neutral voices."""
import glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', '..', 'tools', 'audio')))
from dsp import *
import sfx as B
from sfx import thump, tick, pings, metal, slow
from scipy.signal import lfilter as _lf, fftconvolve as _conv

G = {}
def sound(gain=0.):
    def w(f): G[f.__name__.strip('_')] = (f, gain); return f
    return w
VOICES = {}
def voices(folder):
    """takes of the people around: {kind: [samples]}"""
    for p in sorted(glob.glob(os.path.join(folder, 'contorno', '*.wav'))): x = read(p); VOICES.setdefault(os.path.basename(p).split('_')[0], []).append((os.path.basename(p)[:-4], (x if x.ndim == 1 else x[:, 0]) / (np.abs(x).max() + 1e-9)))
    return VOICES
def takes(kind, who=None): return [x for n_, x in VOICES.get(kind, []) if who is None or n_.split('_')[1] == who]

# ------------------------------------------------------------------ matter
def modes(x, M):
    """x rings a body whose notes are (Hz, seconds to fall 60 dB, strength)"""
    y = np.zeros(len(x))
    for f, t, g in M:
        if f > SR * .45: continue
        r = 10 ** (-3 / (t * SR)); w = 2 * np.pi * f / SR; y += _lf([g * np.sin(w)], [1, -2 * r * np.cos(w), r * r], x)
    return y
def grains(d, rate, lo, hi, seed=0, env_=None, dec=.004, p=3.):
    """thousands of very small blows: sand, gravel, crackle, scraping"""
    g = rng(seed); N = n(d); k = g.poisson(rate * d); q = g.integers(0, N, k); a = g.random(k) ** p * g.choice([-1, 1], k); a = a if env_ is None else a * env_[q]; x = np.zeros(N); np.add.at(x, q, a); K = g.standard_normal(n(dec * 5)) * np.exp(-tt(dec * 5) / dec); return bp(_conv(x, K)[:N], lo, hi)
def bus(d): return np.zeros((n(d), 2))
def pan_(x, a, b): p = np.linspace(a, b, len(x)); q = (np.clip(p, -1, 1) + 1) * np.pi / 4; return np.stack([x * np.cos(q), x * np.sin(q)], 1) * 1.27
def far(x, cut=2600, rt=2., wet=-8, pre=.05): x = lp(stereo(x), cut); r = reverb(x, rt, wet, pre, min(6000, cut * 1.5)); y = np.zeros((len(r), 2)); y[:len(x)] += x; return y + r
def rough(d, f, seed): return .55 + .45 * norm(lp(noise(d, seed), f))
WOOD = [(190, .10, 1), (335, .08, .8), (520, .06, .6), (870, .05, .4), (1350, .035, .25)]
IRON = [(412, .5, 1), (977, .6, .8), (1716, .45, .7), (2611, .35, .5), (3890, .25, .35), (5240, .15, .25)]
def knock_(f=1., seed=0, d=.35, hard=.5): x = np.zeros(n(d)); c = noise(.004, seed) * np.exp(-tt(.004) * 700); x[:len(c)] = c; return norm(modes(x, [(a * f, t, g) for a, t, g in WOOD])) + 0 * hard

# ------------------------------------------------------------------ steps and clothes: the bodies say when
def step(floor='pietra', force=1., seed=0):
    g = rng(seed); f = .92 + .16 * g.random()
    if floor in ('sabbia', 'terra'):
        e = np.concatenate([bell(.13, .25, 1.4), bell(.15, .3, 1.6) * .6]); d = len(e) / SR; y = norm(grains(d + .001, 5200, 500 if floor == 'sabbia' else 260, 6200 if floor == 'sabbia' else 2600, seed)[:len(e)] * e) * .55; q = thump(92 * f, 52, .13, 0, seed); y[:len(q)] += q * .5 * force
    elif floor == 'erba': e = bell(.24, .3, 1.5); y = norm(grains(.24, 2600, 1600, 8500, seed)[:len(e)] * e) * .5; q = thump(85, 50, .12, 0, seed); y[:len(q)] += q * .4 * force
    elif floor == 'neve': e = bell(.26, .35, 1.2) * (.6 + .4 * np.sign(tone(.26, 58))); y = norm(grains(.26, 3400, 700, 5200, seed)[:len(e)] * e) * .7; q = thump(80, 50, .1, 0, seed); y[:len(q)] += q * .25
    elif floor == 'legno': y = knock_(.8 * f, seed, .3) * .5; q = thump(128 * f, 76, .16, .2, seed); y[:len(q)] += q * .8 * force
    elif floor == 'metallo': x = np.zeros(n(.7)); c = noise(.003, seed); x[:len(c)] = c; y = norm(modes(x, [(236 * f, .5, 1), (604 * f, .4, .7), (1177 * f, .3, .5), (2093 * f, .2, .3)])) * .4; q = thump(120, 70, .12, .3, seed); y[:len(q)] += q * .6 * force
    elif floor == 'acqua':
        y = np.zeros(n(.5)); e = bell(.3, .15, 1.3); y[:len(e)] += norm(grains(.3, 3200, 450, 6000, seed)[:len(e)] * e) * .7
        for i in range(5): a = .03 + .22 * g.random(); f0 = 380 + 700 * g.random(); b = tone(.05, curve(.05, [(0, f0), (.05, f0 * 1.7)]), .06); i0 = n(a); y[i0:i0 + len(b)] += b * .22
    else: y = np.zeros(n(.22)); a = tick(2300 * f, .014, seed); y[:len(a)] += a * .42; q = thump(118 * f, 72, .10, 0, seed); y[:len(q)] += q * .62 * force; s = norm(hp(noise(.09, seed + 1), 2400) * bell(.09, .3)); i0 = n(.035); y[i0:i0 + len(s)] += s * .11
    return y * force ** .5
def rustle(env_, t0, dt, seed=0, bright=1.):
    """cloth: noise that is as loud as the limbs are quick. env_ = a value every dt seconds"""
    d = len(env_) * dt; e = np.interp(tt(d), np.arange(len(env_)) * dt + dt / 2, env_); x = bp(noise(d, seed), 500 * bright, 5200 * bright); return x * .33 * rough(d, 34, seed + 1) * e
def fuoco_(d, seed=0, big=1.):
    y = np.stack([lp(noise(d, seed + c), 260) * (.6 + .4 * slow(d, seed + 3 + c, 3)) for c in range(2)], 1); y /= np.abs(y).max(); c = np.stack([grains(d, 9 * big, 700, 6500, seed + 7 + k, dec=.0022, p=5) for k in range(2)], 1); f = np.stack([bp(noise(d, seed + 11 + k), 400, 1500) * slow(d, seed + 13 + k, 5) ** 2 for k in range(2)], 1); return y * .75 + c / (np.abs(c).max() + 1e-9) * .5 + f / np.abs(f).max() * .14

# ------------------------------------------------------------------ 1 · Doomstadt
@sound(-13)
def raschio(d=.86, seed=0): d = d or .86; e = np.interp(tt(d), [0, .05, d * .7, d], [0, 1, .85, 0]); x = grains(d, 2600, 900, 8200, seed, e * rough(d, 45, seed + 2)); y = norm(x) * .8 + norm(modes(x, IRON) * e) * .5; q = tick(1500, .03, seed + 4); y[-n(.09):-n(.09) + len(q)] += q * .35; return y
@sound(-27)
def fruscio(d=1., seed=0): d = d or 1.; e = bell(d, .4, 1.1); return norm(bp(noise(d, seed), 1800, 7500) * rough(d, 60, seed) * e)
@sound(-15)
def pala(d=1., seed=0): d = d or 1.; e = bell(d, .35, 1.2); y = norm(bp(noise(d, seed), 240, 1700) * rough(d, 38, seed) * e) * .6; k = knock_(1.1, seed, .3); y[:len(k)] += k * .55; k = knock_(.9, seed + 1, .3) * .35; i = n(d * .62); m = min(len(k), len(y) - i); y[i:i + m] += k[:m]; return y
@sound(-12)
def paletto(d=0, seed=0): y = np.zeros(n(1.1)); x = np.zeros(n(1.1)); [x.__setitem__(slice(n(a), n(a) + n(.004)), noise(.004, seed + i) * g) for i, (a, g) in enumerate(((0, 1), (.16, .55), (.21, .35)))]; y = norm(modes(x, [(f * .8, t * .5, g) for f, t, g in IRON])) * .6; q = thump(150, 90, .12, .4, seed); y[:len(q)] += q * .6; return y
@sound(-11)
def porta(d=0, seed=0): return B.door(seed=seed)
def bell_(f, d=7., seed=0):
    y = np.zeros(n(d))
    for r, t, g in ((.5, 1., .5), (1, .75, 1), (1.183, .55, .7), (1.506, .4, .45), (2., .42, .7), (2.514, .25, .35), (2.662, .22, .25), (3.011, .18, .3), (4.166, .12, .2), (5.43, .08, .12)): y += g * (tone(d, f * r, d * t) + .5 * tone(d, f * r * 1.0021, d * t))
    q = tick(3200, .02, seed); y[:len(q)] += q * 1.5; return fade(norm(y), .002, .5)
@sound(-17)
def campane(d=8., seed=0):
    d = d or 8.; out = bus(d + 5); g = rng(seed)
    for f, a, gap, p, v in ((196, .0, 2.1, -.4, 1), (246.9, .7, 1.75, .1, .8), (293.7, 1.6, 2.4, .5, .65)):
        t = a
        while t < d: put(out, stereo(bell_(f, 5.5, int(t * 10)), p), t + g.normal(0, .03), v * (.8 + .3 * g.random())); t += gap
    return far(out, 2900, 3., -5, .08)[:n(d + 5)]
@sound(-19)
def persiane(d=4., seed=0):
    d = d or 4.; out = bus(d + 1); g = rng(seed + 3)
    for i in range(9):
        t = g.uniform(0, d); p = g.uniform(-.9, .9); v = g.uniform(.35, 1); k = knock_(1.3 * g.uniform(.8, 1.3), seed + i, .2); put(out, stereo(k, p), t, v); put(out, stereo(knock_(1.5, seed + i + 40, .2), p), t + .09, v * .7)
        if i % 2: q = .3; f = curve(q, [(0, 620 + 300 * g.random()), (q * .5, 900 + 300 * g.random()), (q, 700)]); c = bp(np.sign(tone(q, f)) * (.5 + .5 * np.sign(tone(q, 42))), 700, 3600) * bell(q, .5); put(out, stereo(norm(c), p), t - .28 if t > .3 else t + .2, v * .10)
    return far(out, 4200, 1.3, -9, .03)
@sound(-4)
def scia(d=7., seed=0):
    """a line of fire from one rim of the sky to the other"""
    d = d or 7.; t = tt(d); f = curve(d, [(0, 240), (1.0, 700), (1.9, 2100), (2.7, 900), (4.2, 380), (d, 170)], True); e = np.interp(t, [0, .5, 1.7, 2.1, 3., 5., d], [0, .12, .85, 1, .5, .14, 0]); w = pan_(swept(d, f, .75, seed) * e, 0, 0); p = np.interp(t, [0, 1.2, 2.6, d], [-.95, -.8, .8, .95]); a = (p + 1) * np.pi / 4; w = np.stack([w[:, 0] * np.cos(a), w[:, 0] * np.sin(a)], 1) * 1.3; lo = lp(noise(d, seed + 1), 110); lo = norm(lo) * np.interp(t, [0, .8, 2.1, 4.5, d], [0, .5, 1, .35, 0]); c = grains(d, 260, 900, 7000, seed + 2, np.interp(t, [0, 1.4, 2.2, 5, d], [0, .4, 1, .25, 0]), .003, 4); r = np.tanh(2.2 * bp(noise(d, seed + 5), 70, 420) * np.interp(t, [0, 1.3, 2.1, 3.4, d], [0, .25, 1, .22, 0]) * 6); return w + stereo(lo) * .85 + stereo(norm(c)) * .30 + stereo(norm(r)) * .42
@sound(-17)
def mormorio_niente(d=2.6, seed=0):
    d = d or 2.6; T = takes('niente'); out = bus(d + 3); g = rng(seed + 2)
    for i in range(26): x = T[i % len(T)] if T else noise(1., i); put(out, stereo(resample(x, g.uniform(.94, 1.07)), g.uniform(-.95, .95)), g.uniform(0, d * .55), g.uniform(.25, .9))
    return far(out, 3600, 1.5, -8, .03)
@sound(-9)
def decollo(d=4.8, seed=0): d = d or 4.8; t = tt(d); f = curve(d, [(0, 180), (d * .5, 620), (d, 980)], True); e = np.interp(t, [0, d * .35, d * .85, d], [0, .8, 1, 0]); return np.stack([swept(d, f * (1 + .06 * c), .8, seed + c) * e for c in range(2)], 1) + stereo(norm(lp(noise(d, seed + 5), 130)) * e) * .5
@sound(-15)
def forno(d=8., seed=0): return fade(fuoco_(d, seed, 1.), .3, .5)
@sound(-27)
def strada(d=8., seed=0):
    """a street that wakes up: sparrows, far voices, wood on stone"""
    out = bus(d + 2); g = rng(seed + 9); T = takes('strada')
    for i in range(int(d * 2.4)):
        t = g.uniform(0, d); p = g.uniform(-.9, .9); f = g.uniform(3300, 5200); k = g.integers(2, 7); v = g.uniform(.1, .5)
        for j in range(k): q = g.uniform(.03, .07); put(out, stereo(tone(q, curve(q, [(0, f * g.uniform(.9, 1.1)), (q, f * g.uniform(1.05, 1.35))])) * bell(q, .4), p), t + j * g.uniform(.07, .12), v * .5)
    for i in range(int(d * .8)):
        if T: x = T[g.integers(len(T))]; put(out, lp(stereo(resample(x, g.uniform(.94, 1.07)), g.uniform(-.9, .9)), 1500), g.uniform(-1, d), g.uniform(.3, .8))
    for i in range(int(d * .7)): put(out, lp(stereo(knock_(g.uniform(.7, 1.6), seed + i, .25), g.uniform(-.9, .9)), 2400), g.uniform(0, d), g.uniform(.1, .5))
    return fade(far(out, 6500, 1.4, -10, .03)[:n(d)], .5, .8)
@sound(-19)
def carretto(d=8., seed=0): # wheels with iron rims over stone, two milk cans
    g = rng(seed); out = bus(d + 1); t = 0.
    while t < d: q = thump(140 * g.uniform(.8, 1.2), 85, .08, .5, int(t * 100)) * g.uniform(.3, 1); put(out, stereo(q, .15), t); t += g.uniform(.07, .17)
    t = .2
    while t < d: put(out, stereo(metal(.5, 1180 * g.uniform(.97, 1.03), (1, 1.61, 2.4, 3.3), int(t * 10), 3), -.1), t, .06 * g.uniform(.4, 1)); t += g.uniform(.25, .7)
    r = bp(noise(d, seed), 150, 900) * rough(d, 13, seed); put(out, stereo(norm(r)), 0, .35); return fade(out[:n(d)], .6, .8)
@sound(-24)
def scopa(d=5., seed=0):
    out = bus(d + 1); t = .1; i = 0; g = rng(seed)
    while t < d: q = .42; put(out, stereo(norm(bp(noise(q, seed + i), 1900, 8200) * rough(q, 90, i) * bell(q, .35, 1.3)), .2 * (-1) ** i), t, g.uniform(.7, 1)); t += .78 + g.normal(0, .03); i += 1
    return out[:n(d)]
@sound(-14)
def vento_alto(d=8., seed=0): return B.wind(d, seed=seed)
@sound(-19)
def vento(d=8., seed=0): return B.wind(d, seed=seed + 5)

# ------------------------------------------------------------------ 3 · Helios
def chain_(d, rate, base=620., seed=0, env_=None, dec=.16):
    """big links: rate blows a second"""
    g = rng(seed + 5); out = bus(d + .8); k = g.poisson(rate * d); Q = np.sort(g.uniform(0, d, k)); Z = [norm(metal(dec * 1.6, base * r_, (1, 1.52, 2.31, 3.7, 5.2), seed + i, 5) * np.exp(-tt(dec * 1.6) * 5 / dec) + .7 * np.pad(tick(base * 3.1 * r_, .012, i), (0, max(0, n(dec * 1.6) - n(.012))))[:n(dec * 1.6)]) for i, r_ in enumerate((.78, .9, 1., 1.13, 1.31, 1.5))]
    for t in Q: put(out, stereo(Z[g.integers(6)], g.uniform(-.35, .35)), t, g.uniform(.25, 1) * (1 if env_ is None else np.interp(t, *env_)))
    return out
@sound(-13)
def catene(d=1.6, seed=0): d = d or 1.6; return chain_(d, 13, 560, seed, ([0, .12, d], [1, .8, .1]))
@sound(-10)
def catena_corre(d=.95, seed=0): d = d or .95; return chain_(d, 70, 700, seed, ([0, d * .7, d], [.35, 1, 1]), .1)
@sound(-14)
def catena_gira(d=2.2, seed=0): d = d or 2.2; return chain_(d, 17, 690, seed, ([0, d], [.9, .9]), .12)
@sound(-2.5)
def catena_tesa(d=0, seed=0):
    """twenty metres of iron pulled straight at once: a string for giants"""
    y = bus(5.5); x = np.zeros(n(5)); c = noise(.012, seed) * np.exp(-tt(.012) * 200); x[:len(c)] = c; put(y, norm(modes(x, [(f * r_, t, g) for f, t, g in ((61, 4.2, 1), (122.6, 3.4, .9), (185, 2.6, .7), (249, 2.2, .5), (377, 1.5, .4), (508, 1.1, .3), (902, .7, .22), (1650, .4, .2)) for r_ in (1, 1.004)])), 0, .85); put(y, norm(metal(1.2, 640, (1, 1.48, 2.21, 2.94, 3.87, 5.13), seed, 3)), 0, .45); put(y, thump(120, 40, .5, .9, seed), 0, .8); put(y, swept(1.4, curve(1.4, [(0, 3800), (.25, 1500), (1.4, 420)], True), .3, seed) * bell(1.4, .03, 2), 0, .28); return y
@sound(-9)
def gancio(d=0, seed=0): x = np.zeros(n(.8)); [x.__setitem__(slice(n(a), n(a) + n(.003)), noise(.003, seed + i) * g) for i, (a, g) in enumerate(((0, .6), (.085, 1)))]; y = norm(modes(x, [(f * .7, t * .6, g) for f, t, g in IRON])); q = thump(170, 90, .08, .7, seed); y[n(.085):n(.085) + len(q)] += q * .5; return y
@sound(-16)
def vento_pozzo(d=8., seed=0): L = [bp(noise(d, seed + c), 70, 330) * slow(d, seed + 2 + c, .5) for c in range(2)]; m = np.stack([swept(d, 150 + 90 * slow(d, seed + 5 + c, .35), .16, seed + 7 + c) * slow(d, seed + 9 + c, .4) for c in range(2)], 1); y = np.stack(L, 1); return fade(y / np.abs(y).max() * .7 + m * .5, .5, .8)
@sound(-9)
def fiato_pozzo(d=2.6, seed=0): d = d or 2.6; e = bell(d, .35, 1.3); return np.stack([swept(d, curve(d, [(0, 95), (d * .4, 260), (d, 80)], True), .5, seed + c) * e for c in range(2)], 1) + stereo(norm(lp(noise(d, seed + 4), 90)) * e) * .9
@sound(-10)
def saluto_gola(d=2., seed=0):
    T = takes('uh'); out = bus(4.); g = rng(seed)
    for i, x in enumerate(T * 2): put(out, stereo(resample(x[:n(1.5)], g.uniform(.72, .9)), g.uniform(-.7, .7)), .02 + abs(g.normal(0, .04)), g.uniform(.4, 1))
    for a in (.12, .80, 1.42): put(out, stereo(thump(98, 62, .16, .25, int(a * 9))), a, .8)
    return far(np.tanh(out * .8), 3600, 1.8, -11, .05)
def groan_(d, f0, f1, seed=0, lo=140, hi=1100): g = rng(seed); f = f0 + (f1 - f0) * slow(d, seed, 1.4); x = np.sign(tone(d, f)) * (.4 + .6 * rough(d, 25, seed)); return norm(modes(x + .2 * noise(d, seed), [(230, .05, 1), (410, .04, .9), (690, .03, .7), (1050, .02, .5)])) if hi else x
@sound(-13)
def gru(d=5.5, seed=0):
    d = d or 5.5; out = bus(d + .5); put(out, stereo(groan_(d, 38, 85, seed) * np.interp(tt(d), [0, .6, d - .6, d], [0, 1, 1, 0]) * slow(d, seed + 2, 1.7), .2), 0, .6); t = .1
    while t < d: put(out, stereo(knock_(1.6, int(t * 50), .12), -.3), t, .35); t += .19
    put(out, stereo(bp(noise(d, seed), 300, 1400) * slow(d, 8, 2) * .12), 0); return out
@sound(-11)
def legno_geme(d=2.2, seed=0): d = d or 2.2; e = bell(d, .3, 1.1); y = groan_(d, 26, 58, seed) * e; q = norm(bp(noise(d, seed), 80, 300)) * e * .3; return far(y + q, 3000, 1.6, -12, .04)
@sound(-13)
def risata_bimbo(d=0, seed=0): T = takes('risabimbo'); return T[seed % len(T)] if T else noise(.1) * 0
@sound(-10)
def mazza_fende(d=.5, seed=0): d = d or .5; y = swept(d, curve(d, [(0, 170), (d * .55, 950), (d, 260)], True), .8, seed) * bell(d, .55, 2.); return pan_(y, -.5, .5) + stereo(tone(d, curve(d, [(0, 70), (d * .55, 120), (d, 60)])) * bell(d, .55, 2.)) * .35
@sound(-4)
def colpo_corpo(d=0, seed=0): y = np.zeros(n(.7)); q = np.tanh(2.2 * thump(104, 40, .34, .5, seed)); y[:len(q)] += q; s = norm(lp(noise(.12, seed), 1500) * np.exp(-tt(.12) * 34)); y[:len(s)] += s * .8; c = norm(bp(noise(.2, seed + 1), 900, 4000) * bell(.2, .15)); i = n(.03); y[i:i + len(c)] += c * .2; return y
@sound(-6)
def tonfo(d=0, seed=0): y = np.zeros(n(1.1)); q = np.tanh(1.7 * thump(80, 36, .4, .2, seed)); y[:len(q)] += q; e = bell(.6, .08, 1.5); s = norm(grains(.6, 7000, 400, 5200, seed)[:len(e)] * e); y[:len(s)] += s * .5; return y
@sound(-1.5)
def granito(d=0, seed=0):
    """a block of stone on a dish of bronze, thirteen metres in the air"""
    y = bus(4.5); put(y, np.tanh(2. * thump(74, 29, 1.2, .5, seed)), 0, .9); x = np.zeros(n(3.8)); c = noise(.01, seed); x[:len(c)] = c; put(y, norm(modes(x, [(83, 3.2, 1), (131, 2.6, .8), (209, 2.1, .7), (348, 1.5, .5), (571, 1., .4), (935, .7, .3), (1490, .4, .2)])), 0, .55); e = bell(.9, .05, 1.6); put(y, norm(grains(.9, 1600, 220, 3800, seed)[:len(e)] * e), .02, .5); put(y, chain_(1.6, 24, 500, seed + 1, ([0, .3, 1.6], [1, .7, 0])), .06, .35); put(y, stereo(groan_(1.6, 30, 60, seed) * bell(1.6, .2)), .15, .3); return y
@sound(-11)
def grida(d=1.6, seed=0):
    d = d or 1.6; T = takes('grida'); out = bus(d + 2); g = rng(seed + 4)
    for i in range(22): x = T[g.integers(len(T))] if T else noise(.5, i); put(out, stereo(resample(x, g.uniform(.94, 1.12)), g.uniform(-.8, .8)), abs(g.normal(0, .16)) + (g.uniform(.3, d) if i % 4 == 3 else 0), g.uniform(.3, 1))
    return far(out, 4200, 1.8, -8, .05)
@sound(-4)
def colpo_osso(d=0, seed=0): y = np.zeros(n(.6)); k = knock_(1.25, seed, .3); y[:len(k)] += k * .9; q = thump(135, 60, .2, .9, seed); y[:len(q)] += q * .9; c = norm(grains(.06, 900, 1400, 6500, seed)); y[:len(c)] += c * .3; return y
@sound(-12)
def presa(d=0, seed=0): return B.grab(seed=seed)
@sound(-12)
def sforzo(d=0, seed=0, who='steve'): T = takes('fiato', who) or takes('fiato'); return T[seed % len(T)] if T else noise(.1) * 0
@sound(-3)
def testata(d=0, seed=0): y = np.zeros(n(2.6)); q = np.tanh(2 * thump(180, 66, .22, .7, seed)); y[:len(q)] += q; k = knock_(.9, seed, .2); y[:len(k)] += k * .6; y += .10 * tone(2.6, 3180) * np.interp(tt(2.6), [0, .05, .3, 2.6], [0, 1, .8, 0]) + .05 * tone(2.6, 3187) * np.interp(tt(2.6), [0, .05, 2.6], [0, 1, 0]); return y
@sound(-17)
def fischi(d=3.5, seed=0):
    d = d or 3.5; out = bus(d + 2); g = rng(seed)
    for i in range(18): q = g.uniform(.35, .9); f = g.uniform(1700, 3100); c = curve(q, [(0, f * .8), (q * .25, f), (q * .7, f * g.uniform(.95, 1.2)), (q, f * .7)], True); y = (tone(q, c * (1 + .01 * tone(q, 23))) + .06 * bp(noise(q, i), 1500, 5000)) * bell(q, .3, .8); put(out, stereo(y, g.uniform(-.95, .95)), g.uniform(0, d), g.uniform(.15, .8))
    return far(out, 5200, 2.2, -7, .07)
@sound(-15)
def risate(d=2.6, seed=0):
    d = d or 2.6; T = takes('risa'); out = bus(d + 3); g = rng(seed + 8)
    for i in range(46): x = T[g.integers(len(T))] if T else noise(.5, i); put(out, stereo(resample(x, g.uniform(.86, 1.14)), g.uniform(-.95, .95)), g.uniform(0, d), g.uniform(.2, .9))
    return far(out, 3400, 2.2, -6, .07)
@sound(-20)
def vuoto(d=8., seed=0):
    """when every other noise goes away: the blood in one's ears"""
    y = tone(d, 46.2) * .5 + tone(d, 69.4) * .22; t = .3; out = stereo(y * .5)
    while t < d - .4: put(out, stereo(lp(thump(62, 41, .22, 0, 1), 160)), t, .8); put(out, stereo(lp(thump(55, 38, .2, 0, 2), 140)), t + .27, .5); t += 1.02
    return fade(out + stereo(tone(d, 3150)) * .012, .5, .7)
@sound(-14)
def mano_pietra(d=0, seed=0): y = np.zeros(n(.5)); s = norm(bp(noise(.06, seed), 400, 2600) * np.exp(-tt(.06) * 70)); y[:len(s)] += s; q = thump(170, 110, .07, 0, seed); y[:len(q)] += q * .5; e = bell(.3, .3); c = norm(grains(.3, 900, 900, 5000, seed)[:len(e)] * e); i = n(.08); y[i:i + len(c)] += c * .25; return y
@sound(-10)
def mazza_posa(d=0, seed=0): y = np.zeros(n(.9)); q = thump(96, 52, .22, .1, seed); y[:len(q)] += q * .8; k = knock_(.6, seed, .3); y[:len(k)] += k * .4; e = bell(.4, .1, 1.4); s = norm(grains(.4, 6000, 500, 5000, seed)[:len(e)] * e); y[:len(s)] += s * .4; x = np.zeros(n(.5)); c = noise(.003, 2); x[:len(c)] = c; m = norm(modes(x, IRON)) * .10; y[:len(m)] += m; return y
@sound(-15)
def siede_sabbia(d=0, seed=0): e = bell(.8, .35, 1.2); y = norm(grains(.8, 6000, 450, 5200, seed)[:len(e)] * e) * .7; q = thump(80, 46, .22, 0, seed); i = n(.25); y[i:i + len(q)] += q * .6; return y
@sound(-10)
def libro(d=0, seed=0): y = np.zeros(n(.5)); q = thump(150, 78, .14, .5, seed); y[:len(q)] += q; s = norm(bp(noise(.09, seed), 500, 3200) * np.exp(-tt(.09) * 45)); y[:len(s)] += s * .5; return far(y, 7000, .9, -14, .02)
@sound(-8)
def mani(d=0, seed=0): g = rng(seed + 60); y = np.zeros(n(.2)); s = norm(bp(noise(.05, seed), 700, 4200) * np.exp(-tt(.05) * 95)); y[:len(s)] += s; q = thump(420 * g.uniform(.9, 1.1), 260, .03, 0, seed); y[:len(q)] += q * .5; return far(y, 5200, 2.6, -7, .09)
@sound(-3)
def boato(d=5., seed=0):
    d = d or 5.; e = lambda t: np.interp(t, [0, .35, 1.2, d], [0, .9, 1, .35]); return folla(d, e, seed)

# ------------------------------------------------------------------ 4 · the capsule and the crater
@sound(-15)
def clic(d=0, seed=0): y = bus(.12); [put(y, tick(f, .012, seed + i), a, g) for i, (a, f, g) in enumerate(((.0, 3300, .8), (.034, 2100, 1)))]; return y
@sound(-5)
def colpo_ferro(d=0, seed=0): x = np.zeros(n(2.2)); c = noise(.006, seed) * np.exp(-tt(.006) * 400); x[:len(c)] = c; y = norm(modes(x, [(f * (.94 + .12 * rng(seed).random()), t, g) for f, t, g in ((117, 1.7, 1), (263, 1.2, .8), (431, .8, .6), (702, .5, .45), (1290, .3, .3), (2480, .14, .2))])) * .8; q = thump(92, 41, .42, .5, seed); y[:len(q)] += q; return np.tanh(1.3 * y)
@sound(-15)
def fiume(d=4., seed=0): d = d or 4.; return fade(np.stack([bp(noise(d, seed + c), 260, 2400) * (.6 + .4 * slow(d, seed + 3 + c, 5)) + .5 * norm(grains(d, 900, 500, 4200, seed + 5 + c)) * .6 for c in range(2)], 1), .3, .8)
@sound(-6)
def fiamma_arriva(d=2.4, seed=0): d = d or 2.4; e = curve(d, [(0, .02), (d * .62, 1), (d * .8, .55), (d, .12)]); a = np.stack([swept(d, curve(d, [(0, 180), (d * .62, 1500), (d, 420)], True), .9, seed + c) for c in range(2)], 1); return fade((a / np.abs(a).max() + fuoco_(d, seed, 3.) * .8) * e[:, None], .02, .25)
@sound(-4)
def lancia_fuoco(d=1.3, seed=0): d = d or 1.3; e = np.interp(tt(d), [0, .05, d * .55, d], [0, 1, .7, 0]); a = np.stack([bp(noise(d, seed + c), 90, 2600) * rough(d, 26, seed + 4 + c) for c in range(2)], 1); y = (a / np.abs(a).max() + .5 * fuoco_(d, seed, 4.)) * e[:, None]; q = thump(105, 38, .35, .1, seed); y[:len(q)] += q[:, None] * .7; return np.tanh(1.5 * y)
@sound(-13)
def metallo_taglio(d=1.6, seed=0): d = d or 1.6; e = np.interp(tt(d), [0, .08, d - .15, d], [0, 1, .9, 0]); y = norm(hp(noise(d, seed), 2600) * rough(d, 60, seed)) * .5 + tone(d, 2900 + 260 * slow(d, seed, 6)) * .12 + norm(grains(d, 120, 2500, 11000, seed + 1, dec=.0012, p=4)) * .7; return y * e
@sound(-15)
def gas(d=1.5, seed=0): d = d or 1.5; return norm(hp(noise(d, seed), 2500)) * np.interp(tt(d), [0, .03, .35 * d, d], [0, 1, .5, 0])
@sound(-13)
def fiato_dentro(d=.8, seed=0): d = d or .8; return norm(swept(d, curve(d, [(0, 500), (d, 2300)], True), .7, seed)) * bell(d, .72, 1.5)
@sound(-8)
def fiamma_muore(d=1.3, seed=0): d = d or 1.3; e = np.exp(-tt(d) * 3.2); y = swept(d, curve(d, [(0, 1900), (d, 130)], True), .8, seed); y = norm(y) * e + norm(grains(d, 40, 900, 6000, seed, dec=.002, p=4)) * .3 * e; q = thump(140, 44, .3, .1, seed); y[:len(q)] += q * .6; return y
@sound(-6)
def tuffo(d=0, seed=0): y = bus(1.7); put(y, B.whoosh(seed=seed), 0, .5); put(y, tonfo(seed=seed), .34, 1.); put(y, stereo(norm(grains(.9, 5200, 350, 5200, seed) * bell(.9, .12, 1.6)) * .55), .33); return y
# ------------------------------------------------------------------ 5, 6 · the field and the Table
@sound(-9)
def ombra(d=2.8, seed=0): d = d or 2.8; e = bell(d, .45, 1.6); y = np.stack([lp(noise(d, seed + c), 130) for c in range(2)], 1); y = y / np.abs(y).max() + .5 * tone(d, curve(d, [(0, 34), (d * .45, 47), (d, 30)]))[:, None]; return y * e[:, None]
@sound(-7)
def passo_ferro(d=0, seed=0): y = np.zeros(n(1.1)); q = step('metallo', 1., seed); y[:len(q)] += q * .55; k = thump(78, 36, .38, .55, seed); y[:len(k)] += k; t = norm(metal(.5, 905, (1, 1.61, 2.44, 3.3), seed, 3)) * .16; y[:len(t)] += t; return np.tanh(1.2 * y)
@sound(-14)
def goccia(d=0, seed=0): g = rng(seed); f = 620 * g.uniform(.85, 1.25); y = np.zeros(n(.4)); b = tone(.09, curve(.09, [(0, f), (.03, f * .82), (.09, f * 2.1)]), .05); y[:len(b)] += b; t = tick(3000, .006, seed); y[:len(t)] += t * .25; return y
@sound(-13)
def mantello(d=1.1, seed=0): d = d or 1.1; e = bell(d, .32, 1.2); y = norm(bp(noise(d, seed), 180, 2600) * rough(d, 22, seed)) * e; f = norm(lp(noise(d, seed + 2), 150)) * bell(d, .25, 2) * .7; return y * .8 + f
@sound(-17)
def respiro(d=0, seed=0): T = takes('fiato'); return T[seed % len(T)] if T else norm(swept(.9, 900, .8, seed)) * bell(.9, .5)
def catena_(L, x_=.07):
    """takes one after the other, without a seam"""
    y = L[0].copy(); k = n(x_)
    for z in L[1:]: u = np.linspace(0, 1, k); y[-k:] = y[-k:] * (1 - u) + z[:k] * u; y = np.concatenate([y, z[k:]])
    return y
@sound(-13)
def riso_pianto(d=0, seed=0):
    """somebody who does not know whether he is laughing or crying"""
    T = takes('risa', 'c6') or takes('risa'); x = catena_([resample(T[(seed + i) % len(T)], r_) for i, r_ in enumerate((.90, .86))]); k = len(x); return x * (.65 + .35 * np.sign(np.sin(2 * np.pi * 4.6 * np.arange(k) / SR)) * .5) * np.interp(np.arange(k), [0, k * .1, k * .7, k], [0, 1, .8, 0])
@sound(-10)
def mari(d=4., seed=0): d = d or 4.; e = curve(d, [(0, .25), (d * .3, 1), (d, .3)]); y = np.stack([bp(noise(d, seed + c), 60, 900) * (.4 + .6 * slow(d, seed + 5 + c, .9)) for c in range(2)], 1); return fade(y / np.abs(y).max() * e[:, None], .05, .8)
@sound(-16)
def silenzio(d=1.2, seed=0): d = d or 1.2; y = np.stack([swept(d, curve(d, [(0, 1700), (d, 90)], True), .6, seed + c) for c in range(2)], 1); return y / np.abs(y).max() * np.interp(tt(d), [0, .02, d], [0, 1, 0])[:, None] ** 2
@sound(-13)
def lama(d=0, seed=0): y = np.zeros(n(1.4)); m = norm(metal(1.3, 2150, (1, 1.41, 1.97, 2.63), seed, 2)); y[:len(m)] += m * .5; q = norm(swept(.28, curve(.28, [(0, 1800), (.28, 6800)], True), .4, seed)) * bell(.28, .7); y[:len(q)] += q * .7; return y
@sound(-19)
def campana_piccola(d=0, seed=0): return norm(bell_(1980 * rng(seed).uniform(.9, 1.2), 2.2, seed))
@sound(-22)
def cani_piccoli(d=1.6, seed=0):
    """dogs heard from the height of a god"""
    g = rng(seed); y = bus(1.9)
    for a in (0, .23, .62, .84, 1.2): f = g.uniform(1150, 1500); b = tone(.085, curve(.085, [(0, f * .8), (.03, f * 1.25), (.085, f * .7)])) * bell(.085, .3); b = np.tanh(2 * b + .5 * norm(bp(noise(.085, seed), 1500, 5000)) * bell(.085, .3)); put(y, stereo(b, g.uniform(-.4, .4)), a + g.uniform(0, .05), g.uniform(.5, 1))
    return y
@sound(-12)
def casette(d=1.9, seed=0): d = d or 1.9; e = bell(d, .4, .8); y = norm(grains(d, 700, 700, 7000, seed, dec=.003, p=3) * e) + .35 * norm(bp(noise(d, seed), 300, 1500) * rough(d, 40, seed) * e); return np.stack([y, np.roll(y, 300)], 1)
@sound(-13)
def ali_piccole(d=.7, seed=0): d = d or .7; e = np.clip(np.sin(2 * np.pi * 17 * tt(d)), 0, 1) ** .7 * np.interp(tt(d), [0, .04, d], [0, 1, 0]); return norm(bp(noise(d, seed), 420, 4200) * e)
# ------------------------------------------------------------------ 7, 8 · the pits
@sound(-8)
def osso(d=0, seed=0): y = bus(.4); [put(y, knock_(f, seed + i, .2), a, g) for i, (a, f, g) in enumerate(((0, 2.4, .6), (.016, 1.7, 1), (.05, 2.9, .35)))]; q = thump(150, 70, .10, .3, seed); y[:len(q)] += q[:, None] * .5; return y
@sound(-16)
def benda(d=.9, seed=0): d = d or .9; e = np.interp(tt(d), [0, .1, d * .8, d], [0, .8, 1, 0]); return norm(bp(noise(d, seed), 1400, 7200) * rough(d, 48, seed)) * e
@sound(-9)
def verso(d=0, seed=0): T = takes('uh', 'c1') or takes('uh'); return resample(T[seed % len(T)], .97) if T else noise(.1) * 0
@sound(-4)
def risata_grande(d=0, seed=0): T = takes('risa', 'c1') or takes('risa'); x = catena_([resample(T[(seed + i) % len(T)], r_) * g_ for i, (r_, g_) in enumerate(((.80, 1), (.77, .9), (.82, .6)))]) if T else noise(.1) * 0; return np.tanh(1.6 * shelf(x, 220, 4., False))
@sound(-9)
def petto(d=0, seed=0): y = np.zeros(n(.3)); q = thump(128, 74, .15, .1, seed); y[:len(q)] += q; k = norm(bp(noise(.03, seed), 500, 2600) * np.exp(-tt(.03) * 130)); y[:len(k)] += k * .4; return y
CLAY = [(1410, .11, 1), (2290, .09, .8), (3710, .06, .6), (5230, .04, .35)]
@sound(-10)
def coccio(d=0, seed=0): x = np.zeros(n(.45)); c = noise(.002, seed); x[:len(c)] = c; f = rng(seed).uniform(.92, 1.08); y = norm(modes(x, [(a * f, t, g) for a, t, g in CLAY])); q = thump(260, 160, .05, .3, seed); y[:len(q)] += q * .4; return y
@sound(-15)
def coccio_gira(d=1.5, seed=0): # a bowl that spins faster and faster, and stops
    y = bus(2.2); t, g = 0., .16
    while t < 1.55: put(y, coccio(seed=seed + int(t * 100)), t, .35 + .65 * (1 - t / 1.55)); g = max(.022, g * .90); t += g
    return y
@sound(-14)
def versa(d=1.8, seed=0):
    d = d or 1.8; g = rng(seed); y = stereo(norm(bp(noise(d, seed), 500, 5200) * rough(d, 30, seed)) * .35)
    for i in range(int(26 * d)): f = g.uniform(420, 1250); b = tone(.05, curve(.05, [(0, f), (.05, f * g.uniform(1.3, 1.9))]), .03); put(y, b, g.uniform(0, d - .06), g.uniform(.1, .5))
    return y * np.interp(np.arange(len(y)) / SR, [0, .08, d * .8, d], [0, 1, .8, 0])[:, None]
@sound(-15)
def chiavi(d=.7, seed=0): g = rng(seed); y = bus(1.1); [put(y, stereo(norm(metal(.22, g.uniform(2600, 5200), (1, 1.37, 2.11), seed + i, 2)) * np.exp(-tt(.22) * 14), g.uniform(-.2, .2)), a, g.uniform(.3, 1)) for i, a in enumerate(np.sort(g.uniform(0, .6, 9)))]; return y
@sound(-11)
def bastone(d=0, seed=0): y = np.zeros(n(.4)); k = knock_(1.9, seed, .2); y[:len(k)] += k * .8; t = tick(2500, .01, seed); y[:len(t)] += t * .5; q = thump(170, 100, .06, 0, seed); y[:len(q)] += q * .35; return y
def bimbo_(notes, q, seed=0, vow='a'):
    """a child who hums: (MIDI note, beats). One throat, soft edges, a little breath"""
    d = sum(b for _, b in notes) * q + .25; t = tt(d); T = np.cumsum([0] + [b * q for _, b in notes]); f = np.zeros(len(t)); e = np.zeros(len(t))
    for (m, b), a, z in zip(notes, T[:-1], T[1:]): i, j = n(a), n(z); f[i:] = 440 * 2 ** ((m - 69) / 12); u = np.linspace(0, 1, j - i); e[i:j] = np.interp(u, [0, .07, .3, .86, 1], [.25, 1, .85, .7, .22])
    k = n(.055); K = np.hanning(k); f = np.convolve(np.pad(f, (k, k), 'edge'), K / K.sum(), 'same')[k:-k]; e = np.convolve(e, K / K.sum(), 'same'); f = f * 2 ** ((.22 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t % 1.), 0, .5) + .14 * lp(noise(d, seed), 3) / .02 * .02) / 12)
    ph = np.cumsum(f) / SR; g = sum(np.sin(2 * np.pi * h * ph) / h ** 1.25 for h in range(1, 12)); F = ((930, 1.), (1480, .55), (3150, .20), (4200, .08)) if vow == 'a' else ((300, 1.), (1050, .13), (2350, .05)); y = sum(a * bp(g, fc * .82, fc * 1.2, 1) for fc, a in F) + .25 * lp(g, 700); return norm(y * e) + .035 * norm(hp(noise(d, seed + 1), 2500)) * e
GIRO = [(69, 1.5), (67, .5), (65, 1), (69, 1)]
@sound(-13)
def canto(d=0, seed=0): return bimbo_(GIRO + [(72, 1.5), (69, .5), (67, 2)] + GIRO + [(70, 1), (67, 1), (72, 2)], .455, seed) # an old slow song of ours; at the end of the second round it should go down
@sound(-13)
def canto2(d=0, seed=0): return bimbo_(GIRO[:2] + [(65, .5), (69, .5), (70, 1), (67, 1), (72, 2.6)], .42, seed)
@sound(-13)
def nota_giu(d=0, seed=0): return bimbo_([(67, .5), (65, 1.4)], .38, seed)
@sound(-13)
def nota_su(d=0, seed=0): return bimbo_([(67, .5), (72, 1.4)], .38, seed)
# ------------------------------------------------------------------ beds
@sound(-21)
def ronzio(d=8., seed=0): y = sum(tone(d, f) * a for f, a in ((60, 1), (120.4, .7), (181, .35), (239, .2), (417, .08))) * (.8 + .2 * slow(d, seed, 1.5)); z = np.stack([lp(noise(d, seed + c), 420) for c in range(2)], 1); return fade(norm(y)[:, None] * .7 + z / np.abs(z).max() * .4, .2, .4)
@sound(-13)
def mare(d=8., seed=0): L = [bp(noise(d, seed + c), 900, 7000) * (.25 + .75 * slow(d, seed + 3 + c, .45) ** 2) for c in range(2)]; y = np.stack(L, 1); return fade(y / np.abs(y).max(), .4, .8)
@sound(-18)
def fosse(d=8., seed=0):
    g = rng(seed); y = np.stack([lp(noise(d, seed + c), 170) * (.6 + .4 * slow(d, seed + 3 + c, .5)) for c in range(2)], 1); y = y / np.abs(y).max() * .8; q = bus(d + 1)
    for i in range(int(d / 2.7) + 1): put(q, far(goccia(seed=seed + i), 3400, 1.8, -5, .05), g.uniform(0, max(.1, d - 1)), g.uniform(.10, .30))
    return fade(y + q[:len(y)], .4, .8)

_babble = {}
def babble_(kind, dens, L_=14., seed=0, cut=(180, 2600)):
    """a loop of many people of one mood"""
    k = (kind, dens, seed)
    if k not in _babble:
        T = takes(kind) or [bp(noise(1., i), 300, 2000) for i in range(5)]; g = rng(seed + 70); out = bus(L_ + 6)
        for i in range(int(L_ * dens)): x = resample(T[g.integers(len(T))], g.uniform(.80, 1.18)); x = x[::-1] if kind == 'strada' and i % 3 == 0 else x; put(out, stereo(x, g.uniform(-1, 1)), g.uniform(0, L_), g.uniform(.2, 1))
        N = n(L_); y = out[:N].copy(); y[:n(6)] += out[N:N + n(6)]; y = bp(y, *cut); _babble[k] = y / np.sqrt((y ** 2).mean())
    return _babble[k]
def loop_(x, d, seed=0): N = n(d); o = rng(seed).integers(0, len(x)); return np.take(x, np.arange(o, o + N) % len(x), axis=0)
def folla(d, level_, seed=0):
    """forty thousand people. level_(seconds) 0..1.1: silence, murmur, noise, roar"""
    q = np.arange(0, d, .05); v = np.interp(tt(d), q, np.array([float(level_(a)) for a in q])); sm = lambda x: x[:, None]; mur = loop_(babble_('strada', 46, seed=1, cut=(160, 1500)), d, seed) * sm(np.clip(v * 2.4, 0, 1) ** 1.2 * (1 - .5 * np.clip(v - .5, 0, 1))) * .20; tif = loop_(babble_('tifo', 60, seed=2, cut=(220, 3000)), d, seed + 1) * sm(np.clip((v - .30) / .6, 0, 1.1) ** 1.4) * .34; urla = loop_(babble_('grida', 30, seed=3, cut=(300, 3400)), d, seed + 2) * sm(np.clip((v - .75) / .35, 0, 1) ** 1.5) * .20
    ro = np.stack([modes(bp(noise(d, seed + 9 + c), 200, 3800), [(520 + 40 * c, .004, 1), (940 - 30 * c, .004, .8), (1480, .003, .45), (2500, .002, .2)]) for c in range(2)], 1); ro = ro / np.sqrt((ro ** 2).mean()) * (.75 + .25 * np.stack([slow(d, 40 + c, 2.2) for c in range(2)], 1)) * sm(np.clip((v - .22) / .8, 0, 1.1) ** 1.5) * .36; y = mur + tif + urla + ro; w = reverb(hp(y, 200), 2.8, -7, .09, 3800)[:len(y)]; return y + np.pad(w, ((0, len(y) - len(w)), (0, 0)))

def make(name, d=None, seed=0, **k):
    f, g = G[name]; y = stereo(f(**({'d': d} if d else {}), seed=seed, **k)); return y / (np.abs(y).max() + 1e-9) * db(g)
