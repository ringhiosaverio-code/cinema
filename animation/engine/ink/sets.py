"""The places. Each one is built once, then dressed for every frame: meshes, lights, style, sky."""
import numpy as np
from .core import *; from .rig import *; from .wear import ring, tube, ball, lathe, grid, place, slab
from .hair import nz
from . import core as _c
class Set:
    floor = None; live = False
    def __init__(s): s.items = []; s.made = False
    def put(s, m, mt, flags=0, xf=None, tint=None, oid=None): s.items.append((m, mt, flags, xf, tint)); return s
    def build(s): pass
    def look(s, C): return style(), sky()
    def dress(s, C):
        if not s.made: s.build(); s.made = True
        for m, mt, fl, xf, ti in s.items: C.pg.draw(m, mt, flags=fl | _c.STATIC, xf=xf, tint=ti)
        return s.look(C)
class Plain(Set):
    def build(s): g = grid(40, 40, 24, 24) if False else Mesh(np.array([[-60, 0, -60], [60, 0, -60], [60, 0, 60], [-60, 0, 60]], 'f4'), [[0, 2, 1], [0, 3, 2]]); s.put(g, mat('flat', '#b8b0a6', line=0, rim=0))
    def look(s, C): d = np.array([.5, .8, .6]); sh = C.pg.shadow_sun(d, C.at, 2.6); C.pg.light(sun(d), (sh, 1)); return style(rim='#b9c9ee', rimdir=(-.8, .3, -.6), rimthr=.6), sky(zenith='#8fa3b8', horizon='#d8d2c6', ground='#b8b0a6')

