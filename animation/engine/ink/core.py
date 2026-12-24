"""The bridge to the C++ core: scenes, materials, styles, cameras, frames."""
import ctypes as ct, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); L = ct.CDLL(os.environ.get('INK_CORE') or os.path.join(HERE, '..', 'core', 'ink.so'))
vp, ci, cf = ct.c_void_p, ct.c_int, ct.c_float
L.ink_new.restype = vp; L.ink_new.argtypes = [ci, ci]; L.ink_free.argtypes = [vp]; L.ink_begin.argtypes = [vp]
L.ink_camera.argtypes = [vp, vp, vp, cf, cf, cf, cf, cf]; L.ink_materials.argtypes = [vp, vp, ci]; L.ink_texture.argtypes = [vp, vp, ci, ci]; L.ink_texture.restype = ci
L.ink_draw.argtypes = [vp, ci, vp, vp, vp, vp, ci, vp, vp, ci, ci, ci, vp, vp]; L.ink_draw_many.argtypes = [vp, ci, vp, vp, vp, vp, ci, vp, vp, ci, ci, ci, vp, ci, ci]
L.ink_strokes.argtypes = [vp, ci, vp, vp, vp, vp, vp]; L.ink_style.argtypes = [vp, vp, vp]; L.ink_lights.argtypes = [vp, vp, ci]; L.ink_shadow.argtypes = [vp, ci, vp, vp, cf, cf, cf, ci, cf]
L.ink_render.argtypes = [vp, vp, ci, ci, ci, ci]; L.ink_times.argtypes = [vp, vp]; L.ink_depth.argtypes = [vp, vp]; L.ink_ids.argtypes = [vp, vp]
L.ink_warp.argtypes = [vp, vp, vp, cf, cf, cf, cf, vp, ci, ci, vp]
L.ink_skin.argtypes = [ci, vp, vp, vp, vp, ci, vp, vp, vp]; L.ink_normals.argtypes = [ci, vp, ci, vp, vp]
L.ink_drape.argtypes = [ci, ci, vp, vp, vp, vp, vp, ci, vp, cf, cf, cf, vp, vp, vp]
L.ink_ao.argtypes = [ci, vp, vp, ci, vp, ci, ci, cf, vp]
def P(a): return None if a is None else a.ctypes.data_as(vp)
def f4(a): return np.ascontiguousarray(a, 'f4')
def i4(a): return np.ascontiguousarray(a, 'i4')
CULL, NOCAST, SHADOWONLY, FX, ATEST, NOLINE, STATIC = 1, 2, 4, 8, 16, 32, 64

def hexc(h):
    if not isinstance(h, str): return tuple(h)
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

# ---------------------------------------------------------------- materials
def carattere(p):
    """a font of the system, or the copy that travels with the engine"""
    return p if os.path.exists(p) else os.path.join(HERE, '..', 'data', 'caratteri', os.path.basename(p))
KIND = dict(flat=0, skin=1, metal=2, stone=3, rock=4, eye=5, fire=6, sand=7, water=8, wood=9, marble=10, cobble=11, hair=12, light=13, picture=14, bands=15, mirror=16, blades=17, suit=18,
            curtain=100, flame=101, smoke=102, shaft=103, glow=104, energy=105, image=106, ribbon=107, glass=108, veil=109)
SLOT = dict(line=1, crease=2, part=3, black=16, hatch=17, rim=18, gloss=19, gpow=20, paint=21, glow=22, tex=23, scale=24, fold=41, foldf=42, two=43, nosh=44, dot=45, flat=46, alpha=48, time=49, soft=50, sub=51)
def mat(kind='flat', c0='#888888', c1=None, c2=None, c3=None, p=(), **k):
    m = np.zeros(64, 'f4'); m[0] = KIND[kind]; m[1] = 1; m[18] = 1; m[20] = 40; m[21] = -1; m[23] = -1; m[24] = 1; m[42] = 9; m[48] = 1
    a = hexc(c0); b = hexc(c1) if c1 else a; c = hexc(c2) if c2 else b; d = hexc(c3) if c3 else c; m[4:7] = a; m[7:10] = b; m[10:13] = c; m[13:16] = d; m[25:25 + len(p)] = p
    if kind == 'glass': m[SLOT['alpha']] = .08 # one sees through it, unless told otherwise
    for q, v in k.items(): m[SLOT[q]] = v
    return m

