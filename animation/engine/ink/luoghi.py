"""The places of the episode. A place is geometry plus a few numbers: how much black, which sun, which sky"""
from .sets import *
from . import fx as FX
from .core import FX as FXF
from .props import *
from PIL import Image, ImageDraw, ImageFont
_F = '/usr/share/fonts/opentype/inter/'
def scritta(rows, w=1024, h=256, fg=(230, 226, 214), bg=(0, 0, 0, 0), size=90, font='InterDisplay-Black.otf', gap=1.1, wear_=0, seed=1):
    """letters painted on something: an RGBA picture"""
    im = Image.new('RGBA', (w, h), bg); d = ImageDraw.Draw(im); rows = [rows] if isinstance(rows, str) else rows; y = h / 2 - size * gap * (len(rows) - 1) / 2
    for r in rows: d.text((w / 2, y), r, fill=(*fg, 255), font=ImageFont.truetype(_F + font, size), anchor='mm'); y += size * gap
    a = np.array(im); 
    if wear_: q = np.random.default_rng(seed).random((h // 6 + 1, w // 6 + 1)); q = np.asarray(Image.fromarray((q * 255).astype('u1')).resize((w, h), Image.BICUBIC)); a[..., 3] = np.where(q < wear_ * 255, 0, a[..., 3])
    return np.ascontiguousarray(a)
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
def jet(C, a, b, w=.12, t0=0., seed=0):
    """a white lance of fire"""
    a, b = np.asarray(a, float), np.asarray(b, float); q = np.random.default_rng(int(C.tt * 12) + seed); u = np.linspace(0, 1, 14)[:, None]; p = a + (b - a) * u + q.normal(0, .02, (14, 3)) * w * 6; ribbon(C, p, w * 2.1 * (1 + .2 * q.random(14)), '#ffd24a', '#e8501a', 5., .7, .85); ribbon(C, p, w * (1 + .15 * q.random(14)), '#ffffff', '#ffe690', 7., 1.1)
    n = 16; k = q.random(n); FX.cards(C, a + (b - a) * k[:, None] + q.normal(0, .05, (n, 3)), .16 + .2 * q.random(n), .26, FX.FLAME(C.tt), seed=q.uniform(0, 9, n), alpha=.8, roll=q.uniform(0, 6, n)); FX.cards(C, b[None], 1.4, 1.4, FX.GLOW('#fff6d8', '#ff9a3c', .8, .9))
class Luogo(Set):
    sty, cielo, sole, colsole, luci, hmax, spots, fumo = {}, {}, None, (1.05, 1., .94), (), 48, (), None
    def __init__(s): super().__init__(); s.fill = .75; s.room = None; s.x_ = lambda t: {}; s.sun_ = lambda t: 1.
    def anim(s, C): pass
    def look(s, C):
        pg, t = C.pg, C.t; s.anim(C); e, a = np.asarray(C.eye, float), np.asarray(C.at, float); D = np.linalg.norm(a - e); k = s.sun_(t)
        if s.sole is not None: d = nz(np.asarray(s.sole(t) if callable(s.sole) else s.sole, float)); hf = float(np.clip(D * .8, 3.2, s.hmax)); cen = a if D < 14 else e + nz(a - e) * min(D, hf * .96) * .8; sh = pg.shadow_sun(d, cen, hf, size=3072 if hf > 9 else 2048, depth=max(60, hf * 3)); pg.light(sun(d, np.asarray(hexc(s.colsole)) * k), (sh, 1))
        for i, l in enumerate(s.luci(C) if callable(s.luci) else s.luci):
            p, c, r = l[:3]; q = dict(l[3]) if len(l) > 3 else {}; f = 1 + q.get('tremola', 0) * (np.sin(C.tt * 17 + i * 2) * .6 + np.sin(C.tt * 29.3 + i) * .4); pg.light(lamp(p, np.asarray(hexc(c)) * f, r), (pg.shadow_spot(p, q['verso'], q.get('cono', 120)), 1) if 'verso' in q else None)
        return style(**{**s.sty, **s.x_(t)}), sky(**{**s.cielo, **getattr(s, 'cielo_', lambda t: {})(t)})
SOOT = mat('metal', '#3a3d45', '#8f97a3', '#5f6672', '#15161c', p=(.35, .8, .4, 0, 0), rim=.5, line=1.2); HULL = mat('metal', '#8a9199', '#e2e8ec', '#b4bcc4', '#33373f', p=(.3, .8, .3, 0, 0), rim=.5, line=1.2); BLACK = mat('flat', '#0b0a0e', line=0, black=1); PIC = mat('picture', '#ffffff', p=(0,), line=0, black=-5); SNOW = mat('sand', '#f1f6fc', '#dbe7f4', '#bcd0e6', p=(.05, 1.3, .25, .7), rim=0); SAND = mat('sand', '#eab878', '#dc9f5e', '#c98a50', p=(.09, 1.5, .55, 1.2), rim=0)
REDL = mat('light', '#ff3324', glow=1.1); GREENL = mat('light', '#54ff8a', glow=1.2); WARML = mat('light', '#ffd890', glow=1.)
RUST = mat('rock', '#7a5a4c', '#4c3a36', '#a8755a', '#241a1c', p=(0, 0, 0, 0, .06), rim=0)
# ================================================================ 4 · two worlds sewn with a ruler
class Cratere(Luogo):
    suolo, sala = 'sabbia', 'aperto'
    sty = dict(line=1.75, hb=.34, hbk=.60, tb=-.20, fw=.40, dot=.35, dotpx=6.5, reg=1.6, shade=(.50, .46, .70), mid=(.92, .88, .92), rim='#fff1d0', rimdir=(.6, .4, -.5), rimthr=.7, fog0=50, fog1=420, fog='#cdd9e8', fogmax=.8, sat=1.08, con=1.06)
    cielo = dict(zenith='#2f7fae', horizon='#dfe9ee', ground='#cfd6de', clouds=.42, cscale=1.3, clight='#ffffff', cshade='#a9bcd6', haze=.75, hazedir=(1, 0), hazew=.9, hazecol='#f2c98e', cline=.6); sole = (.62, .66, .50); colsole = (1.10, 1.02, .92)
    def floor(s, x, z):
        r = np.hypot(x, z); A = st_((r - 9) / 34); y = -2.6 * np.clip(1 - (r / 8.6) ** 2, 0, 1) ** 1.4 + .5 * np.exp(-((r - 9.3) / 1.5) ** 2); h = np.where(x > 0, 2.6 * np.sin(.06 * x + .8 * np.sin(.05 * z)) + .8 * np.sin(.17 * x + .11 * z) + 1.2, 1.1 * np.sin(.05 * x + 1) + .5 * np.sin(.13 * z)); y = y + A * h * st_(np.abs(x) / 7.); return np.where((x < -15) & (x > -23), -40., y) if np.ndim(x) else (-40. if -23 < x < -15 else float(y))
    def __init__(s): super().__init__(); s.fill = .8; s.ist = dict(hatch=1e9, cut=1e9); s.gas = lambda t: 0.; s.jets = []; s.groove = 1e9; s.piastra = 1e9; s.led = lambda t: 'verde'
    def build(s):
        f = s.floor; near_ = np.linspace(-11, 11, 89); X1 = np.r_[0, near_[near_ > 0], np.geomspace(11.5, 170, 34)]; X0 = np.r_[-np.geomspace(170, 23.01, 22), -23, -15, -14.4, -13, -12, near_[near_ < 0], 0]; Zs = np.r_[-np.geomspace(170, 11.5, 30), near_, np.geomspace(11.5, 170, 30)]
        s.put(land(X1, Zs, f), SAND); s.put(land(X0[X0 <= -23], Zs, f), SNOW); s.put(land(X0[X0 >= -15], Zs, f), SNOW); cliff = mat('rock', '#5f6880', '#454c66', '#8f9ab4', '#1b1d2c', p=(0, 0, 0, 0, .05), rim=0)
        for x, sg in ((-15, 1), (-23, -1)): V = np.concatenate([np.c_[np.full(len(Zs), x), [f(x + .01 * sg, z) for z in Zs], Zs], np.c_[np.full(len(Zs), x) - sg * 1.5, np.full(len(Zs), -26.), Zs]]); n = len(Zs); s.put(flat(V, [((i, i + 1, i + 1 + n, i + n) if sg > 0 else (i + n, i + 1 + n, i + 1, i)) for i in range(n - 1)]), cliff)
        # the river that stops in the air
        W_ = mat('water', '#141c30', '#33486e', '#cfe0f4', p=(.7, 1.1, .6)); s.wat = W_
        for z0, z1 in ((-90, 9), (29, 120)): s.put(land(np.linspace(-21.8, -15.7, 9), np.linspace(z0, z1, 60), lambda x, z: -1.5 + .06 * np.sin(z * 1.3 + x)), W_); s.put(box(6.1, 1.5, z1 - z0, (-18.75, -3.06, (z0 + z1) / 2)), mat('water', '#22304e', '#3c557e', '#a9c4e4', p=(.9, 1.4, .5)))
        # the lamp nobody lit, the mountains of one side and the mesas of the other
        L_ = lampion(h=3.8); s.put(L_, [mat('metal', '#3c4654', '#8b98a8', '#5a6676', '#191c24', p=(.3, .8, .4, 0, 0)), WARML], xf=X4((24, f(24, 15), 15), 12, r=RZ(-7)))
        pk = mat('stone', '#dfe8f4', '#b5c4dc', '#8d9fc0', p=(9., 9., 0, 0, 0, 0, 0, 0), rim=0); s.put(join([peak(r, h, i, (x, -2, z)) for i, (x, z, r, h) in enumerate(((-150, 40, 60, 62), (-120, 110, 50, 44), (-160, -50, 70, 74), (-110, -120, 46, 40), (-190, 130, 80, 90)))]), pk); ms = mat('rock', '#d79a68', '#b9774c', '#ecc08a', '#5a2f28', p=(0, 0, 0, 0, .02), rim=0); s.put(join([prism([(np.cos(a) * r, np.sin(a) * r * .7) for a in np.linspace(0, 6.28, 9)[:-1]], h, (x, -3, z), top=.72) for x, z, r, h in ((130, 60, 26, 30), (150, -30, 34, 24), (110, 130, 20, 36), (170, 20, 18, 44))]), ms)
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
            if np.mod(t, 1.) < .62: pg.draw(s.bat, PIC, flags=32)
            return
        if t < i['cut']: pg.draw(s.hull, s.hm, xf=s.cx); [pg.draw(m, PIC, xf=s.cx, flags=16 | 32) for m in s.namem]
        else:
            u = min(1, (t - i['cut']) / .7); u = u * u; A = [s.cx @ X4((.75 * u, -.35 * u, 0), 0, RZ(-46 * u)), s.cx @ X4((-.10 * u, 0, 0), 0, RZ(7 * u))]
            for m, x, nm in zip(s.halves, A, s.namem): pg.draw(m, s.hm, xf=x); pg.draw(nm, PIC, xf=x, flags=16 | 32)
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
        if g > .01: q = np.random.default_rng(4); n = int(30 + 60 * g); a, r = q.uniform(0, 6.28, n) + t * .10, 7.4 * np.sqrt(q.random(n)) * (.55 + .45 * g); x, z = np.cos(a) * r, np.sin(a) * r; y = np.array([s.floor(u, v) for u, v in zip(x, z)]); y = y + q.random(n) * np.maximum(0, -2.6 + 2.75 * g + .25 - y) ; FX.cards(C, np.c_[x, y + .08, z], .9 + .7 * q.random(n), .34 + .22 * q.random(n), FX.SMOKE(t * .35, '#ffffff', '#dfeaf6', '#a9bedb', a=.85, ink=.45, soft=.6), seed=q.uniform(0, 9, n), alpha=np.clip(g * 3, 0, 1))
        if t > s.groove: k = min(1, (t - s.groove) / .3); u = np.linspace(-3.5, -3.5 + 7 * k, 12); pg.draw(rope([(-6.4 + .12 * v, s.floor(-6.4 + .12 * v, v) + .02, v) for v in u], .16, 6), mat('flat', '#5a6a8c', line=.8))
    def luci(s, C):
        if C.at[2] > 150: k = .75 + .25 * np.sin(C.t * 5.2); return [((.75, 1.75, 200.9), np.array([1.5, .16, .10]) * k, 5., dict(verso=(0, 1.1, 200), cono=130)), ((.3, 1.0, 200.7), (.42, .10, .09), 3.)]
        return []
    def look(s, C):
        r = super().look(C)
        if C.at[2] > 150: return style(**{**s.sty, **dict(shade=(.16, .07, .10), mid=(.5, .3, .32), hb=.55, hbk=.9, tb=-.05, vig=.35, fogmax=0, rimthr=2)}), sky(zenith='#0c0a10', horizon='#0c0a10', ground='#0c0a10')
        return r
# ================================================================ 5 · the wheat of Vrasna, and the shadow that walks on it
class Grano(Luogo):
    suolo, sala = 'erba', 'aperto'; hmax = 95
    sty = dict(line=1.7, hb=.40, hbk=.66, tb=-.16, fw=.40, shade=(.42, .34, .56), mid=(.90, .82, .84), light=(1.06, 1.0, .90), rim='#ffe6a6', rimdir=(.6, .3, -.6), rimthr=.6, fog0=70, fog1=700, fog='#cdb7c8', fogmax=.7, vig=.24, sat=1.06, con=1.10)
    cielo = dict(zenith='#54508a', horizon='#f0d9a4', ground='#c9a24a', clouds=.5, cscale=1.1, clight='#fff0cc', cshade='#8f7fa8', cline=.8); sole = (.45, .80, -.42); colsole = (1.12, 1.02, .82)
    def __init__(s): super().__init__(); s.ombra = lambda t: None; s.gust = lambda t: 0.
    def floor(s, x, z): r = np.hypot(x, z); v = st_((r - 16) / 60) * (3.2 * np.sin(.035 * x + 1) + 2.4 * np.cos(.05 * z + .4)); return v if np.ndim(x) else float(v)
    def build(s):
        WH = mat('blades', '#d9a73c', '#eec766', p=(5., .8, .9, .35), rim=0); ST = mat('blades', '#c99a54', '#dcb878', p=(7., 1.6, .7, .3), rim=0); xs = np.r_[-np.geomspace(260, 14, 26), np.linspace(-13, 13, 27), np.geomspace(14, 260, 26)]; s.put(land(xs, np.r_[-np.geomspace(260, 2, 40), np.linspace(-1.4, -.75, 3)], lambda x, z: s.floor(x, z) + .62), WH); s.put(land(xs, np.r_[np.linspace(-.8, 12, 16), np.geomspace(13, 260, 26)], s.floor), ST)
        q = np.random.default_rng(2); a = np.array([[-.05, 0], [.05, 0], [.075, .8], [-.02, 1.0], [-.075, .8]]); s.ear = join([flat(np.c_[a[:, 0] + dx, a[:, 1], np.full(5, dz)] @ RY(y).T, [(0, 1, 2, 3, 4)]) for dx, dz, y in ((0, 0, 0), (.05, .06, 60), (-.05, .05, -60))]); n = 5200; x = q.uniform(-17, 17, n); z = -.72 - 15 * q.random(n) ** 1.6; s.W = np.stack([x, [s.floor(u, v) for u, v in zip(x, z)], z, q.uniform(0, 360, n), q.uniform(.85, 1.15, n)], 1); s.wm = mat('flat', '#e2b448', '#a97a2c', two=1, line=.55, rim=.3); s.wt = np.c_[q.uniform(.86, 1.08, (n, 1)) * np.array([[1, 1, 1]]), np.zeros(n)]
        sh = join([move(join([cyl(.16, .75, (0, 0, 0), 8, r2=.03), rope([(0, .4, .15), (0, .42, .17)], .02)]), (x_, 0, z_), q.uniform(0, 360)) for x_, z_ in zip(q.uniform(-12, 12, 16), q.uniform(3.5, 11, 16))]); s.put(sh, mat('blades', '#d9a73c', '#eec766', p=(9., 1.2, .8, .3)))
        s.put(join([peak(r, h, i, (x, -3, z)) for i, (x, z, r, h) in enumerate(((-150, -220, 90, 50), (40, -260, 120, 66), (190, -200, 90, 46)))]), mat('rock', '#8f7fa6', '#6d5f8c', '#b8a6c6', '#2a2440', p=(0, 0, 0, 0, .012), rim=0))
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
        r = np.hypot(x, z); n = lambda a, b, c, d: np.sin(a * x + c) * np.cos(b * z + d); h = .5 * n(.55, .62, 1.3, .4) + .32 * n(1.25, 1.05, .2, 2.) + .2 * n(2.3, 2.6, 4., .7) + .10 * n(5.1, 4.7, 1., 1.); h = np.where(h > .06, .03 + (h - .06) ** 1.5 * .75, -.06); m = np.maximum(0, h - .16); h = h + m * (1.2 + 1.1 * np.abs(np.sin(9 * x + 3 * z)) * np.abs(np.cos(8 * z - 2 * x))); return h * st_((9.9 - r) / .8) - .02 * (r > 9.7)
    def floor(s, x, z): r = np.hypot(x, z); return .02 + max(0., min(.10, float(s.terra(x, z)))) if r < 9.9 and not (abs(x) < 1.7 and z > 5.3) else (.62 if abs(x) < 3.0 and z < -13.6 else .42 if abs(x) < 3.4 and z < -13.2 else .22 if abs(x) < 3.8 and z < -12.8 else .07)
    def build(s):
        q = np.random.default_rng(6); sd = q.uniform(-10, 10, (26, 2)); col = np.array([hexc(c) for c in ('#b7a27a', '#e9c98a', '#7fa07a', '#f2f6fb', '#a8664c', '#d9b04a', '#8fae9a', '#cfd8e2', '#c98f5c', '#5f8a78')]); cc = q.integers(0, 10, 26); cc[np.argmin(((sd - [1.1, 3.9]) ** 2).sum(1))] = 3
        s.seed_ = (sd, cc); tint = lambda X, Z: np.where((s.terra(X, Z) > .30)[..., None], np.array([.95, .97, 1.]), col[cc[np.argmin((X[..., None] - sd[:, 0]) ** 2 + (Z[..., None] - sd[:, 1]) ** 2, -1)]]); g = np.linspace(-10, 10, 210); s.put(land(g, g, s.terra, tint=tint), mat('flat', '#ffffff', rim=0, line=.6)); s.g2 = np.linspace(-9.95, 9.95, 90); s.sea = land(s.g2, s.g2, lambda X, Z: 0 * X + .012); r_ = np.hypot(s.sea.P[:, 0], s.sea.P[:, 2]); s.sea.T = s.sea.T[(r_[s.sea.T] < 9.95).all(1)]; s.sea.G = s.sea.G[:len(s.sea.T)]; s.seam = mat('water', '#2f5f8f', '#5f93bd', '#e6f4ff', p=(2.2, 3.2, .5), rim=0)
        M1 = mat('marble', '#e9edf3', '#c3ccda', '#d6dde8', p=(1.6, .5, .5, 1.6, .8, .010, .5), rim=0); M2 = mat('marble', '#f6f8fb', '#d6deea', '#e6ecf4', p=(.8, .3, .3, 0, 0), rim=.4); ST = mat('metal', '#9fabb8', '#f4f8fb', '#c7d1db', '#414b5a', p=(.3, .8, .3, 0, 0), rim=.8); s.steel = ST
        a = np.linspace(0, 2 * np.pi, 73); s.put(flat(np.concatenate([np.c_[np.cos(a) * 9.9, 0 * a + .07, np.sin(a) * 9.9], np.c_[np.cos(a) * 30, 0 * a + .07, np.sin(a) * 30]]), [(i, i + 1, i + 74, i + 73) for i in range(72)]), M1); s.put(turned([(9.9, -.1), (9.9, .09), (9.98, .13), (10.18, .13), (10.26, .08)], n=72), ST); s.put(box(3.4, .16, 5.2, (0, -.09, 7.85)), M2)
        cl = join([turned([(.95, 0), (.95, .35), (.78, .45), (.70, .6), (.62, 6.5), (.60, 11.2), (.78, 11.6), (1.0, 12.2), (1.05, 12.6)], n=20)]); [s.put(cl, M2, xf=X4((x, .07, z))) for x in (-11.6, 11.6) for z in np.arange(-16.5, 22, 5.5)]
        W = mat('marble', '#dfe5ee', '#b4bfd0', '#c9d3e0', p=(2.2, .5, .5, 2.4, 1.2, .012, .5), rim=0); H = [((z + 17.6 - 1.25), (z + 17.6 + 1.25), 1.6, 11., 1.4) for z in np.arange(-13.75, 19, 5.5)]; s.put(wall((17, -20), (17, 24), 14, .8, [(z0 + 2.4, z1 + 2.4, y0, y1, r) for z0, z1, y0, y1, r in H]), W, flags=2); s.put(wall((-17, 24), (-17, -20), 14, .8), W, flags=2); s.put(wall((-17, -20), (17, -20), 14, .8), W, flags=2); s.put(wall((17, 24), (-17, 24), 14, .8, [(14.6, 19.4, 0, 7.2, 2.4)]), W, flags=2); s.put(box(36, .3, 46, (0, 14, 2)), mat('flat', '#aab6c8', rim=0), flags=2)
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
