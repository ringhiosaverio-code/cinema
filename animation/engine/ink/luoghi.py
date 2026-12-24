"""The places of the episode. A place is geometry plus a few numbers: how much black, which sun, which sky"""
from .sets import *

from .core import FX as FXF
from .hair import nz
from .rig import I
from .props import *
from PIL import Image, ImageDraw, ImageFont
from . import fx as FX
from .core import carattere
_F = '/usr/share/fonts/opentype/inter/'
def tx(a): a = np.asarray(a, 'f4')[::-1] / 255; return np.ascontiguousarray(a) # what the engine reads: height, width, four floats
def scritta(rows, w=1024, h=256, fg=(230, 226, 214), bg=(0, 0, 0, 0), size=90, font='InterDisplay-Black.otf', gap=1.1, wear_=0, seed=1):
    """letters painted on something: an RGBA picture"""
    im = Image.new('RGBA', (w, h), bg); d = ImageDraw.Draw(im); rows = [rows] if isinstance(rows, str) else rows; y = h / 2 - size * gap * (len(rows) - 1) / 2
    for r in rows: d.text((w / 2, y), r, fill=(*fg, 255), font=ImageFont.truetype(carattere(_F + font), size), anchor='mm'); y += size * gap
    a = np.array(im); 
    if wear_: q = np.random.default_rng(seed).random((h // 6 + 1, w // 6 + 1)); q = np.asarray(Image.fromarray((q * 255).astype('u1')).resize((w, h), Image.BICUBIC)); a[..., 3] = np.where(q < wear_ * 255, 0, a[..., 3])
    return tx(a)
def land(xs, zs, f, g=0, tint=None):
    """a surface over any two lists of coordinates"""
    X, Z = np.meshgrid(np.asarray(xs, float), np.asarray(zs, float), indexing='ij'); Y = f(X, Z); n0, n1 = X.shape; i, j = np.meshgrid(np.arange(n0 - 1), np.arange(n1 - 1), indexing='ij'); a = (i * n1 + j).ravel(); m = Mesh(np.stack([X, Y, Z], -1).reshape(-1, 3), np.concatenate([np.c_[a, a + 1, a + n1], np.c_[a + 1, a + n1 + 1, a + n1]])); m.G[:] = g
    if tint is not None: m.A[:, 4:7] = tint(X, Z).reshape(-1, 3)
    return m
def fan(a, b, n0, dens): # coordinates: fine near the middle, coarse far away
    u = np.linspace(-1, 1, n0); u = np.sign(u) * np.abs(u) ** dens; return np.interp(u, [-1, 0, 1], [a, (a + b) / 2 if a * b > 0 else 0, b])
def peak(r, h, seed=0, at=(0, 0, 0), g=0, n=13):
    q = np.random.default_rng(seed); a = np.linspace(0, 2 * np.pi, n, endpoint=False); R_ = [np.c_[np.cos(a) * r * s * (1 + q.uniform(-k, k, n)), np.full(n, h * y) + q.uniform(-.05, .05, n) * h * (0 < y < 1), np.sin(a) * r * s * (1 + q.uniform(-k, k, n))] for s, y, k in ((1, 0, .2), (.62, .36, .25), (.30, .70, .3))]; V = np.concatenate(R_ + [[[0, h, 0]]]); F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]; return fixn(flat(V + np.asarray(at, float), F, g=g), np.asarray(at, float) + [0, h * .2, 0])
def ribbon(C, p, w, c0='#ffffff', c1='#ffb03a', ink=6., glow=.9, a=1.):
    """a line of light through points, always facing us"""
    p = np.asarray(p, float); d = np.gradient(p, axis=0); v = p - C.pg.eye; s = nz(np.cross(d, v)); w = np.broadcast_to(np.asarray(w, float), len(p))[:, None]; n = len(p); V = np.concatenate([p - s * w, p + s * w]); A = np.zeros((2 * n, 8), 'f4'); A[:n, 0] = -1; A[n:, 0] = 1; A[:, 1] = np.tile(np.linspace(0, 1, n), 2); A[:, 3] = a; A[:, 4:7] = 1; i = np.arange(n - 1); C.pg.draw(Mesh(V, np.concatenate([np.c_[i, i + 1, i + n + 1], np.c_[i, i + n + 1, i + n]]), None, None, A), mat('ribbon', c0, c1, p=(ink, glow)), flags=8)
def punto(name, x, v, out=.05, side=1):
    """a place on somebody's chest, to be reached for: (joint, offset)"""
    from .cast import cast; from .wear import path_on; from .rig import fk, I, ID, NJ
    a = cast(name); G, X = fk(np.tile(ID, (NJ, 1)), a.b.stand, a.b.off); P_, N = path_on(a, [(x, v), (x, v + .01)], None, out, side=side); return P_[0] - X[I['chest']] + np.array([0, 0, 0]), N[0]
def CIL(): return once('cil_', lambda: [cyl(.017, .074, (0, 0, 0), 14), cyl(.006, .004, (.0, .074, .006), 8), cyl(.0035, .004, (.009, .074, -.006), 8)]) # Morgan's voice
def sul(C, n, x, v, out=.004):
    """the frame of that place while they move: z out of the chest"""
    from .rig import I, qmat
    e = C.ev[n]; o, _ = once(('sul', e['a'].role, x, v, out), lambda: punto(e['a'].role, x, v, out)); m = np.eye(4); m[:3, :3] = qmat(e['G'][C.i][I['chest']]); m[:3, 3] = e['X'][C.i][I['chest']] + m[:3, :3] @ o; return m
def fiamme(sc, r):
    """whoever burns: tongues that leave the body and look for air"""
    J_ = [('head', .10, .17, .44), ('neck', 0, .12, .30), ('chest', .05, .20, .40), ('armL', 0, .12, .30), ('armR', 0, .12, .30), ('foreL', 0, .10, .26), ('foreR', 0, .10, .26), ('handL', 0, .09, .24), ('handR', 0, .09, .24), ('hips', 0, .16, .30), ('legL', 0, .12, .26), ('legR', 0, .12, .26), ('shinL', 0, .11, .26), ('shinR', 0, .11, .26), ('footL', 0, .09, .2), ('footR', 0, .09, .2)]
    def f(C, n, e):
        if not getattr(e['a'], 'fire', False): return
        from .rig import I
        blu = e['a'].role.endswith('blu'); X = e['X'][C.i]; q = np.random.default_rng(int(C.tt * 12) + 7); P_, W, H = [], [], []; back = nz((X[I['chest']] - C.pg.eye) * [1, 0, 1]) * .10
        for j, up, w, h in J_:
            for _ in range(2 if j in ('head', 'chest', 'hips') else 1): P_.append(X[I[j]] + back + [q.normal(0, .035), up - .06, q.normal(0, .035)]); W.append(w * q.uniform(.7, 1.15)); H.append(h * q.uniform(.45, .75) * (.5 if blu else 1))
        FX.cards(C, np.array(P_), np.array(W), np.array(H), FX.FLAME(C.tt, **(dict(c0='#f4fbff', c1='#9fd4ff', c2='#3f7fe0', c3='#1a2f80') if blu else {})), seed=q.uniform(0, 9, len(P_)), alpha=.55 if blu else .92, base=True)
    r.fx.append(f)
def jet(C, a, b, w=.12, t0=0., seed=0):
    """a white lance of fire"""
    a, b = np.asarray(a, float), np.asarray(b, float); q = np.random.default_rng(int(C.tt * 12) + seed); u = np.linspace(0, 1, 14)[:, None]; p = a + (b - a) * u + q.normal(0, .02, (14, 3)) * w * 6; ribbon(C, p, w * 2.1 * (1 + .2 * q.random(14)), '#ffd24a', '#e8501a', 5., .7, .85); ribbon(C, p, w * (1 + .15 * q.random(14)), '#ffffff', '#ffe690', 7., 1.1)
    n = 16; k = q.random(n); FX.cards(C, a + (b - a) * k[:, None] + q.normal(0, .05, (n, 3)), .16 + .2 * q.random(n), .26, FX.FLAME(C.tt), seed=q.uniform(0, 9, n), alpha=.8, roll=q.uniform(0, 6, n)); FX.cards(C, b[None], 1.4, 1.4, FX.GLOW('#fff6d8', '#ff9a3c', .8, .9))
class Luogo(Set):
    sty, cielo, sole, colsole, luci, hmax, viso = {}, {}, None, (1.05, 1., .94), (), 48, .75
    def __init__(s): super().__init__(); s.fill = .75; s.room = None; s.x_ = lambda t: {}; s.sun_ = lambda t: 1.
    def anim(s, C): pass
    def look(s, C):
        pg, t = C.pg, C.t; s.anim(C); e, a = np.asarray(C.eye, float), np.asarray(C.at, float); D = np.linalg.norm(a - e); k = s.sun_(t)
        if s.sole is not None: d = nz(np.asarray(s.sole(t) if callable(s.sole) else s.sole, float)); hf = float(np.clip(D * .8, 3.2, s.hmax)); cen = a if D < 14 else e + nz(a - e) * min(D, hf * .96) * .8; sh = pg.shadow_sun(d, cen, hf, size=3072 if hf > 9 else 2048, depth=max(60, hf * 3)); pg.light(sun(d, np.asarray(hexc(s.colsole)) * k), (sh, 1))
        for i, l in enumerate(s.luci(C) if callable(s.luci) else s.luci):
            p, c, r = l[:3]; q = dict(l[3]) if len(l) > 3 else {}; f = 1 + q.get('tremola', 0) * (np.sin(C.tt * 17 + i * 2) * .6 + np.sin(C.tt * 29.3 + i) * .4); pg.light(lamp(p, np.asarray(hexc(c)) * f, r), (pg.shadow_spot(p, q['verso'], q.get('cono', 120)), 1) if 'verso' in q else None)
        w = C.x.get('who'); w = w.split(':')[0] if isinstance(w, str) else None
        if w in C.ev and C.x['kind'] in ('ecu', 'cu', 'mcu', 'ms', 'ots', 'two', 'mls') and s.sole is not None and s.viso: # who turns their back to the sun gets a white sheet held in front of the face
            f_ = C.ev[w]['fw'][C.i]; d_ = nz(np.asarray(s.sole(t) if callable(s.sole) else s.sole, float) * [1, 0, 1]); g_ = float(np.clip(.35 - f_ @ d_, 0, 1)) * s.viso; h_ = C.ev[w]['X'][C.i][I['head']]
            if g_ > .03: pg.light(lamp(h_ + nz(f_ * [1, 0, 1] + nz(e - h_) * .8) * .9 + [0, .25, 0], np.array([1., .93, .88]) * g_, 1.9), None)
        for n, q in C.ev.items(): # a man on fire lights what is near him
            if getattr(q['a'], 'fire', False) and q['r'].on(C.t): b_ = q['a'].role.endswith('blu'); pg.light(lamp(q['X'][C.i][3] + [0, .2, 0], (.25, .5, .9) if b_ else (.85, .46, .18), 6.), None)
        return style(**{**s.sty, **s.x_(t)}), sky(**{**s.cielo, **getattr(s, 'cielo_', lambda t: {})(t)})
SOOT = mat('metal', '#3a3d45', '#8f97a3', '#5f6672', '#15161c', p=(.35, .8, .4, 0, 0), rim=.5, line=1.2); HULL = mat('metal', '#8a9199', '#e2e8ec', '#b4bcc4', '#33373f', p=(.3, .8, .3, 0, 0), rim=.5, line=1.2); BLACK = mat('flat', '#0b0a0e', line=0, black=1); PIC = mat('picture', '#ffffff', p=(0,), line=0, black=-5); SNOW = mat('sand', '#f1f6fc', '#dbe7f4', '#bcd0e6', p=(.05, 1.3, .25, .7), rim=0); SAND = mat('sand', '#eab878', '#dc9f5e', '#c98a50', p=(.09, 1.5, .55, 1.2), rim=0)
REDL = mat('light', '#ff3324', glow=1.1); GREENL = mat('light', '#54ff8a', glow=1.2); WARML = mat('light', '#ffd890', glow=1.)
RUST = mat('rock', '#7a5a4c', '#4c3a36', '#a8755a', '#241a1c', scale=.5, rim=0)
# ================================================================ 4 · two worlds sewn with a ruler
class Cratere(Luogo):
    suolo, sala, rilievo = 'sabbia', 'aperto', 1
    sty = dict(line=1.75, hb=.34, hbk=.60, tb=-.20, fw=.40, dot=.35, dotpx=6.5, reg=1.6, shade=(.50, .46, .70), mid=(.92, .88, .92), rim='#fff1d0', rimdir=(.6, .4, -.5), rimthr=.7, fog0=50, fog1=420, fog='#cdd9e8', fogmax=.8, sat=1.08, con=1.06)
    cielo = dict(zenith='#2f7fae', horizon='#dfe9ee', ground='#cfd6de', clouds=.42, cscale=1.3, clight='#ffffff', cshade='#a9bcd6', haze=.75, hazedir=(1, 0), hazew=.9, hazecol='#f2c98e', cline=.6); sole = (.62, .66, .50); colsole = (1.10, 1.02, .92)
    def floor(s, x, z):
        r = np.hypot(x, z); A = st_((r - 9) / 34); y = -2.6 * np.clip(1 - (r / 8.6) ** 2, 0, 1) ** 1.4 + .5 * np.exp(-((r - 9.3) / 1.5) ** 2); h = np.where(x > 0, 2.6 * np.sin(.06 * x + .8 * np.sin(.05 * z)) + .8 * np.sin(.17 * x + .11 * z) + 1.2, 1.1 * np.sin(.05 * x + 1) + .5 * np.sin(.13 * z)); y = y + A * h * st_(np.abs(x) / 7.); return np.where((x < -15) & (x > -23), -1.6, y) if np.ndim(x) else (-1.6 if -23 < x < -15 else float(y))
    def __init__(s): super().__init__(); s.fill = 1.1; s.room = lambda p: p[2] < 150 or (-.62 < p[0] < 1.06 and 199.1 < p[2] < 201.7 and .1 < p[1] < 2.1); s.ist = dict(hatch=1e9, cut=1e9); s.gas = lambda t: 0.; s.jets = []; s.groove = 1e9; s.piastra = 1e9; s.led = lambda t: 'verde'
    def build(s):
        f = s.floor; near_ = np.linspace(-11, 11, 89); X1 = np.r_[0, near_[near_ > 0], np.geomspace(11.5, 170, 34)]; X0 = np.r_[-np.geomspace(170, 23.01, 22), -23, -15, -14.4, -13, -12, near_[near_ < 0], 0]; Zs = np.r_[-np.geomspace(170, 11.5, 30), near_, np.geomspace(11.5, 170, 30)]
        s.put(land(X1, Zs, f), SAND); s.put(land(X0[X0 <= -23], Zs, f), SNOW); s.put(land(X0[X0 >= -15], Zs, f), SNOW); cliff = mat('rock', '#5f6880', '#454c66', '#8f9ab4', '#1b1d2c', scale=.45, rim=0)
        for x, sg in ((-15, 1), (-23, -1)): V = np.concatenate([np.c_[np.full(len(Zs), x), [f(x + .01 * sg, z) for z in Zs], Zs], np.c_[np.full(len(Zs), x) - sg * 1.5, np.full(len(Zs), -26.), Zs]]); n = len(Zs); s.put(flat(V, [((i, i + 1, i + 1 + n, i + n) if sg > 0 else (i + n, i + 1 + n, i + 1, i)) for i in range(n - 1)]), cliff)
        # the river that stops in the air
        W_ = mat('water', '#0b0d16', '#18203a', '#5a76a4', p=(.016,), scale=.8, rim=0); s.wat = W_
        for z0, z1 in ((-90, 9), (29, 120)): s.put(land(np.linspace(-21.8, -15.7, 9), np.linspace(z0, z1, 60), lambda x, z: -.36 + .06 * np.sin(z * 1.3 + x)), W_); s.put(box(6.1, 2.2, z1 - z0, (-18.75, -2.62, (z0 + z1) / 2)), mat('flat', '#12162a', '#060810', hatch=1., rim=0))
        # the lamp nobody lit, the mountains of one side and the mesas of the other
        L_ = lampion(h=3.8); s.put(L_, [mat('metal', '#3c4654', '#8b98a8', '#5a6676', '#191c24', p=(.3, .8, .4, 0, 0)), WARML], xf=X4((24, f(24, 15), 15), 12, r=RZ(-7)))
        pk = mat('stone', '#dfe8f4', '#b5c4dc', '#8d9fc0', p=(9., 9., 0, 0, 0, 0, 0, 0), rim=0); s.put(join([peak(r, h, i, (x, -2, z)) for i, (x, z, r, h) in enumerate(((-150, 40, 60, 62), (-120, 110, 50, 44), (-160, -50, 70, 74), (-110, -120, 46, 40), (-190, 130, 80, 90)))]), pk); ms = mat('rock', '#d79a68', '#b9774c', '#ecc08a', '#5a2f28', scale=.16, rim=0); s.put(join([prism([(np.cos(a) * r, np.sin(a) * r * .7) for a in np.linspace(0, 6.28, 9)[:-1]], h, (x, -3, z), top=.72) for x, z, r, h in ((130, 60, 26, 30), (150, -30, 34, 24), (110, 130, 20, 36), (170, 20, 18, 44))]), ms)
        q = np.random.default_rng(3); s.put(join([rock(q.uniform(.08, .32), i, (x, f(x, z) + .03, z)) for i, (x, z) in enumerate((np.cos(a) * r, np.sin(a) * r) for a, r in zip(q.uniform(0, 6.28, 46), q.uniform(5.2, 13, 46))) if x > .3]), ms); s.put(join([rock(q.uniform(.2, .6), i + 90, (x, f(x, z) + .02, z), sq=(1, .45, 1)) for i, (x, z) in enumerate((np.cos(a) * r, np.sin(a) * r) for a, r in zip(q.uniform(0, 6.28, 40), q.uniform(6, 14, 40))) if -14 < x < -.3]), SNOW)
        # the capsule: as big as a van, nose in the ground
        pr = [(0, -2.7), (.62, -2.62), (1.08, -2.2), (1.28, -1.5), (1.30, 1.3), (1.16, 1.9), (.98, 2.05)]; sh = turned(pr, n=28, rot=RX(90)); inn = turned([(.92, 2.04), (1.02, 1.8), (1.12, 1.2), (1.12, -1.4), (.6, -2.1), (0, -2.2)], n=28, rot=RX(90), g=1); rg = join([turned([(1.31, z), (1.37, z + .03), (1.37, z + .11), (1.31, z + .14)], n=28, rot=RX(90)) for z in (-1.3, -.2, .9)] + [move(box(.05, .26, .9, (0, 1.26, -.9)), r=RZ(a)) for a in (52, -52, 128, -128)]); s.hull = join([sh, inn, rg]); s.hatch = join([cyl(.93, .10, (0, 0, 0), 26, rot=RX(90)), turned([(.16, .10), (.20, .16), (.12, .17)], n=16, rot=RX(90))]); c = s.hull.P[s.hull.T].mean(1)[:, 0]
        def half(k): m = s.hull.copy(); m.T, m.G = m.T[k], m.G[k]; return m
        s.halves = [half(c > 0), half(c <= 0)]; s.cx = X4((0, -1.52, -1.0), 0, RX(5)); s.hm = [SOOT, BLACK]; s.name = scritta(['STARK SOLUTIONS', 'UNITÀ 1 DI 40.000'], 1400, 300, size=118, wear_=.30); s.namem = [picture(s.name, 2.5, .54, (sg * 1.31, .02, -.35), sg * 90, two=True) for sg in (1, -1)]
        s.tank = join([turned([(0, 0), (.09, .01), (.10, .05), (.10, .56), (.07, .64), (.03, .67), (.03, .72), (0, .72)], n=16), box(.09, .035, .03, (0, .70, 0), g=1)]); s.tankt = picture(scritta(['ANTINCENDIO', 'AZOTO'], 512, 256, fg=(30, 26, 30), size=66), .17, .085, (0, .28, .102))
        s.plate_ = box(.46, .02, .16, (0, 0, 0)); s.cyl_ = [cyl(.017, .074, (0, 0, 0), 14), cyl(.006, .004, (.0, .074, .006), 8), cyl(.0035, .004, (.009, .074, -.006), 8)]
        # inside, far from everything: a seat, a wall, a panel, red eyes
        q = np.random.default_rng(8); P = [box(q.uniform(.08, .34), q.uniform(.06, .3), .06 + .1 * q.random(), (x, y, z), yw) for (x, y, z, yw) in [(q.uniform(-1, 1), q.uniform(.1, 2.1), 199.05, 0) for _ in range(40)] + [(1.02, q.uniform(.1, 2.1), 200 + q.uniform(-.9, 1.4), 90) for _ in range(34)] + [(-.62, q.uniform(.1, 2.), 200 + q.uniform(-.9, 1.4), 90) for _ in range(22)]]; s.put(join(P + [box(.06, 2.4, 3.2, (-.70, 0, 200.2)), box(.06, 2.4, 3.2, (1.12, 0, 200.2)), box(2., 2.4, .06, (0, 0, 198.96)), box(2., .06, 3.2, (0, 2.2, 200.2)), box(2., .06, 3.2, (0, -.06, 200.2)), box(.62, .46, .56, (0, 0, 199.86)), box(.60, .9, .14, (0, .40, 199.55)), box(.22, .5, .9, (.62, .55, 200.35))] + [rope([(-.6, y, 199.2), (-.55, y - .1, 200.2), (-.6, y, 201.5)], .025, 6) for y in (1.9, 1.75)]), SOOT); s.put(join([box(.03, .018, .012, (x, y, 199.16)) for x, y in zip(q.uniform(-.9, .9, 18), q.uniform(.3, 2., 18))] + [box(.012, .018, .03, (.93, y, z)) for y, z in zip(q.uniform(.3, 1.9, 14), q.uniform(199.4, 201.2, 14))]), REDL); s.bat = picture(scritta(['BATTERIA 2%'], 640, 160, fg=(255, 70, 50), bg=(20, 6, 8, 255), size=88), .26, .065, (.505, 1.19, 200.42), -90)
    def anim(s, C):
        pg, t, i = C.pg, C.tt, s.ist
        if C.at[2] > 150: # the cabin
            if np.mod(t, 1.) < .62 and C.eye[0] < .50: pg.draw(s.bat, PIC, flags=32)
            return
        if t < i['cut']: pg.draw(s.hull, s.hm, xf=s.cx); [pg.draw(m, PIC, xf=s.cx, flags=16 | 32) for m in s.namem]
        else:
            u = min(1, (t - i['cut']) / .7); u = u * u; A = [s.cx @ X4((.75 * u, -.35 * u, 0), 0, RZ(-46 * u)), s.cx @ X4((-.10 * u, 0, 0), 0, RZ(7 * u))]
            for m, x, nm in zip(s.halves, A, s.namem): pg.draw(m, s.hm, xf=x); (nm is s.namem[1] and t > i.get('strappo', 1e9)) or pg.draw(nm, PIC, xf=x, flags=16 | 32)
            hot = np.exp(-max(0, t - i['cut'] - .3) / 7.); zz = np.linspace(-2.6, 2., 16); rr = np.interp(zz, [-2.7, -2.62, -2.2, -1.5, 1.3, 1.9, 2.05], [0, .62, 1.08, 1.28, 1.30, 1.16, .98])
            if hot > .03:
                for x in A:
                    for sg in (1, -1): q = np.c_[0 * zz, rr * sg, zz, 1 + 0 * zz] @ x.T; ribbon(C, q[:, :3], .035 * hot + .008, '#fff3c0', '#ff7a1e', 5., .9)
            gl = getattr(s, 'glass_', None)
            if gl is None: xs = np.linspace(-.9, 1.9, 12); s.glass_ = gl = land(xs, np.linspace(-6, 5.5, 40), lambda X, Z: s.floor(X, Z) + .035 + .02 * np.sin(5 * X) * np.sin(3 * Z))
            pg.draw(gl, mat('mirror', '#6f8f86', '#d9f0e2', '#a8c8b8', '#1f3330', rim=0))
        ha = i['hatch']; u = np.clip((t - ha) / .55, 0, 1); p = np.array([0, -1.52, 1.12]) if t < ha else np.array([.3 * u, -1.4 + 1.3 * u - 2.35 * u * u, 1.12 + 3.6 * u]); pg.draw(s.hatch, HULL, xf=X4(p, 0, RX(5 + 80 * u)))
        for a, b, w, t0, t1 in s.jets:
            if t0 <= t < t1: A_, B_ = (np.asarray(v(t) if callable(v) else v, float) for v in (a, b)); jet(C, A_, B_, w, t0); pg.light(lamp(B_ + [0, .5, 0], (1.5, .9, .4), 9), None)
        g = s.gas(t)
        if g > .01: q = np.random.default_rng(4); n = int(30 + 60 * g); a, r = q.uniform(0, 6.28, n) + t * .10, 7.4 * np.sqrt(q.random(n)) * (.55 + .45 * g); x, z = np.cos(a) * r, np.sin(a) * r; y = np.array([s.floor(u, v) for u, v in zip(x, z)]); y = y + q.random(n) * np.maximum(0, -2.6 + 2.75 * g + .25 - y) ; FX.cards(C, np.c_[x, y + .08, z], .9 + .7 * q.random(n), .34 + .22 * q.random(n), FX.SMOKE(t * .35, '#ffffff', '#dfeaf6', '#a9bedb', a=.85, ink=.45, soft=.6), seed=q.uniform(0, 9, n), alpha=np.clip(g * 3, 0, 1) * np.clip((np.linalg.norm(np.c_[x, y, z] - C.pg.eye, axis=1) - 1.6) / 1.5, 0, 1))
        if t > s.groove: k = min(1, (t - s.groove) / .3); u = np.linspace(-3.5, -3.5 + 7 * k, 12); pg.draw(rope([(-6.4 + .12 * v, s.floor(-6.4 + .12 * v, v) + .02, v) for v in u], .16, 6), mat('flat', '#5a6a8c', line=.8))
    def luci(s, C):
        if C.at[2] > 150: k = .75 + .25 * np.sin(C.t * 5.2); return [((.75, 1.75, 200.9), np.array([1.35, .30, .20]) * k, 5., dict(verso=(0, 1.1, 200), cono=130)), ((.3, 1.0, 200.7), (.42, .16, .14), 3.), ((-.3, 1.9, 201.3), (.16, .20, .30), 4.)]
        return []
    def look(s, C):
        r = super().look(C)
        if C.at[2] > 150: return style(**{**s.sty, **dict(shade=(.16, .07, .10), mid=(.5, .3, .32), hb=.55, hbk=.9, tb=-.05, vig=.35, fogmax=0, rimthr=2)}), sky(zenith='#0c0a10', horizon='#0c0a10', ground='#0c0a10')
        return r
def targa(C, m, k=0.):
    """the plate with the two words; k folds it"""
    t_ = once('targa', lambda: picture(scritta('STARK SOLUTIONS', 900, 220, size=92, wear_=.18), .44, .108, (0, -.054, .0125)))
    if k > 0: [C.pg.draw(box(.23, .12, .022, (sg * .115, -.06, 0)), SOOT, xf=m @ X4((0, 0, 0), 0, RY(sg * 62 * k))) for sg in (1, -1)]
    else: C.pg.draw(once('targa0', lambda: box(.46, .12, .022, (0, -.06, 0))), SOOT, xf=m); C.pg.draw(t_, PIC, xf=m, flags=16 | 32)
# ================================================================ 5 · the wheat of Vrasna, and the shadow that walks on it
class Grano(Luogo):
    suolo, sala = 'erba', 'aperto'; hmax = 95
    sty = dict(line=1.7, hb=.40, hbk=.66, tb=-.16, fw=.40, shade=(.42, .34, .56), mid=(.90, .82, .84), light=(1.06, 1.0, .90), rim='#ffe6a6', rimdir=(.6, .3, -.6), rimthr=.6, fog0=70, fog1=700, fog='#cdb7c8', fogmax=.7, vig=.24, sat=1.06, con=1.10)
    cielo = dict(zenith='#54508a', horizon='#f0d9a4', ground='#c9a24a', clouds=.5, cscale=1.1, clight='#fff0cc', cshade='#8f7fa8', cline=.8); sole = (.45, .80, -.42); colsole = (1.12, 1.02, .82)
    def __init__(s): super().__init__(); s.ombra = lambda t: None; s.gust = lambda t: 0.
    def floor(s, x, z): r = np.hypot(x, z); v = st_((r - 16) / 60) * (3.2 * np.sin(.035 * x + 1) + 2.4 * np.cos(.05 * z + .4)); return v if np.ndim(x) else float(v)
    def build(s):
        WH = mat('blades', '#d9a73c', '#eec766', p=(5., .8, .9, .35), rim=0); ST = mat('blades', '#c99a54', '#dcb878', p=(7., 1.6, .7, .3), rim=0); xs = np.r_[-np.geomspace(260, 14, 26), np.linspace(-13, 13, 27), np.geomspace(14, 260, 26)]; s.put(land(xs, np.r_[-np.geomspace(260, 2, 40), np.linspace(-1.4, -.75, 3)], lambda x, z: s.floor(x, z) + .62), WH); s.put(land(xs, np.r_[np.linspace(-.8, 12, 16), np.geomspace(13, 260, 26)], s.floor), ST)
        q = np.random.default_rng(2); a = np.array([[-.007, 0], [.007, 0], [.008, .70], [.022, .76], [.018, .92], [0, 1.0], [-.018, .92], [-.022, .76], [-.008, .70]]); s.ear = join([flat((np.c_[a[:, 0] * k_, a[:, 1] * h_, a[:, 1] ** 2 * b_] @ RY(y).T) + [dx, 0, dz], [tuple(range(9))]) for dx, dz, y, h_, b_, k_ in ((0, 0, 0, 1, .10, 1), (.10, .06, 70, .94, .16, 1), (-.09, .05, -50, 1.04, .08, 1.1), (.05, -.09, 140, .90, .20, 1), (-.06, -.08, 200, .97, .13, 1.2), (.13, -.05, 20, 1.02, .1, 1), (-.14, -.02, 100, .92, .18, 1))]); n = 6500; x = q.uniform(-17, 17, n); z = -.78 - 15 * q.random(n) ** 1.9; kk = (np.abs(x - .75) > 1.15) | (z < -2.9); x, z = x[kk], z[kk]; n = len(x); s.W = np.stack([x, [s.floor(u, v) for u, v in zip(x, z)], z, q.uniform(0, 360, n), q.uniform(.85, 1.15, n)], 1); s.wm = mat('flat', '#e6b94e', '#c08d34', two=1, line=.6, rim=.3, black=-4); s.wt = np.c_[q.uniform(.86, 1.08, (n, 1)) * np.array([[1, 1, 1]]), np.zeros(n)]
        sh = join([move(join([turned([(.20, 0), (.17, .10), (.085, .42), (.095, .46), (.18, .80), (.10, .90), (0, .92)], n=12), turned([(.095, .40), (.105, .42), (.105, .46), (.095, .48)], n=12)]), (x_, 0, z_), q.uniform(0, 360)) for x_, z_ in zip(q.uniform(-13, 13, 20), q.uniform(6.5, 15, 20))]); s.put(sh, mat('blades', '#d9a73c', '#eec766', p=(9., 1.2, .8, .3)))
        s.put(join([peak(r, h, i, (x, -3, z)) for i, (x, z, r, h) in enumerate(((-150, -220, 90, 50), (40, -260, 120, 66), (190, -200, 90, 46)))]), mat('rock', '#8f7fa6', '#6d5f8c', '#b8a6c6', '#2a2440', scale=.03, rim=0))
        # the hooded one, as a hole in the light: two halves, so that it can walk
        P = [(-3.0, 0), (-3.4, 5.5), (-3.2, 9.6), (-2.5, 11.4), (-1.25, 12.2), (-1.3, 13.6), (-.75, 14.8), (0, 15.3), (.75, 14.8), (1.3, 13.6), (1.25, 12.2), (2.5, 11.4), (3.2, 9.6), (3.4, 5.5), (3.0, 0)]; s.gig = [extrude(P, .1), extrude([(-1.1, -3.4), (-.2, -3.4), (-.1, 1), (-1.5, 1)], .1), extrude([(.2, -3.4), (1.1, -3.4), (1.5, 1), (.1, 1)], .1)]
        B = lambda c, r, sq: move(ball_((0, 0, 0), 1), c, s=np.array([r * k for k in sq])); s.dog = join([B((0, .17, 0), .17, (1, .85, 2.1)), B((0, .16, -.26), .15, (1.1, .9, 1)), B((.02, .20, .40), .095, (1, .95, 1.25)), B((.02, .165, .53), .05, (1, .8, 1.5)), B((.095, .22, .37), .045, (.5, 1.3, .9)), B((-.055, .22, .37), .045, (.5, 1.3, .9)), B((.10, .05, .34), .045, (1, .8, 3.4)), B((-.10, .05, .34), .045, (1, .8, 3.4)), rope([(0, .10, -.42), (.16, .05, -.52), (.30, .04, -.42)], .028, 7)]); s.dogm = [mat('flat', c, d, rim=.8) for c, d in (('#8a5f3c', '#4f3430'), ('#4a4250', '#262030'), ('#c9a878', '#7f6250'))]
    def anim(s, C):
        pg, t = C.pg, C.tt; g = s.gust(t); v = s.W; k = np.linalg.norm(v[:, :3] - C.pg.eye, axis=1) < 60; v = v[k]; w = np.radians(6 * np.sin(t * 1.6 + v[:, 0] * .5 + v[:, 2] * .4) + 26 * g * (.6 + .4 * np.sin(v[:, 0] * .9 + t * 3))); a = np.radians(v[:, 3]); M = np.zeros((len(v), 3, 4), 'f4'); c, s_ = np.cos(a) * v[:, 4], np.sin(a) * v[:, 4]; M[:, 0, 0] = c; M[:, 0, 2] = s_; M[:, 2, 0] = -s_; M[:, 2, 2] = c; M[:, 0, 1] = np.sin(w); M[:, 1, 1] = np.cos(w) * v[:, 4]; M[:, :, 3] = v[:, :3]; pg.many(s.ear, s.wm, M, s.wt[k], step=0, flags=2)
        o = s.ombra(t)
        if o is not None:
            p, sc_, yw, ph = o; d = nz(np.asarray(s.sole, float)); u = nz(np.array([np.sin(np.radians(yw)), 0, np.cos(np.radians(yw))])); u = nz(u - d * (u @ d)); r = np.cross(u, d); R_ = np.stack([r, u, d], 1) * sc_; q = np.asarray(p, float) + d * 60
            for i, m in enumerate(s.gig): x = np.eye(4); x[:3, :3] = R_; x[:3, 3] = q + (u * sc_ * 1.1 * np.sin(ph + (i - 1) * np.pi) if i else u * sc_ * .15 * np.cos(2 * ph)); pg.draw(m, BLACK, xf=x, flags=4)
# ================================================================ 6 · the hall of the Table: the floor is the world
class Sala(Luogo):
    suolo, sala = 'marmo', 'navata'
    sty = dict(line=1.6, hb=.38, hbk=.62, tb=-.26, fw=.36, paint=.35, shade=(.44, .50, .68), mid=(.88, .91, .97), light=(1.0, 1.02, 1.06), rim='#eaf4ff', rimdir=(.7, .4, -.5), rimthr=.62, fog0=24, fog1=90, fog='#d3deec', fogmax=.42, vig=.2, sat=1.0, con=1.08)
    cielo = dict(zenith='#a9c4de', horizon='#eef5fb', ground='#c2cede', clouds=.3, clight='#ffffff', cshade='#c6d4e6'); sole = (.80, .60, .12); colsole = (1.06, 1.04, 1.0); hmax = 26
    TON = (-1.7, 1.7, 5.3, 10.4)
    def __init__(s): super().__init__(); s.fill = .85; s.trema = lambda t: 0.; s.room = lambda p: abs(p[0]) < 16.4 and -19 < p[2] < 22.4 and p[1] < 13; s.paesi = lambda t: None; s.aperta = False
    def terra(s, x, z):
        r = np.hypot(x, z); n = lambda a, b, c, d: np.sin(a * x + c) * np.cos(b * z + d); h = .5 * n(.55, .62, 1.3, .4) + .32 * n(1.25, 1.05, .2, 2.) + .2 * n(2.3, 2.6, 4., .7) + .10 * n(5.1, 4.7, 1., 1.); h = np.where(h > .06, .03 + np.maximum(0, h - .06) ** 1.5 * .75, -.06); m = np.maximum(0, h - .16); h = h + m * (1.2 + 1.1 * np.abs(np.sin(9 * x + 3 * z)) * np.abs(np.cos(8 * z - 2 * x))); return h * st_((9.9 - r) / .8) - .02 * (r > 9.7)
    def floor(s, x, z): r = np.hypot(x, z); return .02 + max(0., min(.10, float(s.terra(x, z)))) if r < 9.9 and not (abs(x) < 1.7 and z > 5.3) else (.62 if abs(x) < 3.0 and z < -13.6 else .42 if abs(x) < 3.4 and z < -13.2 else .22 if abs(x) < 3.8 and z < -12.8 else .07)
    def build(s):
        q = np.random.default_rng(6); sd = q.uniform(-10, 10, (26, 2)); col = np.array([hexc(c) for c in ('#b7a27a', '#e9c98a', '#7fa07a', '#f2f6fb', '#a8664c', '#d9b04a', '#8fae9a', '#cfd8e2', '#c98f5c', '#5f8a78')]); cc = q.integers(0, 10, 26); cc[np.argmin(((sd - [1.1, 3.9]) ** 2).sum(1))] = 3
        s.seed_ = (sd, cc); tint = lambda X, Z: np.where((s.terra(X, Z) > .30)[..., None], np.array([.95, .97, 1.]), col[cc[np.argmin((X[..., None] - sd[:, 0]) ** 2 + (Z[..., None] - sd[:, 1]) ** 2, -1)]]); g = np.linspace(-10, 10, 210); s.put(land(g, g, s.terra, tint=tint), mat('flat', '#ffffff', rim=0, line=.6)); s.g2 = np.linspace(-9.95, 9.95, 90); s.sea = land(s.g2, s.g2, lambda X, Z: 0 * X + .012); r_ = np.hypot(s.sea.P[:, 0], s.sea.P[:, 2]); s.sea.T = s.sea.T[(r_[s.sea.T] < 9.95).all(1)]; s.sea.G = s.sea.G[:len(s.sea.T)]; s.seam = mat('water', '#2b5a8c', '#4d86b4', '#e6f4ff', '#3f78a8', p=(.022,), scale=3.2, rim=0)
        M1 = mat('marble', '#e9edf3', '#cfd7e4', '#dae1eb', p=(1.6, .5, .5, 1.6, .8, .010, .5), rim=0, black=-3); M2 = mat('marble', '#f6f8fb', '#d6deea', '#e6ecf4', p=(.8, .3, .3, 0, 0), rim=.4); ST = mat('metal', '#9fabb8', '#f4f8fb', '#c7d1db', '#414b5a', p=(.3, .8, .3, 0, 0), rim=.8); s.steel = ST
        a = np.linspace(0, 2 * np.pi, 73); s.put(flat(np.concatenate([np.c_[np.cos(a) * 9.9, 0 * a + .07, np.sin(a) * 9.9], np.c_[np.cos(a) * 30, 0 * a + .07, np.sin(a) * 30]]), [(i, i + 1, i + 74, i + 73) for i in range(72)]), M1); s.put(turned([(9.9, -.1), (9.9, .09), (9.98, .13), (10.18, .13), (10.26, .08)], n=72), ST); s.put(box(3.4, .16, 5.2, (0, -.09, 7.85)), M2)
        cl = join([turned([(.95, 0), (.95, .35), (.78, .45), (.70, .6), (.62, 6.5), (.60, 11.2), (.78, 11.6), (1.0, 12.2), (1.05, 12.6)], n=20)]); [s.put(cl, M2, xf=X4((x, .07, z))) for x in (-11.6, 11.6) for z in np.arange(-16.5, 22, 5.5)]
        W = mat('marble', '#dfe5ee', '#c4cedd', '#ced7e4', p=(2.2, .5, .5, 2.4, 1.2, .012, .5), rim=0, black=-3); H = [((z + 17.6 - 1.25), (z + 17.6 + 1.25), 1.6, 11., 1.4) for z in np.arange(-13.75, 19, 5.5)]; s.put(wall((17, -20), (17, 24), 14, .8, [(z0 + 2.4, z1 + 2.4, y0, y1, r) for z0, z1, y0, y1, r in H]), W, flags=2); s.put(wall((-17, 24), (-17, -20), 14, .8), W, flags=2); s.put(wall((-17, -20), (17, -20), 14, .8), W, flags=2); s.put(wall((17, 24), (-17, 24), 14, .8, [(14.6, 19.4, 0, 7.2, 2.4)]), W, flags=2); s.put(box(36, .3, 46, (0, 14, 2)), mat('flat', '#aab6c8', rim=0), flags=2)
        s.put(join([box(.07, 9.6, .07, (17.1, 1.6, z + d)) for z in np.arange(-13.75, 19, 5.5) for d in (-.62, 0, .62)] + [box(.06, .06, 2.5, (17.1, y, z)) for z in np.arange(-13.75, 19, 5.5) for y in (3.4, 5.2, 7., 8.8)]), ST); s.put(join([box(4.8, 7.4, .2, (0, 0, 24.3))]), mat('metal', '#6f7b8a', '#dfe7ee', '#98a5b4', '#2c3440', p=(.6, .8, .3, 0, 0)))
        s.put(join([box(7.6 - .8 * i, .20, 6 - .4 * i, (0, .07 + .2 * i, -15.8 - .2 * i)) for i in range(3)]), M2); s.put(join([box(1.7, .55, 1.3, (0, .67, -16)), box(1.7, 3.8, .3, (0, .67, -16.6)), box(.26, 1.1, 1.3, (.86, .67, -16)), box(.26, 1.1, 1.3, (-.86, .67, -16)), prism([(-.85, -.15), (.85, -.15), (.85, .15), (-.85, .15)], 1.1, (0, 4.47, -16.6), top=.1)]), ST)
        s.put(join([box(.09, 1.02, .09, (-3.2, .07, -11.0)), box(.5, .05, .4, (-3.2, .07, -11.)), box(.74, .04, .54, (-3.2, 1.10, -11.0), r=RX(20))]), ST); s.leggio = X4((-3.2, 1.19, -11.0), 180, RY(180) @ RX(20)); s.libro_ = join([box(.31, .035, .42, (-.157, 0, 0)), box(.31, .035, .42, (.157, 0, 0))])
        for x in (-11.6, 11.6): # long pale banners with a steel hem
            for z in np.arange(-13.75, 19, 11.): s.put(sheet([(x * .98, 10.6, z - .8), (x * .98, 10.6, z + .8), (x * .98, 4.4, z + .8), (x * .98, 4.4, z - .8)], (4, 8), bulge=.02), mat('flat', '#f3f5f8', '#c9d3e2', two=1, rim=0))
        # towns like crusts of salt
        T = []; 
        for i in range(34):
            x, z = q.uniform(-8.6, 8.6, 2); h = float(s.terra(x, z))
            if .02 < h < .2 and np.hypot(x, z) < 9 and not (abs(x) < 2 and z > 5): T += [box(q.uniform(.014, .034), q.uniform(.014, .05), q.uniform(.014, .034), (x + a_, float(s.terra(x + a_, z + b_)) - .004, z + b_), q.uniform(0, 90)) for a_, b_ in q.normal(0, .10, (22, 2))]
        s.put(join(T), mat('flat', '#f2ece2', '#b9b2b8', line=.5, rim=0)); s.nub = np.c_[q.uniform(-9, 9, 70), q.uniform(.20, .34, 70), q.uniform(-9, 9, 70), q.uniform(.22, .6, 70)]; k = np.hypot(s.nub[:, 0], s.nub[:, 2]) < 8.8; s.nub = s.nub[k]
        ho = lambda c: join([box(.040, .030, .046, (0, 0, 0)), prism([(-.024, -.027), (.024, -.027), (.024, .027), (-.024, .027)], .022, (0, .030, 0), top=.05, g=1)]); s.casa = ho(0); s.camp = join([box(.026, .095, .026), prism([(-.017, -.017), (.017, -.017), (.017, .017), (-.017, .017)], .04, (0, .095, 0), top=.03, g=1)])
    def anim(s, C):
        pg, t = C.pg, C.tt; k = s.trema(t); X, Z = s.sea.P[:, 0], s.sea.P[:, 2]; m = s.sea.copy(); m.P = m.P.copy(); m.P[:, 1] = .012 + .004 * np.sin(3 * X + 2 * t) + k * .035 * np.sin(14 * np.hypot(X - 1.1, Z - 3.9) - 22 * t) * np.cos(5 * X); pg.draw(m, s.seam); d = s.nub; x = np.mod(d[:, 0] + t * .03 + 9, 18) - 9; ok = np.hypot(x, d[:, 2]) < 9
        FX.cards(C, np.c_[x, d[:, 1], d[:, 2]][ok], d[ok, 3], d[ok, 3] * .30, FX.SMOKE(t * .15, '#ffffff', '#e2ebf6', '#b4c4dc', a=.9, ink=.35, soft=.8), seed=d[ok, 0]); 
        if not C.x.get('noshaft'):
            for z in np.arange(-13.75, 19, 5.5):
                a = np.array([[17, 11.2, z - 1.2], [17, 11.2, z + 1.2]]); v = -nz(np.asarray(s.sole)) * 15.5; V = np.concatenate([a, a + v]); A = np.zeros((4, 8), 'f4'); A[:, 0] = [-1, 1, -1, 1]; A[:, 1] = [0, 0, 1, 1]; A[:, 3] = .20; A[:, 4:7] = 1; pg.draw(Mesh(V, [[0, 1, 3], [0, 3, 2]], None, None, A), mat('shaft', '#f4f9ff', '#dbe8f8', alpha=.5), flags=8)
        o = s.paesi(t)
        if o is not None:
            u, c, y = o; n = 5; cols = [[mat('flat', '#efe6d6', '#b4a8a4', line=.8), mat('flat', '#b4513c', line=.8)], [mat('flat', '#e2e6ea', '#a5adba', line=.8), mat('flat', '#46607e', line=.8)]]
            for j, sg in enumerate((-1, 1)):
                I_, J_ = np.meshgrid(np.arange(n), np.arange(6)); I_, J_ = I_.ravel(), J_.ravel(); xx = (I_ - 2) * .125 + sg * .031 * 1. + sg * (1 - u) * .40; zz = (J_ - 2.5) * .085 + .02 * ((I_ + j) % 2); lift = .10 * np.sin(np.pi * np.clip(u, 0, 1)) * (1 - .0 * I_); M = np.tile(np.eye(4)[:3], (30, 1, 1)); M[:, 0, 3] = c[0] + xx; M[:, 1, 3] = y + lift * (.6 + .4 * np.sin(I_ * 1.3 + J_)); M[:, 2, 3] = c[1] + zz; w = np.ones(30, bool); w[13 + j] = False; pg.many(s.casa, cols[j], M[w], step=0); pg.many(s.camp, cols[j], M[~w], step=0)
# ================================================================ 7, 8 · the Pits: rust, black, and one blade of light
def nz3(x, y, z, s=1., seed=0): # a cheap bumpy field
    return (np.sin(1.7 * x * s + seed) * np.cos(2.1 * y * s + 1.3 * seed) + .6 * np.sin(3.9 * z * s + 2 * seed + 1.1 * y * s) + .4 * np.sin(6.3 * x * s + 5.1 * y * s + seed) * np.cos(5.7 * z * s) + .25 * np.sin(13 * y * s + 9 * z * s) * np.cos(11 * x * s + seed)) / 2.25
def parete(p0, p1, h, k=.14, seed=0, y0=0., step=.28, g=0): # a wall cut in the rock, front to the left hand of p0 -> p1
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L_ = np.linalg.norm(p1 - p0); d = (p1 - p0) / L_; nr = np.array([d[1], -d[0]]); a, b = np.linspace(0, L_, max(2, int(L_ / step))), np.linspace(y0, h, max(2, int((h - y0) / step))); U, V = np.meshgrid(a, b, indexing='ij'); X, Z = p0[0] + d[0] * U, p0[1] + d[1] * U; o = k * nz3(X, V, Z, 1.1, seed); P_ = np.stack([X + nr[0] * o, V, Z + nr[1] * o], -1).reshape(-1, 3); n1 = len(b); i, j = np.meshgrid(np.arange(len(a) - 1), np.arange(n1 - 1), indexing='ij'); q = (i * n1 + j).ravel(); m = Mesh(P_, np.concatenate([np.c_[q, q + n1, q + n1 + 1], np.c_[q, q + n1 + 1, q + 1]])); m.G[:] = g; return m
def tacche(n=2500, w=2048, h=1024): # five by five, the fifth across from the left
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = np.random.default_rng(4); G = n // 5; cols = 32
    for g_ in range(G):
        x, y = 20 + g_ % cols * (w - 40) / cols, 12 + g_ // cols * (h - 24) / (G / cols); c = tuple(int(v) for v in np.array([236, 196, 160]) * q.uniform(.8, 1.05)) + (int(q.uniform(190, 255)),)
        for i in range(4): e = q.normal(0, 1.6, 4); d.line([(x + 5 + i * 11 + e[0], y + 8 + e[1]), (x + 5 + i * 11 + e[2], y + 50 + e[3])], fill=c, width=4)
        e = q.normal(0, 2, 4); d.line([(x - 1 + e[0], y + 16 + e[1]), (x + 46 + e[2], y + 43 + e[3])], fill=c, width=4)
    return tx(im)
def branda(at, yaw, seed=0, tone=0): # 0 wood 1 cloth 2 rope
    q = np.random.default_rng(seed); a = np.linspace(-.92, .92, 12); b = np.linspace(-.36, .36, 7); m = land(a, b, lambda x, z: .44 + .035 * np.sin(5 * x + seed) * np.cos(6 * z) - .05 * np.exp(-(x / .5) ** 2) + .02, g=1); sd = [box(1.86, .10, .04, (0, .36, s_ * .37), g=1) for s_ in (1, -1)]; bl = land(np.linspace(-.92, -.42, 7), np.linspace(-.38, .38, 7), lambda x, z: .50 + .03 * np.sin(17 * x + seed) + .015 * np.cos(9 * z), g=2)
    return move(join([box(1.96, .07, .06, (0, .30, s_ * .40)) for s_ in (1, -1)] + [box(.06, .07, .80, (s_ * .95, .30, 0)) for s_ in (1, -1)] + [box(.07, .50, .07, (a_ * .95, 0, b_ * .40)) for a_ in (1, -1) for b_ in (1, -1)] + [m, bl] + sd), at, yaw)
class Fosse(Luogo):
    suolo, sala = 'pietra', 'grotta'
    sty = dict(line=1.8, hb=.58, hbk=.84, tb=-.10, fw=.38, hk=1., shade=(.40, .27, .34), mid=(.80, .66, .62), light=(1.06, .98, .88), rim='#ffd9a0', rimdir=(.3, .8, -.4), rimthr=.66, vig=.32, sat=1.0, con=1.12, fogmax=0, grain=.055)
    cielo = dict(zenith='#f0d8a8', horizon='#f0d8a8', ground='#1a1014'); sole = (.16, .95, .24); colsole = (1.35, 1.18, .92); ora = 0; viso = .32; PR = mat('rock', '#7d5442', '#6d483b', '#8f6248', '#2b191a', p=(0, 0, 0, 0, 0, .12, 2.6), scale=.62, rim=0); FL_ = mat('rock', '#8a604a', '#76503f', '#b17c58', '#24161a', p=(0, 0, 0, 0, 0, .14), scale=.55, rim=0); LEG = mat('wood', '#5d3f2c', '#47301f', p=(.07, 0, .7, .003)); CENCI = [mat('flat', c, d, line=1.) for c, d in (('#8f8372', '#5c5254'), ('#6d5a55', '#433640'), ('#7c7f7d', '#4b4c58'))]
    def __init__(s, ora=0): super().__init__(); s.ora = ora; s.fill = .55; s.room = lambda p: abs(p[0]) < 3.25 and -7.6 < p[2] < 8.6 and .1 < p[1] < 2.95; s.ciotola = lambda C: None
    def floor(s, x, z): return 0. if z < 4.6 or abs(x) > 1.0 else min(3.2, .17 * int((z - 4.6) / .30 + 1))
    def build(s):
        W = 3.45; s.put(land(np.linspace(-W - .2, W + .2, 26), np.linspace(-8, 9.4, 60), lambda x, z: .018 * nz3(x, 0, z, 1.6, 3) - .02), s.FL_, flags=2); s.put(parete((-W, 9), (-W, -7.8), 3.3, .13, 1), s.PR, flags=2); s.put(parete((W, -7.8), (W, 9), 3.3, .13, 2), s.PR, flags=2); s.put(parete((-W, -7.8), (W, -7.8), 3.3, .16, 5), s.PR, flags=2); s.put(parete((-1.05, 4.6), (-W, 4.6), 3.3, .1, 6), s.PR, flags=2); s.put(parete((W, 4.6), (1.05, 4.6), 3.3, .1, 7), s.PR, flags=2)
        for sg in (1, -1): s.put(parete((sg * 1.05, 4.6) if sg < 0 else (1.05, 9.4), (sg * 1.05, 9.4) if sg < 0 else (1.05, 4.6), 4.6, .07, 8 + sg), s.PR, flags=2)
        s.put(join([box(.24, 2.55, .26, (sg * 1.02, 0, 4.58)) for sg in (1, -1)] + [box(2.4, .26, .3, (0, 2.5, 4.58))]), s.LEG); s.put(join([box(2.1, .17 * (i + 1), .30, (0, 0, 4.75 + .30 * i)) for i in range(16)]), mat('rock', '#8a604a', '#6b473c', '#b17c58', '#24161a', scale=.9))
        xs, zs = np.linspace(-W - .2, W + .2, 27), np.linspace(-8, 4.7, 48); c = land(xs, zs, lambda x, z: 3.12 - .42 * (x / W) ** 2 + .10 * nz3(x, 1, z, 1., 9)); ce = c.P[c.T].mean(1); k = (np.abs(ce[:, 0] - .35) < .62) & (np.abs(ce[:, 2] + .35) < .95); c.T = c.T[~k]; c.G = c.G[:len(c.T)]; s.put(c, s.PR, flags=2); s.put(join([cyl(.022, 2.1, (.35 + x, 3.12, -1.4), 7, rot=RX(90)) for x in np.linspace(-.55, .55, 7)] + [cyl(.022, 1.4, (-.35, 3.13, -.35 + z), 7, rot=RZ(-90)) for z in (-.6, 0, .6)]), IRONP)
        B = [(-2.85, 0, 90, 0), (-2.85, -2.6, 90, 1), (-2.85, 2.5, 90, 2), (2.85, .9, 270, 1), (2.85, -1.7, 270, 2), (2.85, -4.3, 270, 0), (-2.85, -5.1, 90, 2)]; s.brande = B
        for i, (x, z, yw, t) in enumerate(B): s.put(branda((x, 0, z), yw, i), [s.LEG, s.CENCI[t], s.CENCI[(t + 1) % 3]])
        s.put(picture(tacche(), 2.6, 1.3, (-3.30, .86, 0.), 90, two=True), mat('picture', '#ffffff', p=(0,), line=0, black=0), flags=16 | 32); s.put(join([flat([(-3.36, .80, -1.4), (-3.36, 2.24, -1.4), (-3.36, 2.24, 1.4), (-3.36, .80, 1.4)], [(0, 1, 2, 3)])]), mat('flat', '#8a5c48', '#5b3b36', hatch=.5, rim=0), flags=2)
        s.put(join([box(1.9, .52, .10, (.6, 0, -6.55)), box(1.9, .52, .10, (.6, 0, -7.25)), box(.10, .52, .8, (-.35, 0, -6.9)), box(.10, .52, .8, (1.55, 0, -6.9)), box(1.9, .10, .7, (.6, 0, -6.9))]), mat('stone', '#8f7a6c', '#6e5a54', '#b39a88', p=(.5, .9, .022, .8, .3, 0, 0, .4))); s.put(box(1.8, .02, .62, (.6, .43, -6.9)), mat('water', '#1c2a3a', '#33506c', '#cfe4f4', '#28405a', p=(.03,), scale=5))
        q = np.random.default_rng(5); s.put(join([rope([(3.18, .02, z), (3.30, 1.9 + .2 * q.random(), z + .05)], .018, 7) for z in np.linspace(2.4, 3.6, 7)] + [box(.05, .06, 1.6, (3.28, 1.35, 3.0))]), s.LEG); s.put(join([box(.03, .34, .10, (3.27, 1.75, z), g=0) for z in np.linspace(2.4, 3.4, 4)]), IRONP); s.put(join([crate_((2.3, 0, 3.6), 12), crate_((-2.6, 0, 3.75), -8), crate_((-2.55, 0, 1.28), 4, .42)]), s.LEG); s.put(stool((-1.65, 0, .06), .44, .19), s.LEG)
        s.fur = pelliccia(); s.put(rope([(3.20, 2.02, .9), (3.05, 2.04, .9)], .012, 6), IRONP)
    def anim(s, C):
        pg, t = C.pg, C.tt; pg.draw(s.fur, mat('flat', '#eef1f4', '#aab4c8', line=1., hatch=.5), xf=X4((3.12, 1.98, .9), 270)); s.ciotola(C)
        if s.ora == 0 or C.x.get('raggio'):
            d = -nz(np.asarray(s.sole)); o = np.array([[-.25, 3.1, -1.25], [.95, 3.1, -1.25], [.95, 3.1, .55], [-.25, 3.1, .55]]); e = o + d * 3.1 / -d[1]
            for i in range(4): j = (i + 1) % 4; A = np.zeros((4, 8), 'f4'); A[:, 0] = [-1, 1, 1, -1]; A[:, 1] = [0, 0, 1, 1]; A[:, 3] = .5; A[:, 4:7] = 1; pg.draw(Mesh(np.array([o[i], o[j], e[j], e[i]]), [[0, 1, 2], [0, 2, 3]], None, None, A), mat('shaft', '#ffe9bd', '#ffd28a', alpha=.42 * C.x.get('polvere', 1.)), flags=8)
            q = np.random.default_rng(2); p = q.uniform([-.3, .1, -1.3], [1.0, 3., .6], (60, 3)); p[:, 1] = np.mod(p[:, 1] - t * .05, 3.); pg.many(once('mote', lambda: ball_((0, 0, 0), .0032)), mat('light', '#ffe9bd', glow=.4), np.stack([X4(v)[:3] for v in p]), step=0)
        if s.ora: pg.draw(once('lume', lambda: join([turned([(0, 0), (.05, 0), (.055, .02), (.03, .05), (.045, .09), (0, .10)], n=14), rope([(0, .10, 0), (.004, .125, 0)], .005, 5, g=1)])), [mat('metal', '#6a4a2c', '#d9a860', '#a87840', '#2a1a10', p=(.3, .8, .3, 0, 0)), BLACK], xf=X4((-2.55, .42, 1.28))); FX.cards(C, np.array([[-2.55, .555, 1.28]]), .045, .10, FX.FLAME(t), seed=1., base=True); FX.cards(C, np.array([[-2.55, .60, 1.28]]), .35, .35, FX.GLOW('#ffd890', '#ff8a30', .3, .5))
    def luci(s, C):
        if s.ora: return [((-2.45, .98, 1.18), (.82, .52, .28), 5.2, dict(tremola=.04)), ((.35, 2.9, -.35), (.26, .26, .42), 6.), ((0, 3.4, 7.5), (.50, .33, .20), 6.)]
        return [((.5, .5, -.2), (.50, .37, .27), 4.6), ((.35, 2.7, -.3), (.42, .37, .30), 5.), ((0, 4.2, 7.8), (.62, .52, .40), 6.5)]
    def look(s, C):
        s.sun_ = (lambda t: .0) if s.ora else (lambda t: 1.); return super().look(C)
def crate_(at, yaw=0, s=.5): return move(join([box(s, s * .9, s * .8, (0, 0, 0))] + [box(s * 1.04, s * .14, s * .84, (0, y * s * .9, 0)) for y in (0, .86)]), at, yaw)
def pelliccia(): # a white mantle on a nail: thick, three fingers deep
    q = np.random.default_rng(7); u, v = np.linspace(-1, 1, 21), np.linspace(0, 1, 16); U, V_ = np.meshgrid(u, v, indexing='ij'); w = .20 + .30 * np.sqrt(V_) ; X = U * w; Y = -1.18 * V_ - .05 * U ** 2; Z = .06 + .05 * np.sin(U * 9 + 2 * V_) * V_ + .05 * (1 - U ** 2); P_ = np.stack([X, Y, Z], -1); n1 = 16; i, j = np.meshgrid(np.arange(20), np.arange(15), indexing='ij'); k = (i * n1 + j).ravel(); b = Mesh(P_.reshape(-1, 3), np.concatenate([np.c_[k, k + 1, k + n1], np.c_[k + 1, k + n1 + 1, k + n1]])); T = []
    for _ in range(520): a_, b_ = q.uniform(-1, 1), q.random() ** .8; w_ = .20 + .30 * np.sqrt(b_); o = np.array([a_ * w_, -1.18 * b_ - .05 * a_ * a_, .06 + .05 * np.sin(a_ * 9 + 2 * b_) * b_ + .05 * (1 - a_ * a_)]); L_ = q.uniform(.07, .12); d = np.array([a_ * .35 + q.normal(0, .2), -1., .55]); d = d / np.linalg.norm(d) * L_; r = np.array([.016, 0, .004]); T.append(flat([o - r, o + r, o + d * .6 + r * .6 + [0, 0, .01], o + d, o + d * .6 - r * .6 + [0, 0, .01]], [(0, 1, 2, 3, 4)]))
    return join([b] + T)
# ================================================================ 9 · the market in the scar: two hands drew it, one on top of the other
_DV, _FS, _WQ, _IP = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/freefont/FreeSansBold.ttf', '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
CARTELLI = [('SALE', _DV, '#e9dfc6', '#7a2f28'), ('ХЛЕБ', _DV, '#27465e', '#f0e6cf'), ('ΝΕΡΟ', _DV, '#f3efe2', '#23598a'), ('לחם', _DV, '#c98d3c', '#2a1c14'), ('ماء', _DV, '#1f5a4c', '#f2e7c6'), ('ՀԱՑ', _DV, '#8c3b2c', '#f4ead2'), ('ღვინო', _DV, '#4b2a3e', '#efd9b0'), ('चाय', _FS, '#e0a93a', '#5a1f1a'), ('米', _WQ, '#a62a22', '#f6e3b8'), ('うどん', _IP, '#2c3440', '#f3ead8'), ('빵', _WQ, '#e8e2d2', '#334a6a')]
def cartello(t, font, bg, fg, w=.9, h=.42): # a painted board
    im = Image.new('RGBA', (450, 210), tuple(int(v * 255) for v in hexc(bg)) + (255,)); d = ImageDraw.Draw(im); f = ImageFont.truetype(carattere(font), 118 if len(t) < 5 else 96); c = tuple(int(v * 255) for v in hexc(fg)) + (255,); d.text((225, 104), t, font=f, fill=c, anchor='mm'); d.rectangle([10, 10, 440, 200], outline=c, width=5); return tx(im)
def saccoditela(w=1280, h=720): # a potato sack seen from the wrong side
    q = np.random.default_rng(9); y, x = np.mgrid[:h, :w]; u, v = x / 13.3 + .22 * np.sin(y / 41), y / 13.3 + .22 * np.sin(x / 53); fu, fv = u % 1, v % 1; i, j = u.astype(int), v.astype(int); r = q.random((200, 200)); hole = (np.abs(fu - .5) < .17) & (np.abs(fv - .5) < .17); th = .55 + .45 * np.where((i + j) % 2, np.sin(np.pi * fu), np.sin(np.pi * fv)); b = r[j % 200, i % 200]; a = np.zeros((h, w, 4), 'f4'); base = np.array([.17, .105, .07]); a[..., :3] = base * th[..., None] * (.8 + .4 * b[..., None]); k = hole * (b > .35) * (.45 + .55 * b); a[..., :3] = a[..., :3] * (1 - k[..., None]) + np.array([1., .74, .42]) * k[..., None]; a[..., 3] = 1 - .86 * k; return np.ascontiguousarray(a[::-1].astype('f4'))
def statua(): # a man of marble with a mask
    m = turned([(.50, 0), (.47, .5), (.40, 1.1), (.36, 1.45), (.44, 1.62), (.36, 1.80), (.17, 1.90), (0, 1.92)], n=26); m.P[:, 0] *= 1. + .10 * np.sin(np.arctan2(m.P[:, 2], m.P[:, 0]) * 9) * (m.P[:, 1] < 1.5) * .6; m.R = m.P.copy(); h = move(ball_((0, 0, 0), 1), (0, 2.08, .02), s=np.array([.155, .205, .175])); hd = move(ball_((0, 0, 0), 1, g=1), (0, 2.09, -.02), s=np.array([.20, .25, .205])); msk = join([box(.20, .03, .02, (0, 2.115, .175), g=2), box(.05, .018, .02, (-.055, 2.095, .183), g=2), box(.05, .018, .02, (.055, 2.095, .183), g=2), box(.10, .010, .02, (0, 1.975, .170), g=2)]); return join([m, h, hd, msk])
class Mercato(Luogo):
    suolo, sala = 'selciato', 'piazza'; hmax = 34
    sty = dict(line=1.75, lmin=.6, hb=.36, hbk=.62, tb=-.18, fw=.40, dot=.42, dotpx=6.5, reg=1.9, shade=(.46, .42, .72), mid=(.93, .84, .84), light=(1.08, 1.0, .90), rim='#ffdca0', rimdir=(.7, .25, .3), rimthr=.6, fog0=40, fog1=240, fog='#e8b99a', fogmax=.6, vig=.22, sat=1.10, con=1.08)
    cielo = dict(zenith='#3f6f9a', horizon='#ffcf8a', ground='#d9a27a', clouds=.5, cscale=1.2, clight='#ffe2b4', cshade='#a987a8', cline=.8, haze=.7, hazedir=(1, .3), hazew=.9, hazecol='#ff9f5a'); sole = (.78, .44, .42); colsole = (1.16, .96, .72)
    ST = mat('stone', '#b5634a', '#9a4c3c', '#cf8560', p=(.62, 1.25, .022, 1., .35, 0, 0, .4), rim=0); WD = mat('wood', '#7a5436', '#5a3b26', p=(.10, 0, .7, .003)); BRZ = mat('metal', '#8a5f2c', '#f0c878', '#c08c44', '#2d1b10', p=(.35, .9, .4, 0, 0))
    def __init__(s): super().__init__(); s.fill = .95; s.room = lambda p: -6.6 < p[0] < 7.2 and -8.4 < p[2] < 11 and p[1] < 9; s.scritta_ = 1e9; s.folla = 1.; s.porta = lambda t: 0.
    def floor(s, x, z): return .02
    def build(s):
        a = lambda x0, x1, z0, z1, m: s.put(land(np.linspace(x0, x1, 24), np.linspace(z0, z1, 40), lambda x, z: .02 + .012 * np.sin(2.1 * x) * np.cos(1.7 * z)), m, flags=2); a(-9, -3.2, -9.5, 14, SNOW); a(-3.2, 3.6, -9.5, 14, mat('cobble', '#b8a896', '#8f8288', '#d8cbb8', p=(.24, .3, .5), rim=0)); a(3.6, 12, -9.5, 14, SAND)
        # the wall of the city, the gate, the mouths above it
        W = [(-16, -9), (16, -9)]; s.put(wall(W[1], W[0], 9.5, 1.8, [(13.6, 18.4, 0, 3.6, 2.2)]), s.ST, flags=2); s.anta = join([box(2.36, 5.8, .22, (1.2, 0, 0))] + [box(2.3, .14, .06, (1.2, y, z_), g=1) for y in (.9, 2.4, 3.9) for z_ in (.14, -.14)]); s.put(box(8, 6, .2, (0, 0, -14)), BLACK); s.put(cornice((-16, -9), (16, -9), 9.0, prof=((0, 0), (.2, .08), (.26, .3), (.4, .36), (.4, .6), (0, .6))), s.ST); s.put(join([box(.9, 1.1, .8, (x, 9.5, -9.5)) for x in np.arange(-15, 16, 1.9)]), s.ST); s.put(cornice((-5.6, -9), (5.6, -9), 7.6, ends=.1), s.ST); s.put(picture(scritta(['HELIOS', 'TRECENTOMILA ANIME'], 1500, 330, fg=(74, 28, 24), size=120, gap=1.15), 5.6, 1.23, (0, 6.22, -8.985)), PIC, flags=16 | 32 | 2)
        for x in (-3.9, 3.9): s.put(move(bocca(), (x, 5.3, -8.9), s=1.15), [s.BRZ, BLACK, s.BRZ, s.BRZ])
        s.put(join([box(7, 14, 7, (sg * 19, 0, -14)) for sg in (1, -1)] + [turned([(30, 8), (30, 17), (29, 17), (29, 8)], (0, 0, -52), n=40)]), s.ST)
        # left: a timber house; right: a brick corner with a neon that still works
        L_ = mat('stone', '#d9c9ae', '#b9a890', '#efe3cb', p=(2.4, 2.2, .045, .5, .2, 0, 0, .5), rim=0); s.put(wall((-7, -9), (-7, 13), 7, .5, [(22 - b, 22 - a, *k) for a, b, *k in ((5, 6.4, 1.2, 2.8), (2, 3.3, 0, 2.3), (4.4, 5.6, 4.2, 5.7), (8, 9.2, 4.2, 5.7), (13, 14.2, 4.2, 5.7), (17.5, 18.7, 4.2, 5.7))]), L_, flags=2); s.put(join([box(.14, 7, .20, (-6.96, 0, z)) for z in (-8.8, -6.2, -3.4, 1.6, 4.6, 7.4, 11)] + [box(.14, .22, 22, (-6.96, y, 2)) for y in (3.3, 6.6)] + [move(box(.12, 3.4, .16, (0, -1.7, 0)), (-6.95, 4.9, z), r=RX(q)) for z, q in ((-4.8, 38), (-2.0, -38), (3.2, 38), (6., -38))]), s.WD); s.put(join([prism([(-7.9, -9.2), (-5.9, -9.2), (-5.9, 13.4), (-7.9, 13.4)], .12, (0, 7.0, 0)), box(6, 3.4, 22.4, (-10.2, 7.1, 2), taper=.2) if False else box(4, .3, 22.4, (-8.4, 7.1, 2))]), mat('flat', '#7c4436', '#4d2a2c', hatch=.6, rim=0)); s.put(join([box(.1, 1.7, 1.5, (-7.3, 1.1, z)) for z in (7.3,)] + [box(.1, 1.6, 1.3, (-7.3, 4.1, z)) for z in (8, 4.4, -.6, -5.1)]), mat('flat', '#3a3f58', '#23263a'))
        BK = mat('stone', '#a85a46', '#8c463a', '#c07a5e', p=(.09, .26, .010, .35, .5, 0, 0, .1), rim=0); s.put(wall((7.6, 13), (7.6, -9), 6.4, .5, [(22 - b, 22 - a, *k) for a, b, *k in ((6.4, 9.6, .8, 3.0), (10.6, 11.9, 0, 2.5), (3, 4.2, 4, 5.4), (7.4, 8.6, 4, 5.4), (12, 13.2, 4, 5.4))]), BK, flags=2); s.put(join([box(.1, 2.3, 3.3, (7.95, .75, -1.0)), box(.1, 2.5, 1.4, (7.95, 0, 2.25))]), mat('flat', '#ffd890', '#e0a860')); s.put(join([box(.5, .3, 22, (7.5, 6.3, 2)), box(.12, .10, 3.4, (7.5, .74, -1.0)), box(.12, .10, 3.4, (7.5, 3.0, -1.0))]), mat('flat', '#d9cfc0', '#a89a98')); s.neon = [((7.38, 3.75, -1.0), scritta('APERTO', 900, 260, fg=(255, 104, 168), size=200), 2.4, .69)]; s.neonm = [picture(t, w, h, (p[0], p[1] - h / 2, p[2]), -90, two=True) for p, t, w, h in s.neon]
        s.put(lampion((5.4, .02, -5.6), h=3.4), [mat('metal', '#33404a', '#7b8a98', '#55636f', '#14181f', p=(.3, .8, .4, 0, 0)), WARML])
        # eleven alphabets
        bd = []; P_ = [((-6.82, 2.55, 3.1), 90), ((-6.82, 2.4, -6.9), 90), ((-6.82, 3.75, -3.3), 90), ((-6.82, 3.8, 1.0), 90), ((7.45, 2.95, 4.6), -90), ((7.45, 3.65, -5.2), -90), ((7.45, 2.2, 6.4), -90), ((-3.6, 2.7, -8.8), 0), ((3.5, 2.75, -8.8), 0), ((-5.3, 2.5, -8.8), 0), ((5.4, 2.4, -8.8), 0)]
        for (p, yw), (t, f, bg, fg) in zip(P_, CARTELLI): d = np.array([np.sin(np.radians(yw)), 0, np.cos(np.radians(yw))]); s.put(box(.96, .48, .04, (p[0], p[1] - .24, p[2]), yw), s.WD); s.put(picture(cartello(t, f, bg, fg), .9, .42, tuple(np.array(p) + d * .028 - [0, .21, 0]), yw), PIC, flags=16 | 32 | 2)
        # the man of marble in the middle
        MB = mat('marble', '#e9e6e2', '#b9b6c0', '#d6d2d2', p=(.8, .3, .5, 0, 0), rim=.6); s.put(statua(), [MB, MB, mat('flat', '#4a4654')], xf=X4((1.0, 1.22, -4.6), 14)); s.put(join([box(1.5, .22, 1.5, (1.0, 0, -4.6), 14), box(1.2, .92, 1.2, (1.0, .22, -4.6), 14), box(1.36, .10, 1.36, (1.0, 1.13, -4.6), 14)]), MB); d = RY(14) @ np.array([0, 0, .606]); s.put(picture(scritta(['UN NOME,', 'UN VOLTO'], 800, 420, fg=(60, 54, 66), size=140), 1.02, .54, (1.0 + d[0], .40, -4.6 + d[2]), 14), PIC, flags=16 | 32 | 2)
        # the stalls
        q = np.random.default_rng(3); T = [((-5.35, -1.5), 90, '#d8893a', '#f1e4c8', 2.3), ((-5.6, 3.6), 90, '#3f6f7a', '#e9dcc0', 2.0), ((5.9, 2.9), 270, '#8f3f4c', '#e6cf9c', 2.3), ((5.8, 6.4), 270, '#5a7f4e', '#efe2c2', 1.8), ((-4.4, -6.9), 30, '#7a4f86', '#ecdcc4', 1.8), ((4.6, -7.2), -35, '#b8472e', '#f0e0bc', 1.8)]
        for (x, z), yw, c0, c1, w in T:
            X = X4((x, .02, z), yw); s.put(join([table(w, .85, .86)] + [cyl(.03, 2.3, (sx * (w / 2 + .05), 0, sz * .5), 8) for sx in (1, -1) for sz in (1, -1)]), s.WD, xf=X)
            n = 8; [s.put(sheet([(-w / 2 - .15 + (w + .3) * i / n, 2.34, -.6), (-w / 2 - .15 + (w + .3) * (i + 1) / n, 2.34, -.6), (-w / 2 - .15 + (w + .3) * (i + 1) / n, 2.02, .85), (-w / 2 - .15 + (w + .3) * i / n, 2.02, .85)], (2, 5), bulge=.03), mat('flat', (c0, c1)[i % 2], two=1, line=1.1, rim=0), xf=X) for i in range(n)]
        s.scat = [move(box(.46, .20, .34, (0, 0, 0)), (0, 0, 0))]; C_ = join([box(.46, .02, .34, (0, 0, 0))] + [box(.46, .20, .02, (0, 0, sz * .17)) for sz in (1, -1)] + [box(.02, .20, .34, (sx * .23, 0, 0)) for sx in (1, -1)]); s.cassa = C_; s.arancia = ball_((0, 0, 0), .040); s.ORM = mat('flat', '#f08a24', '#c0541a', gloss=.24, gpow=20, line=1.)
        ja = join([milkcan((x, .88, z), .5) for x, z in ((.5, 0), (.75, .1), (.6, -.2))] + [basket((-.6, .88, .0), .2, .18), sack((0, .88, -.1), .5)]); [s.put(ja, mat('flat', c, d), xf=X4((x, .02, z), yw)) for (x, z), yw, c, d in (((-5.6, 3.6), 90, '#b98a5a', '#7a5444'), ((5.8, 6.4), 270, '#8fa08a', '#5a6a64'), ((-4.4, -6.9), 30, '#c9b28a', '#8a7462'), ((4.6, -7.2), -35, '#a86a54', '#6a3f3c'))]
        # a cart with four wheels from four centuries
        cx = X4((-1.9, .02, 6.6), 24); s.put(join([box(1.9, .10, 1.0, (0, .62, 0)), box(1.9, .34, .05, (0, .72, .48)), box(1.9, .34, .05, (0, .72, -.48)), sack((.4, .72, 0), 1.), sack((-.1, .72, .1), .9, seed=4), box(1.3, .06, .07, (1.5, .60, 0))]), s.WD, xf=cx); s.put(move(wheel(.42, 10), (.62, .42, .56), 90 if False else 0), s.WD, xf=cx); s.put(cyl(.36, .09, (-.62, .36, .52), 22, rot=RX(90)), s.WD, xf=cx); s.put(join([rope([(np.cos(a_) * .27, np.sin(a_) * .27, 0) for a_ in np.linspace(0, 6.283, 21)], .09, 8), cyl(.17, .07, (0, 0, -.035), 14, rot=RX(90), g=1)]), [mat('flat', '#2b2a30', '#141318'), mat('metal', '#9aa4b0', '#eef4fa', '#c4ccd6', '#3a414c', p=(.3, .8, .3, 0, 0))], xf=cx @ X4((.62, .36, -.58))); s.put(join([rope([(np.cos(a_) * .40, np.sin(a_) * .40, 0) for a_ in np.linspace(0, 6.283, 25)], .022, 6)] + [rope([(0, 0, .02), (np.cos(a_) * .40, np.sin(a_) * .40, 0)], .005, 4) for a_ in np.linspace(0, 6.283, 17)[:-1]]), mat('metal', '#7b8794', '#e8f0f8', '#aab6c4', '#262c36', p=(.3, .8, .3, 0, 0)), xf=cx @ X4((-.62, .42, -.56)))
        from .crowd import Crowd
        nm = [f'sutura-{i}{c}' for i, c in enumerate('mfmfmfmf')]; s.cr = Crowd(nm, do=['attesa', 'fermo', 'guarda', 'dama', 'parla1', 'fianchi', 'attesa', 'giunte'], n=8); q = np.random.default_rng(8); PP = np.array([(-4.3, 3.2), (-3.6, 4.2), (4.6, 5.9), (4.0, 6.8), (-3.0, -6.2), (-2.2, -6.9), (3.0, -6.6), (3.6, -5.9), (6.6, 6.2), (-6.4, 3.4), (5.3, -7.9), (-5.1, -7.8), (0.4, 7.6), (1.6, 8.4), (-4.9, 6.8), (3.2, 8.8), (6.6, .4), (-.4, 9.4)]); s.PP = np.c_[PP[:, 0], np.full(len(PP), .02), PP[:, 1]]; s.PY = np.degrees(np.arctan2(-4.5 - PP[:, 0], -1.5 - PP[:, 1])) + q.uniform(-14, 14, len(PP)); s.cr.place(s.PP, s.PY, seed=2)
        s.rossa = picture(vernice(), 3.0, 1.32, (-6.975, .86, -.60), 90, two=True)
    def anim(s, C):
        pg, t = C.pg, C.tt; b = 0 if np.sin(t * 9.1) + np.sin(t * 23) > 1.75 else 1
        for m, (p, _, w, h) in zip(s.neonm, s.neon): pg.draw(m, mat('picture', '#ffffff' if b else '#7a4a5a', p=(0,), line=0, black=-5, glow=.5 * b), flags=16 | 32); b and FX.cards(C, np.array([p]) + [.10, 0, 0], 3.0, 1.4, FX.GLOW('#ff9ac8', '#ff4a94', .40, .6))
        FX.cards(C, np.array([[5.4, 3.35, -5.6]]), .9, .9, FX.GLOW('#ffe9b0', '#ff9a3c', .5, .8)); keep = np.linalg.norm(s.PP - C.pg.eye, axis=1) > 1.6; s.cr.draw(C, keep=keep, rate=s.passo(C.t) if callable(getattr(s, 'passo', None)) else .12) if s.folla else None
        if t >= s.scritta_: pg.draw(s.rossa, PIC, flags=16 | 32 | 2)
        k = 78 * st_(s.porta(C.t)); pg.draw(s.anta, [s.WD, IRONP], xf=X4((-2.4, 0, -10.2), k)); pg.draw(s.anta, [s.WD, IRONP], xf=X4((2.4, 0, -10.2), 180 - k))
        q = np.random.default_rng(1); n = 46; p = q.uniform([-9, 0, -9], [-2.4, 5, 12], (n, 3)); p[:, 1] = np.mod(p[:, 1] - t * .55, 5.); p[:, 0] += .25 * np.sin(t * .9 + p[:, 2]); pg.many(once('fiocco', lambda: ball_((0, 0, 0), .014)), mat('flat', '#ffffff', line=.4, black=-3), np.stack([X4(v)[:3] for v in p]), step=0)
    def luci(s, C): return [((5.4, 3.2, -5.4), (.75, .50, .22), 5.5), ((7.0, 3.6, -1.0), (.70, .22, .42), 4.2)]
def vernice(): # who paints in a hurry does not put the full stop
    im = Image.new('RGBA', (1360, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = np.random.default_rng(12); F_ = ImageFont.truetype(carattere(_F + 'InterDisplay-Black.otf'), 212); c = (206, 24, 26, 255)
    for r, y in (('SIAMO PIÙ', 150), ('DI UNO', 390)):
        x = 60 if r[0] == 'S' else 230
        for ch in r:
            g = Image.new('RGBA', (300, 330), (0, 0, 0, 0)); ImageDraw.Draw(g).text((150, 165), ch, font=F_, fill=c, anchor='mm'); g = g.rotate(q.uniform(-6, 6), resample=Image.BICUBIC); w = d.textlength(ch, font=F_); im.alpha_composite(g, (max(0, int(x + w / 2 - 150)), int(max(0, y - 165 + q.uniform(-14, 14))))); 
            if ch != ' ' and q.random() < .75: xx = x + w * q.uniform(.2, .8); d.line([(xx, y + 60), (xx, y + 80 + q.uniform(20, 110))], fill=c, width=int(q.uniform(6, 12)))
            x += w * .97 + 4
    a = np.array(im).astype('f4'); h, w = a.shape[:2]; n = np.asarray(Image.fromarray((q.random((h // 5, w // 9)) * 255).astype('u1')).resize((w, h), Image.BICUBIC)); a[..., 3] = np.where(n < 46, a[..., 3] * .25, a[..., 3]); return tx(a)
# ================================================================ 10, 12, 18 · the tower at night
class Torre(Luogo):
    """a balcony half way up a tower, and a river of candles below"""
    suolo, sala = 'marmo', 'aperto'; hmax = 14; viso = 0
    sty = dict(line=1.7, hb=.48, hbk=.74, tb=-.16, fw=.38, dot=.30, dotpx=6.5, shade=(.38, .42, .66), mid=(.74, .80, .96), light=(.98, 1.0, 1.04), rim='#ffd08a', rimdir=(.1, -.7, .6), rimthr=.60, fog0=60, fog1=420, fog='#2a3a6a', fogmax=.72, vig=.30, sat=1.02, con=1.10, grain=.05)
    cielo = dict(zenith='#0c1230', horizon='#33487f', ground='#141c3a', clouds=.28, cscale=1.3, clight='#5a6da4', cshade='#1f2a54', cline=.5); sole = (-.45, .62, .60); colsole = (.52, .62, .92); Y = -62.
    def __init__(s): super().__init__(); s.fill = .55; s.acc = lambda t: 1.; s.stelle = stelle()
    def floor(s, x, z): return 0.
    def build(s):
        M2 = mat('marble', '#dfe4ee', '#a9b4cc', '#c6cfe0', p=(.9, .3, .3, 1.6, .7, .010, .5), rim=.3); GD = mat('metal', '#6b7590', '#dfe8f8', '#9daac4', '#232a40', p=(.3, .8, .3, 0, 0)); s.put(join([box(7.4, .34, 3.4, (0, -.34, -.1)), box(7.0, .3, 3.0, (0, -.64, -.1)), box(6.2, .5, 2.4, (0, -1.14, -.2))]), M2); s.put(join([box(7.4, .16, .34, (0, .0, 1.42)), box(7.4, .13, .40, (0, .92, 1.42))] + [box(.34, .16, 2.9, (sg * 3.53, 0, 0)) for sg in (1, -1)] + [box(.40, .13, 2.9, (sg * 3.53, .92, 0)) for sg in (1, -1)] + [box(.42, 1.16, .42, (sg * 3.5, 0, z)) for sg in (1, -1) for z in (1.42, -1.5)]), M2); bl = turned([(.075, 0), (.075, .05), (.045, .10), (.085, .28), (.06, .46), (.035, .62), (.06, .70), (.075, .76)], n=12); s.put(join([move(bl, (x, .16, 1.42)) for x in np.linspace(-3.1, 3.1, 19)] + [move(bl, (sg * 3.53, .16, z)) for sg in (1, -1) for z in np.linspace(-1.1, 1.05, 7)]), M2)
        TW = mat('stone', '#cfd6e4', '#aeb8d0', '#e0e6f0', p=(1.1, 2.2, .020, .8, .16, 0, 0, 0), rim=0); s.put(wall((9, -1.8), (-9, -1.8), 34, .8, [(7.6, 10.4, 40, 43.2, 1.3)], y0=-46) if False else join([wall((-9, -1.8), (9, -1.8), 26, .8, [(7.7, 10.3, 0, 3.1, 1.2)]), box(18, 62, .8, (0, -62, -2.2))]), TW, flags=2); s.put(join([box(.5, 3.6, 4.6, (sg * 1.62, 0, -4.4)) for sg in (1, -1)] + [box(3.8, .5, 4.6, (0, 3.25, -4.4)), box(3.8, 3.6, .3, (0, 0, -6.5)), box(3.0, .1, 4.6, (0, -.1, -4.4))]), mat('stone', '#8d7f86', '#5f5670', '#a8959a', p=(1.1, 2.2, .020, .8, .16, 0, 0, 0), rim=0)); s.put(join([cyl(.012, .55, (0, 2.72, -3.6), 6), cyl(.10, .05, (0, 2.68, -3.6), 12), cyl(.10, .04, (0, 2.38, -3.6), 12)]), IRONP); s.put(cyl(.075, .27, (0, 2.42, -3.6), 12), mat('light', '#ffdf9a', glow=1.1, line=0)); s.put(join([box(1.0, 88, 1.6, (sg * 9.2, -62, -2.0)) for sg in (1, -1)] + [box(.7, 88, 1.2, (sg * 5.6, -62, -1.7)) for sg in (1, -1)]), TW)
        s.citta()
    def citta(s):
        """the city, a long way down, and the streets that lead to the square"""
        q = np.random.default_rng(4); Y = s.Y; s.put(land(np.linspace(-260, 260, 30), np.linspace(-2, 420, 30), lambda x, z: 0 * x + Y), mat('flat', '#1c2648', '#141b36', rim=0), flags=2); B = []; s.vie = [[(-3, 46), (-18, 78), (-30, 120), (-64, 176), (-90, 260)], [(4, 48), (14, 92), (8, 150), (22, 214), (12, 320)], [(10, 44), (48, 66), (84, 104), (140, 130)], [(-12, 40), (-52, 52), (-100, 60), (-150, 96)]]
        def near_street(x, z): return min(np.min(np.hypot(x - np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(v)), [p[0] for p in v]), z - np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(v)), [p[1] for p in v]))) for v in s.vie)
        for x in np.arange(-190, 191, 11.5):
            for z in np.arange(12, 380, 12.5):
                X, Z = x + q.uniform(-2, 2), z + q.uniform(-2, 2)
                if near_street(X, Z) < 12.5 or np.hypot(X, Z - 34) < 24: continue
                h = q.uniform(5, 11); w, d = q.uniform(8, 11), q.uniform(8, 11.5); B.append(join([box(w, h, d, (X, Y, Z), q.uniform(-6, 6)), prism([(-w / 2 - .4, -d / 2 - .4), (w / 2 + .4, -d / 2 - .4), (w / 2 + .4, d / 2 + .4), (-w / 2 - .4, d / 2 + .4)], 3.4, (X, Y + h, Z), top=.12, g=1)]))
        s.put(join(B), [mat('stone', '#5a688f', '#46527a', '#7484ae', p=(3.2, 2.6, .045, .3, .3, 0, 0, .2), rim=0), mat('flat', '#3d3f66', '#2a2b4a', rim=0)], flags=2)
        W_ = q.uniform([-190, Y + 2, 12], [190, Y + 14, 380], (900, 3)); s.fin = np.stack([X4(p, 0, s=np.array([.9, 1.3, .9]) * q.uniform(.5, .9))[:3] for p in W_]); s.quad = flat([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [(0, 1, 2, 3)]); C_ = []
        for v in s.vie: n_ = 2600; u = q.random(n_) ** .9; p = np.linspace(0, 1, len(v)); C_.append(np.c_[np.interp(u, p, [a[0] for a in v]) + np.clip(q.normal(0, 3.4, n_), -7, 7), np.full(n_, Y + 1.5), np.interp(u, p, [a[1] for a in v]) + np.clip(q.normal(0, 3.4, n_), -7, 7)])
        a, r = q.uniform(0, 6.28, 2600), 19 * np.sqrt(q.random(2600)); C_.append(np.c_[np.cos(a) * r, np.full(2600, Y + 1.5), 34 + np.sin(a) * r]); s.can = np.concatenate(C_); s.cph = q.uniform(0, 6.28, len(s.can)); s.cand = ball_((0, 0, 0), .19); s.fiume()
    def fiume(s):
        """the stones of the streets, lit from so near by so many"""
        Y = s.Y + .12
        for v in s.vie:
            a = np.array(v, float); u = np.linspace(0, len(a) - 1, 60); p = np.stack([np.interp(u, np.arange(len(a)), a[:, k]) for k in (0, 1)], 1); d = nz(np.gradient(p, axis=0)); n = np.c_[-d[:, 1], d[:, 0]]; w = 7.5; V = np.concatenate([np.c_[(p + n * w * k)[:, 0], np.full(60, Y), (p + n * w * k)[:, 1]] for k in (-1, -.45, .45, 1)]); I_ = np.arange(59)
            for k, c in ((0, '#6a3f2a'), (1, '#b9713a'), (2, '#6a3f2a')): s.put(flat(V, [(k * 60 + i, k * 60 + i + 1, (k + 1) * 60 + i + 1, (k + 1) * 60 + i) for i in I_]), mat('light', c, glow=.10, line=0), flags=2)
        for r, c in ((22.5, '#6a3f2a'), (17, '#b9713a')): s.put(cyl(r, .1, (0, Y - .06 + (.05 if r < 20 else 0), 34), 48), mat('light', c, glow=.10, line=0), flags=2)
    def anim(s, C):
        pg, t = C.pg, C.tt; s.stelle(C); d = np.linalg.norm(s.can - pg.eye, axis=1); k = s.acc(t); n = int(len(s.can) * k); sz = (1.1 + d / 95) * (.85 + .3 * np.sin(t * 7 + s.cph)); M = np.zeros((len(d), 3, 4), 'f4'); M[:, 0, 0] = M[:, 1, 1] = M[:, 2, 2] = sz; M[:, :, 3] = s.can; M[:, 0, 3] += .5 * np.sin(t * .5 + s.cph); pg.many(s.cand, mat('light', '#ffd27a', glow=.9, line=0), M[:n], step=0)
        c = s.can[::60]; FX.cards(C, c, 9., 6., FX.GLOW('#ffc870', '#ff8a30', .16, .5))
    def luci(s, C): return [((0, 2.35, -3.4), (.95, .56, .26), 6.), ((0, -7., 10.), (.55, .33, .15), 14.)]
NO_ = lambda t: 0.
class stelle:
    """the hung sky: always the same. The Pole at forty-five degrees, Vega to the west, Capella to the east"""
    def __init__(s, n=520, seed=77):
        q = np.random.default_rng(seed); a = q.uniform(0, 2 * np.pi, n); e = np.arcsin(q.uniform(.06, 1, n)); s.d = np.stack([np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)], 1); s.m = q.random(n) ** 4 * 1.0 + .28; A = lambda az, el, m: (np.array([np.cos(np.radians(el)) * np.sin(np.radians(az)), np.sin(np.radians(el)), np.cos(np.radians(el)) * np.cos(np.radians(az))]), m)
        for i, (d, m) in enumerate((A(0, 45, 1.25), A(-78, 34, 1.7), A(82, 30, 1.6), A(-22, 38, 1.0), A(-27, 43, 1.05), A(-33, 44, .95), A(-38, 41, .9), A(-41, 46, 1.0), A(-49, 47, 1.0), A(-47, 41, .95), A(26, 52, 1.0), A(31, 48, 1.05), A(36, 52, .95), A(40, 47, 1.), A(46, 50, .9))): s.d[i], s.m[i] = d, m
        s.ph = q.uniform(0, 6.28, n); s.b = ball_((0, 0, 0), 1.); s.spenta = NO_; s.riga = lambda t: 0.; s.R = 900.
    def __call__(s, C, k=1.):
        pg, t = C.pg, C.tt; p = pg.eye + s.d * s.R; z = s.m * (.82 + .22 * np.sin(t * 2.3 + s.ph)) * 1.35 * k; o = s.spenta(t); z[60] = (1.5 + (1.3 + .5 * np.sin(t * 5.1)) * (s.spenta is not NO_)) * (1 - o); s.d[60] = nz(np.array([.30, .62, .72])); M = np.zeros((len(z), 3, 4), 'f4'); M[:, 0, 0] = M[:, 1, 1] = M[:, 2, 2] = z; M[:, :, 3] = p; pg.many(s.b, mat('light', '#e8f0ff', glow=.5, line=0), M, step=0)
        if o > .99: pg.draw(s.b, mat('light', '#ffffff', line=0), xf=X4(pg.eye + s.d[60] * s.R, 0, s=1.0)) # a white point that does not twinkle
        r = s.riga(t)
        if r > 0: a = nz(np.array([-.42, .70, .60])); b = nz(np.array([.62, .30, .74])); u = np.linspace(0, r, 40)[:, None]; ribbon(C, pg.eye + (a + (b - a) * u) * s.R, .55, '#ffffff', '#ffffff', 9., .3)
