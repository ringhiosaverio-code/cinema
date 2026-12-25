"""New noises of episode 2, made of the same matter. Importing this adds them to the bench"""
from rumori import *
from rumori import G, sound, WOOD, IRON, modes, grains, knock_
def _put(y, x, t, g=1.): i = n(t); k = min(len(x), len(y) - i); k > 0 and y.__setitem__(slice(i, i + k), y[i:i + k] + x[:k] * g); return y
def _hit(M, seed=0, d=1., ms=2.5): x = np.zeros(n(d)); c = noise(.004, seed)[:n(.004)] * np.exp(-tt(.004) * 1000 / ms * .9); x[:len(c)] = c; return norm(modes(x, M))
@sound(-15)
def cuore(d=0, seed=0): y = np.zeros(n(.9)); a = thump(62, 38, .20, .04, seed); b = thump(70, 44, .16, .03, seed + 1); return lp(_put(_put(y, a, .02), b, .30, .7), 300)
@sound(-24)
def pane(d=0, seed=0): y = np.zeros(n(.4)); _put(y, thump(150, 88, .14, .10, seed), 0); _put(y, knock_(1.1, seed, .3), .004, .35); g = grains(.12, 900, 1800, 6000, seed); return _put(y, norm(g), .02, .16)
@sound(-25)
def gesso(d=1.2, seed=0):
    g = rng(seed); y = np.zeros(n(d)); t = .02
    while t < d - .08: L = min(d - t - .02, g.uniform(.09, .30)); q = bp(noise(L, int(g.integers(1e6))), 2300, 6800) * np.sin(np.pi * np.linspace(0, 1, n(L)) ** .7) ** .6 * (.6 + .4 * np.sin(tt(L) * 2 * np.pi * g.uniform(60, 110))); _put(y, q, t, g.uniform(.5, 1)); _put(y, knock_(2.2, int(g.integers(99)), .08), t, .5); t += L + g.uniform(.02, .10)
    return y
@sound(-29)
def scrive(d=1.2, seed=0):
    g = rng(seed + 5); y = np.zeros(n(d)); t = .02
    while t < d - .06: L = min(d - t - .02, g.uniform(.05, .20)); q = bp(noise(L, int(g.integers(1e6))), 3200, 9000) * np.sin(np.pi * np.linspace(0, 1, n(L))) ** .7; _put(y, q, t, g.uniform(.4, 1)); t += L + g.uniform(.01, .07)
    return y
@sound(-31)
def gessetto(d=.45, seed=0): return scrive(d or .45, seed=seed + 3) # a short line of chalk
@sound(-20)
def corpo(d=0, seed=0): return G['colpo_corpo'][0](seed=seed)
@sound(-20)
def vagito(d=2.4, seed=0):
    """the first cry: short, high, rough, and a breath, and again"""
    d = d or 2.4; out = np.zeros(n(d)); g = rng(seed + 11); t = .05; k = 0
    while t < d - .45:
        L = min(d - t - .05, g.uniform(.35, .6)); u = np.arange(n(L)) / SR; f = 470 * (1 + .13 * np.sin(np.pi * np.clip(u / L, 0, 1)) - .10 * np.clip(u / L - .7, 0, 1)) * (1 + .02 * np.sin(2 * np.pi * 7 * u + k)); ph = 2 * np.pi * np.cumsum(f) / SR
        x = sum(np.sin(h * ph) * a for h, a in ((1, .5), (2, .8), (3, 1.), (4, .55), (5, .3), (6, .18))) * (.75 + .25 * np.sin(2 * np.pi * 34 * u)) * np.clip(u / .04, 0, 1) * np.clip((L - u) / .12, 0, 1)
        _put(out, x, t, 1. if k % 2 == 0 else .7); t += L + g.uniform(.14, .26); k += 1
    return bp(out, 350, 4200)
