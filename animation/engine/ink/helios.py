"""Helios: the arena of red stone, forty thousand people, and the Balance."""
import numpy as np
from .core import *; from .rig import *; from .build import *; from .town import *; from .props import *; from .hair import nz
from .sets import Set, mat, st_, facet; from .crowd import Crowd; from . import fx as FX
RS, WALL, RUN, RISE = 42., 4.2, .78, .42
RED = mat('stone', '#c8583c', '#a94632', '#d98058', p=(1.05, 1.9, .03, 1, .7, .25, .5, .6)); RED2 = mat('stone', '#b84c36', '#9a3e2e', '#cf7350', p=(.62, 1.2, .02, 1, .8, .5, .5, .4)); TRIM = mat('stone', '#e2a070', '#cf8a5c', '#efb98a', p=(.8, 2.4, .02, .8, .4, .4, .4, .3)); BRONZE = mat('metal', '#6e3f1c', '#cf8a3c', '#ffd98e', '#22100c', p=(.16, .8, .3, 0, 0)); IRON = mat('metal', '#33323c', '#6f7482', '#c4cad6', '#121018', p=(.12, .7, .4, 0, 0)); BEAM = mat('wood', '#7a4a2c', '#5f3822', p=(.42, 0, 1, .012)); DARKW = mat('wood', '#5a3622', '#482a1c', p=(.24, 1, .9, .01)); SAND = mat('sand', '#eab878', '#dc9f5e', '#c98a50', p=(.09, 1.5, .55, 1.2)); BLACK = mat('flat', '#160c12', line=0); TURQ = mat('flat', '#1f9a9c', two=1); OCRA = mat('flat', '#e0a030', two=1); GRAN = mat('stone', '#9a9298', '#8a828c', '#aca4a4', p=(9, 9, 0, 0, 0, 6, .8, .5))
def tiers():
    """(radius of the first row, height of its step, rows)"""
    r, y, o = RS + 1.6, WALL - .1, []
    for k in range(3): o.append((r, y, 20)); r += 20 * RUN + 1.7; y += 20 * RISE + 1.7
    return o
def body(h, sk, cl, hr, up=False, wide=1.):
    """someone in the crowd, sixty triangles: shoulders, neck, a round head with hair on it, arms"""
    w = .165 * wide; M = [flat([(-w, 0, -.12), (w, 0, -.12), (w, 0, .20), (-w, 0, .20), (-w * 1.12, .37, -.08), (w * 1.12, .37, -.08), (w * 1.12, .37, .08), (-w * 1.12, .37, .08), (-.06, .49, -.05), (.06, .49, -.05), (.06, .49, .05), (-.06, .49, .05)], [(3, 2, 6, 7), (1, 0, 4, 5), (2, 1, 5, 6), (0, 3, 7, 4), (7, 6, 10, 11), (5, 4, 8, 9), (6, 5, 9, 10), (4, 7, 11, 8), (8, 11, 10, 9)]).paint(cl)]
    a = np.radians([90, 150, 210, 270, 330, 30]); ring = lambda y, r, z=0.: [(np.cos(t) * r, y, np.sin(t) * r * 1.12 + z) for t in a]; V = ring(.47, .040) + ring(.545, .070, .012) + ring(.625, .092) + ring(.70, .080, -.008) + [(0, .742, -.01)]; F, K = [], []
    for k in range(3):
        for i in range(6): j = (i + 1) % 6; F.append((k * 6 + i, k * 6 + 6 + i, k * 6 + 6 + j, k * 6 + j)); K.append(k < 2 and i in (0, 5, 1, 4) or k == 0)
    for i in range(6): F.append((18 + i, 24, 18 + (i + 1) % 6)); K.append(False)
    for q, c in ((True, sk), (False, hr)): M.append(flat(V, [f for f, k_ in zip(F, K) if k_ == q]).paint(c))
    for s in (-1, 1):
        P = [(s * w, .44, -.04), (s * (w + .075), .40, -.04), (s * (w + .13), .86, .05), (s * (w + .085), .87, .05)] if up else [(s * w * 1.05, .40, -.05), (s * (w + .075), .36, -.05), (s * (w + .06), .04, .10), (s * (w + .005), .04, .12)]
        M.append(flat(P, [(0, 1, 2, 3), (3, 2, 1, 0)]).paint(cl)); hx, hy, hz_ = (P[2][0] + P[3][0]) / 2, P[2][1], P[2][2]; d = .075 if up else -.06; M.append(flat([(hx - .032, hy, hz_), (hx + .032, hy, hz_), (hx + .028, hy + d, hz_ + .01), (hx - .028, hy + d, hz_ + .01)], [(0, 1, 2, 3), (3, 2, 1, 0)]).paint(sk))
    m = join(M); m.R = m.P.copy(); return m