# ---------------------------------------------------------------- style: the hand that draws
STYLE = dict(line=(0, 1), lmin=(1, 1), ink=(2, 3), t1=(5, 1), soft=(6, 1), hb=(7, 1), hbk=(8, 1), tb=(9, 1), fw=(10, 1), hsp=(11, 1), hk=(12, 1), paint=(13, 1), psc=(14, 1), dot=(15, 1), dotpx=(16, 1), dotdir=(17, 2), expo=(19, 1), light=(20, 3), mid=(23, 3), shade=(26, 3), rim=(29, 3), rimdir=(32, 3), rimthr=(35, 1), fog0=(36, 1), fog1=(37, 1), fog=(38, 3), fogmax=(41, 1), fogh=(42, 1), reg=(43, 1), grain=(44, 1), vig=(45, 1), sat=(46, 1), con=(47, 1), lift=(48, 3), gain=(51, 3), ao=(54, 1), lworld=(55, 1), boil=(56, 1), hnoise=(57, 1), cast=(58, 1), foghc=(59, 1), glow=(62, 1), glowdot=(63, 1), amb=(64, 1), farline=(65, 1), time=(67, 1), fk=(68, 3), fks=(71, 1), ft=(72, 1), fsh=(73, 1), flt=(74, 3), fdk=(77, 3), fnt=(80, 1), bgink=(81, 1), bglw=(82, 1), dfz=(83, 1), dfr=(84, 1), dfn=(85, 1), bloom=(86, 1), fsil=(87, 1), mis=(88, 1))
BASE = dict(line=1.55, lmin=.55, ink='#140f16', t1=.12, soft=.018, hb=.42, hbk=.55, tb=-.34, fw=.34, hsp=8.5, hk=.9, paint=0, psc=3, dot=0, dotpx=6.5, dotdir=(.94, .34), expo=1, light=(1, 1, 1), mid=(.93, .92, .95), shade=(.55, .52, .70), rim=(1, 1, 1), rimdir=(-.5, .5, -.7), rimthr=2, fog0=30, fog1=300, fog=(.7, .75, .85), fogmax=0, fogh=0, foghc=0, reg=.55, grain=.045, vig=.16, sat=1.04, con=1.04, lift=(0, 0, 0), gain=(1, 1, 1), ao=.55, lworld=.0042, boil=0, hnoise=.7, cast=.10, glow=.9, amb=.12, farline=.6, fk=(0, .6, .8), fks=0, ft=.10, fsh=-1, flt=(1.50, 1.42, 1.32), fdk=(.86, .86, .98), fnt=.42, bgink=.62, bglw=.74, dfz=1, dfr=0, dfn=1, bloom=.30, fsil=1.2, mis=1.6)
def style(**k):
    s = np.zeros(96, 'f4'); d = {**BASE, **k}
    for q, v in d.items():
        a, n = STYLE[q]; s[a:a + n] = hexc(v) if isinstance(v, str) else v
    r = s[32:35]; s[32:35] = r / max(1e-6, np.linalg.norm(r)); return s

SKYS = dict(zenith=(1, 3), horizon=(4, 3), ground=(7, 3), sundir=(10, 3), suncol=(13, 3), sunsize=(16, 1), clouds=(17, 1), cscale=(18, 1), clight=(19, 3), cshade=(22, 3), ctime=(25, 1), csoft=(26, 1), cline=(27, 1), width=(28, 1), dots=(29, 1), steps=(30, 1), halopow=(31, 1), halo=(32, 1), cstretch=(33, 1), calpha=(34, 1), haze=(35, 1), hazedir=(36, 2), hazew=(38, 1), hazecol=(39, 3))
def sky(**k):
    s = np.zeros(64, 'f4'); d = {**dict(zenith='#4b86c6', horizon='#cfe3ee', ground='#8d8f94', sundir=(.4, .5, .4), suncol='#fff2c8', sunsize=0, clouds=0, cscale=1.6, clight='#ffffff', cshade='#b9c6dc', csoft=.02, cline=0, width=.75, dots=0, steps=0, halopow=60, halo=.35, cstretch=1.8, calpha=1, haze=0, hazedir=(1, 0), hazew=.55, hazecol='#444a60'), **k}
    for q, v in d.items():
        a, n = SKYS[q]; s[a:a + n] = hexc(v) if isinstance(v, str) else v
    r = s[10:13]; s[10:13] = r / max(1e-6, np.linalg.norm(r)); s[0] = 1
    if s[16] > 0: s[16] = np.cos(np.radians(s[16]))
    return s

def sun(d, col=(1, 1, 1)): d = np.asarray(d, float); d = d / np.linalg.norm(d); return dict(type=0, v=d, col=hexc(col), r=1e6, sh=None, cut=0)
def lamp(p, col, r, shadow=None, cut=.25): return dict(type=1, v=np.asarray(p, float), col=hexc(col), r=r, sh=shadow, cut=cut)