@sound(-24)
def canticchia(d=0, seed=0):
    """a boy hums to keep time for the threads: the lullaby of Battleworld, and the last note goes up"""
    N_ = ((523.25, 1.5), (493.88, .5), (440.0, 1.), (392.0, 1.5), (440.0, .5), (329.63, 1.), (349.23, 1.5), (392.0, .5), (440.0, 1.), (523.25, 2.6)); beat = .44; out = np.zeros(n(sum(b for _, b in N_) * beat + .5)); g = rng(seed + 5); t = .02
    for i, (f, b) in enumerate(N_):
        L = b * beat + .07; u = np.arange(n(L)) / SR; ff = f * (1 + .008 * np.sin(2 * np.pi * 5.3 * u) * np.clip(u / .35, 0, 1) - .014 * np.exp(-u / .06)); ph = 2 * np.pi * np.cumsum(ff) / SR
        x = sum(np.sin(h * ph) * q for h, q in ((1, 1.), (2, .32), (3, .10), (4, .04))) * np.clip(u / .09, 0, 1) * np.clip((L - u) / .12, 0, 1)
        _put(out, x, t, .9 if i < len(N_) - 1 else .75); t += b * beat
    return lp(out, 1900)
@sound(-14)
def applauso(d=0, seed=0):
    """one person, slow, exact"""
    out = np.zeros(n(5.2)); g = rng(seed + 9)
    for i in range(5):
        x = bp(noise(.09, seed + i), 700, 3400) * np.exp(-tt(.09) * 48); _put(out, x / max(np.abs(x).max(), 1e-6), .05 + 1.0 * i, g.uniform(.85, 1.))
    return out
@sound(-13)
def risata_doom(d=0, seed=0):
    """short, young, surprised: the only time"""
    T = takes('risa', 'c6') or takes('risa')
    if not T: return noise(.1) * 0
    x = resample(T[seed % len(T)], .93); k = min(len(x), n(2.2)); y = x[:k].copy(); f = min(n(.25), k); y[-f:] *= np.linspace(1, 0, f); return y
@sound(-22)
def metallo_vibra(d=1.6, seed=0): t = tt(d); e = np.clip(t / .15, 0, 1) * np.clip((d - t) / .5, 0, 1); x = noise(d, seed) * e * (.55 + .45 * np.sin(2 * np.pi * 31 * t)); return modes(x * .02, [(212, .3, 1), (431, .4, .8), (977, .5, .5), (1716, .4, .25)])
@sound(-17)
def coperchio(d=0, seed=0): y = np.zeros(n(1.3)); q = _hit([(620, .35, 1), (1130, .45, .9), (1890, .3, .6), (2950, .2, .35)], seed, 1.); [_put(y, q, t, a) for t, a in ((0, 1), (.13, .45), (.22, .28), (.29, .18), (.345, .12))]; return y
@sound(-13)
def ali_grandi(d=0, seed=0): # steel wings that open and take the air
    y = np.zeros(n(1.5)); w = bp(noise(.6, seed), 90, 900) * np.sin(np.pi * np.linspace(0, 1, n(.6)) ** .6) ** 1.6; _put(y, norm(w), .05, 1.); [_put(y, _hit([(1450 + 130 * i, .10, 1), (2700 + 170 * i, .07, .6)], seed + i, .2), .02 + .022 * i, .16) for i in range(9)]; return y
@sound(-15)
def scudo_lancia(d=.8, seed=0): t = tt(d); w = bp(noise(d, seed), 300, 2600) * np.exp(-t * 3.2) * np.clip(t / .03, 0, 1); r = np.sin(2 * np.pi * (780 - 160 * t) * t) * (.5 + .5 * np.sin(2 * np.pi * 17 * t)) * np.exp(-t * 2.6); return norm(w) + .28 * r
@sound(-11)
def scudo_urta(d=0, seed=0): y = np.zeros(n(2.4)); q = _hit([(393, 1.5, 1), (806, 1.8, .9), (1361, 1.4, .7), (2093, 1.0, .5), (3270, .6, .35)], seed, 2.3, 3.5); _put(y, q, 0); return _put(y, thump(120, 60, .16, .5, seed), 0, .6)
@sound(-14)
def scudo_prende(d=0, seed=0): y = np.zeros(n(1.2)); q = _hit([(393, .35, 1), (806, .4, .7), (1361, .3, .5)], seed, .9); _put(y, q, 0, .7); return _put(y, thump(170, 90, .12, .4, seed), 0)
@sound(-12)
def legno_spacca(d=0, seed=0): y = np.zeros(n(.9)); [_put(y, knock_(.8 + .5 * i % .7, seed + i, .3), t, a) for i, (t, a) in enumerate(((0, 1), (.018, .7), (.05, .8), (.11, .4), (.19, .3)))]; return _put(y, norm(grains(.5, 1600, 600, 5000, seed, dec=.003)), .01, .35)
@sound(-20)
def vetro_tic(d=0, seed=0): return _hit([(2350, .09, 1), (3900, .07, .7), (6100, .05, .4)], seed, .4, 1.2)
@sound(-24)
def passero(d=0, seed=0):
    g = rng(seed); y = np.zeros(n(.7)); t = .02
    for _ in range(int(g.integers(2, 4))): L = g.uniform(.05, .10); q = tt(L); f = g.uniform(3600, 4600) + 1500 * np.sin(np.pi * q / L); _put(y, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * q / L) ** .8, t, 1); t += L + g.uniform(.05, .12)
    return y
