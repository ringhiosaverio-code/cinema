"""Helios, the noon the Balance threw a stone: a ring of green fire that puts to sleep row after row, children handed down over the heads, the cistern let into the sand, steam, and a street behind the Gate."""
import numpy as np
from .helios import *
from .helios import BRONZE, IRON, DARKW, RED, RED2, TRIM, SAND, TURQ, OCRA, GRAN, BEAM, BLACK
from .town import house, ball_
from .props import cadono, giri, axis, once
from .crowd import Crowd
from . import fx as FX, luoghi as Lu
AP, AL, XG = 242., 219., -RS - 2.6                 # the way into the pits, the lever, the leaves of the Gate
def at_(a, r=41.9, y=0.): t = np.radians(a); return np.array([np.cos(t) * r, y, np.sin(t) * r])
def yw_(a): t = np.radians(a); return float(np.degrees(np.arctan2(-np.cos(t), -np.sin(t))))
def mix(a, b, k): f = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float); c = f(a) * (1 - k) + f(b) * k; return '#%02x%02x%02x' % tuple(int(round(x)) for x in c)
def split_(m, n, c, up): # the triangles on one side of a plane
    q = ((m.P[m.T].mean(1) - c) @ n > 0) == up; r = m.copy(); r.T = m.T[q]; r.G = m.G[q]; return r
