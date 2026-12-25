"""The camera: sizes, angles, moves. Every shot becomes eye, target, lens, roll and shift for each frame."""
import numpy as np
from .rig import *; from .moves import smooth
from .hair import nz
SIZE = dict(ecu=(.165, .00, 20), cu=(.36, .035, 24), mcu=(.62, .135, 28), ms=(.95, .29, 33), mls=(1.42, .50, 38), ls=(2.25, .78, 42), xls=(4.6, .80, 48)) # height seen, how far below the eyes the centre is, lens
W_, H_ = 16., 9.
def st(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def yv(a): a = np.radians(a); return np.stack([np.sin(a), np.zeros_like(a), np.cos(a)], -1)
def vfov(f): return 2 * np.arctan(np.tan(np.radians(f) / 2) * H_ / W_)
def angle(v): return np.degrees(np.arctan2(v[..., 0], v[..., 2]))
def noise1(n, sd, f=1.2):
    """hand-held drift: n frames, three axes, unit amplitude"""
    t = np.arange(n) / 24; r = np.random.default_rng(sd); return np.stack([sum(np.sin(t * 2 * np.pi * f * k + r.uniform(0, 7)) / k for k in (.31, .73, 1.13, 1.9)) / 4 for _ in range(3)], 1)
def lerpk(K, t):
    """keys [(t, value...)] eased between"""
    ts = np.array([k[0] for k in K], float); v = np.array([np.ravel(np.asarray(k[1], float)) for k in K]); 
    if len(K) == 1: return np.tile(v[0], (len(t), 1))
    i = np.clip(np.searchsorted(ts, t, side='right') - 1, 0, len(K) - 2); u = st((t - ts[i]) / np.maximum(1e-6, ts[i + 1] - ts[i])); return v[i] * (1 - u[:, None]) + v[i + 1] * u[:, None]
def shot(sc, x, ev):
    """-> eye (n, 3), at (n, 3), fov (n,), roll (n,), shift (n, 2)"""
    n = x['f1'] - x['f0']; tt = np.arange(x['f0'], x['f1']) / 24; u = np.arange(n) / max(1, n - 1); kd = x['kind']; e_ = st(u) if x.get('ease') else u; roll = np.full(n, float(x.get('roll', 0))) + float(x.get('spin', 0)) * e_; sh = np.zeros((n, 2)); off = x.get('off', None)
    def P(w):
        if isinstance(w, str):
            a, _, b = w.partition(':')
            if a in ev and (b.startswith('palm') or (x['kind'] == 'ins' and b.startswith('hand'))): from .film import grip; e = ev[a]; return np.stack([grip(e['a'].b, e['pl']['M'][i], b[-1])[:3, 3] for i in range(n)]) # the hollow of the hand
            if a in ev: return ev[a]['X'][:, I[b]] if b in I else ev[a]['eye']
            return np.tile(sc.point(a), (n, 1))
        if callable(w): return np.asarray(w(tt), float).reshape(n, 3)
        w = np.asarray(w, float); w = np.array([w[0], 1.5, w[1]]) if w.shape == (2,) else w; return np.tile(w, (n, 1))
    def still(p, k=None):
        """follow only what really moves; k: 'fix' first place, 'mean', 'follow'"""
        k = x.get('track', k); d = np.linalg.norm(p.max(0) - p.min(0))
        if k == 'fix': return np.tile(p[0], (n, 1))
        if k == 'end': return np.tile(p[-1], (n, 1))
        if k == 'follow' or (k is None and d > .30): return smooth(p, x.get('lag', 6))
        m = np.tile(np.median(p, 0), (n, 1)); return m + (smooth(p, 14) - m) * (.55 if k is None else 0)
    who, to = x.get('who'), x.get('to'); fv = x.get('fov')
    if kd == 'free':
        def KK(v): return v if isinstance(v, list) and len(v) and isinstance(v[0], tuple) and len(v[0]) == 2 and np.isscalar(v[0][0]) and not np.isscalar(v[0][1]) else None
        def way(v):
            k = KK(v)
            if k is not None: return lerpk([(tt[0] + a * (tt[-1] - tt[0]) if x.get('rel', True) else a, b) for a, b in k], tt) if all(not isinstance(b, str) for _, b in k) else sum(0 for _ in ())
            return P(v)
        eye = way(x['eye']); at = way(x['at']) if not isinstance(x['at'], str) else still(P(x['at']))
        if 'eye2' in x: eye = eye + (P(x['eye2']) - eye) * st(u)[:, None] if x.get('ease', 1) else eye + (P(x['eye2']) - eye) * u[:, None]
        if 'at2' in x: at = at + (P(x['at2']) - at) * (st(u) if x.get('ease', 1) else u)[:, None]
        fov = np.full(n, float(fv or 40.)); fov = fov + (x.get('fov2', fov[0]) - fov[0]) * e_
        if off: sh[:] = off
    elif kd == 'ins': # a thing, seen from yaw and pitch
        c = still(P(who), 'mean' if not isinstance(who, str) else None); hh = x.get('size', .4); fov = np.full(n, float(fv or 26.)); D = hh / 2 / np.tan(vfov(fov) / 2) * (1 - x.get('push', 0) * e_); yw = np.full(n, float(x.get('yaw', 0))) + x.get('orbit', 0) * e_; pt = np.radians(np.full(n, float(x.get('pitch', 12))) + x.get('tilt', 0) * e_); d = yv(yw) * np.cos(pt)[:, None] + np.stack([0 * pt, np.sin(pt), 0 * pt], 1); eye = c + d * D[:, None]; at = c
        if off: sh[:] = off
    elif kd == 'two': # both, from the side of the line between them
        a, b = still(P(who)), still(P(to)); m = (a + b) / 2; v = (b - a) * [1, 0, 1]; L_ = np.linalg.norm(v, axis=1); dr = nz(v.mean(0)); s = x['side'] * (1 if str(who) < str(to) else -1); base = angle(np.cross(dr, [0, 1, 0]) * -s); yw = base + x.get('yaw', 0) + x.get('orbit', 0) * e_; yw = yw if x.get('az') is None else np.full(n, float(x['az'])) + x.get('orbit', 0) * e_; fov = np.full(n, float(fv or 38.)); w = L_.max() * abs(np.cos(np.radians(x.get('yaw', 0)))) + x.get('air', 1.15); hh = max(w * H_ / W_, x.get('size', .95)); D = hh / 2 / np.tan(vfov(fov) / 2) * (1 - x.get('push', 0) * e_); c = m.copy(); c[:, 1] = np.maximum(a[:, 1], b[:, 1]).mean() + .17 - hh / 2 + x.get('dy', 0); pt = np.radians(x.get('pitch', 2)); eye = c + yv(yw) * (np.cos(pt) * D)[:, None] + np.array([0, 1, 0]) * np.sin(pt) * D[:, None]; at = c
        if off: sh[:] = off
    else:
        k = kd if kd != 'ots' else x.get('size', 'mcu'); H, dy, f0 = SIZE[k] if isinstance(k, str) else (k, k * .25, 30); r = ev[who]['r'] if who in ev else None; hs = r.b.height / 1.75 if r else 1.; H = H * hs * x.get('zoom', 1.); dy = dy * hs * x.get('zoom', 1.) + x.get('dy', 0); p = still(P(who)); fov = np.full(n, float(fv or f0)); D = H / 2 / np.tan(vfov(fov) / 2) * (1 - x.get('push', 0) * e_)
        if kd == 'ots' and to in ev:
            b = still(P(to), 'mean'); v = nz(((p - b) * [1, 0, 1]).mean(0)); s = x['side'] * (1 if str(who) < str(to) else -1); lat = np.cross(v, [0, 1, 0]) * s; hb = ev[to]['r'].b.height / 1.75; eye = b - v * x.get('back', .62) * hb + lat * x.get('lat', .27) * hb + np.array([0, x.get('up', .10), 0]); gap = np.linalg.norm(p - eye, axis=1); fov = np.degrees(2 * np.arctan(np.maximum(H * 1.25, .55) / 2 / gap * W_ / H_)) if not fv else fov; at = p - np.array([0, dy * .8, 0]); eye = eye + (at - eye) * (x.get('push', 0) * .5 * e_)[:, None]; sh[:, 0] = (-1 if True else 1) * s * x.get('comp', .10) * -1
            if off: sh[:] = off
        else:
            if x.get('abs') is not None: base = np.full(n, float(x['abs']))
            elif to is not None: q = P(to); v = ((q - P(who)) * [1, 0, 1]); base = np.full(n, float(angle(nz(np.median(v, 0))))); 
            else: g = ev[who]['fw'] * [1, 0, 1] if who in ev else np.tile([0, 0, 1.], (n, 1)); g = np.median(g[:max(1, min(n, 24))], 0) if x.get('track') != 'follow' else g.mean(0); base = np.full(n, float(angle(nz(g))))
            s = x['side'] * (1 if to is None or str(who) < str(to) else -1); yw = base + (x['yaw'] if x.get('yaw') is not None else 32) * s + x.get('orbit', 0) * e_ * s; yw = yw if x.get('az') is None else np.full(n, float(x['az'])) + x.get('orbit', 0) * e_; pt = np.radians(x.get('pitch', 0) + x.get('tilt', 0) * e_) * np.ones(n); d = yv(yw) * np.cos(pt)[:, None] + np.stack([0 * pt, np.sin(pt), 0 * pt], 1); c = p - np.array([0, 1, 0]) * dy; eye = c + d * D[:, None]; at = c.copy()
            if x.get('lead', True) and off is None and kd in ('cu', 'mcu', 'ms', 'mls'): right = np.stack([-np.cos(np.radians(yw)), 0 * yw, np.sin(np.radians(yw))], 1); lk = (yv(base) * right).sum(1); sh[:, 0] = -.11 * np.clip(lk * 1.6, -1, 1) * -1 * -1
            elif off: sh[:] = off
        if 'rise' in x: eye = eye + np.array([0, 1, 0]) * (x['rise'] * e_)[:, None]
    if x.get('pan'): eye = np.tile(eye[0], (n, 1)); at = still(P(x['pan'] if isinstance(x['pan'], str) else who), 'follow') - ([0, SIZE.get(kd, (0, .2))[1], 0] if kd in SIZE else [0, 0, 0])
    if x.get('dolly'): v = np.asarray(x['dolly'], float); eye = eye + v * (e_[:, None]); at = at + v * (e_[:, None])
    if x.get('hand'): q = noise1(n, x['n'] * 7 + 3); D_ = np.linalg.norm(at - eye, axis=1, keepdims=True); eye = eye + q * x['hand'] * .5; at = at + noise1(n, x['n'] * 7 + 4) * x['hand'] * D_
    sk = list(x.get('shake') or []) + [q for q in getattr(sc, 'scosse', ()) if x['f0'] / 24 - .1 < q[0] < x['f1'] / 24]
    if sk: # blows: [(t, strength)] from the beginning of the scene
        for t0, a in sk: q = noise1(n, int(t0 * 100) + 9, 5.5) * a * (np.exp(-np.maximum(0, tt - t0) * 5) * (tt >= t0))[:, None]; at = at + q * np.linalg.norm(at - eye, axis=1, keepdims=True); eye = eye + q * .3
    if x.get('zoomto'): fov = fov + (x['zoomto'] - fov) * e_
    rm = getattr(sc.stage, 'room', None)
    if rm and kd not in ('free', 'ins'): # walls: come nearer with a wider lens
        k = np.ones(n)
        for i in range(0, n, 4):
            while k[i] > .2 and not rm(at[i] + (eye[i] - at[i]) * k[i]): k[i] -= .04
        k = k[::4].min(); eye = at + (eye - at) * k; fov = np.degrees(2 * np.arctan(np.tan(np.radians(fov) / 2) / k)) if k < 1 else fov
    fl = sc.floor; up = .06 if kd in ('free', 'ins') else .30
    lo = np.array([fl(a, b) for a, b in eye[:, [0, 2]]]) + up if fl else up
    if not x.get('under'): eye = eye.copy(); eye[:, 1] = np.maximum(eye[:, 1], lo)
    if fl and getattr(sc.stage, 'rilievo', 0) and not x.get('under'): # a hill between us and them: we climb
        need = 0.
        for i in (0, n // 2, n - 1):
            for a in np.linspace(0, .8, 17)[1:]: q = eye[i] + (at[i] - eye[i]) * a; need = max(need, (fl(q[0], q[2]) + .10 - q[1]) / (1 - a))
        eye[:, 1] += min(need, x.get('climb', 3.5))
    x['cam_'] = (eye, at, fov); return eye, at, fov, roll, sh