@sound(-31)
def sutura(d=6., seed=0): # two worlds badly sewn: a hum with a beat, and dry air
    t = tt(d); h = sum(a * np.sin(2 * np.pi * f * t + 2 * np.sin(2 * np.pi * .13 * t + i)) for i, (f, a) in enumerate(((55, 1.), (55.9, .9), (110.6, .5), (166, .28), (221.7, .18)))); return norm(h) * (.7 + .3 * np.sin(2 * np.pi * .23 * t)) + .30 * norm(bp(noise(d, seed), 900, 3600) * (.5 + .5 * np.sin(2 * np.pi * .9 * t + 3 * np.sin(.7 * t))))
@sound(-33)
def dormienti(d=6., seed=0): # a thousand people breathing behind glass
    g = rng(seed); t = tt(d); y = np.zeros(n(d)); 
    for i in range(7): y += bp(noise(d, seed + i), 180, 900) * np.clip(np.sin(2 * np.pi * t / g.uniform(4.6, 6.4) + g.uniform(0, 6)), 0, 1) ** 1.5
    return norm(y) + .35 * norm(lp(noise(d, seed + 31), 90))
@sound(-18)
def mela(d=0, seed=0): y = np.zeros(n(.5)); return _put(y, norm(grains(.22, 2600, 900, 7000, seed, dec=.0025, env_=None)), 0)
@sound(-16)
def neve(d=0, seed=0): return norm(bp(noise(.5, seed), 2500, 8000) * np.exp(-tt(.5) * 9)) * .5
@sound(-15)
def starnuto(d=0, seed=0): # under a foot of ash: breath in, then all of it out
    y = np.zeros(n(1.1)); a = noise(.42, seed); q = tt(.42); y = _put(y, norm(bp(a, 700, 3200)) * (q / .42) ** 2.2, 0, .30); L = .20; c = norm(bp(noise(L, seed + 1), 1800, 6800)) * np.clip(tt(L) / .012, 0, 1) * np.exp(-tt(L) * 13); _put(y, c, .46, .9); V = .30; t = tt(V); f = np.interp(t, [0, .05, V], [330, 250, 130]); p = 2 * np.pi * np.cumsum(f) / SR; v = sum(np.sin(k * p) / k ** .8 for k in range(1, 14)); v = norm(bp(v, 260, 900) + .5 * bp(v, 1400, 2300)) * np.clip(t / .015, 0, 1) * np.exp(-t * 9); _put(y, v, .50, .8); return norm(lp(y, 3400))
@sound(-24)
def carte_gioco(d=0, seed=0): y = np.zeros(n(.35)); _put(y, norm(bp(noise(.10, seed), 1800, 8000)) * np.sin(np.pi * np.linspace(0, 1, n(.10))), 0, .5); return _put(y, knock_(1.7, seed, .12), .10, .8)
@sound(-17)
def aliante(d=5., seed=0): # a glider with a turbine in it
    t = tt(d); w = 1 + .012 * np.sin(2 * np.pi * 5.3 * t) + .02 * np.sin(2 * np.pi * .4 * t + seed); p = 2 * np.pi * np.cumsum(820 * w) / SR; q = 2 * np.pi * np.cumsum(96 * w) / SR; return norm(norm(np.sin(p) + .5 * np.sin(2.02 * p) + .25 * np.sin(3.1 * p)) * .28 + norm(bp(noise(d, seed), 240, 2600) * (.75 + .25 * np.sin(q))) + norm(lp(noise(d, seed + 1), 160)) * .7)
