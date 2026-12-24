"""Things in people's hands."""
import numpy as np
from .core import *; from .rig import *; from .build import *; from .town import *; from .hair import nz
WOODP = mat('wood', '#a8743f', '#8a5a2e', p=(.05, 0, .6, .003)); IRONP = mat('metal', '#3a3c46', '#7b8494', '#cfd8e4', '#14141c', p=(.1, .6, .3, 0, 0)); STRAW = mat('flat', '#d9b45f', hatch=.4); BREADP = mat('flat', '#d38c45', line=1.); TIN = mat('metal', '#6d7684', '#b7c2d0', '#eef4fb', '#2a2e3a', p=(.1, .5, .1, 0, 0)); CLOTHP = mat('flat', '#f1e7d6', fold=.6, two=1)
_m = {}
def once(k, f):
    if k not in _m: _m[k] = f()
    return _m[k]
def axis(a, b, up=(0, 1, 0)):
    """a frame at a whose z looks to b"""
    a, b = np.asarray(a, float), np.asarray(b, float); z = nz(b - a); x = np.cross(up, z); x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-4 else np.array([1., 0, 0]); y = np.cross(z, x); m = np.eye(4); m[:3, :3] = np.stack([x, y, z], 1); m[:3, 3] = a; return m
def fist(C, n, S='R'): return C.hand(n, S)
def between(C, n): # a frame between two hands: x from the right to the left one, y up
    a, b = C.hand(n, 'R')[:3, 3], C.hand(n, 'L')[:3, 3]; x = nz(b - a); z = nz(np.cross(x, [0, 1, 0])); y = np.cross(z, x); m = np.eye(4); m[:3, :3] = np.stack([x, y, z], 1); m[:3, 3] = (a + b) / 2; return m, np.linalg.norm(b - a)
def shovel(): return join([cyl(.014, 1.75, (0, 0, .28), 10, rot=RX(90)), extrude([(-.11, 0), (.11, 0), (.12, .30), (-.12, .30)], .008, (0, 0, 0), r=RX(90), g=1), box(.24, .035, .010, (0, .0, .30), g=1)])
def peel(): m = extrude([(-.05, .0), (-.16, .10), (-.17, .42), (-.10, .50), (.10, .50), (.17, .42), (.16, .10), (.05, 0)], .014, (0, 0, 0), r=RX(90)); m = move(m, (0, 0, -.5)); return join([m, cyl(.015, 1.7, (0, -.006, -.02), 10, rot=RX(90))])
def broom(): return join([cyl(.013, 1.35, (0, 0, .28), 8, rot=RX(90)), turned([(.02, .30), (.05, .22), (.085, .02), (.06, 0)], n=10, g=1, rot=RX(90))])
def tray(w=.56, d=.34): return join([box(w, .012, d, (0, 0, 0)), box(w, .028, .012, (0, 0, d / 2)), box(w, .028, .012, (0, 0, -d / 2)), box(.012, .028, d, (w / 2, 0, 0)), box(.012, .028, d, (-w / 2, 0, 0))])
def rolls(n=4, m=2, w=.52, d=.28, seed=1): q = np.random.default_rng(seed); return join([loaf((w * ((i + .5) / n - .5), .012, d * ((j + .5) / m - .5)), .15, .045, q.uniform(-14, 14)) for i in range(n) for j in range(m)])
def bucket(r=.15, h=.27): # groups 0 wood 1 iron 2 water
    return join([turned([(r * .8, 0), (r, h), (r * .93, h), (r * .76, .02), (0, .02)], n=18), turned([(r * .845, .05), (r * .86, .05), (r * .875, .085), (r * .855, .085)], n=18, g=1), turned([(r * .97, h * .78), (r * .985, h * .78), (r * 1., h * .88), (r * .985, h * .88)], n=18, g=1), rope([(r * np.cos(a), h - .01 + (r * 1.15) * np.sin(a), 0) for a in np.linspace(0, np.pi, 13)], .006, 6, g=1), flat([(r * .94 * np.cos(a), h * .86, -r * .94 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 18, endpoint=False)], [tuple(range(18))], g=2)])
def bowl(r=.085, h=.06): return turned([(r * .4, 0), (r * .8, h * .35), (r, h), (r * .93, h), (r * .7, h * .4), (0, h * .15)], n=20)

