"""Scena 2 — il volo. Quattro terre cucite male, una riga di fuoco, un uomo che guarda in alto"""
from ink.film import *; from ink.props import *; from ink import mondi as Mo, fx as FX
from ink.mondi import curva, st_
def scene():
    st = Mo.Volo(); sc = Scene('02', st); V = lambda *a: np.array(a, float); A, B, C1, C2, E, F, Z = 0., 4.7, 7.2, 8.95, 10.45, 14.5, 17.1; sc.fade(0, 1, .12, t=0)
    ser = lambda t, K: np.stack([np.interp(t, [k[0] for k in K], [k[1][j] for k in K]) for j in range(3)], -1)
    def liscia(K, t0): # a road through the given points, taken without corners
        T = np.array([k[0] for k in K], float) + t0; P = np.array([k[1] for k in K], float); W = np.linspace(T[0], T[-1], 240); X = np.stack([np.interp(W, T, P[:, j]) for j in range(3)], 1); n = 25; h = np.hanning(n + 2)[1:-1]; h /= h.sum(); X = np.stack([np.convolve(np.pad(X[:, j], n // 2, mode='reflect', reflect_type='odd'), h, 'valid') for j in range(3)], 1); return lambda t: np.stack([np.interp(t, W, X[:, j]) for j in range(3)], -1)
    # the line of fire: always ahead of us
    y_ = lambda z: np.interp(z, [700, 1200, 1500, 2000, 2250, 2450, 2900, 3000, 3500, 4100, 4800, 6400], [70, 66, 58, 34, 62, 66, 60, 70, 108, 190, 420, 900]); x_ = lambda z: 14 * np.sin(z / 230) + 7
    def scia(t): z0 = zc(t); L = 240 if t < E else 240 + 900 * st_((t - E - .8) / 2.6); z = np.linspace(z0 - 20, z0 + L, 70); return np.stack([x_(z), y_(z) + .5 * np.sin(z * .13 + t * 9), z], 1), np.interp(z, [z0, z0 + 60, z0 + L], [.9, 1.0, .55 if t < E else 1.6])
    ea = liscia([(0, V(-6, 60, 770)), (1.2, V(-4, 54, 1010)), (2.1, V(2, 46, 1200)), (3.1, V(6, 40, 1450)), (4.0, V(-8, 26, 1750)), (4.75, V(-3, 9, 2004))], A); aa = liscia([(0, V(4, 24, 960)), (1.2, V(16, -4, 1190)), (2.1, V(26, -6, 1420)), (3.0, V(20, 0, 1640)), (3.9, V(-26, 10, 1960)), (4.75, V(0, 5, 2060))], A)
    ec = liscia([(0, V(16, 24, 2384)), (.9, V(6, 38, 2411)), (1.2, V(-1.6, 44.4, 2418.5)), (1.75, V(-7.0, 46.2, 2427.6))], C1); ac = lambda t: np.stack([-15.9 + 0 * t, st.capo(t) + np.interp(t, [C1, C1 + 1.2], [-2, 1.55]), 2438.0 + 0 * t], -1)
    ed = liscia([(0, V(4, 44, 2486)), (.6, V(12, 24, 2566)), (1.5, V(21, 4.2, 2627))], C2); ad = liscia([(0, V(22, 6, 2660)), (1.5, V(23, 2.4, 2660))], C2)
    ee = liscia([(0, V(-4, 40, 3040)), (.7, V(-3, 46, 3210)), (1.8, V(0, 84, 3440)), (3.0, V(0, 170, 3640)), (4.1, V(0, 232, 3738))], E); ae = liscia([(0, V(12, 0, 3230)), (.8, V(4, 8, 3560)), (1.8, V(0, 6, 3740)), (4.1, V(0, 0, 3752))], E)
    zc = lambda t: float((ea if t < B else ec if t < C2 else ed if t < E else ee)(min(max(t, 0), F))[2]) if not B <= t < C1 else 2000.; st.scia = lambda t: scia(t) if not B <= t < C1 else (np.stack([np.linspace(6, 3, 30), np.linspace(30, 24, 30), np.linspace(2010, 2330, 30)], 1), np.full(30, .8))
    st.bianco = lambda t: max(st_((t - B + .55) / .5) if t < B else 1 - st_((t - B - .05) / .75), st_((t - C1 + .5) / .45) if t < C1 else 1 - st_((t - C1 - .05) / .8), 0) if t > .5 else 0.
    # A · from the roofs to the fog
    sc.cut('free', t=A, eye=ea, at=aa, fov=64); sc.sfx('scia', t=.1, dur=7.); sc.bed('vento_alto', 0, None, .9); sc.sfx('picchiata', t=1.15, dur=1.5, gain=.6)
    # B · the only one who looks at us, and asks not to be looked at
    gy = float(st.terra(0., 2040.)); r = sc.role('rossa', at=(0, 2040), yaw=180, do='fermo'); k1 = sc.role('bimbo', at=(.36, 2039.86), yaw=196, do='fermo'); k2 = sc.role('bimba', at=(-.35, 2039.84), yaw=166, do='fermo'); [x.leave(-1) for x in (r, k1, k2)]; [(x.enter(B - .02), x.leave(C1)) for x in (r, k1, k2)]
    r.mood('paura', .55, t=B - 1); r.look((1.0, 2.0, 2030), t=B - 1); r.look((1.4, 9, 2026), t=B + .55); r.mood('serio', t=B + .9); r.arms('giu', t=B - 1, fade=.01); r.hands('molle', 'molle', t=B - 1)
    [(x.mood('paura', t=B - 1), x.look((1.4, 9, 2026), t=B - .2), x.look('rossa', t=B + 1.0)) for x in (k1, k2)]; k1.lean(z=-7, t=B - 1); k2.lean(z=7, t=B - 1)
    sc.cut('free', t=B, eye=liscia([(0, V(1.5, gy + 4.6, 2030.0)), (.9, V(.80, gy + 2.05, 2036.6)), (2.5, V(.46, gy + 1.86, 2037.75))], B), at=liscia([(0, V(0, gy + 1.0, 2040)), (.9, V(.02, gy + 1.30, 2040)), (2.5, V(.02, gy + 1.36, 2040))], B), fov=38); sc.t = B + .75; sc.say('2.1', off=True, over=True, k=1.7, look=False, react=False)
    # C · a neck higher than the trees, a lance, a thousand heads
    st.capo = lambda t: 24 + 19.5 * float(st_((t - C1 + .25) / 1.25)) if np.ndim(t) == 0 else 24 + 19.5 * st_((t - C1 + .25) / 1.25); g = sc.role('legionario', at=(-16.9, 2439.6), yaw=130, do='seduto2', y=0.); g.leave(-1); g.enter(C1 - .02); g.leave(E); f0 = float(st.terra(-16.9, 2439.6)); g.su(lambda tt: st.capo(np.asarray(tt, float)) + 1.62 - .52 - f0, t=C1 - .1); g.mood('ira', t=C1); g.look((6, 60, 2460), t=C1)
    g.reach('R', ('legionario:chest', (-.34, .42, .80)), t=C1 - .1, dur=4, fade=.05, point=(.2, .5, .8)); g.hands(None, 'pugno', t=C1 - .1); sc.mute('legionario', C1 + .95, .7, 'o a', 1.); lan = join([cyl(.055, 6.2, (0, -2.4, 0), 8), cyl(.17, .75, (0, 3.8, 0), 6, g=1, r2=.01)])
    def lancia(C):
        if C1 <= C.t < C2 + .4 and C.on('legionario'): h = C.hand('legionario', 'R')[:3, 3]; d = nz(V(6 + 30, 62, 2520) - h); C.pg.draw(lan, [WOODP, IRONP], xf=axis(h, h + d) @ X4(r=RX(90)))
    sc.draw(lancia, C1, E); sc.cut('free', t=C1, eye=ec, at=ac, fov=50, fov2=37); sc.sfx('bestia', t=C1 + .1, dur=2.2); sc.sfx('ordine', t=C1 + .95); sc.cut('free', t=C2, eye=ed, at=ad, fov=60); st.volta = C2 + .62; sc.sfx('mille', t=C2 + .74); sc.sfx('picchiata', t=C2, dur=1.4, gain=.5)
    # E · the scar again, the desert, thirty-two mirrors for the first sun
    N = 32; st.acceso = lambda i, t: float(np.clip((t - (E + .95 + i * .062)) / .30, 0, 1)); [sc.sfx('disco', t=E + .95 + i * .062, gain=.55 + .45 * (i % 5 == 0)) for i in range(0, N, 2)]; sc.cut('free', t=E, eye=ee, at=ae, fov=62)
    # F · we fall on the only man who is looking up
    a = st.vera; a.cheer = lambda t: .22; st.caduta = F; s = sc.role('steve', at=(-3.5, 15), yaw=52, do='fermo'); s.leave(-1); s.enter(F - .02); s.look((-1.6, 40, 16.6), t=F - 1, head=1.); s.mood('dubbio', t=F - 1); u = V(np.sin(np.radians(52)), 0, np.cos(np.radians(52))); P = [sc.role(f'pesatore{i}', at=(-3.0 + 1.2 * i, -8.0 + .25 * (i % 2)), yaw=0, do=('forte', 'fermo', 'fianchi', 'forte', 'attesa', 'fermo')[i]) for i in range(6)]; [(p.leave(-1), p.enter(F - .02)) for p in P]
    pt = np.array([-3.5, 1.60, 15.0]) + u * .10; fin = pt + u * .62 + V(0, 1.02, 0) # over his face, a breath away
    def cade(tt): k = np.clip((np.asarray(tt, float) - F) / 1.8, 0, 1); e = (1 - k ** 2.2)[..., None]; w = np.clip((np.asarray(tt, float) - F - 1.8) / .8, 0, 1)[..., None]; return fin + V(1.4, 174, -20) * e * V(1, 1, 1) - (fin - pt) * .10 * w
    def mira(tt): k = st_((np.asarray(tt, float) - F) / 1.35)[..., None]; return V(0, 0, 3) + (pt - V(0, 0, 3)) * k
    s.look(tuple(fin + V(0, .3, 0)), t=F + .2, head=1.); s.lean(x=-9, t=F - .5); sc.cut('free', t=F, eye=cade, at=mira, fov=62, fov2=46, hide=('legionario',)); sc.sfx('picchiata', t=F, dur=2.0); sc.sfx('tonfo', t=F + 1.85, gain=.5); sc.room('arena', F + 1.2)
    sc.score('volo', t=0, marks=dict(taglio=2.1, brughiera=B, giungla=C1, mille=C2 + .62, helios=E, dischi=E + .95, cade=F, occhi=F + 1.8)); sc.t = Z; return sc