# ================================================================ 1 · the lower town of Doomstadt: the oven, the shop, the street
from .town import *
from .build import *
def mat(*a, **k): return _c.mat(*a, **{**dict(rim=0), **k}) # what is built does not catch the rim light
def st_(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
MARMO = dict(p=(.42, .35, .22, 1.15, .55, .012, .5), line=.9); 
def tower(h=230., g=0):
    """the Tower: a white blade with buttresses, a crown of thorns and one bare terrace. groups 0 marble 1 dark glass 2 terrace"""
    M = []; prof = [(26, 0), (21, 16), (16.5, 40), (13, 90), (10.6, 150), (9.6, 188), (12.6, 200), (13.4, 206), (12, 207), (9, 207)]; M.append(facet(turned(np.array(prof), n=8, a0=22.5, a1=382.5)))
    for i in range(8): # fins that climb and break into spikes
        a = 45 * i + 22.5; H = (214, 182, 226, 172, 240, 176, 222, 186)[i]; out = [(47, 0), (39, 12), (31, 24), (25.5, 44), (20.5, 80), (17, 120), (15.4, 160), (16.5, H - 26), (13.5, H), (12.4, H - 18), (10.5, H - 30), (6, H - 40), (6, 0)]; M.append(move(extrude(out, 2.0, (0, 0, 1.)), (0, 0, 0), a)); M.append(move(extrude([(47, 0), (49, 0), (49, 9), (47.6, 19), (46, 9)], 3.4, (0, 0, 1.7)), (0, 0, 0), a))
        for r_, y_ in ((31, 24), (25.5, 44), (20.5, 80)): M.append(move(extrude([(r_ - 2, y_ - 3), (r_ + 1.2, y_ - 3), (r_ + .6, y_ + 9), (r_ - .6, y_ - 1)], 2.8, (0, 0, 1.4)), (0, 0, 0), a))
        for k in range(6): rr = np.interp(46 + k * 24, [p[1] for p in prof[:7]], [p[0] for p in prof[:7]]) * .925; M.append(move(join([extrude([(-1.5, 0), (1.5, 0), (1.5, 13), (0, 17.5), (-1.5, 13)], .3, (0, 46 + k * 24, rr + .35), g=1), box(3.9, 1.0, 1.4, (0, 44.6 + k * 24, rr))]), (0, 0, 0), 45 * i))
    for y_, r_ in ((40, 17.4), (88, 14.0), (148, 11.6)): M.append(facet(turned([(r_ - 1.5, y_ - 2.2), (r_ + .9, y_ - .4), (r_ + .9, y_ + .9), (r_ - 1.6, y_ + 1.4)], n=8, a0=22.5, a1=382.5)))
    M.append(turned([(7.5, 206), (7.5, 209), (7.2, 209.1), (0, 209.1)], n=24, g=2)); m = join(M); m.P = f4(m.P * (h / 230.)); m.R = m.P.copy(); return m
def facet(m): # hard edges for a coarse mesh
    q = flat(m.P, m.T); q.G = np.asarray(m.G, 'i4'); return q
_ht = {}
def far_house(k): # houses for the hill: complete, but without balconies and pots
    if k not in _ht: _ht[k] = house((9, 7, 11, 8, 13, 6.5)[k % 6], (3, 4, 3, 5, 4, 6)[k % 6], 9, 700 + k, balcony=0, trim=True, roof=('tetto', 'tetto', 'piano', 'tetto', 'piano', 'tetto')[k % 6], y0=-9, gap=2.3, lit=.1)[0]
    return _ht[k]
def hill(R0=262, R1=62, H=70, n=11, spread=80, seed=5):
    """the marble city on its mountain: rows of houses on terraces round the Tower (at the origin). -> {kind: transforms, tints}"""
    q = np.random.default_rng(seed); X = {k: [] for k in range(6)}; T = {k: [] for k in range(6)}; ter = []
    for i in range(n):
        u = i / (n - 1); R = R0 + (R1 - R0) * u; y = H * u ** 1.05; a = -spread; ter.append((R, y))
        while a < spread: k = int(q.integers(6)); w = (9, 7, 11, 8, 13, 6.5)[k] * 1.0; th = np.radians(a + 90); X[k].append(X4((np.sin(th) * R, y + q.uniform(-1, 1.5), np.cos(th) * R), a + 90 + q.uniform(-3, 3))[:3]); c = q.uniform(.93, 1.05); T[k].append((c, c * q.uniform(.95, 1.), c * q.uniform(.92, 1.), 0)); a += np.degrees((w + q.choice([.2, .2, 3.5])) / R)
    M = [turned([(R + 10, -30 if i == 0 else ter[i - 1][1] - 1), (R + 9, y - .4), ((ter[i + 1][0] if i + 1 < n else 0) + 9, y - .3)], n=72) for i, (R, y) in enumerate(ter)]; return {k: (np.stack(X[k]), np.array(T[k])) for k in X if X[k]}, join([facet(m) for m in M])
class LowerTown(Set):
    """x runs along the street (up towards -x), the shop door looks to +z. Dawn; the sun can be turned by the hand of the scene"""
    SL = .115
    def __init__(s): super().__init__(); s.open_ = 0.; s.sunturn = lambda t: 0.; s.door = lambda t: 0.; s.fire = 1.; s.streak = lambda t: None; s.cartat = None; s.inside = lambda t: 1.; s.lit = True
    def floor(s, x, z): return 0. if z < .32 and abs(x) < 3.6 else max(-6., -s.SL * (x - 1.45)) * float(st_((z - .32) / .01))
    def build(s):
        C = dict; WALLI = mat('stone', '#e8d2b4', '#dcc09a', '#c9a57c', p=(.9, 1.6, .004, .0, .3, .9, .7, .7), rim=0); WOOD = mat('wood', '#9a5f34', '#7d4a28', p=(.16, 0, .9, .006)); DARK = mat('flat', '#1a1216', line=0); STONE = mat('stone', '#cfa184', '#b98568', '#8e5b46', p=(.17, .34, .012, 1, .7, 2.2, .4, .5)); IRON = mat('metal', '#3a3a44', '#6d7280', '#b9c0cc', '#15151c', p=(.1, .6, .2, 0, 0)); TILE = mat('stone', '#d99a72', '#c98660', '#a8664a', p=(.34, .34, .012, 1, .8, 2.5, .3, .3)); PALE = mat('flat', '#f7ead2', line=.6, rim=0); BREAD = mat('flat', '#d8924a', gloss=.1, line=1.); CLOTH = mat('flat', '#efe2cb', fold=.5)
        # inside: x -3.4..3.4, z -6..0
        I_ = [wall((-3.4, -6), (3.4, -6), 3.2, .5, [(2.95, 3.85, 1.02, 1.62, .34)], g=0), wall((3.4, -6), (3.4, 0), 3.2, .3, g=0), wall((-3.4, 0), (-3.4, -6), 3.2, .3, g=0), wall((3.4, -.02), (-3.4, -.02), 3.2, .1, [(1.35, 2.55, 0, 2.55, .58), (4.0, 5.9, .75, 2.45, .3)], g=0)]
        s.put(join(I_), WALLI); s.put(ground(-3.4, 3.4, -6, 0), TILE); s.put(ground(-3.4, 3.4, -6, 0, lambda x, z: 0 * x + 3.2).xf(np.diag([1, 1, 1, 1.])) if False else flat([(-3.4, 3.2, 0), (3.4, 3.2, 0), (3.4, 3.2, -6), (-3.4, 3.2, -6)], [(0, 3, 2, 1)]), mat('flat', '#8a5a3a', rim=0)); s.put(join([box(.22, .26, 6, (x, 2.95, -3)) for x in (-2.4, -.8, .8, 2.4)]), WOOD)
        # the oven: a brick face, the mouth, a vault behind it
        a = np.linspace(0, np.pi, 11); ar = [(.45 * np.cos(t), 1.28 + .34 * np.sin(t)) for t in a]; ob = [(.62 * np.cos(t), 1.28 + .52 * np.sin(t)) for t in a]; F_ = extrude([(-1.45, 0), (1.45, 0), (1.45, 2.05), (1.0, 2.5), (-1.0, 2.5), (-1.45, 2.05)], .02, (0, 0, -5.995)); 
        vt = np.linspace(-1, 1, 15); zz = np.linspace(-6.0, -8.1, 7); wd = np.array([.45, .60, .95, 1.10, 1.05, .85, .5]); hh = np.array([.60, .68, .80, .86, .82, .66, .4]); X = np.stack([wd[:, None] * vt[None], 1.02 + hh[:, None] * np.sqrt(np.maximum(0, 1 - vt[None] ** 4)), np.repeat(zz[:, None], 15, 1)], -1); vm = grid(X, flip=False); s.put(vm, mat('stone', '#8a4a30', '#6d3524', '#3b1c18', p=(.12, .26, .012, 1, .8, 3, .7, .5), two=1, rim=0)); s.hearth = ground(-1.12, 1.12, -8.1, -5.98, lambda x, z: 0 * x + 1.02); s.put(s.hearth, mat('stone', '#e0a880', '#cf9068', '#a8603e', p=(.5, .5, .008, 1, .4, 2, .4, .4), rim=0)); s.put(flat([(-1.2, 1.0, -8.09), (1.2, 1.0, -8.09), (1.2, 1.9, -8.09), (-1.2, 1.9, -8.09)], [(0, 1, 2, 3)]), DARK)
        br = [box(1.06, .10, .34, (0, .93, -5.86))] + [move(box(.125, .19, .13, (0, 0, 0)), (.475 * np.cos(b), 1.285 + .365 * np.sin(b), -5.70), r=RZ(np.degrees(np.arctan2(np.sin(b) / .365, np.cos(b) / .475)) - 90)) for b in np.radians(np.linspace(5, 175, 13))] + [box(.17, .24, .13, (x, 1.02, -5.70)) for x in (-.56, .56)]; s.put(join(br), STONE); s.put(join([box(.18, 2.0, .08, (x, 0, -5.96)) for x in (-1.5, 1.5)] + [box(3.2, .16, .22, (0, 2.0, -5.9))]), STONE)
        # furniture and bread
        s.put(join([table(2.3, .8, .88, (-1.9, 0, -2.6), 90), table(1.6, .7, .90, (1.9, 0, -3.6), 90), box(2.4, .95, .6, (-1.7, 0, -.75)), box(2.5, .06, .7, (-1.7, .95, -.75))] + [box(.34, .05, 2.6, (3.2, y, -3.4)) for y in (1.3, 1.8, 2.3)] + [box(.3, .05, 1.9, (-3.2, y, -4.3)) for y in (1.5, 2.0)]), WOOD)
        q = np.random.default_rng(4); bl = [loaf((3.2 + q.uniform(-.03, .03), y + .06, z), .30, .07, 90 + q.uniform(-14, 14)) for y in (1.3, 1.8, 2.3) for z in np.arange(-4.5, -2.3, .19) if q.random() < .8] + [loaf((-1.9 + a_, .89, -2.6 + b_), .3, .075, q.uniform(0, 180)) for a_, b_ in ((-.2, .3), (.1, .5), (.2, -.1), (-.15, -.4))] + [loaf((-1.7 + a_, 1.02, -.75 + b_), .3, .08, q.uniform(-20, 20)) for a_ in (-.9, -.5, -.1, .3, .75) for b_ in (-.12, .12)]; s.put(join(bl), mat('flat', '#cf8a45', line=.9)); s.put(join([sack((2.9, 0, -5.3), 1.25, seed=1), sack((2.4, 0, -5.5), 1.1, seed=2), sack((2.95, 0, -4.75), 1.05, seed=3), sack((-2.9, 0, -5.4), 1.2, seed=4)]), CLOTH); s.put(join([basket((-2.8, 1.02, -.7), .22, .24), basket((1.9, .9, -3.2), .2, .2)]), mat('wood', '#b98a4e', '#9c6f3a', p=(.03, 0, .5, .003)))
        s.put(join([move(join([cyl(.016, 1.7, (0, 0, 0), 8), box(.24, .30, .015, (0, 1.65, 0))]), (.98 + i * .16, .02, -5.75), r=RX(-7) @ RZ(-3 + 4 * i)) for i in range(2)]), WOOD)
        # the pale rectangle by the door and its nail: right of the door seen from inside
        s.rect = (.42, 1.62); s.put(flat([(.42 - .19, 1.38, -.135), (.42 + .19, 1.38, -.135), (.42 + .19, 1.90, -.135), (.42 - .19, 1.90, -.135)], [(0, 3, 2, 1)]), PALE); s.put(cyl(.007, .035, (.42, 1.955, -.13), 8, rot=RX(-90)), IRON)
        # the street: two rows of houses that climb
        MB = mat('marble', '#e6c3ae', '#cf9f8c', '#dcb4a8', p=(.42, .45, .45, 1.2, .62, .007, .5)); TR = mat('marble', '#f2dfcf', '#dcc0ae', p=(.9, .3, .0, 0), line=1.05); GL = mat('mirror', '#5f7fa8', '#8fb0cc', '#b39a94', '#3c4664', line=.7, black=-5); RF = mat('stone', '#c46a4a', '#b05a40', '#8a4334', p=(.20, .26, .02, 1, .9, 2, .3, 0)); WD = mat('wood', '#6f86a0', '#5f7690', p=(.09, 1, .4, .004)); IR = mat('flat', '#2a2a36', line=.7); LT = mat('flat', '#ffcf7a', glow=.35, line=.7); s.hm = [MB, TR, GL, RF, WD, IR, LT, mat('flat', '#5f8a4c', line=1.)]; tint = [(1, 1, 1), (1, .95, .90), (.95, .97, 1.02), (1.02, .97, .93), (.97, .93, .97)]
        s.sh = []; y = lambda x: -s.SL * (x - 1.45)
        def put(x, w, fl, side, sd, **k):
            m, sh, H = house(w, fl, 8, sd, **k); at = (x, y(x) - (.0 if side > 0 else 0), 0 if side > 0 else 7.0); yw = 0 if side > 0 else 180; s.put(m, s.hm, xf=X4(at, yw), tint=(*tint[sd % 5], 0)); s.sh.append((sh, at, yw, sd))
        # the shop's own house: ground floor open, upper floors only
        m, sh, H = house(6.9, 2, 6.4, 11, door=False, plain=False, balcony=1.); 
        w0 = wall((-3.45, .32), (3.45, .32), 3.4, .32, [(3.45 + .85, 3.45 + 2.05, 0, 2.55, .58), (3.45 - 2.5, 3.45 - .6, .75, 2.45, .3)], back=False); up = m.copy(); keep = up.P[up.T][:, :, 1].min(1) > 3.35; up.T = up.T[keep]; up.G = up.G[keep]; s.put(up, s.hm, xf=X4((0, 0, .32), 0)); s.put(join([w0, box(.25, 6, 1.6, (-3.33, -3, -.5)), box(.25, 6, 1.6, (3.33, -3, -.5)), box(6.9, 3, .3, (0, -3.0, .17))]), s.hm); s.sh.append((sh, (0, 0, .32), 0, 11)); s.put(join([box(1.9, .10, .55, (-1.55, .66, .50)), box(1.5, .12, .5, (1.45, -.12, .50)), cornice((-3.45, .32), (3.45, .32), 3.25)]), TR)
        s.put(sheet([(-2.7, 2.95, .34), (-.4, 2.95, .34), (-.4, 2.5, 1.35), (-2.7, 2.5, 1.35)], (6, 5), bulge=.04), mat('bands', '#f3e6d2', '#c9553c', p=(.14, .5), two=1) if False else mat('flat', '#c9553c', two=1))
        x = -3.5; sd = 20
        while x > -74: w = (6.4, 5.2, 7.4, 4.6, 6.0)[sd % 5]; put(x - w / 2, w - .05, 2 + (sd * 7 % 3 > 0) + (x < -40), 1, sd, shop=sd % 4 == 1, roof='tetto' if sd % 3 else 'piano'); x -= w; sd += 1
        x = 3.5; sd = 60
        while x < 34: w = (5.6, 6.8, 4.8)[sd % 3]; put(x + w / 2, w - .05, 2, 1, sd, roof='tetto'); x += w; sd += 1
        x = 34; sd = 80
        while x > -74: w = (5.8, 7.0, 4.8, 6.4, 5.2)[sd % 5]; put(x - w / 2, w - .05, 2 + (sd * 5 % 3 == 0) + (x < -36), -1, sd, shop=sd % 3 == 2, roof='tetto' if sd % 4 else 'piano'); x -= w; sd += 1
        gy = lambda X, Z: -s.SL * (X - 1.45); s.put(ground(-80, 40, .30, 7.05, gy, (60, 4)), mat('marble', '#e3cabc', '#cfae9f', '#d8bcb4', p=(.5, .35, .4, .9, .6, .010, .5), rim=0)); s.put(join([join([box(1.9, .16, .9, (i * 1.9, gy(i * 1.9, 0) - .03, zz_), r=RZ(-np.degrees(np.arctan(s.SL)))) for i in range(-40, 18) if zz_ > 3 or abs(i * 1.9) > 3.4]) for zz_ in (.78, 6.6)]), TR)
        # the Mouths, on the corners
        bm = [mat('metal', '#6a4526', '#c98f4e', '#f3c983', '#2a1812', p=(.18, .8, .3, 0, 0), line=1.2), mat('flat', '#0c0808', line=0), TR]; s.mouths = [((-3.5, 6.0 + y(-3.5), .5), 12), ((-9.9, 6.2 + y(-9.9), .45), 0), ((2.2, 5.9 + y(2.2), 6.5), 180), ((-22, 6.4 + y(-22), 6.5), 180), ((-27.4, 6.4 + y(-27.4), .45), 0)]
        for at, yw in s.mouths: s.put(bocca(), bm, xf=X4(at, yw, s=1.15))
        for (a_, b_) in ((-14, .06), (-31, .10), (9, .05)): s.put(rope([(a_, y(a_) + 7.6, .3), (a_ - .8, y(a_) + 7.9, 6.8)], .012, 5, sag=.35), IR); s.put(join([sheet([(a_ - .8 * t_ - .0, y(a_) + 7.55 + .3 * t_ - 1.4 * t_ * (1 - t_), .3 + 6.5 * t_), (a_ - .8 * t_, y(a_) + 7.55 + .3 * t_ - 1.4 * t_ * (1 - t_), .3 + 6.5 * t_ + .62), (a_ - .8 * t_ + .1, y(a_) + 6.6 + .3 * t_ - 1.4 * t_ * (1 - t_), .3 + 6.5 * t_ + .62), (a_ - .8 * t_ + .1, y(a_) + 6.6 + .3 * t_ - 1.4 * t_ * (1 - t_), .3 + 6.5 * t_)], (3, 3), g=i % 3) for i, t_ in enumerate((.18, .32, .46, .62, .76))]), [mat('flat', '#f6eee2', two=1), mat('flat', '#7fa3c4', two=1), mat('flat', '#d98b72', two=1)])
        # what stands over the roofs
        far = mat('marble', '#f4eef2', '#e2dbe6', '#d9d6e6', p=(.05, .4, .4, 5., 3., .03, .5), line=.9, rim=.6); s.put(tower(), [far, mat('flat', '#56628c', line=.7, black=-5), far], xf=X4((-346, 77, 3.4), 0)); hx, tm = hill(); s.put(tm, mat('stone', '#e2cdc2', '#d2b8ac', p=(2.2, 3.4, .05, .8, .5, .3, .4, .8), line=.8), xf=X4((-346, 7, 3.4), 0)); s.hill = [(far_house(k), X4((-346, 7, 3.4), 0) @ np.concatenate([x, np.tile([[[0, 0, 0, 1.]]], (len(x), 1, 1))], 1), t) for k, (x, t) in hx.items()]; s.leaf = shutter(); s.cart = cart(); s.wh = wheel(.50); s.box_ = box(1.14, 2.5, .07, (-.57, .02, 0)); s.bolt = box(1.3, .09, .06, (0, 0, 0)); s.cm = [mat('wood', '#7a5234', '#684428', p=(.16, 1, .8, .006)), mat('flat', '#b4bfcd', '#8d98aa', gloss=.28, gpow=24), WOOD]; s.wood = WOOD; s.blue = WD
        s.glowm = ball_((0, 0, 0), 1)
    def look(s, C):
        pg, t = C.pg, C.t; ins = C.eye[2] < .05 and abs(C.eye[0]) < 3.4
        if not ins: [pg.many(m, s.hm, x[:, :3], ti, step=0, flags=_c.STATIC) for m, x, ti in s.hill]
        o = s.open_(t) if callable(s.open_) else s.open_
        for k, (sh, at, yw, sd) in enumerate(s.sh): op = (o if not callable(o) else 0); a = lambda i: 172 * float(st_(op * 1.8 - ((sd * 37 + i * 53) % 97) / 97. * .8)) if op < 1.5 else 172; pg.many(s.leaf, s.blue, leaves(sh, at, yw, a), step=0, flags=_c.STATIC)
        d_ = s.door(t); pg.draw(s.box_, s.blue, xf=X4((2.03, 0, .06), -96 * d_)); 
        if d_ < .3: pg.draw(s.bolt, s.wood, xf=X4((1.45, 1.05, -.12), 0, RZ(80 * min(1, d_ * 6))))
        if s.cartat is not None: x, z, yw, ro = s.cartat(t); X = X4((x, s.floor(x, z), z), yw) @ X4(r=RX(np.degrees(np.arctan(s.SL)) * (np.sin(np.radians(yw)) * 1))); pg.draw(s.cart, s.cm, xf=X); [pg.draw(s.wh, s.cm[0], xf=X @ X4((xx, .5, -.1), 0, RX(np.degrees(ro)) @ RY(90))) for xx in (-.58, .58)]
        g = np.radians(s.sunturn(t)); base = np.array([.62, .62, .55]); c_, s_ = np.cos(g), np.sin(g); d = np.array([base[0] * c_ + base[2] * s_, base[1], -base[0] * s_ + base[2] * c_]); fl = 1 + .10 * np.sin(C.tt * 17) + .08 * np.sin(C.tt * 29.3)
        if ins:
            pg.light(lamp((0, 1.40, -5.75), np.array([1.25, .72, .34]) * fl * s.fire, 7.5), (pg.shadow_spot((0, 1.40, -5.75), (0, 1.1, 0), 156), 1)); sh = pg.shadow_sun(d, C.at, 4.5); k = .95 if d_ > .02 else .8; pg.light(sun(d, np.array([1.0, .93, .84]) * k), (sh, 1)); return style(line=1.45, shade=(.42, .30, .46), mid=(.92, .80, .74), rim='#ffd49a', rimdir=(.1, .25, -1), rimthr=.62, hb=.20, hbk=.5, tb=-.42, amb=.24, grain=.04, vig=.24, fogmax=0), sky(zenith='#f4c79a', horizon='#ffe9c8', ground='#e8d4c0')
        c = np.asarray(C.at); f = c - C.eye; f = f / max(1e-6, np.linalg.norm(f)); near_ = C.eye + f * 9; sh = pg.shadow_sun(d, near_ if np.linalg.norm(c - C.eye) > 10 else c, 13 if np.linalg.norm(c - C.eye) > 5 else 7.5, size=3072, depth=90); lc = getattr(s, 'suncol', lambda t: (1.04, .96, .86))(t); pg.light(sun(d, lc), (sh, 1)); return style(line=1.4, shade=(.52, .61, .86), mid=(.93, .95, .98), rim='#fff3df', rimdir=(-.4, .5, -.6), rimthr=.72, hb=.10, hbk=.30, tb=-1.6, fw=.22, amb=.20, fog0=60, fog1=620, fog='#f3dfd8', fogmax=.62, grain=.035, vig=.10, sat=1.05), sky(zenith='#7fb2da', horizon='#ffe3cc', ground='#e8d6cc', clouds=.42, cscale=.9, clight='#fff6ec', cshade='#e8c3c8', csoft=.03, ctime=t * .01, sundir=d, width=.6)