def club(): # M'Baku's: a trunk hooped with iron. groups 0 wood 1 iron 2 leather; held at the origin, head towards +z
    q = turned([(.0, -.30), (.030, -.30), (.034, -.27), (.022, -.24), (.021, .30), (.034, .52), (.062, .78), (.080, 1.00), (.078, 1.10), (.05, 1.15), (0, 1.16)], n=16, rot=RX(90)); r = [turned([(a - .004, z - .022), (a + .012, z - .018), (a + .012, z + .018), (a - .004, z + .022)], n=16, g=1, rot=RX(90)) for a, z in ((.052, .70), (.071, .86), (.082, 1.03))]; st_ = [turned([(.018, 0), (.012, .035), (0, .040)], (0, 0, 0), n=8, g=1, rot=RZ(-90)).xf(X4((0, 0, z), 0, RZ(a) @ np.eye(3))) for z, k in ((.78, 5), (.945, 6)) for a in np.arange(k) * 360 / k]; st_ = [move(m, (0, 0, 0)) for m in st_]
    for m, (z, k, i) in zip(st_, [(z, k, i) for z, k in ((.78, 5), (.945, 6)) for i in range(k)]): a = np.radians(i * 360 / k); m.P = f4(m.P + np.array([np.cos(a), np.sin(a), 0]) * (.066 if z < .8 else .078)); m.R = m.P.copy()
    return join([q] + r + st_ + [turned([(.026, -.24), (.027, -.22), (.026, .16), (.022, .18)], n=14, g=2, rot=RX(90))])
CLUBM = [mat('wood', '#6d452a', '#54331f', p=(.06, 0, .8, .003)), IRONP, mat('bands', '#2f2320', '#453228', p=(30, .2))]
def cadono(P0, V0, T=4., r=.04, e=.38, mu=2.0, floor=lambda x, z: 0., t0=None, hz=120):
    """round things that fall, bounce and roll until they stop: weight, restitution, friction. Returns f(seconds) -> places, turns (radians, axis)"""
    P0, V0 = np.asarray(P0, float).copy(), np.asarray(V0, float).copy(); n = int(T * hz) + 1; dt = 1 / hz; X = np.empty((n, len(P0), 3)); A = np.empty((n, len(P0), 3)); p, v = P0, V0; w = np.zeros_like(p); a = np.zeros_like(p); t0 = np.zeros(len(p)) if t0 is None else np.asarray(t0, float)
    for i in range(n):
        X[i] = p; A[i] = a; go = (i * dt >= t0)[:, None]; v = v + go * np.array([0, -9.81, 0]) * dt; q = p + go * v * dt; y = np.asarray(floor(q[:, 0], q[:, 2])) + r; hit = q[:, 1] < y; q[:, 1] = np.where(hit, y, q[:, 1]); vy = np.where(hit, np.where(-v[:, 1] > .45, -v[:, 1] * e, 0), v[:, 1]); s = np.hypot(v[:, 0], v[:, 2]); k = np.where(hit, np.maximum(0, 1 - np.where(vy > 0, .18, mu * dt / np.maximum(s, 1e-6))), 1.); v = np.stack([v[:, 0] * k, vy, v[:, 2] * k], 1); w = np.where(hit[:, None], np.stack([v[:, 2], 0 * s, -v[:, 0]], 1) / r, w); a = a + w * dt * go; p = q
    def f(t): k = float(np.clip(t * hz, 0, n - 1.001)); i = int(k); u = k - i; return X[i] * (1 - u) + X[i + 1] * u, A[i] * (1 - u) + A[i + 1] * u
    return f
def giri(P_, A): # matrices of things that turned by A
    th = np.linalg.norm(A, axis=1); k = A / np.maximum(th, 1e-9)[:, None]; c, s = np.cos(th), np.sin(th); K = np.zeros((len(P_), 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -k[:, 2], k[:, 1], k[:, 2], -k[:, 0], -k[:, 1], k[:, 0]; R = np.eye(3) + s[:, None, None] * K + (1 - c)[:, None, None] * (K @ K); return np.concatenate([R, np.asarray(P_, float)[:, :, None]], 2).astype('f4')