@sound(-18)
def tela(d=0, seed=0): # a line that leaves the wrist and arrives
    y = np.zeros(n(.42)); L = .13; t = tt(L); _put(y, norm(bp(noise(L, seed), 1500, 9000)) * np.clip(t / .004, 0, 1) * np.exp(-t * 22), 0, .9); f = np.interp(t, [0, L], [900, 3600]); _put(y, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26), 0, .35); return _put(y, knock_(1.5, seed, .10), .16, .7)
@sound(-20)
def vernice_strappa(d=0, seed=0): # old paint that comes away with a hand
    y = np.zeros(n(.9)); _put(y, norm(grains(.55, 900, 900, 6200, seed, dec=.004, env_=None)) * np.linspace(1, .3, n(.55)), 0, .8); return _put(y, norm(bp(noise(.35, seed), 500, 2600) * np.exp(-tt(.35) * 9)), 0, .7)
@sound(-19)
def piatti(d=0, seed=0): # bowls on bowls
    g = rng(seed); y = np.zeros(n(.9)); [_put(y, _hit([(f, .16, 1), (2.3 * f, .10, .6), (3.9 * f, .06, .35)], seed + i, .5, 1.5), .02 + .07 * i + g.uniform(0, .03), a) for i, (f, a) in enumerate(((1180, 1), (1320, .7), (1040, .5)))]; return y
@sound(-16)
def sirena(d=4., seed=0): # patrol siren, two notes, far
    t = tt(d); f = np.where(np.mod(t, 1.2) < .6, 520, 690); p = 2 * np.pi * np.cumsum(f) / SR; return norm(lp(np.sin(p) + .4 * np.sin(2 * p) + .2 * np.sin(3 * p), 1800)) * np.clip(t / .3, 0, 1) * np.clip((d - t) / .5, 0, 1)
SEGN = ((0., 62, 1.), (.40, 69, .8), (.80, 76, .9), (1.40, 74, .8), (1.70, 69, .7), (2.30, 71, 1.)) # the same instants as SEGN_T in ink/ep2b.py
@sound(-19)
def segnale(d=0, seed=0): # ten bronze rings that ask something
    y = np.zeros(n(5.6))
    for i, (t, m, a) in enumerate(SEGN): f = 440 * 2 ** ((m - 69) / 12); q = tt(3.2); x = sum(g * np.sin(2 * np.pi * f * r * (1 + .0009 * j) * q + j) * np.exp(-q / k) for j, (r, g, k) in enumerate(((.5, .55, 1.5), (1, 1, 1.2), (1.004, .8, 1.1), (2.76, .42, .7), (5.40, .20, .35), (8.93, .10, .18)))); x *= np.clip(q / .004, 0, 1); _put(y, x + .25 * bp(noise(3.2, seed + i), 3000, 9000) * np.exp(-q * 60), t, a)
    return y
@sound(-27)
def nota_cielo(d=4.5, seed=0): # one note, very high, behind the sky
    t = tt(d); e = np.clip(t / 1.1, 0, 1) ** 2 * np.clip((d - t) / 1.6, 0, 1); return sum(a * np.sin(2 * np.pi * f * t + .8 * np.sin(2 * np.pi * 4.6 * t) * t / d) for f, a in ((1975.5, 1), (1977.1, .8), (3951, .25), (987.8, .22))) * e
@sound(-21)
def bussa(d=0, seed=0): # three knuckles on a door
    y = np.zeros(n(1.1))
    for i, (t, g) in enumerate(((.0, .8), (.21, 1.), (.40, .9))): _put(y, knock_(.72 + .03 * i, seed + i, .28), t, g); _put(y, thump(118, 82, .10, .05, seed + i), t, .55 * g)
    return y

@sound(-27)
def bussa2(d=0, seed=0): # two knuckles, and an apology
    y = np.zeros(n(.9))
    for i, (t, g) in enumerate(((.0, .8), (.30, .7))): _put(y, lp(knock_(.62 + .02 * i, seed + i, .24), 2600), t, g); _put(y, thump(108, 80, .08, .05, seed + i), t, .5 * g)
    return y