def look(eye, at, up=(0, 1, 0), roll=0):
    e, a = np.asarray(eye, float), np.asarray(at, float); f = a - e; f /= np.linalg.norm(f); r = np.cross(f, up); n = np.linalg.norm(r); r = r / n if n > 1e-6 else np.array([1., 0, 0]); u = np.cross(r, f)
    if roll: c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll)); r, u = c * r + s * u, c * u - s * r
    return np.stack([r, u, f])

class Page:
    """One renderer. Collect what is on stage, then ink it."""
    def __init__(s, w=1920, h=1080, ss=1.34):
        s.w, s.h = w, h; s.W = int(round(w * ss / 16)) * 16; s.H = int(round(h * s.W / w)); s.c = L.ink_new(s.W, s.H); s.begin()
    fig = 0
    def begin(s): L.ink_begin(s.c); s.fig = 0; s.keep = []; s.mats = []; s.key = {}; s.lights = []; s.oid = 0; s.stk = []; s.tex = {}; s.shspec = []
    def k(s, a): s.keep.append(a); return a
    def m(s, m):
        b = m.tobytes(); 
        if b not in s.key: s.key[b] = len(s.mats); s.mats.append(m)
        return s.key[b]
    def picture(s, a):
        if id(a) not in s.tex: s.tex[id(a)] = L.ink_texture(s.c, P(s.k(a)), a.shape[1], a.shape[0])
        return s.tex[id(a)]
    def newid(s): s.oid += 1; return s.oid
    def draw(s, m, mt, oid=None, flags=0, xf=None, tint=None, tex=None):
        """m: Mesh; mt: material or list of materials (one per triangle group)"""
        if oid is None: oid = s.newid()
        if not isinstance(mt, (list, tuple)) and mt[0] == KIND['glass']: flags |= 8 | 2 # one sees through glass, and it throws no shadow
        def one(q):
            if tex is not None or (q[23] < 0 and getattr(m, 'tex', None) is not None and q[0] in (14, 106)): q = q.copy(); q[23] = s.picture(tex if tex is not None else m.tex)
            return s.m(q)
        if isinstance(mt, (list, tuple)): ids = np.array([one(q) for q in mt], 'i4'); tm = s.k(ids[m.G]); mi = int(ids[0])
        else: tm = None; mi = one(mt)
        x = None if xf is None else s.k(f4(xf).reshape(-1)[:12].copy()); t = None if tint is None else s.k(f4(tint))
        for a in (m.P, m.N, m.R, m.A, m.T): s.k(a)
        L.ink_draw(s.c, len(m.P), P(m.P), P(m.N), P(m.R), P(m.A), len(m.T), P(m.T), P(tm), mi, oid, flags | s.fig, P(x), P(t)); return oid
    def many(s, m, mt, X, tint=None, flags=0, step=1):
        """X: n x 3 x 4 transforms"""
        n = len(X)
        if n == 0: return
        a = np.zeros((n, 16), 'f4'); a[:, :12] = np.asarray(X, 'f4').reshape(n, -1)[:, :12]; a[:, 12:15] = 1
        if tint is not None: a[:, 12:16] = tint
        if isinstance(mt, (list, tuple)): ids = np.array([s.m(q) for q in mt], 'i4'); tm = s.k(ids[m.G]); mi = int(ids[0])
        else: tm = None; mi = s.m(mt)
        oid = s.oid + 1; s.oid += n * step if step else 1; s.k(a)
        for q in (m.P, m.N, m.R, m.A, m.T): s.k(q)
        L.ink_draw_many(s.c, len(m.P), P(m.P), P(m.N), P(m.R), P(m.A), len(m.T), P(m.T), P(tm), mi, oid, flags | s.fig, P(a), n, step)
    def stroke(s, pts, w, col=None, alpha=1, bias=.002, wmax=99, glow=0):
        """pts n x 3, w: half width in metres per point (negative: pixels)"""
        pts = np.asarray(pts, 'f4'); a = np.empty((len(pts), 5), 'f4'); a[:, :3] = pts; a[:, 3] = w; a[:, 4] = wmax; c = (0, 0, 0) if col is None else hexc(col); s.stk.append((a, (*c, alpha), bias, 0 if col is None else (1 if not glow else 1 + 2 * (glow == 2) if glow != 3 else 2)))
    def camera(s, eye, at, fov=35, up=(0, 1, 0), roll=0, shift=(0, 0), near=.03):
        R = look(eye, at, up, roll); s.eye = np.asarray(eye, float); s.Rc = R; f = s.W * .5 / np.tan(np.radians(fov) * .5); s.f = f; s.fov = fov; s.shift = shift
        L.ink_camera(s.c, P(s.k(f4(R))), P(s.k(f4(eye))), f, f, s.W * (.5 + shift[0]), s.H * (.5 + shift[1]), near)
    def shadow_sun(s, d, center, half, size=2048, depth=None):
        """the frame of the shadows goes by steps, so that a slow camera finds the shadows of the set already cast"""
        d = np.asarray(d, float); d = d / np.linalg.norm(d); h = 1.2 ** np.ceil(np.log(half / .875) / np.log(1.2)); size = int(min(4096, np.ceil(size * min(h / half, 1.34) / 256) * 256)); depth = 1.25 ** np.ceil(np.log((depth or half * 4) * 1.1) / np.log(1.25)); R = look((0, 0, 0), -d, (0, 1, 0) if abs(d[1]) < .95 else (0, 0, 1)); q = R @ np.asarray(center, float); q[:2] = np.round(q[:2] / (h * .25)) * h * .25; q[2] = np.round(q[2] / (depth * .08)) * depth * .08; c = R.T @ q
        s.shspec.append((size, R, c + d * depth * .5, size * .5 / h, 0., depth, 0, 0.0022 * (h / 3) ** .5 * 6 / depth))
        return len(s.shspec) - 1
    def shadow_fig(s, d, c, half, size=1280): """the shadows people throw on themselves and on each other, under the light an animator gives them"""; i = s.shadow_sun(d, c, half, size, half * 4); q = s.shspec[i]; s.shspec[i] = (*q[:6], 2, .0018); return i
    def shadow_spot(s, p, at, fov=100, size=2048, near=.05): R = look(p, at, (0, 1, 0) if abs(np.asarray(at, float)[1] - np.asarray(p, float)[1]) < 4 * np.hypot(at[0] - p[0], at[2] - p[2]) + 1e-3 else (0, 0, 1)); s.shspec.append((size, R, p, size * .5 / np.tan(np.radians(fov) / 2), near, 1., 1, .012)); return len(s.shspec) - 1
    def light(s, l, sh=(-1, 0)): s.lights.append((l, sh))
    def render(s, sty, skyv, seed=0, glow=True):
        M = s.k(f4(np.stack(s.mats))) if s.mats else s.k(np.zeros((1, 64), 'f4')); L.ink_materials(s.c, P(M), len(M)); L.ink_style(s.c, P(s.k(f4(sty))), P(s.k(f4(skyv)))); la = np.zeros((16, 16), 'f4')
        for i, (l, sh) in enumerate(s.lights[:16]): la[i, 0] = l['type']; la[i, 1:4] = l['v']; la[i, 4:7] = l['col']; la[i, 7] = l['r']; la[i, 8:10] = sh; la[i, 10] = l['cut']
        L.ink_lights(s.c, P(s.k(la)), len(s.lights))
        for z, R, o, f, zn, zr, p, b in s.shspec: L.ink_shadow(s.c, z, P(s.k(f4(R))), P(s.k(f4(o))), f, zn, zr, p, b)
        if s.stk: n = i4([len(a) for a, *_ in s.stk]); L.ink_strokes(s.c, len(s.stk), P(n), P(s.k(np.concatenate([a for a, *_ in s.stk]))), P(f4([c for _, c, *_ in s.stk])), P(f4([b for _, _, b, _ in s.stk])), P(i4([g for *_, g in s.stk])))
        out = np.empty((s.h, s.w, 3), 'u1'); L.ink_render(s.c, P(out), s.w, s.h, seed, int(glow)); return out
    def warp(s, eye, at, fov, roll=0, shift=(0, 0)):
        """the last drawing, from a camera that moved a little: -> (picture, largest move, largest tear) in pixels"""
        R = look(eye, at, (0, 1, 0), roll); f = s.W * .5 / np.tan(np.radians(fov) * .5); out = np.empty((s.h, s.w, 3), 'u1'); st = np.zeros(2, 'f4'); a, b = f4(R), f4(eye); L.ink_warp(s.c, P(a), P(b), f, f, s.W * (.5 + shift[0]), s.H * (.5 + shift[1]), P(out), s.w, s.h, P(st)); return out, float(st[0]), float(st[1])
    def ids(s):
        """who is in every pixel (the object id), after render()"""
        o = np.zeros((s.H, s.W), 'i4'); L.ink_ids(s.c, P(o)); return o >> 8
    def project(s, X): d = np.asarray(X, float) - s.eye; q = d @ s.Rc.T; z = np.maximum(1e-6, q[..., 2]); return s.W * (.5 + s.shift[0]) + s.f * q[..., 0] / z, s.H * (.5 + s.shift[1]) - s.f * q[..., 1] / z, q[..., 2]
    def times(s): t = np.zeros(6, 'f4'); L.ink_times(s.c, P(t)); return dict(zip(('raster', 'ombre', 'colore', 'inchiostro', 'effetti', 'stampa'), t.round().astype(int).tolist()))

