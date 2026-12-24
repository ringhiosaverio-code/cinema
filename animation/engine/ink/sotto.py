"""Under the arena: the low gallery that slopes to the aqueduct, two thousand people breathing in it, a steel door with nothing on this side of it."""
import numpy as np
from .film import *; from .props import *; from . import luoghi as Lu
from .luoghi import Luogo, land, parete, nz3, scritta, picture, BLACK, PIC, IRONP, WOODP
from .town import ball_; from .crowd import Crowd; from . import fx as FX
W, H0, SL = 2.35, 1.55, .030                      # half width, spring of the vault, slope
class Acquedotto(Luogo):
    """the door is the plane z = 0; the gallery climbs towards +z, the walkway runs into the dark towards -z"""
    suolo, sala = 'acqua', 'pozzo'
    sty = dict(line=1.8, hb=.64, hbk=.88, tb=-.02, fw=.38, hk=.95, shade=(.34, .25, .36), mid=(.78, .64, .60), light=(1.08, .98, .86), rim='#ffc27a', rimdir=(.2, .7, .6), rimthr=.62, vig=.36, sat=1.0, con=1.12, fogmax=.0, grain=.055)
    cielo = dict(zenith='#05060a', horizon='#05060a', ground='#05060a'); viso = 0
    ST = mat('stone', '#8d6f5c', '#6e554a', '#ab8a70', p=(.44, .92, .016, .8, .22, 0, 0, 0), rim=0); VO = mat('stone', '#80634f', '#634b42', '#9c7c64', p=(.36, .70, .014, .8, .22, 0, 0, 0), rim=0); PV = mat('stone', '#6f5a50', '#574640', '#8a7060', p=(.7, 1.1, .016, .8, .2, 0, 0, 0), rim=0); AC = mat('metal', '#69727f', '#9aa6b6', '#cfd9e4', '#3c434f', p=(.10, .10, .30, 0, 0), line=1.3, rim=0)
    def __init__(s):
        super().__init__(); s.fill = .42; s.acqua = lambda t: .02; s.porta = lambda t: 0.; s.crepa = None; s.vento = lambda t: 0.; s.room = lambda p: abs(p[0]) < W and .3 < p[2] < 25 and .05 < p[1] - SL * p[2] < 2.2; s.gente = lambda t: True; s.passa = None; s.tor = np.array([(W - .16, 1.62, 1.05), (-W + .16, 1.62, 3.5), (W - .16, 1.62, 6.8), (-W + .16, 1.62, 10.4), (W - .16, 1.62, 14.4), (-W + .16, 1.62, 19.)]); s.tor[:, 1] += SL * s.tor[:, 2]; s.va = None
    def floor(s, x, z): return SL * z if z > -.4 else -.012
    def build(s):
        arco = lambda z0, z1, n, m, k: s.put(land(np.linspace(-1, 1, 25), np.linspace(z0, z1, n), lambda u, z: 0 * u), m) # placeholder of the grid, bent below
        def volta(z0, z1, n, sl): # the barrel, seen from inside
            a = np.linspace(0, np.pi, 23); z = np.linspace(z0, z1, n); A, Z = np.meshgrid(a, z, indexing='ij'); P_ = np.stack([np.cos(A) * W, H0 + np.sin(A) * .98 + sl * Z, Z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(22), np.arange(n - 1), indexing='ij'); k = (i * n + j).ravel(); T = np.concatenate([np.c_[k, k + 1, k + n], np.c_[k + 1, k + n + 1, k + n]]); m = Mesh(P_, T); return m if (m.N @ [0, 1, 0]).mean() < 0 else Mesh(P_, T[:, ::-1])
        muro = lambda x, z0, z1, sl: flat([(x, -.2 + sl * z0, z0), (x, -.2 + sl * z1, z1), (x, H0 + .02 + sl * z1, z1), (x, H0 + .02 + sl * z0, z0)], [(0, 1, 2, 3) if x > 0 else (3, 2, 1, 0)])
        s.put(join([muro(sg * W, 0, 26, SL) for sg in (1, -1)]), s.ST, flags=2); s.put(volta(0, 26, 60, SL), s.VO, flags=2); s.put(land(np.linspace(-W, W, 12), np.linspace(-.05, 26, 70), lambda x, z: SL * z + .008 * nz3(x, 0, z, 2., 3)), s.PV, flags=2)
        def anello(z, n=25): # an arch of dressed stone
            a = np.linspace(0, np.pi, n); o = np.stack([np.cos(a) * (W + .06), H0 + SL * z + np.sin(a) * 1.04], 1); i = np.stack([np.cos(a) * (W - .24), H0 + SL * z + np.sin(a) * .72], 1); V_ = np.concatenate([np.c_[q_, np.full(n, z + dz)] for q_ in (o, i) for dz in (.25, -.25)]); F_ = []
            for k in range(n - 1): F_ += [(2 * n + k, 2 * n + k + 1, 3 * n + k + 1, 3 * n + k), (k, k + 1, 2 * n + k + 1, 2 * n + k), (3 * n + k, 3 * n + k + 1, n + k + 1, n + k)]
            m = flat(V_, F_); c = np.array([0, H0 + SL * z + .3, z]); f = m.P[m.T]; N_ = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); g = f.mean(1); w = np.where((np.abs(N_[:, 2]) > np.abs(N_[:, :2]).max(1)), N_[:, 2] * (g[:, 2] - z), (N_ * (c - g)).sum(1)) < 0; m.T[w] = m.T[w][:, ::-1]; return m
        for z in (5.2, 11.6, 18.): s.put(join([box(.34, H0 + .05, .5, (sg * (W - .10), SL * z - .02, z)) for sg in (1, -1)] + [anello(z)]), s.ST)
        # behind: what is left of the way in
        q = np.random.default_rng(3); s.put(join([rock(q.uniform(.35, .85), i, (q.uniform(-W, W), SL * 24 + q.uniform(0, 2.2), 24.2 + q.uniform(-.6, 1.6)), q.uniform(.7, 1)) for i in range(34)]), s.VO)
        # the door: two slabs of one steel, a seam thin as a hair
        lf = lambda sg: join([box(W + .02, 2.62, .16, (sg * (W + .02) / 2, -.06, -.10)), box(W - .30, .012, .012, (sg * W / 2, .34, -.014), g=1), box(W - .30, .012, .012, (sg * W / 2, 2.0, -.014), g=1), box(.012, 1.66, .012, (sg * (W - .16), .35, -.014), g=1)]); s.anta = [lf(1), lf(-1)]; s.put(join([box(.5, 2.9, .5, (sg * (W + .22), -.1, -.12)) for sg in (1, -1)] + [box(2 * W + .9, .6, .5, (0, 2.50, -.12))]), s.VO)
        s.pan = join([box(.20, .28, .010, (0, -.14, .0)), box(.17, .25, .012, (0, -.125, .001), g=1)] + [cyl(.011, .022, (x, .02, .006), 10, g=2, rot=RX(90)) for x in (-.035, .035)] + [box(.05, .012, .008, (0, -.07, .008), g=2)]); s.pu = picture(scritta(['PROMETEA'], 700, 150, fg=(20, 24, 33), bg=(143, 155, 171, 255), size=104), .150, .032, (0, 0, .002), 0, two=True); s.PUX = X4((W - .30, .16, -.018))
        # beyond it: a ledge of stone, eight kilometres of dark
        s.put(join([muro(sg * W, -70, -.35, 0) for sg in (1, -1)]), s.ST, flags=2); s.put(volta(-70, -.35, 40, 0), s.VO, flags=2); s.put(join([box(1.7, .5, 70, (W - .85, -.51, -35.3)), box(.12, .10, 70, (W - 1.74, -.02, -35.3), g=1)]), [s.PV, s.ST], flags=2); s.put(land(np.linspace(-W, W - 1.7, 5), np.linspace(-70, -.3, 30), lambda x, z: -.62 + 0 * x), mat('water', '#0c1420', '#182636', '#6f8aa4', '#0a0f18', p=(.016,), scale=3., rim=0), flags=2)
        s.ferro = join([rope([(0, -.42, -.02), (0, -.10, .10), (0, .02, .11)], .016, 6), turned([(.030, .0), (.052, .06), (.040, .20), (0, .22)], (0, .0, .11), 10)])
        n = 160; P_ = []; zf = 6.9
        while len(P_) < n: x, z = q.uniform(-W + .32, W - .32), zf + q.random() ** .85 * 16.4; P_.append((x, z)) if all((x - a) ** 2 + (z - b) ** 2 > .40 ** 2 for a, b in P_) else None
        P_ = np.array(P_); s.PG = np.stack([P_[:, 0], SL * P_[:, 1], P_[:, 1]], 1); s.PYw = 180 + q.normal(0, 14, n); s.wm = mat('water', '#1c2a36', '#33485a', '#d79a58', '#141c26', p=(.012,), scale=3.2, rim=0); xs, zs = np.linspace(-W, W, 24), np.linspace(-.08, 24, 120); s.wat = land(xs, zs, lambda x, z: 0 * x)
    def prepare(s, sc=None):
        nm = [f'helios-{a}' for a in ('31m', '32f', '33m', '34f', '36m', '37f', '38m', '39f', '40m', '41f')]; s.cr = Crowd(nm, do=['attesa', 'fermo', 'freddo', 'giunte', 'guarda'], n=8, cells=(.022, .05)); s.cr.place(s.PG, s.PYw, seed=3); q = np.random.default_rng(6); i = np.nonzero(q.random(len(s.PG)) < .30)[0]; s.bi = i; s.cw = Crowd(nm, gait='cammina', n=8, cells=(.022, .05)).place(s.PG, 180, seed=3); s.cb = Crowd([f'helios-{a}' for a in ('35k', '42k', '55k', '65k')], do='portato', n=4, cells=(.022, .05)).place(s.PG[i], s.PYw[i], seed=5, scale=.92)
    def anim(s, C):
        pg, t, e = C.pg, C.tt, C.pg.eye
        if not hasattr(s, 'cr'): s.prepare()
        k = s.porta(t)
        s.wild = k < .004 and e[2] < -.02 # the camera stands where the door is: on a film set it would be a wild wall
        for m, sg in zip(s.anta, (1, -1)): s.wild or pg.draw(m, [s.AC, IRONP], xf=X4((sg * (W - .22) * k, 0, 0)))
        if k < .5 and not s.wild: pg.draw(s.pan, [IRONP, mat('flat', '#14161c'), mat('metal', '#8a6a3a', '#e8c070', '#fff0c0', '#2a1a10', p=(.2, .8, .3, 0, 0))], xf=X4((-.30, 1.02, -.012)))
        s.wild or pg.draw(s.pu, mat('picture', '#ffffff', p=(0,), line=0, black=0), xf=X4((W - .32 + (W - .22) * k, .17, -.016)), flags=16 | 32); w = float(s.vento(t))
        for i, p in enumerate(s.tor): X = X4(p, 90 if p[0] < 0 else -90, s=1.); f = p + [.11 * (1 if p[0] < 0 else -1), .24, 0]; pg.draw(s.ferro, IRONP, xf=X); FX.cards(C, np.stack([f + [0, .05, .22 * w], f + [0, .13, .40 * w]]), [.26, .16], [.46, .34], FX.FLAME(t + i * 3.1), seed=np.array([i, i + 4.]), base=True); FX.cards(C, f[None] + [0, .16, 0], .95, .95, FX.GLOW('#ffd890', '#ff8a30', .26, .5))
        if C.x.get('nocrowd'): pass
        elif s.va is not None and t > s.va: # one after the other, through the door and along the ledge
            u = np.maximum(0, t - s.va - .14 * (s.PG[:, 2] - 3.7)); z = s.PG[:, 2] - 1.15 * u; h = np.clip((1.9 - z) / 1.9, 0, 1); h = h * h * (3 - 2 * h); X = np.stack([s.PG[:, 0] * (1 - h) + (.86 + (s.PG[:, 0] + W) / (2 * W) * (W - 1.24)) * h, SL * np.maximum(z, 0), z], 1); s.cw.draw(C, X=X, yaw=np.full(len(z), 180.), near=9., keep=((X - e) @ pg.Rc[2] > -.6) & (np.hypot(*(X - e)[:, [0, 2]].T) > .62) & (z > -66))
        elif s.gente(C.t):
            g = getattr(s, 'gira', None); yw = s.PYw if g is None else s.PYw + g(C.t); cl = np.ones(len(s.PG), bool) if s.passa is None else s.passa(C.t); vis = ((s.PG - e) @ pg.Rc[2] > -.6) & (np.hypot(*(s.PG - e)[:, [0, 2]].T) > .75) & cl; s.cr.draw(C, X=s.PG, yaw=yw, near=9., rate=.10, keep=vis); b = s.bi; X = s.PG[b] + [0, 1.36, 0] + np.stack([np.sin(np.radians(yw[b])) * -.06, 0 * b, np.cos(np.radians(yw[b])) * -.06], 1); s.cb.draw(C, X=X, yaw=yw[b], near=9., rate=.15, keep=vis[b])
        lv = float(s.acqua(t))
        if lv > .004: m = s.wat.copy(); m.P = m.P.copy(); m.P[:, 1] = lv + .004 * np.sin(m.P[:, 0] * 5 + t * 2.2) * np.cos(m.P[:, 2] * 3.1 - t * 1.7); pg.draw(m, s.wm)
        if s.crepa is not None and t > s.crepa:
            q = np.random.default_rng(11); n = 46; u = np.linspace(0, 1, n); a = np.pi / 2 + .22 * np.sin(u * 9) + q.normal(0, .07, n); z = 15.5 - 15.2 * u; c = np.stack([np.cos(a) * (W - .012), H0 + np.sin(a) * .965 + SL * z, z], 1); j = max(2, int(n * min(1, (t - s.crepa) / .55))); pg.stroke(c[:j], np.interp(u[:j], [0, .5, 1], [.030, .020, .008]), '#0c0708', wmax=14); [pg.stroke(np.stack([c[h], c[h] + [q.uniform(-.4, .4), -.02 - .1 * abs(q.normal()), q.uniform(-.3, .3)]]), np.array([.012, .002]), '#0c0708', wmax=8) for h in range(3, j, 4)]
            r = np.random.default_rng(4); m = 90; a_ = r.uniform(0, 1.6, m); u_ = t - s.crepa - a_ * .8; i = (u_ > 0) & (u_ < 1.1); P_ = np.stack([r.normal(0, .5, m), H0 + .95 - 2.6 * np.maximum(0, u_) ** 1.6, 15 - 15 * a_ / 1.6 + r.normal(0, .3, m)], 1); P_[:, 1] += SL * P_[:, 2]; FX.cards(C, P_[i], .10 + .16 * u_[i], .22 + .3 * u_[i], FX.SMOKE(t, '#d8b48c', '#a8825f', '#4c342a', a=.55, ink=.2, soft=.6), seed=a_[i] * 9, alpha=1 - u_[i] / 1.1) if i.any() else None
        if k > .02 or e[2] < 0: # a grain of light
            FX.cards(C, np.array([[.2, 1.35, -69.]]), 1.5, 1.9, FX.GLOW('#ffffff', '#cfe4ff', 1., 1.)); FX.cards(C, np.array([[.2, 1.35, -68.8]]), 7., 7., FX.GLOW('#dfeeff', '#7fa8d8', .35, .5))
    def luci(s, C):
        k = float(s.porta(C.tt)); L = [((*(p + [.40 * (1 if p[0] < 0 else -1), .20, 0]),), (.98, .60, .27), 5.4, dict(tremola=.05)) for p in s.tor if abs(p[2] - np.asarray(C.at)[2]) < 11 or abs(p[2] - C.pg.eye[2]) < 7]
        if getattr(s, 'wild', False): L.append(((*(np.asarray(C.pg.eye) + [.25, .35, .05]),), (.40, .30, .24), 3.6))
        return L + ([((.2, 1.5, -3.5), (.30 * k, .42 * k, .60 * k), 9.)] if k > .01 else [])