@sound(-41)
def sibilo(d=8., seed=0): # so thin that nobody hears it until it stops
    t = tt(d); return sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in ((3322., 1, 0), (3325.4, .8, 1), (4983., .22, 2), (1661.5, .20, .4))) * (.86 + .14 * np.sin(2 * np.pi * .31 * t)) * np.clip(t / 2.5, 0, 1) * np.clip((d - t) / .05, 0, 1)
@sound(-20)
def sedia_cade(d=0, seed=0): # it tips, it lands on its back, it bounces once
    y = np.zeros(n(1.5)); _put(y, bp(noise(.30, seed), 260, 1500) * np.linspace(.1, 1, n(.30)) ** 2, 0, .16)
    for i, (t, g) in enumerate(((.42, 1.), (.455, .7), (.70, .42), (.80, .20), (.88, .10))): _put(y, knock_(.50 + .07 * (i % 3), seed + i, .30), t, g); _put(y, thump(96, 62, .13, .06, seed + i), t, .8 * g)
    return y
def _monte(d, seed, C, su): # something as large as a landscape, with lungs. Enough middle in it for a telephone
    e = bell(d, su, 1.15); a = np.stack([swept(d, curve(d, C, True), .55, seed + c) * e for c in range(2)], 1); b = stereo(norm(bp(noise(d, seed + 7), 260, 820) * rough(d, 8, seed) * e ** 1.4)) * .20; return a + b + stereo(norm(lp(noise(d, seed + 4), 85)) * e) * .8
@sound(-21)
def monte_dentro(d=3.2, seed=0): d = d or 3.2; return _monte(d, seed, [(0, 80), (d * .7, 250), (d, 170)], .66)
@sound(-20)
def monte_fuori(d=4., seed=0): d = d or 4.; return _monte(d, seed + 20, [(0, 210), (d * .25, 180), (d, 62)], .20)
def _onda(d, seed, w=1.): # black water, a wooden post, a little air that gets caught
    g = rng(seed); e = bell(d, .38, 1.3); y = lp(bp(noise(d, seed), 260, 1500) * rough(d, 11, seed) * e, 2200); y = norm(y) * .6 + norm(lp(noise(d, seed + 1), 130)) * e * .5 * w
    for i in range(3 + seed % 3): t0 = d * (.34 + .13 * i) + g.uniform(-.05, .05); q = tt(.16); f = g.uniform(300, 520); _put(y, np.sin(2 * np.pi * (f * q + f * 1.9 * q * q)) * np.exp(-q * 26) * np.clip(q / .006, 0, 1), t0, g.uniform(.10, .26))
    return y
@sound(-24)
def onda(d=2.4, seed=0): return _onda(d or 2.4, seed)
@sound(-34)
def lago(d=8., seed=0):
    d = d or 8.; out = bus(d + 3); g = rng(seed + 5); t = -.4
    while t < d: put(out, stereo(_onda(g.uniform(1.9, 3.1), int(g.integers(1, 9999))), g.uniform(-.7, .7)), max(0, t), g.uniform(.35, 1.)); t += g.uniform(1.5, 2.9)
    return out[:n(d)]
@sound(-20)
def pianto_bimbo(d=9., seed=0):
    """a child who cries somewhere far below: the real voice of ours, slow, with the breath between one sob and the next; it comes from inside"""
    out = np.zeros(int(SR * d)); q = np.random.default_rng(5); t = .1; k = 0
    while t < d - 1.2:
        x = bimbo_([(74 - k % 2, .34), (71, .30), (67 - k % 3, .75)], .40, k, vow='a'); x = x if x.ndim == 1 else x.mean(1); n = len(x); u = np.arange(n) / SR; x = x * (.72 + .28 * np.sin(2 * np.pi * 5.8 * u + k)) * np.minimum(1, u / .08) * np.minimum(1, (n / SR - u) / .25); i = int(t * SR); m = min(n, len(out) - i); out[i:i + m] += x[:m] * (.75 + .25 * q.random()); t += n / SR + q.uniform(.28, .62); k += 1
    out = lp(out, 2600); return fade(out / (np.abs(out).max() + 1e-9) * .5, .05, .8)