WHITE = '#f4ead8'
class Fuga(Arena):
    def __init__(s):
        super().__init__(); s.dopo(); s.fila = lambda t: 99.; s.vapore = lambda t: 0.; s.liv = lambda t: -.4; s.fr = lambda t: 0.; s.grata = lambda t: 3.05; s.leva = lambda t: 0.; s.aperte = lambda t: 0.; s.bimbi = lambda t: False; s.taglio = s.crollo = s.colpo = s.ante = s.scatto_ = None; s.XP = X4(at_(AP), yw_(AP)); s.XL = X4(at_(AL), yw_(AL)); s.calca = None
    def L(s, x, y, z, a=AP): """a point of the porch (x along the wall, z towards the sand)"""; return (X4(at_(a), yw_(a)) @ np.array([x, y, z, 1.]))[:3]
    def build(s):
        super().build(); XP, XL = s.XP, s.XL; pl = mat('stone', '#d98a62', '#b86a4a', '#eaa67c', p=(.62, 1.1, .016, .8, .4, 0, 0, 0)); s.pl = pl
        # the porch of the pits: two piers, nine wedges, a course of blocks; every piece can fall
        s.put(join([box(.95, 2.25, 2.3, (x, 0, 1.15)) for x in (-2.0, 2.0)] + [box(1.12, .22, 2.46, (x, 2.12, 1.15), g=1) for x in (-2.0, 2.0)] + [box(3.04, .13, .42, (0, 0, 1.96), g=1)]), [pl, TRIM], xf=XP)
        s.put(join([box(.06, 3.4, 2.2, (x, 0, 1.1)) for x in (-1.53, 1.53)]), mat('flat', '#5a2c26', black=-2), xf=XP); P, C = [], []
        for k in range(9): b = np.pi * (k + .5) / 9; P.append(box(.63, .62, 2.3, (0, -.31, 0), r=RZ(np.degrees(b) - 90), g=k % 2)); C.append((np.cos(b) * 1.80, 2.30 + np.sin(b) * 1.80, 1.15))
        for k in range(5): P.append(box(1.02, .58, 2.34, (0, -.29, 0))); C.append((-2.08 + 1.04 * k, 4.72, 1.15))
        for x in (-1, 1): P.append(box(.78, .62, 2.3, (0, -.31, 0))); C.append((x * 2.06, 4.10, 1.15)); P.append(box(.66, .80, 2.3, (0, -.40, 0))); C.append((x * 2.12, 2.72 + .70, 1.15))
        for k in range(3): P.append(box(1.86, .24, 2.6, (0, -.12, 0), g=1)); C.append((-1.88 + 1.88 * k, 5.13, 1.15))
        s.conci = P; s.cc = np.array(C); s.cw = (np.c_[s.cc, np.ones(len(C))] @ XP.T)[:, :3]
        xs = np.arange(-1.40, 1.41, .28); s.grata_ = join([cyl(.030, 3.1, (x, -.10, 0), 7) for x in xs] + [cyl(.030, .16, (x, -.26, 0), 6, r2=.004) for x in xs] + [box(2.9, .075, .06, (0, y, 0)) for y in (0, .58, 1.16, 1.74, 2.32)])
        # two hooded guardians of stone, as everywhere in His world
        g = Crowd(['doom'], do='forte', n=1, cells=(.024,)).M[0][0][0].copy(); g.A[:, 4:7] = 1; g.G[:] = 0; hd = turned([(.0, 2.02), (.07, 1.995), (.135, 1.92), (.168, 1.80), (.172, 1.66), (.20, 1.55), (.30, 1.44), (.33, 1.36), (.0, 1.30)][::-1], n=18); hd.P = f4(hd.P * [1, 1, 1.18] + [0, 0, .015]); hd.P[:, 2] -= .10 * np.clip((hd.P[:, 1] - 1.75) / .25, 0, 1); hd = Mesh(hd.P, hd.T); vo = ball_((0, 0, 0), 1.); vo.P = f4(vo.P * [.105, .165, .05] + [0, 1.735, .168]); vo.G[:] = 1; hd.G[:] = 0; g = join([g, hd, vo]); s.st_ = g; s.sm = [mat('flat', '#dba07a', '#a5694e', line=1.1, black=-2), mat('flat', '#5a2c26', line=0)]; K = 2.55; n_ = nz(np.array([-.42, 1., .10])); c_ = np.array([0, 1.16, 0]); s.s_su, s.s_giu = split_(g, n_, c_, True), split_(g, n_, c_, False); s.sn = n_
        s.xs = [XP @ X4((x, 1.15, 1.25), 0, s=K) for x in (-4.5, 4.5)]; s.put(join([box(1.9, .95, 1.9, (x, 0, 1.25)) for x in (-4.5, 4.5)] + [box(2.1, .22, 2.1, (x, .95, 1.25), g=1) for x in (-4.5, 4.5)]), [pl, TRIM], xf=XP); s.put(g, s.sm, xf=s.xs[1])
        # the lever, three metres up, meant for a man with a ladder; the stone doors at the foot of the wall
        s.put(join([cyl(.42, .10, (0, 3.26, .02), 24, rot=RX(90)), cyl(.12, .26, (0, 3.26, .02), 14, g=1, rot=RX(90)), box(.10, 2.82, .08, (.0, .35, .06), g=1), box(.36, .10, .12, (0, 1.6, .06), g=1)]), [BRONZE, IRON], xf=XL); s.lv = join([cyl(.032, .86, (0, 0, 0), 10, rot=RX(90)), cyl(.052, .22, (0, 0, .70), 10, g=1, rot=RX(90))]); s.oa = np.array([a for a in np.arange(196.5, 530, 7.5) if min(abs(a - AP), abs(a - 270), abs(a - 298), abs(a - 360), abs(a - 422), abs(a - 478), abs(a - AL)) > 4.6 or abs(a - AL - 4) < 1])
        s.oa = np.r_[s.oa, AL - 4.3, AL + 4.3]; hole = join([extrude([(-.62, 0), (.62, 0), (.62, .55), (.44, .92), (0, 1.08), (-.44, .92), (-.62, .55)], .05), ]); rim = join([box(.24, .34, .30, (np.cos(b) * .80, .42 + np.sin(b) * .78, .08), r=RZ(np.degrees(b) - 90)) for b in np.linspace(0, np.pi, 8)] + [box(.24, .46, .30, (x * .80, 0, .08)) for x in (-1, 1)]); O = [X4(at_(a, 41.93), yw_(a)) for a in s.oa]; s.put(join([hole.xf(o) for o in O]), BLACK); s.put(join([rim.xf(o) for o in O]), TRIM); s.lastra = extrude([(-.60, 0), (.60, 0), (.60, .55), (.43, .90), (0, 1.05), (-.43, .90), (-.60, .55)], .12, (0, 0, .10)); s.OX = np.stack([o[:3] for o in O])
        # two columns beside the Gate
        fu = lambda y0, y1, g=0: turned([(0, y0), (.56, y0), (.52, y1), (0, y1)], n=16, g=g); s.put(join([box(1.5, .35, 1.5, (0, 0, 0), g=1), fu(.35, 6.4), turned([(.52, 6.4), (.80, 6.75), (.80, 6.95), (0, 6.95)], n=16, g=1), box(1.7, .3, 1.7, (0, 6.95, 0), g=1)]), [pl, TRIM], xf=X4((-38.4, 0, -6.1))); s.put(join([box(1.5, .35, 1.5, (0, 0, 0), g=1), turned([(0, .35), (.56, .35), (.55, 1.0), (.40, 1.16), (.18, 1.05), (0, 1.12)], n=16)]), [pl, TRIM], xf=X4((-38.4, 0, 6.1))); s.fusti = [fu(-.95, .95), fu(-.95, .95), join([turned([(.52, -.35), (.80, 0), (.80, .2), (0, .2)], n=16, g=1), box(1.7, .3, 1.7, (0, .2, 0), g=1)])]
        # the stairs of the box of honour: twenty steps along the wall
        s.put(stairs(1.9, 20, .23, .34), s.pl, xf=s.scala_()); s.put(join([rope([tuple(s.SC + s.SD * 6.9 + s.SN * 1.02 + [0, .95, 0]), tuple(s.SC + s.SN * 1.02 + [0, 5.55, 0])], .05, 7)] + [cyl(.032, .95, tuple(s.SC + s.SD * u + s.SN * 1.02 + [0, 4.6 * (1 - u / 6.8), 0]), 7) for u in np.arange(.1, 6.9, .85)]), BRONZE)
        s.sassi = [rock(1., i, (0, 0, 0), .9) for i in range(5)]
        s.strada()
        # water keeps its level, sand does not: so it lies in pools
        xs = np.linspace(-RS, RS, 85); m = ground(-RS, RS, -RS, RS, None, (84, 84)); c = m.P[m.T].mean(1); r = np.hypot(c[:, 0], c[:, 2]); ok = (r < RS + .4) & (np.hypot(c[:, 0] - 14.2, c[:, 2]) > 5.3) & (np.hypot(c[:, 0] + 14.2, c[:, 2]) > 5.3); m.T = m.T[ok]; m.G = m.G[ok]; s.wat = m; s.wr = np.hypot(m.P[:, 0], m.P[:, 2]); s.wm = mat('water', '#5a9aa0', '#8fc4c0', '#ffffff', '#3f7480', p=(.022,), scale=1.6)
    SC, SD = np.array([6.3, 0, -40.55]), np.array([.958, 0, .287]); SN = np.array([-.287, 0, .958])
    def scala_(s): m = np.eye(4); m[:3, :3] = np.stack([s.SN, [0, 1, 0], s.SD], 1) if np.linalg.det(np.stack([s.SN, [0, 1, 0], s.SD], 1)) > 0 else np.stack([-s.SN, [0, 1, 0], s.SD], 1); m[:3, 3] = s.SC + s.SD * 6.8; return m
    def gr(s, u, n=0.): """a point of those stairs: u metres down, n towards the sand"""; q = s.SC + s.SD * u + s.SN * n; return np.array([q[0], 4.6 - .23 * np.ceil(np.clip(u, 0, 6.8) / .34 - 1e-6), q[2]])
    def floor(s, x, z):
        d = np.array([x, 0, z]) - s.SC; u, n = d @ s.SD, d @ s.SN
        if 0 <= u < 6.8 and abs(n) < 1.0: return 4.66 - .23 * u / .34 # a ramp for the hips: the feet find the steps
        if x < -RS and abs(z) < 6.4: return 0.
        return super().floor(x, z)
    def strada(s):
        """a straight street, full of light: shops, washing, a dog running away"""
        q = np.random.default_rng(12); hm = [mat('flat', '#e3a07a', '#b9705a', line=1.), mat('flat', '#f2cfa8', '#cf9f80', line=1.), mat('flat', '#4a5a70', line=.7), mat('flat', '#c8654a', '#9a4a3a', line=1.), mat('wood', '#4f8a8c', '#3f7274', p=(.09, 1, .4, .004)), mat('flat', '#3a2a2e', line=.7), mat('flat', '#ffd98a', glow=.2, line=.7), mat('flat', '#5f8a4c', line=1.)]; T = [(1, 1, 1, 0), (1.05, .94, .86, 0), (.96, .90, .92, 0), (1.06, 1.0, .90, 0)]
        for sd in (1, -1):
            x = -51.5; k = 0
            while x > -170: w = float(q.choice([6.5, 8., 9.5])); m = house(w, int(q.integers(1, 3)), 7, 900 + k * 2 + (sd > 0), roof='piano', shop=bool(k % 2), balcony=.5, y0=-.3, lit=0.)[0]; s.put(m, hm, xf=X4((x - w / 2, 0, sd * 6.0), 180 if sd > 0 else 0), tint=T[(k + (sd > 0)) % 4]); x -= w + .02; k += 1
        g = ground(-172, -RS - .5, -6.4, 6.4, lambda x, z: .012 * np.sin(x * 1.9) * np.cos(z * 1.4), (130, 12)); s.put(g, mat('stone', '#efc79a', '#dcae80', '#f8dab4', p=(.9, 1.3, .018, .5, .25, 0, 0, 0)), flags=2)
        R, S_ = [], [[], [], [], []]
        for i, x in enumerate((-56, -61.5, -68, -74, -83, -92, -101)):
            h = 5.4 + .7 * (i % 3); R.append(rope([(x, h, -6), (x + .1, h - .55, 0), (x, h + .2, 6)], .018, 5))
            for j in range(4): z = -4 + 2.3 * j + q.uniform(-.3, .3); w = q.uniform(.5, .85); y = h - .50 + abs(z) * .075; S_[(i + j) % 4].append(sheet([(x, y, z - w), (x, y, z + w), (x + .16, y - q.uniform(.9, 1.5), z + w * .95), (x - .10, y - q.uniform(.9, 1.5), z - w * .95)], (5, 5), bulge=.10))
        s.put(join(R), mat('flat', '#5a4034', line=0)); [s.put(join(a), mat('flat', c, two=1)) for a, c in zip(S_, ('#f8f1e2', '#1f9a9c', '#e0a030', '#d8604a'))]
        for x, z, h in ((-96, 15, 26), (-128, -14, 31), (-175, 4, 36)): s.put(join([facet(turned([(0, h), (4.2, h), (4.2, h - 1.2), (3.7, h - 1.6), (3.9, 0)][::-1], (x, 0, z), n=9))]), RED); s.put(s.disc, BRONZE, xf=X4((x + 4.2, h - 6, z), s=.72))
        aw = [sheet([(x - 1.6, 2.75, sd * 5.95), (x + 1.6, 2.75, sd * 5.95), (x + 1.6, 2.25, sd * 4.5), (x - 1.6, 2.25, sd * 4.5)], (8, 3), bulge=.06) for x, sd in ((-59, 1), (-66, -1), (-78, 1), (-86, -1))]; s.put(join(aw[::2]), TURQ); s.put(join(aw[1::2]), OCRA)
        from .wear import ball; s.cane = join([ball((0, .42, 0), .13, 8, (1, 1.05, 2.1)), ball((0, .56, .34), .085, 8, (1, 1, 1.35)), cyl(.012, .30, (0, .48, -.24), 5, rot=RX(-55)), ball((.05, .64, .30), .03, 5, (1, 1.6, .7)), ball((-.05, .64, .30), .03, 5, (1, 1.6, .7))]); s.zampa = cyl(.022, .36, (0, -.36, 0), 6)
    # ----- what happens
    def scatto(s, t0, dove, molla):
        """the pin is out: three tons go down the well, the other arm whips up. dove(t): where the belt is; molla: when it breaks"""
        s.scatto_ = t0; f = lambda t: 25. if t < t0 + .06 else 25 + 23.5 * min(1., ((t - t0 - .06) / .34) ** 1.7) - 2.6 * np.exp(-3.2 * max(0, t - t0 - .40)) * np.sin(13 * max(0, t - t0 - .40)) * (t > t0 + .40); s.tilt = f; sw = s.swing; s.swing = lambda t: sw(t) if t < t0 else 7 * np.exp(-.8 * (t - t0)) * np.sin(3.4 * (t - t0)); s.legata = lambda t: t < t0; r0 = s.rig
        tip = lambda t: np.array([15.3 * np.cos(np.radians(f(t))), s.H_ + 15.3 * np.sin(np.radians(f(t))), 0]); s.punta = tip
        def rig(t):
            if t < t0: return r0(t)
            a = tip(t)
            if t < molla: b = np.asarray(dove(t), float); return FX.hang(a, b, max(22.6, np.linalg.norm(b - a) * 1.004), None, 60)
            u = t - molla; th = 1.9 * np.exp(-.5 * u) * np.cos(2.0 * u + .2); l = np.linspace(0, 22.6, 60)[:, None]; w = th * (1 - .35 * l / 22.6) + .25 * np.exp(-u) * np.sin(l * .5 - 9 * u); return a + np.concatenate([np.sin(w), -np.cos(w), 0 * w], 1).cumsum(0) * (22.6 / 60)
        s.rig = rig
    def ondata(s, t0): # the cistern
        s.leva = lambda t: np.clip((t - t0) / .32, 0, 1) ** 1.6; s.aperte = lambda t: np.clip((t - t0 - .30) / .28, 0, 1) if t < t0 + 9 else 0.; s.liv = lambda t: -.4 if t < t0 + .45 else np.interp(t, [t0 + .45, t0 + 2.5, t0 + 8, t0 + 26, t0 + 45], [.02, .10, .10, .0, -.020]); s.fr = lambda t: 42 - 42 * np.clip((t - t0 - .55) / 2.6, 0, 1) ** .8
    def look(s, C):
        pg, t, tw = C.pg, C.t, C.tt; v = float(np.clip(s.vapore(tw), 0, 1)); s.look_ = dict(s.look0) if hasattr(s, 'look0') else {}; e = pg.eye
        if v > 0: s.look_.update(fog0=60 * (1 - v) + 3.2 * v, fog1=float(np.exp(np.log(2400) * (1 - v) + np.log(40) * v)), fog=mix('#e9b9a0', WHITE, min(1, v * 1.6)), fogmax=.75 + .20 * v, vig=.22 * (1 - .5 * v), hk=.95 - .25 * v)
        g_ = s.gate
        if s.ante is not None and t >= s.ante: s.gate = lambda t: 2. # down in the street, not on its hinges
        out = super().look(C); s.gate = g_; far = np.hypot(e[0], e[2]) > RS + 1
        s.porticato(C); s.bocche(C); s.anello(C); s.muta(C) if s.bimbi(t) else None; s.pezzi(C); s.folla_(C) if s.calca else None
        lv = float(s.liv(tw))
        if lv > -.3: m = s.wat; q = m.copy(); fr = float(s.fr(tw)); q.P = q.P.copy(); q.P[:, 1] = np.where(s.wr > fr, lv + .05 * np.exp(-np.abs(s.wr - fr) * .7) * (fr > .5), -.4); pg.draw(q, s.wm)
        if v > .02: # steam in cards, near and far
            r = np.random.default_rng(8); n = 46; d = r.uniform(3.4, 30, n) ** 1.0; a = r.uniform(-.75, .75, n); f = nz((np.asarray(C.at, float) - e) * [1, 0, 1]); si = np.cross(f, [0, 1, 0]); P_ = e + f * d[:, None] + si * (a * d)[:, None]; P_[:, 1] = r.uniform(.2, 7, n) + .5 * np.sin(tw * r.uniform(.3, .8, n) + d); P_ += np.stack([np.sin(tw * .25 + d), 0 * d, np.cos(tw * .21 + a * 7)], 1) * .8; w = r.uniform(3, 6.5, n) * (.6 + d / 26); FX.cards(C, P_, w, w * .72, FX.SMOKE(tw * .55, '#fffaf0', '#f3e6d2', '#d9c2aa', a=.40 * v, ink=.12, soft=2.2), seed=r.uniform(0, 9, n), alpha=np.clip((d - 3) / 5, .12, 1))
        if v > .02: st_, sk = out; d = nz(np.array(s.sd, float)); k = min(1, v * 1.15); return st_, sky(zenith=mix('#12808f', WHITE, k), horizon=mix('#e9e2b4', WHITE, k), ground=mix('#e8bd84', WHITE, k), clouds=.40 * (1 - k), cscale=.75, clight='#fff6e0', cshade=mix('#e9b7a0', WHITE, k), cline=.55 * (1 - k), cstretch=2.2, width=.62, sundir=d)
        return out
    def porticato(s, C):
        pg, t = C.pg, C.tt; XP = s.XP
        if s.crollo is None or t < s.crollo:
            for m, c in zip(s.conci, s.cc): pg.draw(m, [s.pl, TRIM], xf=XP @ X4(c), tint=(1.07, 1.03, 1.0, 0) if False else None)
        else:
            q = np.random.default_rng(5); n = len(s.cw); f = once(('crollo', id(s)), lambda: cadono(s.cw, np.c_[q.normal(0, .5, n), q.uniform(-.4, .2, n), q.normal(0, .5, n)] + (XP[:3, 2] * .7), T=5., r=.33, e=.10, mu=7., t0=q.uniform(0, .30, n) + (5.2 - s.cw[:, 1]) * .10)); p, a = f(t - s.crollo); M = giri(p, a * .30)
            for m, x in zip(s.conci, M): X = np.eye(4); X[:3] = x; R_ = np.eye(4); R_[:3, :3] = XP[:3, :3]; pg.draw(m, [s.pl, TRIM], xf=X @ R_)
        if s.taglio is not None and t > s.taglio and (s.crollo is None or t < s.crollo + .3):
            Z = np.array([(-2.5, 4.98), (-1.75, 4.62), (-1.55, 4.18), (-.85, 4.02), (-.55, 3.55), (.10, 3.62), (.38, 3.12)]); z = (np.c_[Z, np.full(len(Z), 2.36), np.ones(len(Z))] @ XP.T)[:, :3]; k = min(1., (t - s.taglio) / .12); n = max(2, int(len(z) * k)); pg.stroke(z[:n], np.linspace(.075, .02, n), '#1a0c0c', wmax=16); h = np.exp(-1.1 * (t - s.taglio)); Lu.ribbon(C, z[:n], .05, '#fff6d8', '#ffb03a', 1.5, .9 * h, h) if h > .05 else None
        pg.draw(s.grata_, IRON, xf=XP @ X4((0, s.grata(t), 1.72)))
        if s.taglio is None or t < s.taglio: pg.draw(s.st_, s.sm, xf=s.xs[0])
        else:
            u = t - s.taglio; pg.draw(s.s_giu, s.sm, xf=s.xs[0]); d = np.array([-1., -.42, 0]); d /= np.linalg.norm(d); sl = min(u, .75); k = .30 * sl + 1.05 * sl ** 2; X = s.xs[0] @ X4(d * k / 2.55 * -1 * -1)
            if u > .75: w = u - .75; y = 3.9; T_ = np.sqrt(2 * y / 9.81); w1 = min(w, T_); X = X4((0, -4.905 * w1 ** 2, 0)) @ X; c = X[:3, 3].copy(); Q = np.eye(4); Q[:3, :3] = s.XP[:3, :3] @ RZ(74 * min(1, w1 / T_) ** 1.4) @ s.XP[:3, :3].T; h_ = c + s.XP[:3, 1] * 2.55 * 1.5; X = X4(h_) @ Q @ X4(-h_) @ X; X[1, 3] += .0
            pg.draw(s.s_su, s.sm, xf=X)
        th = 62 * float(s.leva(t)); pg.draw(s.lv, [IRON, DARKW], xf=s.XL @ X4((0, 3.26, .20), 0, RX(th)))
    def presa_leva(s, t): X = s.XL @ X4((0, 3.26, .20), 0, RX(62 * float(s.leva(t)))); return (X @ np.array([0, 0, .74, 1.]))[:3]
    def bocche(s, C):
        k = float(s.aperte(C.tt)); X = s.OX.copy(); X[:, 1, 3] += 1.0 * k; C.pg.many(s.lastra, s.pl, X, step=0)
        if k <= .02: return
        d = np.linalg.norm(s.OX[:, :, 3] - C.pg.eye, axis=1); t = C.tt
        for i in np.nonzero(d < 60)[0]:
            o, z, x = s.OX[i, :, 3], s.OX[i, :, 2], s.OX[i, :, 0]; u = np.linspace(0, 1, 9); L_ = 3.6 * k
            for j, dx in enumerate((-.34, 0, .34)): p = o + x * dx + z * (u[:, None] * L_) + np.stack([0 * u, .50 + .12 * np.sin(t * 11 + i + j) * u - .52 * u ** 2, 0 * u], 1); C.pg.stroke(p, .24 + .16 * u, ('#dff2f0', '#a9d6d6', '#f7ffff')[(j + i) % 3], wmax=60)
            r = np.random.default_rng(i); n = 7; w = np.mod(r.uniform(0, 1, n) + t * 1.5, 1); P_ = o + z * (L_ * (.55 + .8 * w))[:, None] + x * r.uniform(-.8, .8, n)[:, None] + np.stack([0 * w, .15 + .9 * np.sin(w * np.pi), 0 * w], 1); FX.cards(C, P_, .7 + 1.1 * w, .6 + .9 * w, FX.SMOKE(t, '#ffffff', '#e6f4f2', '#9cc4c4', a=.8 * k, ink=.3, soft=.5), seed=r.uniform(0, 9, n), alpha=np.sin(w * np.pi))
    def rr(s, f): k = int(min(2, f // 20)); j = f - 20 * k; r0, y0, n = s.T_[k]; return r0 + j * RUN, y0 + j * RISE
    def anello(s, C):
        f = float(s.fila(C.tt))
        if f >= 60.4: return
        r, y = s.rr(max(0., f)); a = np.radians(np.linspace(193, 527, 190)); p = np.stack([np.cos(a) * r, 0 * a + y, np.sin(a) * r], 1); t = C.tt; FX.curtain(C, p, 1.75, FX.CURTAIN(t * 1.5, '#0b7a3c', '#35e07a', '#eafff0', .98, .55), seed=2.); FX.curtain(C, p * [1.004, 1, 1.004], 3.2, FX.CURTAIN(t * .9, '#0b7a3c', '#1fae5c', '#a8ffd0', .42, .3), seed=7.); Lu.ribbon(C, p + [0, .12, 0], .16, '#6dffb0', '#eafff0', 1.5, 1.1, .95)
    def muta(s, C):
        """hundreds of children come down over the heads, like buckets at a fire"""
        k = once('muta', lambda: Crowd(['helios-35k', 'helios-42k', 'helios-55k', 'helios-65k'], do='portato', n=4, cells=(.030, .06))); q = np.random.default_rng(21); L_ = np.repeat(np.arange(196, 524, 3.0), 12); n = len(L_); st = .44; h = np.mod(q.uniform(0, 60, n) - C.tt / st, 60.); i = np.floor(h); u = np.clip((h - i - .25) / .6, 0, 1); u = u * u * (3 - 2 * u); f = i + u; f_ = float(s.fila(C.tt)); ok = (f < f_) & (np.abs(L_ - 270) > 8) & (np.abs(L_ - AP) > 0); f, L_, i = f[ok], L_[ok], i[ok]; ti = np.minimum(2, i // 20).astype(int); j = f - 20 * ti; T_ = np.array(s.T_); r = T_[ti, 0] + (np.clip(j, 0, 19.4) + .5) * RUN; y = T_[ti, 1] + np.clip(j, 0, 19.4) * RISE; a = np.radians(L_ + q.uniform(-1.2, 1.2, n)[ok] + 1.0 * np.sin(i * 2.3 + L_)); up = 1.02 + .16 * np.sin(np.pi * u[ok]); X = np.stack([np.cos(a) * r, y + up + s.alza(C.tt), np.sin(a) * r], 1); yw = np.degrees(np.arctan2(-np.cos(a), -np.sin(a))) + 60 * np.sin(i * 1.7 + L_); kd = (L_ * 7).astype(int) % 4; lb = C.x.get('libero')
        if lb is not None: D = np.asarray(lb[0], float) - C.pg.eye; v = X - C.pg.eye; m = np.linalg.norm(v - np.clip(v @ D / (D @ D), 0, 1.)[:, None] * D, axis=1) > lb[1]; X, yw, kd = X[m], yw[m], kd[m]
        k.place(X, yw, kind=kd, seed=3, scale=1.); k.draw(C, near=20, rate=.9)
    def folla_(s, C): # those who run, or press: s.calca = [(crowd, fn(t) -> X, yaw | None, rate)]
        for cr, fn, rate in s.calca:
            q = fn(C.t)
            if q is not None:
                X, yw, keep = q; v = np.asarray(C.at, float) - C.eye; L = np.hypot(v[0], v[2]); D = (X - C.eye) @ (v * [1, 0, 1] / L); lib = ~((D > -.6) & (D < L * .93) & (np.linalg.norm((X - C.eye)[:, [0, 2]] - D[:, None] * (v[[0, 2]] / L), axis=1) < .55 + .30 * np.clip(D, 0, 3))) if L < 9 else np.linalg.norm((X - C.eye)[:, [0, 2]], axis=1) > .9; keep = lib if keep is None else keep & lib # nobody of the crowd stands between us and the scene
                cr.draw(C, X=X, yaw=yw, near=15., rate=rate, keep=keep if keep is None else keep & (((X - C.eye) @ C.pg.Rc[2]) > -3))
    def pezzi(s, C):
        pg, t = C.pg, C.tt
        for i, y in enumerate((2.15, 4.05, 6.05)): # the column on the right of the Gate, until a fist takes it away
            c = np.array([-38.4, y, 6.1])
            if s.colpo is None or t < s.colpo: pg.draw(s.fusti[i], [s.pl, TRIM], xf=X4(c))
            else: f = once(('fusti', id(s)), lambda: cadono([(-38.4, 2.15, 6.1), (-38.4, 4.05, 6.1), (-38.4, 6.05, 6.1)], [(4.2, .8, 5.6), (1.4, .2, 2.4), (.5, 0, 1.2)], T=6., r=.52, e=.10, mu=3.5)); p, a = f(t - s.colpo); X = np.eye(4); X[:3] = giri(p, a * .8)[i]; pg.draw(s.fusti[i], [s.pl, TRIM], xf=X)
        if s.colpo is not None and t >= s.colpo: q = np.random.default_rng(2); n = 34; f = once(('schegge', id(s)), lambda: (cadono(np.array([-38.4, 1.7, 6.1]) + q.normal(0, .25, (n, 3)), np.c_[q.normal(4, 2.4, n), q.uniform(0, 5, n), q.normal(5, 2.4, n)], T=5., r=.07, e=.3, mu=3.), q.uniform(.05, .20, n))); (p, a), z = f[0](t - s.colpo), f[1]; M = giri(p, a); M[:, :, :3] *= z[:, None, None]; [pg.many(s.sassi[k], s.pl, M[k::5], step=0) for k in range(5)]
        if s.ante is not None and t >= s.ante: # the two leaves go down outwards, and ring
            for lf, sz, dl in ((s.leaf_, 1, 0.), (s.leaf2, -1, .16)):
                th = once(('anta', sz), lambda: _anta(9.4, 1.35)); u = max(0., t - s.ante - dl); g = float(np.interp(u, np.arange(len(th)) / 120, th)); X = X4((XG, .05, sz * 4.95)); R_ = np.eye(4); R_[:3, :3] = RZ(np.degrees(g)); pg.draw(lf, BRONZE, xf=X @ R_ @ X4((0, 0, 0), 90))
def _anta(h, w0, T=9.):
    """a slab hinged at its foot, struck near the top: falls, bounces twice, lies"""
    a, w, o = .06, w0, []
    for i in range(int(T * 120)):
        w += 1.5 * 9.81 / h * np.sin(a) / 120; a += w / 120
        if a > np.pi / 2: a = np.pi / 2; w = -w * .17 if abs(w) > .25 else 0.
        o.append(a)
    return np.array(o)