class Arena(Set):
    """x: Steve's plate towards -x (the Gate of the Sun), M'Baku's towards +x; the box of honour looks out from -z; the hammer is the origin"""
    suolo, sala = 'sabbia', 'arena'
    H_, B_, C_ = 11.2, 15., 6.3          # pivot, half beam, chains of the plates
    def __init__(s):
        super().__init__(); s.tilt = lambda t: 0.; s.swing = lambda t: 0.; s.cheer = lambda t: .25; s.blocks = lambda t: (0, 0); s.crane = None; s.rig = None; s.folk = lambda t: (True, True); s.gate = lambda t: 0.; s.look_ = {}; s.lines = None; s.wind = 1.; s.night = 0.; s.fill = .9; s.room = lambda p: np.hypot(p[0], p[2]) < RS - 1.4; s.push = None; s.gente = False; s.folk = None; s.near_ = {}; s.crew = {}; s.baked = {}; s.fila = None; s.alza = lambda t: 0.; s.sd = (.62, .70, .48); s.arco = None
    def dopo(s):
        """the day after: three blocks on the plate that sank, the other arm pointing at the sky, the chain tight down to the hammer, three turns round the handle"""
        s.gente = True; s.tilt = lambda t: 25.; s.swing = lambda t: .22 * np.sin(t * .7); s.blocks = lambda t: (3, 0); s.push = lambda side, t: (0, 0, 1.22) if side < 0 else (0, 0, 0); s.crane = lambda t: (-145., 9., False); s.tip = np.array([15.3 * np.cos(np.radians(25)), s.H_ + 15.3 * np.sin(np.radians(25)), 0]); s.rig = lambda t: FX.hang(s.tip, (0, .14, 0), 22.6, .04, 60); s.sd = (.44, .84, .32); s.legata = lambda t: True
        s.coil_ = FX.links([(.050 * np.cos(a), .06 + .034 * a / 6.28, .050 * np.sin(a)) for a in np.linspace(0, 6 * np.pi, 60)], .055); s.lk3 = FX.link(.06, .009, .020); s.hook_ = join([rope([(.0, .0, 0), (0, .07, 0), (.045, .11, 0), (.08, .07, 0), (.07, .02, 0)], .014, 7), cyl(.02, .06, (0, -.05, 0), 10)]); return s
    def floor(s, x, z):
        r = np.hypot(x, z)
        if abs(x) < 6.2 and z < -RS + 2.6: return 4.6
        if r < RS: return 0.
        for r0, y0, n in s.T_:
            if r < r0 + n * RUN: return y0 + max(0, np.floor((r - r0) / RUN)) * RISE
        return 30.
    def seat(s, a, row, tier=0): r0, y0, n = s.T_[tier]; r = r0 + (row + .5) * RUN; a = np.radians(a); return np.array([np.cos(a) * r, y0 + row * RISE, np.sin(a) * r]), np.degrees(np.arctan2(-np.cos(a), -np.sin(a)))
    def gradini(s, a, b, n=14, tier=0):
        """real steps between two angles, for a camera that stands among the people: whoever stands on row k has its feet .36 above floor()"""
        r, y, _ = s.T_[tier]; q = [(r, y - .06)]
        for k in range(n): q += [(r + k * RUN, y + (k + 1) * RISE - .06), (r + (k + 1) * RUN, y + (k + 1) * RISE - .06)]
        return facet(turned(q[::-1], n=40, a0=a, a1=b))
    def plate(s, side, t): f = np.radians(s.tilt(t)); w = np.radians(s.swing(t)); e = np.array([side * s.B_ * np.cos(f), s.H_ + side * s.B_ * np.sin(f) - .5, 0]); q = np.asarray(s.push(side, t), float) if s.push else 0.; return e, e + s.C_ * np.array([np.sin(w) * .8, -np.cos(w), np.sin(w * 1.3) * .5]) + q
    def ride(s, side): return lambda tt: np.stack([s.plate(side, t)[1] - np.array([side * s.B_, s.H_ - .5 - s.C_, 0]) for t in np.asarray(tt)])
    def folkdish(s, sc, side, L_):
        """ten people tied by the ankles on a plate. L_: [(cast name, alias, angle, clip)]; printed from afar, real when near(side) says so"""
        R = []
        for nm, al, an, do in L_: a = np.radians(an); r = sc.role(nm, alias=al, at=(side * s.B_ + np.cos(a) * 1.86, np.sin(a) * 1.86), yaw=np.degrees(np.arctan2(np.cos(a), np.sin(a))), y=s.H_ - .5 - s.C_ + .03, do=do); r.ride = s.ride(side); r.leave(-1e8); r.home = r.pos.copy(); R.append(r)
        s.near_[side] = []; s.crew[side] = (R, [nm for nm, *_ in L_]); return R
    def near(s, side, t0, t1, only=None):
        for r in s.crew[side][0]:
            if only is None or r.name in only: r.enter(t0); r.leave(t1)
        s.near_[side].append((t0, t1))
    def prepare(s, sc=None):
        """the people of the plates, printed small: once, before the shooting"""
        from .crowd import prebake
        do = ['spavento', 'attesa', 'freddo', 'giunte']; k = dict(n=6, cells=(.034, .06)); jobs = [(n, dict(do=do[i % 4], **k)) for sd, (R, nm) in s.crew.items() if sd not in s.baked for i, n in enumerate(nm)]
        k2 = dict(n=8, cells=(.026, .055, .088)); s.gente and jobs.extend((n, dict(do=q, **k2)) for q in ('guarda', 'esulta2') + (('dorme',) if s.fila else ()) for n in s.FOLK)
        if jobs: prebake(jobs)
        if s.gente and s.folk is None: s.folk = [Crowd(list(s.FOLK), do=q, **k2) for q in ('guarda', 'esulta2') + (('dorme',) if s.fila else ())]
        for sd, (R, nm) in s.crew.items():
            if sd not in s.baked: s.baked[sd] = Crowd(nm, do=do, **k).place(np.stack([r.home for r in R]), [r.base[0]['yaw'] for r in R], kind=np.arange(len(R)), seed=sd + 3, scale=1.)
    def men(s, C):
        t = C.tt
        if (s.crew and not s.baked) or (s.gente and s.folk is None): s.prepare()
        for sd in s.crew:
            R = s.crew[sd][0]
            if any(a <= C.t < b for a, b in s.near_[sd]):
                on = [r for r in R if r.on(C.t) and r.name in C.ev and r.name not in C.x.get('hide', ())]; A = sorted(((np.arctan2(*(C.ev[r.name]['X'][C.i, I['hips']] - (r.ride(np.array([C.t]))[0] + [sd * s.B_, 0, 0]))[[2, 0]]), r) for r in on), key=lambda q: q[0]); an = lambda r, S: C.ev[r.name]['X'][C.i, I['foot' + S]] + [0, .045, 0]
                for (a0, r0), (a1, r1) in zip(A, A[1:] + A[:1]):
                    for S in 'LR': c_ = an(r0, S); C.pg.stroke(np.stack([c_ + [.058 * np.cos(q) * r0.b.height / 1.75, .012 * np.sin(q * 2), .070 * np.sin(q) * r0.b.height / 1.75] for q in np.linspace(0, 6.6, 15)]), np.full(15, .013), '#c9a46a', wmax=12)
                    for p0, p1, L_ in ((an(r0, 'L'), an(r0, 'R'), 1.02), (an(r0, 'R'), an(r1, 'L'), 1.12)):
                        if np.linalg.norm(p1 - p0) < 2.2: q = FX.hang(p0, p1, np.linalg.norm(p1 - p0) * L_ + .02, C.ev[r0.name]['X'][C.i, I['footL']][1] - .05, 14); C.pg.stroke(q, np.full(len(q), .011), '#c9a46a', wmax=10)
                continue
            c = s.baked[sd]; c.draw(C, X=c.X + s.ride(sd)([t])[0], near=22, rate=.22)
    def build(s):
        s.T_ = tiers(); g0, g1 = 180 + 11.5, 540 - 11.5 + 0; arc = lambda p, g=0, n=150: turned(p, n=n, g=g, a0=g0, a1=g1); top = s.T_[2][0] + 20 * RUN, s.T_[2][1] + 20 * RISE
        s.put(facet(arc([(RS + .02, WALL - .4), (RS, 0), (RS, -1.)], n=120)), RED); s.put(facet(arc([(RS + 1.8, WALL - .1), (RS + 1.8, WALL + .5), (RS - .25, WALL + .5), (RS - .25, WALL - .4), (RS, WALL - .4)], n=120)), TRIM)
        M = []
        for k, (r, y, n) in enumerate(s.T_): M.append(arc([(r + n * RUN, y + n * RISE - .06), (r, y - .06)])); r1, y1 = r + n * RUN, y + n * RISE; M.append(facet(arc([(r1 + 1.7, y1 + 1.7), (r1 + 1.5, y1 + 1.7), (r1 + 1.5, y1 - .1), (r1, y1 - .1), (r1, y1 - .4)], n=110))) if k < 2 else None
        s.put(join([m for m in M if m is not None]), mat('flat', '#b2543c', line=.6)); r1, y1 = top; s.put(facet(arc([(r1 + 1.2, y1 + 8.4), (r1 + 1.2, y1 - .4), (r1, y1 - .4)], n=100)), RED2)
        ar = []; bn = [[], []]
        for i in range(90):
            a = g0 + 2 + (g1 - g0 - 4) * (i + .5) / 90; t = np.radians(a); yw = np.degrees(np.arctan2(-np.cos(t), -np.sin(t))); R = r1 + 1.15; c = np.array([np.cos(t) * R, y1, np.sin(t) * R]); w = 5.1; ar += [move(extrude([(-1.5, 0), (1.5, 0), (1.5, 3.6), (1.06, 4.7), (0, 5.2), (-1.06, 4.7), (-1.5, 3.6)], .1, (0, .2, .25), g=1), c, yw), move(box(.8, 7.6, .9, (w / 2 + .1, 0, .2)), c, yw)]
            if i % 6 == 3: bn[(i // 6) % 2].append(move(join([sheet([(-1.2, 7.0, 1.0), (1.2, 7.0, 1.0), (1.2, -1.5, 1.4), (-1.2, -1.5, 1.4)], (3, 6), bulge=.1)]), c, yw))
        s.put(join(ar), [RED2, BLACK]); [s.put(join(b), m) for b, m in zip(bn, (TURQ, OCRA))]; s.put(facet(arc([(r1 + 2.4, y1 + 9.3), (r1 + .5, y1 + 9.3), (r1 + .5, y1 + 8.3), (r1 + 1.2, y1 + 8.3)], n=100)), TRIM)
        # the box of honour
        zb = -RS + 2.4; P_ = [box(12.4, 4.5, 9, (0, .1, zb - 4.5), taper=1.), box(12.8, .25, 9.2, (0, 4.45, zb - 4.45), g=1), box(12.6, .16, .3, (0, 5.35, zb - .2), g=1)] + [cyl(.09, .75, (x, 4.65, zb - .2), 8, g=2, r2=.07) for x in np.arange(-6, 6.1, .6)] + [cyl(.13, 4.3, (x, 4.6, z), 10, g=2) for x in (-6, 6) for z in (zb - .5, zb - 7.5)] + [box(12.4, 6, .4, (0, 4.6, zb - 8.8), g=0), cyl(.55, .12, (0, 7.6, zb - 8.55), 24, g=2, rot=RX(90))]
        s.put(join(P_), [RED, TRIM, BRONZE]); s.put(join([sheet([(-6.6, 8.9, zb + .4), (6.6, 8.9, zb + .4), (6.6, 9.5, zb - 8.8), (-6.6, 9.5, zb - 8.8)], (12, 6), bulge=.25)]), TURQ); s.put(join([sheet([(-6.6 + i * 1.1, 8.9, zb + .4), (-6.6 + i * 1.1 + 1.1, 8.9, zb + .4), (-6.6 + i * 1.1 + 1.1, 8.35, zb + .45), (-6.6 + i * 1.1, 8.35, zb + .45)], (2, 1)) for i in range(12)]), OCRA)
        ch = [join([box(.8, .5, .7, (x, 4.6, zb - 2.35)), box(.8, h, .12, (x, 4.6, zb - 2.72)), box(.10, .82, .7, (x - .42, 4.6, zb - 2.35)), box(.10, .82, .7, (x + .42, 4.6, zb - 2.35)), cyl(.16, .05, (x, 4.6 + h - .25, zb - 2.64), 16, g=1, rot=RX(90))]) for x, h in ((-1.15, 1.75), (1.15, 1.55), (0, 1.2))]; s.put(join(ch), [DARKW, BRONZE])
        # the galleries of the fighters: bars and darkness
        for a in (0, 118, 62, 242, 298):
            t = np.radians(a); c = np.array([np.cos(t) * (RS - .08), 0, np.sin(t) * (RS - .08)]); yw = np.degrees(np.arctan2(-np.cos(t), -np.sin(t))); w = 2.4 if a == 0 else 1.5; g = [move(extrude([(-w, 0), (w, 0), (w, 1.9), (w * .7, 2.9), (0, 3.3), (-w * .7, 2.9), (-w, 1.9)], .06), c, yw)]; s.put(join(g), BLACK); s.put(join([move(box(.5, .62, .5, (np.cos(b) * (w + .15), 1.75 + np.sin(b) * 1.5 * (.9 if a else 1), .12), r=RZ(np.degrees(b) - 90)), c, yw) for b in np.linspace(0, np.pi, 9)] + [move(box(.5, 1.8, .5, (sx * (w + .2), 0, .12)), c, yw) for sx in (-1, 1)]), TRIM)
            if a not in (0, 242): s.put(join([move(cyl(.035, 3.1, (x, 0, .1), 6), c, yw) for x in np.arange(-w + .2, w, .32)] + [move(box(2 * w, .07, .05, (0, y_, .1)), c, yw) for y_ in (.8, 1.7)]), IRON)
        # the Gate of the Sun and its two towers
        X0 = -RS - .5; gt = [wall((X0, 8.2), (X0, -8.2), 15.5, 5, [(8.2 - 5, 8.2 + 5, 0, 12.6, 4.6)], g=0), box(5.6, 1.2, 17.6, (X0 - 2.4, 15.5, 0), g=1)] + [box(.5, 1.0, .9, (X0 + .15, 7.9 + np.sin(b) * 4.9 - .2, np.cos(b) * 5.45), r=RX(-np.degrees(b) + 90), g=1) for b in np.linspace(.05, np.pi - .05, 15)]
        for sz in (-1, 1): gt += [facet(turned([(0, 43), (6.4, 43), (6.4, 41), (5.7, 40.4), (5.7, 27), (6.3, 26.6), (6.3, 25.6), (6.0, 25), (6.4, 0)][::-1], (X0 - 4, 0, sz * 13.6), n=10))]
        s.put(join(gt), [RED, TRIM]); ds = join([turned([(4.6, 0), (4.6, .3), (4.1, .55), (3.6, .35), (1.5, .8), (0, .95)], n=40, rot=RZ(-90), g=0)] + [move(extrude([(-.28, 4.4), (.28, 4.4), (0, 5.9)], .25, (0, 0, .1)), (0, 0, 0), r=RY(90) @ RZ(i * 18)) for i in range(20)]); s.disc = ds; s.put(ds, BRONZE, xf=X4((X0 + 2.3, 34, -13.6))); s.put(ds, BRONZE, xf=X4((X0 + 2.3, 34, 13.6)))
        dr = [extrude([(0, 0), (4.9, 0), (4.9, 12.6), (3.3, 12.1), (1.6, 10.8), (.5, 9.2), (0, 8.0)], .35, (0, 0, 0))] + [cyl(.16, .14, (x, y, .02), 10, rot=RX(90)) for x in (.7, 2.4, 4.2) for y in np.arange(.8, 8.2, 1.2)] + [box(4.9, .5, .16, (2.45, y, .1)) for y in (2.0, 5.6)]; s.leaf_ = join(dr); m2 = s.leaf_.copy(); m2.P = f4(m2.P * [-1, 1, 1]); m2.N = f4(m2.N * [-1, 1, 1]); m2.T = i4(m2.T[:, ::-1]); m2.R = m2.P.copy(); s.leaf2 = m2
        q = np.random.default_rng(3); bump = lambda x, z: 90 + 520 * np.maximum(0, np.sin(z * .0031 + 1.1) * .5 + .62 + .30 * np.sin(z * .0117 + 2) + .14 * np.sin(z * .031) + .10 * np.sin(z * .071 + 1)) * np.clip((-x - 1100) / 500., 0, 1) * np.clip((2300 + x) / 500., .0, 1) + 26 * np.sin(x * .021 + z * .013) * np.sin(z * .027)
        mt_ = ground(-2300, -1050, -2600, 2600, bump, (12, 90)); s.put(facet(mt_), mat('flat', '#b26a78', line=.8, rim=.4), flags=2); s.put(Mesh(np.array([[-2400, -2, -2600], [-70, -2, -2600], [-70, -2, 2600], [-2400, -2, 2600]], 'f4'), [[0, 2, 1], [0, 3, 2]]), mat('flat', '#e8bd84', line=0), flags=2)
        # the Mouths of the arena, and the crier's pulpit
        bm = [mat('metal', '#6a4526', '#c98f4e', '#f3c983', '#2a1812', p=(.18, .8, .3, 0, 0), line=1.2), BLACK, TRIM]; s.mouths = []
        for a in (232, 308, 128, 52, 205, 335): t = np.radians(a); s.mouths.append(((np.cos(t) * (RS - .05), 2.35, np.sin(t) * (RS - .05)), np.degrees(np.arctan2(-np.cos(t), -np.sin(t)))))
        for at, yw in s.mouths: s.put(bocca(), bm, xf=X4(at, yw, s=1.25))
        # sand, with two holes
        xs = np.linspace(-RS - 1, RS + 1, 117); n = len(xs); X, Z = np.meshgrid(xs, xs, indexing='ij'); r = np.hypot(X, Z); Y = .05 * np.sin(X * .7) * np.sin(Z * .9) * np.clip(r / 6, 0, 1); m = ground(xs[0], xs[-1], xs[0], xs[-1], lambda x, z: .05 * np.sin(x * .7) * np.sin(z * .9), (116, 116)); c = m.P[m.T]; hole = (np.minimum(np.hypot(c[..., 0] - 14.2, c[..., 2]), np.hypot(c[..., 0] + 14.2, c[..., 2])) < 4.9).any(1) & (np.minimum(np.hypot(c[..., 0] - 14.2, c[..., 2]), np.hypot(c[..., 0] + 14.2, c[..., 2])) < 5.4).all(1); m.T = m.T[~hole]; m.G = m.G[~hole]; m.N = normals(m.P, m.T); s.put(m, SAND)
        for sx in (-1, 1): s.put(facet(turned([(5.9, -.3), (5.9, .16), (5.6, .22), (4.05, .22), (4.0, .1)], (sx * 14.2, 0, 0), n=30)), RED2); sh_ = facet(turned([(4.0, .1), (4.0, -1.2), (4.0, -2.6), (4.0, -4.4), (4.0, -6.6), (4.0, -9.5), (4.0, -26)], (sx * 14.2, 0, 0), n=30)); sh_.A[:, 4:7] *= np.clip(np.exp((sh_.P[:, 1:2] + .6) / 2.9), .02, 1); s.put(sh_, RED2); s.put(flat([(sx * 14.2 + 4 * np.cos(a), -25.9, -4 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 24, endpoint=False)], [tuple(range(24))]), mat('light', '#16060a', glow=.10, line=0))
        # the trestle and what it straddles
        H = s.H_; tr = []
        for sx in (-1, 1):
            for sz in (-1, 1): a, b = np.array([sx * 3.4, 0, sz * 4.6]), np.array([sx * .55, H - .4, sz * 1.15]); X = axis(a, b); tr.append(box(.85, np.linalg.norm(b - a), .85, (0, 0, 0)).xf(X @ X4(r=RX(90)))); tr.append(box(1.5, .5, 1.5, (sx * 3.4, 0, sz * 4.6), g=2))
        for sz in (-1, 1): z = lambda y: sz * (4.6 - 3.45 * y / (H - .4)); x = lambda y: 3.4 - 2.85 * y / (H - .4); tr += [box(2 * x(y) + .5, .5, .5, (0, y, z(y))) for y in (3.2, 6.6)]
        for sx in (-1, 1): tr += [box(.45, .45, 2 * (4.6 - 3.45 * y / (H - .4)) + .4, (sx * (3.4 - 2.85 * y / (H - .4)), y, 0)) for y in (4.0, 7.4)]
        tr += [box(1.9, 1.3, .5, (0, H - .9, sz * 1.15), g=1) for sz in (-1, 1)] + [cyl(.34, 3.1, (0, H, -1.55), 18, g=1, rot=RX(90))] + [cyl(.6, .2, (0, H, sz * 1.5 - .1), 18, g=1, rot=RX(90)) for sz in (-1, 1)]; s.put(join(tr), [BEAM, BRONZE, RED2])
        B = s.B_; pr = [(-B - .6, -.5), (-B - .6, .15), (-B, .35), (-2, 1.15), (2, 1.15), (B, .35), (B + .6, .15), (B + .6, -.5), (3, -.85), (-3, -.85)]; bm = [extrude(pr, .95, (0, 0, .475))] + [box(.34, 1.45 - abs(x) * .045, 1.12, (x, -.68 + abs(x) * .018, 0), g=1) for x in (-14.2, -11.5, -8.5, -5.5, 5.5, 8.5, 11.5, 14.2)] + [cyl(.95, 1.3, (0, 0, -.65), 24, g=1, rot=RX(90)), extrude([(-.16, 0), (.16, 0), (0, 3.4)], .2, (0, 1.0, .1), g=1), cyl(.55, .14, (0, 4.1, -.07), 24, g=1, rot=RX(90))]; s.beam = join(bm)
        s.dish = join([turned([(0, -.32), (2.2, -.22), (2.62, .10), (2.7, .34), (2.6, .34), (2.5, .12), (2.1, 0), (0, 0)], n=36)] + [cyl(.09, .2, (np.cos(a) * 2.62, .28, np.sin(a) * 2.62), 8, g=0) for a in np.radians([45, 135, 225, 315])] + [rope([(np.cos(a) * 1.75, .06, np.sin(a) * 1.75) for a in np.linspace(0, 2 * np.pi, 29)], .03, 5, g=0)]); s.lk, s.lk2 = FX.link(.20, .026, .062), FX.link(.30, .036, .09)
        s.block = join([box(.86, .82, .86, (0, 0, 0)), rope([(0, .82, 0), (0, 1.15, 0)], .03, 6, g=1), rope([(-.44, .0, 0), (-.44, .83, 0), (.44, .83, 0), (.44, 0, 0)], .025, 5, g=1), rope([(0, .0, -.44), (0, .83, -.44), (0, .83, .44), (0, 0, .44)], .025, 5, g=1)])
        # the crane that loads them: a mast, a jib that turns, a wheel men walk in
        s.mast = join([box(3.4, .6, 3.4, (0, 0, -10.5), g=1), cyl(.45, 14.6, (0, .5, -10.5), 12), box(.5, .5, 4, (0, 1.2, -10.5), g=0)] + [box(.3, 7.2, .3, (0, 0, 0), g=0).xf(axis((a, .5, -10.5 + b), (a * .1, 7.2, -10.5 + b * .1)) @ X4(r=RX(90))) for a, b in ((2, 0), (-2, 0), (0, -2), (0, 2))]); L_ = 17.2; s.jib = join([extrude([(-3.4, -.1), (L_, -.05), (L_, .3), (-3.4, .55)], .45, (0, 14.4, .225)), box(.5, 1.9, .5, (0, 14.2, 0)), rope([(-3.2, 14.9, 0), (0, 16.1, 0), (L_ - .3, 14.75, 0)], .05, 6, g=1), box(1.6, 1.3, 1.5, (-2.8, 13.0, 0), g=1)])
        s.wheel = join([turned([(2.1, -.55), (2.3, -.55), (2.3, .55), (2.1, .55), (2.1, -.55)], n=28, rot=RZ(90))] + [box(.10, 4.3, .22, (x, 0, 0), r=RX(a)).xf(X4(r=np.eye(3))) for x in (-.6, .6) for a in (0, 60, 120)]) if False else None
        # the hammer: what shows of it
        s.ham = join([cyl(.024, .30, (0, -.02, 0), 14), cyl(.031, .035, (0, .27, 0), 14, g=1), cyl(.034, .03, (0, -.01, 0), 14, g=1), rope([(0, .30, 0), (.03, .36, 0), (.075, .33, .02), (.085, .24, .035), (.06, .17, .04)], .008, 6, g=2)]); s.put(s.ham, [mat('bands', '#6a3f28', '#4a2a1c', p=(38, .22)), mat('metal', '#8a8d9a', '#c9d0dc', '#ffffff', '#2a2a36', p=(.05, .7, .1, 0, 0)), mat('flat', '#54301f')])
        # people
        PX, PY, K, PR = [], [], [], []; stw = np.linspace(g0, g1, 26)
        for k, (r0, y0, n) in enumerate(s.T_):
            for j in range(n):
                r = r0 + (j + .5) * RUN; da = np.degrees(.56 / r); a = np.arange(g0 + .8, g1 - .8, da) + q.uniform(0, da); a = a + q.uniform(-.2, .2, len(a)) * da; ok = np.abs(a[:, None] - stw[None]).min(1) > np.degrees(.65 / r); ok &= ~((np.abs(r * np.cos(np.radians(a))) < 6.6) & (np.sin(np.radians(a)) < 0) & (r < 52)); ok &= q.random(len(a)) < .965; a = a[ok]; t = np.radians(a); PX.append(np.stack([np.cos(t) * r, 0 * t + y0 + j * RISE, np.sin(t) * r], 1)); PY.append(np.degrees(np.arctan2(-np.cos(t), -np.sin(t))) + q.normal(0, 9, len(a))); PR.append(np.full(len(a), k * 20 + j))
        s.PX = np.concatenate(PX); s.PR = np.concatenate(PR); s.PY = np.concatenate(PY); n = len(s.PX); s.PK = q.integers(0, 10, n); s.PF = q.uniform(0, 1, n); c = q.uniform(.80, 1.08, (n, 1)) * q.uniform(.93, 1.05, (n, 3)); s.PT = np.c_[c, np.zeros(n)]; s.PS = q.uniform(.94, 1.10, n)
        sk = ['#d9a07c', '#a8714e', '#7a4c34', '#e0b090', '#c08a62']; hr = ['#2a1c18', '#4a2f22', '#171214', '#8a8078', '#5f3a24']; cl = ['#a8613c', '#d9a24a', '#7d4a3c', '#cfa884', '#5f6a5a', '#c47a44', '#8f3f34', '#e0c090', '#3f6f74', '#9a7a4a']; s.PM = [(body(1, sk[i % 5], cl[i], hr[(i * 3) % 5]), body(1, sk[i % 5], cl[i], hr[(i * 3) % 5], True)) for i in range(10)]; s.pm = mat('flat', '#ffffff', line=.75, rim=.5)
    FOLK = tuple(f'helios-{n}' for n in ('31m', '32f', '33m', '34f', '35k', '36m', '37f', '38m', '39f', '40m', '41f', '42k'))
    def real(s, C, i, t, ch):
        """whoever sits close to the camera is a person of the cast, not a doll"""
        import copy
        zz = s.PR[i] >= s.fila(t) if s.fila else np.zeros(len(i), bool); hi = np.mod(s.PF[i] * 9.1, 1) < ch * 1.15
        for st_k, m in ((1, hi & ~zz), (0, ~hi & ~zz)) + (((2, zz),) if s.fila else ()):
            j = i[m]
            if len(j): c = copy.copy(s.folk[st_k]); c.X, c.yaw, c.kind, c.phase, c.speed, c.scale, c.tint = s.PX[j] + [0, s.alza(t), 0], s.PY[j], (s.PF[j] * 997).astype(int) % len(s.FOLK), s.PF[j], np.ones(len(j)), s.PS[j] * .98, s.PT[j]; f_ = C.pg.f / C.pg.W * 1920; c.draw(C, near=(f_ * .5 / 120, f_ * .5 / 52), rate=.62 if st_k else .16, t=t)
    def sgombra(s, C, m):
        """nobody of the crowd between the lens and what we look at: libero=((x, y, z), radius) in a cut"""
        q = C.x.get('libero')
        if q is None or not len(m): return m
        P_, r = np.asarray(q[0], float), q[1]; D = P_ - C.pg.eye; X = s.PX[m] + [0, .65, 0] - C.pg.eye; u = np.clip(X @ D / (D @ D), 0, 1.); return m[np.linalg.norm(X - u[:, None] * D, axis=1) > r]
    def crowd(s, C, near=26.):
        t = C.tt; ch = float(s.cheer(t)); pg = C.pg; v = s.PX + [0, .4, 0] - pg.eye; d = np.linalg.norm(v, axis=1); f = pg.Rc[2]; z = v @ f; hx = pg.W * .5 / pg.f * 1.06 + 2.2 / np.maximum(z, 1); hy = pg.H * .5 / pg.f * 1.06 + 2.2 / np.maximum(z, 1); sx, sy = pg.shift; big = (d <= 15.) | (d < pg.f / pg.W * 1920 * .5 / 27.); ok = (z > .4) & (~big if s.folk else True) & (np.abs(v @ pg.Rc[0] / np.maximum(z, .1) + sx * pg.W / pg.f) < hx) & (np.abs(v @ pg.Rc[1] / np.maximum(z, .1) + sy * pg.H / pg.f) < hy); i = np.nonzero(ok)[0]
        if s.folk: m_ = np.nonzero(big & (z > .2) & (np.abs(v @ pg.Rc[0]) < z * (pg.W * .5 / pg.f) * 1.08 + 1.2) & (np.abs(v @ pg.Rc[1]) < z * (pg.H * .5 / pg.f) * 1.08 + 1.4))[0]; m_ = s.sgombra(C, m_); s.real(C, m_, t, ch) if len(m_) else None
        ph = s.PF[i] * 6.28; up = (np.sin(t * (6.5 + 2 * s.PF[i]) + ph * 3) * .5 + .5) * ch; arms = (up > .42) & (np.mod(s.PF[i] * 7.3, 1) < ch * 1.1); a = np.radians(s.PY[i] + np.sin(t * .7 + ph) * 8); c, s_ = np.cos(a) * s.PS[i], np.sin(a) * s.PS[i]; M = np.zeros((len(i), 3, 4), 'f4'); M[:, 0, 0] = c; M[:, 0, 2] = s_; M[:, 1, 1] = s.PS[i] * (1 + .35 * (ch > .6) * (np.mod(s.PF[i] * 3.7, 1) < ch - .3)); M[:, 2, 0] = -s_; M[:, 2, 2] = c; M[:, :, 3] = s.PX[i]; M[:, 1, 3] += up * .12
        if s.fila: # whoever the ring has touched sits down against the neighbour, and does not move any more
            zz = s.PR[i] >= s.fila(t); arms &= ~zz; th = np.radians(np.where(np.mod(s.PF[i] * 13.3, 1) < .5, -1, 1) * (13 + 13 * np.mod(s.PF[i] * 5.7, 1))); a = np.radians(s.PY[i]); c, s_, C_, S_, h_ = np.cos(a), np.sin(a), np.cos(th), np.sin(th), s.PS[i]; Z = np.zeros_like(M); Z[:, 0, 0] = c * C_ * h_; Z[:, 1, 0] = S_ * h_; Z[:, 2, 0] = -s_ * C_ * h_; Z[:, 0, 1] = -c * S_ * h_; Z[:, 1, 1] = C_ * h_ * .93; Z[:, 2, 1] = s_ * S_ * h_; Z[:, 0, 2] = s_ * h_; Z[:, 2, 2] = c * h_; Z[:, :, 3] = s.PX[i]; M[zz] = Z[zz]
        for k in range(10):
            for u in (0, 1): m = (s.PK[i] == k) & (arms == bool(u)); pg.many(s.PM[k][u], s.pm, M[m], s.PT[i][m], step=1, flags=2) if m.any() else None
    def look(s, C):
        pg, t = C.pg, C.t; tw = C.tt; f = s.tilt(tw)
        if not C.x.get('nocrowd'): s.crowd(C)
        s.men(C)
        pg.draw(s.beam, [BEAM, BRONZE], xf=X4((0, s.H_, 0), 0, RZ(f))); L1, L2 = [], []; bl = s.blocks(tw)
        for k, sd in enumerate((-1, 1)):
            e, p = s.plate(sd, tw); pg.draw(s.dish, IRON, xf=X4(p)); tip = e + [0, -.1, 0]
            for a in np.radians([45, 135, 225, 315]): L1.append(FX.links([tip, p + [np.cos(a) * 2.62, .45, np.sin(a) * 2.62]], .20))
            for i in range(bl[k]): pg.draw(s.block, [GRAN, IRON], xf=X4(p + [(-.46, .46, 0)[i % 3] * sd, (0, 0, .83)[i % 3], (.1, -.05, 0)[i % 3]], (8, -12, 25)[i % 3]))
        pg.many(s.lk, IRON, np.concatenate(L1), step=0); g = s.gate(t)
        for lf, sz in ((s.leaf_, 1), (s.leaf2, -1)): pg.draw(lf, BRONZE, xf=X4((-RS - 2.6, 0, sz * 4.95), 90 - sz * 78 * g)) if g < 1.5 else None
        cr = s.crane(tw) if callable(s.crane) else (-90., 6., False); pg.draw(s.mast, [DARKW, RED2]); psi = cr[0]; c_, s_ = np.cos(np.radians(psi)), np.sin(np.radians(psi)); pg.draw(s.jib, [DARKW, IRON], xf=X4((0, 0, -10.5), psi)); jt = np.array([c_ * 16.9, 14.4, -10.5 - s_ * 16.9]); pg.stroke(np.stack([jt, jt - [0, cr[1], 0]]), np.array([.035, .035]), '#1c1418')
        if cr[2]: pg.draw(s.block, [GRAN, IRON], xf=X4(jt - [0, cr[1] + 1.15, 0], tw * 9))
        if getattr(s, 'legata', None) and s.legata(tw): pg.many(s.lk3, IRON, s.coil_, step=0); pg.draw(s.hook_, IRON, xf=X4((.06, .15, .03), 40, s=.8))
        if s.rig is not None:
            p = s.rig(tw)
            if p is not None: pg.many(s.lk2, IRON, FX.links(p, .30), step=0)
        d = nz(np.array(s.sd, float)); D = np.linalg.norm(np.asarray(C.at) - C.eye); hf = float(np.clip(D * .8, 3.4, 48)); fwd = nz(np.asarray(C.at) - C.eye); cen = np.asarray(C.at) if D < 14 else C.eye + fwd * min(D, 46) * .8; cen = cen * [1, 0, 1] + [0, np.clip(cen[1], 0, 9), 0]; sh = pg.shadow_sun(d, cen, hf, size=3072 if hf > 9 else 2048, depth=max(60, hf * 3)); pg.light(sun(d, (1.10, 1.02, .90)), (sh, 1))
        for sd in (-1, 1): # the warm breath of the wells
            q = np.random.default_rng(5 + sd); n = 9; u = np.mod(q.uniform(0, 1, n) + tw * q.uniform(.10, .22, n), 1); a = q.uniform(0, 6.28, n) + tw * .3; r = q.uniform(.6, 3.4, n); P_ = np.stack([sd * 14.2 + np.cos(a) * r, -1.5 + u * 7.5, np.sin(a) * r], 1); FX.cards(C, P_, .8 + 1.4 * u, 1.2 + 1.6 * u, FX.SMOKE(tw * .8, '#ffd9a0', '#f0a868', '#c8703c', a=.34 * s.wind, ink=.35, soft=1.), seed=q.uniform(0, 9, n), alpha=np.sin(u * np.pi))
        k = dict(line=1.85, lmin=.62, hb=.30, hbk=.62, tb=-.10, fw=.42, hsp=9.5, hk=.95, dot=.55, dotpx=7., shade=(.55, .36, .50), mid=(.93, .82, .82), light=(1.06, 1.01, .95), rim='#ffe2a0', rimdir=(.6, .35, -.6), rimthr=.60, vig=.22, sat=1.10, con=1.08, fog0=60, fog1=2400, fog='#e9b9a0', fogmax=.75, grain=.05); k.update(s.look_); return style(**k), sky(zenith='#12808f', horizon='#e9e2b4', ground='#e8bd84', clouds=.40, cscale=.75, clight='#fff6e0', cshade='#e9b7a0', cline=.55, cstretch=2.2, width=.62, sundir=d)
