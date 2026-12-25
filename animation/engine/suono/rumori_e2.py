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