class Mesh:
    """P points, N normals, T triangles, R rest position, A attributes (along, around, ao, cavity, r, g, b, mask), G group per triangle"""
    def __init__(s, P_, T, N=None, R=None, A=None, G=None, smooth=True):
        s.P = f4(P_); s.T = i4(T)
        if N is None: N = normals(s.P, s.T)
        s.N = f4(N); s.R = s.P if R is None else f4(R)
        if A is None: A = np.zeros((len(s.P), 8), 'f4'); A[:, 2] = 1; A[:, 4:7] = 1
        s.A = f4(A); s.G = i4(np.zeros(len(s.T)) if G is None else G)
    def copy(s): m = Mesh.__new__(Mesh); m.__dict__.update({k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in s.__dict__.items()}); return m
    def xf(s, M):
        m = s.copy(); M = np.asarray(M, float); m.P = f4(s.P @ M[:3, :3].T + M[:3, 3]); C = np.linalg.inv(M[:3, :3]).T; n = s.N @ C.T; m.N = f4(n / np.maximum(1e-9, np.linalg.norm(n, axis=1, keepdims=True)))
        if np.linalg.det(M[:3, :3]) < 0: m.T = i4(m.T[:, ::-1])
        return m
    def paint(s, c): s.A[:, 4:7] = hexc(c); return s
    def group(s, g): s.G = i4(np.full(len(s.T), g)); return s
def normals(P_, T): n = np.empty_like(P_); L.ink_normals(len(P_), P(P_), len(T), P(T), P(n)); return n
def memo(f):
    """what takes long and depends only on its numbers is computed once and kept on disk, byte for byte"""
    import functools, hashlib, os, tempfile
    D_ = os.path.join(os.environ.get('INK_CACHE', os.path.join(tempfile.gettempdir(), 'inchiostro', 'cache')), 'memo')
    @functools.wraps(f)
    def g(*a, **k):
        h = hashlib.blake2b(f.__name__.encode(), digest_size=16)
        for v in (*a, *(x for q in sorted(k.items()) for x in q)):
            if isinstance(v, np.ndarray): v = np.ascontiguousarray(v); h.update(repr((v.dtype.str, v.shape)).encode()); h.update(v.data)
            else: h.update(repr(v).encode())
        p = os.path.join(D_, h.hexdigest() + '.npy')
        try: return np.load(p)
        except Exception: pass
        r = f(*a, **k)
        try: os.makedirs(D_, exist_ok=True); q = f'{p}.{os.getpid()}.npy'; np.save(q, r); os.replace(q, p)
        except OSError: pass
        return r
    return g
@memo
def ao(P_, N, T, n=96, size=512, bias=.004): o = np.empty(len(P_), 'f4'); a, b, c = f4(P_), f4(N), i4(T); L.ink_ao(len(a), P(a), P(b), len(c), P(c), n, size, bias, P(o)); return o
def join(ms):
    ms = [m for m in ms if m is not None and len(m.T)]; o = np.cumsum([0] + [len(m.P) for m in ms]); r = Mesh.__new__(Mesh); r.P, r.N, r.R, r.A = (np.concatenate([getattr(m, k) for m in ms]) for k in 'PNRA'); r.T = np.concatenate([m.T + o[i] for i, m in enumerate(ms)]).astype('i4'); r.G = np.concatenate([m.G for m in ms]); return r
def drape(P_, N, R, A, T, d): a = np.empty_like(A); L.ink_drape(len(P_), d['n0'], P(R), P(A), P(d['pat']), P(d['val']), P(d['own']), len(T), P(T), d['amp'], d['base'], d['gain'], P(P_), P(N), P(a)); return a
def skin(P_, N, bi, bw, M): a, b = np.empty_like(P_), np.empty_like(N); L.ink_skin(len(P_), P(P_), P(N), P(bi), P(bw), bi.shape[1], P(M), P(a), P(b)); return a, b
