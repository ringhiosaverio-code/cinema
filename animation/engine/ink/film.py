"""The film: scenes, lines, cuts, cameras, frames."""
import numpy as np, json, os, subprocess, sys, time
from .stage import *; from .core import *; from .rig import *; from .moves import *; from .cast import cast
from .face import MOOD, VIS, blend, LR; from .cloth import layers; from .hair import nz
EP = os.path.join(CORE, 'episode_01'); _j = lambda p, d: json.load(open(p)) if os.path.exists(p) else d
COPY = _j(os.path.join(EP, 'copione.json'), {}); CUTS = _j(os.path.join(EP, 'tagli.json'), {})
for _i, _P in CUTS.get('accorciate', {}).items(): # the rhythm cuts: the script stays whole, the film uses the short line
    for _p in _P: COPY[_i]['text'] = COPY[_i]['text'].replace(_p, '')
TIMES = _j(os.path.join(CORE, 'audio', 'tempi.json'), {})
COPY.update(_j(os.path.join(CORE, 'episode_02', 'copione.json'), {})); TIMES.update(_j(os.path.join(CORE, 'audio', 'tempi2.json'), {})) # episode 2: scenes from 101 on
VOW = 'aeiou'; ACC = str.maketrans('àèéìíòóùú', 'aeeiioouu')
def visemes(text):
    """letters -> mouth shapes with a length each"""
    w = ''.join(c for c in text.lower().translate(ACC) if c.isalpha() or c in ' .,;:!?…'); r = []; i = 0
    while i < len(w):
        c = w[i]; n = w[i + 1] if i + 1 < len(w) else ' '
        if c in VOW: r.append((c, 1.15))
        elif c in 'mpb': r.append(('m', .75 + .25 * (n == c)))
        elif c in 'fv': r.append(('f', .75))
        elif c in 'tdnl': r.append(('l', .55))
        elif c in 'sz': r.append(('s', .8))
        elif c in 'cg': r.append((('c', .7) if n in 'ei' else ('k', .6)))
        elif c == 'q': r.append(('u', .6))
        elif c == 'r': r.append(('r', .55))
        elif c == 'h': pass
        elif c in 'kxjwy': r.append(('k', .5))
        elif c in '.!?…:;': r.append(('sil', 1.6))
        elif c == ',': r.append(('sil', .9))
        else: r.append(('sil', .12))
        i += 2 if n == c and c not in VOW else 1
    return r
def guess(text): n = sum(c.isalpha() for c in text); return .25 + n / 13.5 + .28 * sum(text.count(c) for c in '.!?…') + .12 * text.count(',')
def mouth(l, tt):
    """amounts of the face units while a line is spoken"""
    v = visemes(l['text']); d = l['t1'] - l['t0']; env = np.asarray(l['env'], float); n = len(env); on = np.maximum(env, .04) ** .5; cum = np.concatenate([[0], np.cumsum(on)]); cum /= cum[-1]; w = np.array([x[1] for x in v]); c = np.concatenate([[0], np.cumsum(w)]) / w.sum(); ts = np.interp(c, cum, np.arange(n + 1) / n * d) + l['t0']; mid = (ts[1:] + ts[:-1]) / 2; hw = np.maximum((ts[1:] - ts[:-1]) * .78, .040); r = {}; W = np.maximum(0, 1 - np.abs(tt[:, None] - mid[None]) / hw[None]); W = W / np.maximum(1, W.sum(1, keepdims=True)); e = np.interp(tt, l['t0'] + (np.arange(n) + .5) / n * d, env, 0, 0); k = np.clip(.45 + e * .85, 0, 1.25) * (e > .02); k = smooth(k[:, None], .6)[:, 0]
    for i, (s, _) in enumerate(v):
        if W[:, i].max() > 0:
            for u, a in VIS[s].items(): r[u] = r.get(u, 0) + W[:, i] * a * (k if u in ('JawDrop', 'lowerLipDown', 'UpperLipUp') else np.minimum(1, k + .3) * (e > .02))
    r['InnerE'] = e; return r
SIZE = dict(ecu=(.150, -.02), cu=(.300, .04), mcu=(.52, .17), ms=(.86, .27), mls=(1.28, .34), ls=(2.15, .37), xls=(4.2, .30))
def clock(f0, f1, i, twos=True):
    """the time a drawing tells: two frames each from the cut on, never a hair before it nor what belongs to the next"""
    i = np.asarray(i); o = f0 / FPS; t = o + (np.floor(i / 2) / 12 if twos else i / FPS)
    if not twos: t = np.where(i >= 0, t + .035 * np.clip(1 - i / 14, 0, 1), t); return np.where(i >= 0, np.minimum(t, max(o + .035, f1 / FPS - .046)), t) # the shift melts away: no drawing is held at a cut
    return np.where(i >= 0, np.clip(t, o + .035, max(o + .035, f1 / FPS - .105)), t)
LIVELLO = {**dict.fromkeys('fermo attesa forte fiero solenne fianchi giunte dama signora parla1 parla2 parla3 parla4 parla5 cammina svelto marcia corsetta corsa lento bimbo seduto siede spavento porta esulta esulta2 timoroso'.split(), 1.), 'zoppo': .8, 'vecchio': .7, 'boxe': .7, 'freddo': .6, 'affanno': .5, 'ferito': .5, 'seduto2': .6} # clips in which nobody has a reason to look at the ground
_TESTA = {}
def testa_di(c):
    """how the person who was recorded carried the head: median pitch, yaw and lean on the chest, in degrees"""
    if c not in _TESTA:
        q = np.asarray(clip(c).q); G, _ = fk(q, np.zeros((len(q), 3)), np.zeros((NJ, 3))); h = qm(qc(G[:, I['chest']]), G[:, I['head']]); f, u = qr(h, V3(0, 0, 1)), qr(h, V3(0, 1, 0)); y = np.arctan2(f[:, 0], f[:, 2]); _TESTA[c] = tuple(float(np.median(np.degrees(x))) for x in (np.arcsin(np.clip(f[:, 1], -1, 1)), y, np.arcsin(np.clip(u[:, 0] * np.cos(y) - u[:, 2] * np.sin(y), -1, 1))))
    return _TESTA[c]
class Scene:
    def __init__(s, num, stage=None, seed=0):
        if stage is not None and not stage.made: stage.build(); stage.made = True
        s.num = num; s.t = 0.; s.roles = {}; s.lines = []; s.shots = []; s.cues = []; s.props = []; s.stage = s.casa = stage; s.set_ = None; s.floor = getattr(stage, 'floor', None); s.side = 1; s.cover_ = None; s.last = None; s.marks = {}; s.fx = []; s.music = []; s.beds = []; s.wind = (0, 0, 0); s.gust = .25; s.twos = False; s.fades = None
    def role(s, name, *a, **k): return Role(s, name, *a, **k)
    def su(s, st=None): s.set_ = st; return s # from now on the shots are taken in another place (None: back home)
    def luogo(s, x):
        """the place of a shot, built the first time somebody goes there"""
        st = x.get('set') or s.casa
        if s.stage is not st: s.stage = st; s.floor = getattr(st, 'floor', None)
        if st is not None and not st.made: st.build(); st.made = True; hasattr(st, 'prepare') and st.prepare(s)
    ritmo = 1. # how much of every pause survives in the cutting room
    def wait(s, d): s.t += d * (s.ritmo if d > .5 else 1); return s
    def mark(s, n): s.marks[n] = s.t; return s.t
    def fade(s, a, b, dur=1., t=None, col=(0, 0, 0)): t = s.t if t is None else t; s.fades = (s.fades or []) + [(t, a, col), (t + dur, b, col)]; return s
    def sfx(s, name, gain=1., t=None, dt=0., **k): s.cues.append(dict(t=(s.t if t is None else t) + dt, name=name, gain=gain, **k)); return s
    def bed(s, name, a=None, b=None, gain=1., **k):
        """a sound that lasts: from a to b (None: to the end of the scene); gain may be a list of (time, gain)"""
        s.beds.append(dict(name=name, a=s.t if a is None else a, b=b, gain=gain, **k)); return s
    def room(s, name, t=None):
        """from now on we are in this place, for the ear (the names are in tools/suono.py)"""
        s.rooms = getattr(s, 'rooms', []) + [(s.t if t is None else t, name)]; return s
    def score(s, name, t=None, **k): s.music.append(dict(name=name, t=s.t if t is None else t, **k)); return s
    def draw(s, fn, a=None, b=None): s.fx.append((a, b, fn)); return s
    def mute(s, who, t, dur, text, k=.8):
        """somebody's lips move, and the voice comes from elsewhere"""
        n = max(3, int(dur * 24)); s.lines.append(dict(id=f'm{who}{t:.2f}', who=who, text=text, t0=t, t1=t + dur, env=[abs(np.sin(i * .9)) * .6 * k + .25 for i in range(n)], gest=0, to=None, off=False, gain=0, mute=True)); return s
    def point(s, who):
        if isinstance(who, str): r = s.roles[who.split(':')[0]]; return r.pos + V3(0, r.b.height * .93, 0)
        if isinstance(who, Role): return who.pos + V3(0, who.b.height * .93, 0)
        return np.asarray(who, float) if len(who) == 3 else V3(who[0], 1.4, who[1])
    def say(s, id_, to=None, gap=.30, mood=None, gest=None, look=True, dt=0., k=1., over=False, who=None, off=False, react=True, also=()):
        """the line id_ is spoken now; time moves on to its end plus gap"""
        d = COPY[id_]; t = TIMES.get(id_); w = who or d['role']; dur = t['dur'] if t else guess(d['text']); n = max(2, int(dur * 24)); env = t['env'] if t else [abs(np.sin(i * .9)) * .6 + .3 if (i % 31) > 2 else .05 for i in range(n)]; t0 = s.t + dt; l = dict(id=id_, who=w, text=d['text'], t0=t0, t1=t0 + dur, env=env, gest=gest, to=to, off=off, gain=k, also=also); s.lines.append(l)
        if to is None and s.last and s.last != w and s.last in s.roles: to = s.last
        if s.cover_ and not off: s._auto(w, to, t0, dur)
        if w in s.roles and not off:
            r = s.roles[w]
            if mood: r.mood(mood, t=t0 - .15)
            if look and to is not None: r.look(to, t=t0 - .12)
            if look and react and isinstance(to, str) and to in s.roles: s.roles[to].look(w, t=t0 + .18)
        s.last = w
        if not over: s.t = t0 + dur + gap
        return l
    # ------------------------------------------------------------ cutting
    def cut(s, kind='mcu', who=None, to=None, t=None, dt=0., **k):
        t = (s.t if t is None else t) + dt
        if s.set_ is not None: k.setdefault('set', s.set_)
        while s.shots and 0 <= t - s.shots[-1]['t'] < .30: s.shots.pop() # nobody can read a shot of a few frames
        s.shots.append(dict(t=t, kind=kind, who=who, to=to, side=k.pop('side', s.side), **k)); return s
    def cover(s, *sizes, **k):
        """let the camera follow the dialogue: sizes used in turn for every new speaker"""
        s.cover_ = dict(sizes=sizes, i=0, who=None, k=k) if sizes else None; return s
    def _auto(s, w, to, t0, dur):
        c = s.cover_
        if w == c['who'] and s.shots and t0 - s.shots[-1]['t'] < 7: return
        kd = c['sizes'][c['i'] % len(c['sizes'])]; c['i'] += 1; c['who'] = w; o = to if to is not None else None
        if kd == 'ots' and not (isinstance(o, str) and o in s.roles): kd = 'mcu'
        s.cut(kd, w, o, t=t0 - .10, **c['k'])
        if dur > 5.2 and isinstance(o, str) and o in s.roles: s.cut('cu' if kd != 'cu' else 'mcu', o, w, t=t0 + dur * .55, **c['k']); s.cut('cu' if kd != 'cu' else 'mcu', w, o, t=t0 + dur * .55 + 1.5, **c['k'])
    # ------------------------------------------------------------ evaluation
    def times(s): # the list of shots, with an end each
        S = sorted(s.shots, key=lambda x: x['t']); S = [x for i, x in enumerate(S) if i + 1 == len(S) or S[i + 1]['t'] - x['t'] > 1 / 48]; r = []
        for i, x in enumerate(S): a = round(max(0, x['t']) * FPS); e = round((S[i + 1]['t'] if i + 1 < len(S) else s.t) * FPS); r.append({**x, 'f0': a if i else 0, 'f1': e, 'n': i})
        return [x for x in r if x['f1'] > x['f0']]
    def stacchi(s):
        """nobody is moved by hand in front of the camera: a change of place or of pose without a movement waits for the nearest cut"""
        s._ok = len(s.shots); S = s.times(); C = [(x['f0'] / FPS, x['f1'] / FPS) for x in S]; s.spostati = []
        for r in s.roles.values():
            B = sorted(r.base, key=lambda g: g['t'])
            for i, g in enumerate(B): # whoever changes place exactly at a cut is already there in its first frame
                c0 = next((c[0] for c in C if abs(c[0] - g['t']) < .045), None)
                if i and c0 is not None and g['k'] == 'fly' and 0 < g.get('fade', 0) < .13:
                    try: gap = np.linalg.norm(r._seg(B[i - 1], np.array([g['t']]))[1][0] - r._seg(g, np.array([g['t']]))[1][0])
                    except Exception: gap = 0
                    if gap > .25: g['fade'] = 0
            for i, g in enumerate(B):
                if i == 0 or not (g.get('fade') == 0 or g['k'] == 'fly' and g.get('fade', 1) < .1) or not r.on(g['t'] - .06): continue
                w = next((c for c in C if c[0] + .012 < g['t'] < c[1] - .012), None)
                if w is None: continue
                try: q0, p0 = r._seg(B[i - 1], np.array([g['t']])); q1, p1 = r._seg(g, np.array([g['t']]))
                except Exception: continue
                gap = np.linalg.norm(p0[0] - p1[0]) + .5 * (1 - abs(float((q0[0, 0] * q1[0, 0]).sum())))
                if gap < .07: continue
                if g['k'] == 'fly' and min(g['t'] - w[0], w[1] - g['t']) > .12: g['fade'] = .16; continue
                go_ = w[1] - g['t'] < max(.45 * (w[1] - w[0]), min(1., .8 * (w[1] - w[0]))) and w[1] - g['t'] <= g['t'] - w[0] + .6; new = w[1] if go_ else w[0] + .001; d = new - g['t']; s.spostati.append((r.name, round(g['t'], 2), round(new, 2), round(float(gap), 2)))
                if go_: [h.__setitem__('t', h['t'] + d) for h in B[i + 1:] if h['t'] < w[1]]
                g['t'] = new; g['fade'] = 0
    def evaluate(s, f0, f1, pad=20, only=None):
        """a gesture prepared for the next shot is not seen in the last frames of this one"""
        if getattr(s, '_ok', None) != len(s.shots): s.stacchi()
        x_ = next((x for x in s.times() if x['f0'] <= f0 < x['f1']), None); x_ and s.luogo(x_); tc = f1 / FPS; K = ('reach_', 'over', 'gaze', 'moods', 'hand', 'leans', 'heads'); old = []; when = lambda g: g['t'] if isinstance(g, dict) else g[0]
        for r in s.roles.values():
            if any(abs(g['t'] - tc) < .035 and g.get('fade', 1) < .03 for g in r.base):
                for k in K: L = getattr(r, k); old.append((r, k, L)); setattr(r, k, [g for g in L if not tc - .36 < when(g) < tc - 1e-6])
        try: return s._evaluate(f0, f1, pad, only)
        finally: [setattr(r, k, L) for r, k, L in old]
    def _evaluate(s, f0, f1, pad=20, only=None):
        tt = np.arange(f0 - pad, f1 + pad) / FPS; ev = {}; cut = slice(pad, len(tt) - pad); tm = (f0 + f1) / 2 / FPS
        for n, r in s.roles.items():
            if not (r.on(f0 / FPS) or r.on(f1 / FPS) or any(f0 / FPS <= a <= f1 / FPS for a, _ in r.on_)): continue
            T = clock(f0, f1, np.arange(-pad, f1 - f0 + pad), r.twos and s.twos); lb = max([b['t'] + b['fade'] for b in r.base if tt[0] < b['t'] <= f0 / FPS + .035 and b['fade'] < .06], default=-1e9); T = np.maximum(T, min(lb, f0 / FPS + .035)); r._cut_ = f0 / FPS; q, p, G, X = r.play(T); ev[n] = dict(r=r, q=q, p=p, G=G, X=X, a=cast(r.costume_at(f0 / FPS + .02)), tt=tt, tq=T)
        for n, e in ev.items(): s._porta(e, ev)
        for n, e in ev.items(): b = e['r'].b; e['eye'] = e['X'][:, I['head']] + qr(e['G'][:, I['head']], V3(0, .040, .085) * b.height / 1.75); e['fw'] = qr(e['G'][:, I['head']], V3(0, 0, 1))
        for n, e in ev.items(): s._gaze(e, ev, e['tq'])
        for n, e in ev.items(): s._reach(e, ev, e['tq'])
        for n, e in ev.items(): s._collo(e, pad, f1 - f0)
        for n, e in ev.items():
            r = e['r']; u, bl, fg = s._face(r, tt); pl = e['a'].plan(e['q'], e['p'], u, e['gz'], bl, fg); [stira(e['a'].b, pl['M'], tt, *q) for q in getattr(r, 'gomma', ())]; e['pl'] = {k: (v[cut] if isinstance(v, np.ndarray) and len(v) == len(tt) else {a: b[cut] for a, b in v.items()} if isinstance(v, dict) else v) for k, v in pl.items()}
            for k in ('q', 'p', 'G', 'X', 'eye', 'fw', 'gz'): e[k] = e[k][cut]
            e['G'], e['X'] = e['pl']['G'], e['pl']['X']; e['eye'] = e['X'][:, I['head']] + qr(e['G'][:, I['head']], V3(0, .040, .085) * r.b.height / 1.75); e['tt'] = e['tq'][cut]
        return ev
    def _porta(s, e, ev):
        """who is carried goes where the one who carries goes, step by step, and turns with them"""
        for t0, w, j, o, dy in getattr(e['r'], 'attacchi', ()):
            if w is None: continue # put down
            tq = e['tq']; nx = min([a[0] for a in e['r'].attacchi if a[0] > t0 + 1e-6] or [1e9]); m = (tq >= t0 - 1e-6) & (tq < nx - 1e-6)
            if w not in ev or not m.any(): continue
            L = ev[w]; yw = lambda G: (lambda f: np.unwrap(np.arctan2(f[:, 0], f[:, 2])))(qr(G[:, I['hips']], V3(0, 0, 1))); yl = yw(L['G']); k = np.hanning(15); k /= k.sum(); yl = np.convolve(np.pad(yl, 7, 'edge'), k, 'valid'); ym = yw(e['G'])[m]; a = yl + np.radians(dy) - np.arctan2(np.sin(ym).mean(), np.cos(ym).mean()); Q = np.stack([np.cos(a / 2), 0 * a, np.sin(a / 2), 0 * a], 1); Y = np.stack([np.cos(yl / 2), 0 * yl, np.sin(yl / 2), 0 * yl], 1)
            P = L['X'][:, I[j]] + qr(Y, np.asarray(o(tq), float) if callable(o) else V3(*o)); h0 = e['X'][:, I['hips']].copy(); X = P[:, None] + qr(Q[:, None], e['X'] - h0[:, None]); G = qm(np.repeat(Q[:, None], e['G'].shape[1], 1), e['G']); q0 = qm(Q, e['q'][:, 0]); d = P + qr(Q, e['p'] - h0); e['X'] = np.where(m[:, None, None], X, e['X']); e['G'] = np.where(m[:, None, None], G, e['G']); e['q'] = e['q'].copy(); e['q'][:, 0] = np.where(m[:, None], q0, e['q'][:, 0]); e['p'] = np.where(m[:, None], d, e['p'])
    def _target(s, w, e, ev, tt):
        if w is None: return None
        if callable(w): return np.asarray(w(tt), float)
        if isinstance(w, str):
            n, _, part = w.partition(':')
            if n in ev:
                o = ev[n]
                if part in I: return o['X'][:, I[part]]
                return o['eye']
            if n in ('cam', 'avanti'): return 'cam'
            return np.tile(s.point(n), (len(tt), 1)) if n in s.roles else None
        w = np.asarray(w, float); w = w if len(w) == 3 else V3(w[0], 1.4, w[1]); return np.tile(w, (len(tt), 1))
    def _collo(s, e, pad, N):
        """a head has weight, and an ear that keeps it level: it does not take the jolts of the trunk, it lags and smooths them. Then the neck, once more, within what a neck can do"""
        G, _ = fk(e['q'], e['p'], e['r'].b.off); H = G[:, I['head']].copy(); H[1:] *= np.cumprod(np.where((H[1:] * H[:-1]).sum(1) < 0, -1., 1.))[:, None]; tq = e['tq']; f0 = pad; f1 = pad + N; a = [0] + [i for i in range(1, f1) if np.linalg.norm(e['p'][i] - e['p'][i - 1]) > .30 or any(g['fade'] < .03 and tq[i - 1] < g['t'] - 1e-6 <= tq[i] for g in e['r'].base)] + [f1]; out = H.copy()
        def liscia(z, sg):
            k = int(3 * sg) + 1; w = np.exp(-.5 * (np.arange(-k, k + 1) / sg) ** 2); w /= w.sum(); y = np.pad(z, ((k, k), (0, 0)), mode='edge'); o = np.stack([np.convolve(y[:, c], w, 'valid') for c in range(4)], 1); return o / np.linalg.norm(o, axis=1, keepdims=True)
        for i, j in zip(a[:-1], a[1:]):
            if j - i < 4: continue
            z = H[i:j]; v = np.degrees(2 * np.arccos(np.clip(np.abs((z[1:] * z[:-1]).sum(1)), 0, 1))) * FPS; v = np.r_[v[:1], np.maximum(v[1:], v[:-1]), v[-1:]]; v = np.max(np.stack([np.pad(v, 4, mode='edge')[k:k + len(v)] for k in range(9)]), 0); w = np.convolve(np.pad(st((v - 170) / 260), 3, mode='edge'), np.ones(7) / 7, 'valid')[:, None]; a1, a2 = liscia(z, 1.1), liscia(z, 2.9); o = a1 * (1 - w) + a2 * w; out[i:j] = o / np.linalg.norm(o, axis=1, keepdims=True)
        d = qm(out, qc(H)); d = d * np.where(d[:, :1] < 0, -1, 1); half = d + np.array([1., 0, 0, 0]); half /= np.linalg.norm(half, axis=1, keepdims=True); G[:, I['neck']] = qm(half, G[:, I['neck']]); G[:, I['head']] = out; s._limiti(G); e['q'] = tolocal(G); e['G'], e['X'] = fk(e['q'], e['p'], e['r'].b.off)
    def _livello(s, r, G, gc, y0, p0, tt):
        """who was recorded had a head of his own: bowed by forty degrees in one take, turned in another. That is his, not our character's: standing people carry the head level, and only what moves is kept.
        -> yaw and pitch (in the chest) a glance starts from; the same for whoever looks at nothing; the lean to take away; how much of all this"""
        n = len(tt); w, mp, my, mr = (np.zeros(n) for _ in range(4)); B = sorted(r.base, key=lambda g: g['t'])
        for i, g in enumerate(B):
            if g['t'] > tt[-1] or (i + 1 < len(B) and B[i + 1]['t'] + B[i + 1]['fade'] < tt[0]): continue
            c = str(g.get('c', 'fermo')); a, b_, d = testa_di(c); k = ramp(tt, g['t'], g['fade']) if g['fade'] else (tt >= g['t']).astype(float); k = k if g['t'] > -1e8 else 1 + 0 * tt; v = LIVELLO.get(c.rstrip('~'), 0.); w, mp, my, mr = (o * (1 - k) + q * k for o, q in ((w, v), (mp, a), (my, b_), (mr, d)))
        molle = lambda x, L: L * np.tanh(x / L); cf, cu = qr(gc, V3(0, 0, 1)), qr(gc, V3(0, 1, 0)); ci = np.degrees(np.arcsin(np.clip(cf[:, 1], -1, 1))); u = qr(qc(gc), qr(G[:, I['head']], V3(0, 1, 0))); r0 = np.degrees(np.arcsin(np.clip(u[:, 0] * np.cos(y0) - u[:, 2] * np.sin(y0), -1, 1))); up = st((cu[:, 1] - .52) / .26)
        e = np.radians(np.clip(-4 + .35 * np.minimum(0, ci + 9), -24, 0) + molle(np.degrees(p0) - mp, 8.)); f = np.arctan2(cf[:, 0], cf[:, 2]) + np.radians(molle(np.degrees(y0) - my, 10.) + .15 * my); v = qr(qc(gc), np.stack([np.sin(f) * np.cos(e), np.sin(e), np.cos(f) * np.cos(e)], 1)); yn, pn = np.arctan2(v[:, 0], v[:, 2]), np.arcsin(np.clip(v[:, 1], -1, 1)); w = w * up; mix = lambda a, b, k: a * (1 - k) + b * k
        return mix(y0, yn, up), mix(p0, pn, up), mix(y0, yn, w), mix(p0, pn, w), (r0 - molle(r0 - mr, 5.)) * .85 * up, w
    def _limiti(s, G):
        """how far a neck goes: free up to the knee of the curve, then softer and softer, never beyond the last figure"""
        def molle(x, a, L): z = np.abs(x); return np.where(z <= a, x, np.sign(x) * (a + (L - a) * (1 - np.exp(-(z - a) / (L - a)))))
        gc = G[:, I['chest']]; rel = qm(qc(gc), G[:, I['head']]); f, u = qr(rel, V3(0, 0, 1)), qr(rel, V3(0, 1, 0)); y = np.degrees(np.arctan2(f[:, 0], f[:, 2])); p = np.degrees(np.arcsin(np.clip(f[:, 1], -1, 1))); c, n = np.cos(np.radians(y)), np.sin(np.radians(y)); l = -np.degrees(np.arcsin(np.clip(u[:, 0] * c - u[:, 2] * n, -1, 1)))
        y1, p1, l1 = molle(y, 52, 70), np.where(p < 0, molle(p, 38, 54), molle(p, 34, 48)), molle(l, 21, 34); m = (np.abs(y1 - y) + np.abs(p1 - p) + np.abs(l1 - l)) > .05
        if not m.any(): return
        new = qm(qa((0, 1, 0), y1), qm(qa((1, 0, 0), -p1), qa((0, 0, 1), l1))); d = qm(new, qc(rel)); d = d * np.where(d[:, :1] < 0, -1, 1); half = d + np.array([1., 0, 0, 0]); half /= np.linalg.norm(half, axis=1, keepdims=True); G[m, I['neck']] = qm(gc, qm(half, qm(qc(gc), G[:, I['neck']])))[m]; G[m, I['head']] = qm(gc, new)[m]
    def _gaze(s, e, ev, tt):
        r = e['r']; G, X, b = e['G'], e['X'], r.b; eye = e['eye']; gc = G[:, I['chest']]; f0 = qr(qc(gc), qr(G[:, I['head']], V3(0, 0, 1))); y0, p0 = np.arctan2(f0[:, 0], f0[:, 2]), np.arcsin(np.clip(f0[:, 1], -1, 1)); Y, P_ = y0.copy(), p0.copy(); yb, pb, yz, pz, dr, wl = s._livello(r, G, gc, y0, p0, tt); Y, P_ = yz.copy(), pz.copy(); wr = wl.copy(); gz = eye + qr(G[:, I['head']], V3(0, -.02, 1)) * 4; TB = np.zeros(len(tt)); arco = np.zeros(len(tt)); E = sorted(r.gaze, key=lambda x: x[0]); E = [x for i, x in enumerate(E) if x[0] <= tt[-1] and not (i + 1 < len(E) and E[i + 1][0] + 2.5 < tt[0])]; first = True
        for t, w, hd, dt in E:
            tg = s._target(w, e, ev, tt); ke = ramp(tt, t, .09); i0 = int(np.clip(np.searchsorted(tt, t), 0, len(tt) - 1))
            def passo(ty, tp): # the further it has to go, the longer it takes; the head dips a little on its way, and the shoulders come after it
                dA = np.degrees(np.hypot(ty[i0] - Y[i0], tp[i0] - P_[i0])); T_ = max(dt + .12, .20 + .0050 * dA); k = ramp(tt, t + .04, T_); return k, ramp(tt, t + .10, T_ + .28), np.sin(np.pi * k) * min(5., .075 * abs(np.degrees(ty[i0] - Y[i0])))
            if isinstance(tg, str) or tg is None: k, kb, a_ = passo(yz, pz); TB = TB * (1 - kb); arco += a_; wr = wr * (1 - k) + wl * k; ty, tp, g2 = yz, pz, eye + qr(G[:, I['head']], V3(0, -.02, 1)) * 4; Y = Y * (1 - k) + ty * k; P_ = P_ * (1 - k) + tp * k; gz = gz * (1 - ke[:, None]) + g2 * ke[:, None]; continue
            v = qr(qc(gc), nz(tg - eye)); ty = np.arctan2(v[:, 0], v[:, 2]); tp = np.arcsin(np.clip(v[:, 1], -1, 1)); wy = st((2.95 - np.abs(ty)) / 1.0); wz = st((np.hypot(v[:, 0], v[:, 2]) - .12) / .5); ty = np.clip(ty, -1.25, 1.25) * wy * wz; tp = tp * np.maximum(wy, 1 - wz); tp = np.clip(tp, -.75, .6); dg = np.degrees(ty); bt = np.sign(dg) * np.clip(np.abs(dg) - 16, 0, 56) * .30 * min(1., hd / .6); ty = yb + (ty - yb) * hd; tp = pb + (tp - pb) * min(1., hd * 1.05); k, kb, a_ = passo(ty, tp); wr = wr * (1 - k) + k; TB = TB * (1 - kb) + bt * kb; arco += a_; Y = Y * (1 - k) + ty * k; P_ = P_ * (1 - k) + tp * k; gz = gz * (1 - ke[:, None]) + tg * ke[:, None]
        nx = np.zeros(len(tt)); ny = np.zeros(len(tt)); nz_ = np.zeros(len(tt))
        nz_ += dr * wr
        for t, ax, k, n, dt in r.heads:
            u = (tt - t) / dt; m = (u > 0) & (u < n)
            if ax == 'z': nz_ += k * st((tt - t) / .3) * st((t + dt - tt) / .35)
            else: w = np.where(m, np.sin(np.clip(u, 0, n) * 2 * np.pi - (np.pi / 2 if ax == 'x' else 0)) + (1 if ax == 'x' else 0), 0) * k * (.5 if ax == 'x' else 1); nx, ny = (nx + w, ny) if ax == 'x' else (nx, ny + w)
        for l in s.lines: # the head marks the stresses of what it says
            if (l['who'] == r.name or r.name in l.get('also', ())) and l['t1'] > tt[0] and l['t0'] < tt[-1]: env = np.asarray(l['env'], float); e_ = np.interp(tt, l['t0'] + np.arange(len(env)) / 24, env, 0, 0); frase = smooth(e_[:, None], 19)[:, 0]; e_ = frase * .62 + .22 * np.clip(smooth(e_[:, None], 7)[:, 0] - frase, 0, 1); rr = np.random.default_rng(hash_(l['id'])); on = st((tt - l['t0']) / .2) * st((l['t1'] - tt) / .2); nx += e_ * 5.5 * (1 if r.talk[1] > .1 else .35); ny += on * np.sin(tt * rr.uniform(1.6, 2.6) + rr.uniform(0, 6)) * 2.2 * (r.talk[1] > .1); nz_ += on * np.sin(tt * rr.uniform(1., 1.9) + rr.uniform(0, 6)) * 1.8 * (r.talk[1] > .1)
        upr = st((qr(gc, V3(0, 1, 0))[:, 1] - .62) / .22); TB = TB * upr
        if np.abs(TB).max() > .3 and not r.fermo_busto: # the trunk follows the head: low, mid, chest, and everything that hangs from it
            G = G.copy()
            for j, w_ in [('low', .35), ('mid', .70)] + [(j, 1.) for j in ('chest', 'neck', 'head') + tuple(a + S for S in 'LR' for a in ('clav', 'arm', 'fore', 'hand'))]: G[:, I[j]] = qm(qa((0, 1, 0), TB * w_), G[:, I[j]])
            gc = G[:, I['chest']]; Y = Y - np.radians(TB)
        dY, dP = np.degrees(Y - y0) + ny, np.degrees(P_ - p0) - nx - arco; yy0 = qa((0, 1, 0), np.degrees(y0)); half = qm(qm(yy0, qa((1, 0, 0), -dP * .4)), qc(yy0)); full = qm(qm(yy0, qa((1, 0, 0), -dP)), qc(yy0)); R1 = qm(qa((0, 1, 0), dY * .42), half); R2 = qm(qa((0, 1, 0), dY), full); rl = qa((0, 0, 1), nz_); G = G.copy()
        G[:, I['neck']] = qm(gc, qm(R1, qm(qc(gc), G[:, I['neck']]))); G[:, I['head']] = qm(gc, qm(R2, qm(qc(gc), qm(G[:, I['head']], rl)))); s._limiti(G); e['q'] = tolocal(G); e['G'], e['X'] = fk(e['q'], e['p'], b.off)
        rg = np.random.default_rng(hash_(r.name)); k = np.floor(tt * 1.7 + rg.uniform(0, 1)).astype(int); js = np.array([np.random.default_rng((abs(int(a)) + 17) * 131 + hash_(r.name) % 1000).normal(0, 1, 3) for a in k]); d = np.linalg.norm(gz - eye, axis=1, keepdims=True); e['gz'] = gz + js * d * .010
    def _reach(s, e, ev, tt):
        """hands really arrive: if arm and trunk are not enough, whoever reaches stands a little closer for the whole shot"""
        if not e['r'].reach_: return s._reach1(e, ev, tt)
        keep = {k: e[k].copy() for k in ('q', 'p', 'G', 'X', 'eye')}; e['prese'] = []; s._reach1(e, ev, tt, .45); c = slice(20, len(tt) - 20); R = []; tm = tt[len(tt) // 2]; B = [g for g in e['r'].base if g['t'] <= tm]; n = str(max(B, key=lambda g: g['t']).get('c', '')) if B else ''; lim = .16 if any(w in n for w in ('sedut', 'terra', 'trono', 'sdraiat', 'gomito', 'fianco')) else .50
        for S, g, tg, k, d in e['prese']:
            m = (np.broadcast_to(k, d.shape) > .985); m = m[c] if len(d) > 41 else m
            if m.sum() < 3 or (getattr(s, 'saldo', 0) and isinstance(g['p'], tuple) and str(g['p'][0]).partition(':')[0] == e['r'].name): continue # a point of one's own body comes along: no use walking to it
            h = e['H_'][S] if 'H_' in e else None; D = d[c] if len(d) > 41 else d; w = float(np.median(D[m]))
            if .022 < w < .95: G, X = fk(e['q'], e['p'], e['r'].b.off); v = (tg - X[:, I['hand' + S]])[c] if len(d) > 41 else tg - X[:, I['hand' + S]]; v = np.median(v[m], axis=0) * [1, 0, 1]; L = np.linalg.norm(v); L > .015 and R.append(v * (1 + .05 / L))
        v = np.mean(R, axis=0) if R else V3(0, 0, 0); L = np.linalg.norm(v); v = v * min(1., lim / max(L, 1e-6)); [e.__setitem__(k, keep[k] + (v if k in ('p', 'X', 'eye') else 0)) for k in keep]; e['prese'] = []; e['accosta'] = v; s._reach1(e, ev, tt)
    def _reach1(s, e, ev, tt, tk=1.):
        r = e['r']; b = r.b; done = False
        G, X = fk(e['q'], e['p'], b.off); T0 = tt[min(20, len(tt) - 1)]; nuovo = any(q.get('fade', 1) < .03 and abs(q['t'] - T0) < .085 and q['k'] == 'do' for q in r.base) # put somewhere else at this cut: what the hands held before it stays before it
        for g in sorted(r.reach_, key=lambda x: x['t']):
            if g['t'] > tt[-1] or (g['dur'] is not None and g['t'] + g['dur'] + 1 < tt[0]): continue
            if nuovo and g['dur'] is not None and g['t'] < T0 - .1 and g['t'] + g['dur'] <= T0 + .085: continue
            fi = g['fade'] if g['t'] <= tt[min(20, len(tt) - 1)] + .06 else max(g['fade'], .18); k = kb = ramp(tt, g['t'], fi) # nothing snaps in front of the camera: hands take a fifth of a second, the trunk a little longer
            if g['dur'] is not None: ou = max(g.get('out', g['fade']), .24); k = k * (1 - ramp(tt, g['t'] + g['dur'], ou)); kb = kb * (1 - ramp(tt, g['t'] + g['dur'], ou + .14))
            p = g['p']; off = 0
            if isinstance(p, tuple) and isinstance(p[0], str): p, off = p[0], V3(*p[1])
            if isinstance(p, str) and np.ndim(off) and p.partition(':')[0] not in ev: continue # nobody there any more
            tg = s._target(p, e, ev, tt)
            if tg is None: continue
            if isinstance(p, str) and np.ndim(off): n, _, part = p.partition(':'); o = ev[n]; tg = tg + qr(o['G'][:, I[part] if part in I else I['head']], off)
            S = g['S']; hq = None
            if g['point'] is not None:
                x = 1 if S == 'L' else -1; f = nz(np.asarray(g['point'], float)); pl = np.asarray(g['palm'] if g['palm'] is not None else (0, -1, 0), float); pl = nz(pl - f * (f @ pl)); hq = matq(np.stack([f, pl, np.cross(f, pl)], 1) @ np.stack([[x, 0, 0], [0, -1, 0], np.cross([x, 0, 0], [0, -1, 0])], 1).T); hq = np.tile(hq, (len(tt), 1))
                if g.get('rel'): n, _, part = (g['rel'] if isinstance(g['rel'], str) else p).partition(':'); hq = qm(ev[n]['G'][:, I[part if part in I else 'head']], hq)
            pole = None if g['pole'] is None else qr(G[:, I['chest']], np.asarray(g['pole'], float) * [1 if S == 'L' else -1, 1, 1]); G, X = tendi(G, X, e['p'], b.off, S, tg, kb, tuple(v_ * tk for v_ in (14, 11, 9, 20))); G, X = ik2(G, X, b.off, (f'arm{S}', f'fore{S}', f'hand{S}'), tg, pole, hq, k); done = True; e.setdefault('prese', []).append((S, g, tg, k, np.linalg.norm(X[:, I[f'hand{S}']] - tg, axis=1)))
        if not done: G, X = fk(e['q'], e['p'], b.off)
        G, X = ginocchia(G, X, b.off); done = True
        for S, x in (('L', 1.), ('R', -1.)): # no wrist folds beyond what a wrist can do
            f = X[:, I['hand' + S]] - X[:, I['fore' + S]]; f = f / np.maximum(1e-9, np.linalg.norm(f, axis=1))[:, None]; h = qr(G[:, I['hand' + S]], V3(x, 0, 0)); a = np.arccos(np.clip((f * h).sum(1), -1, 1)); lim = np.radians(62); ov = np.where(a > lim, a - lim - np.radians(14) * np.tanh((a - lim) / np.radians(14)), 0)
            if ov.max() > .02: ax = np.cross(h, f); n = np.linalg.norm(ax, axis=1); ax = np.where(n[:, None] < 1e-4, V3(0, 1, 0), ax / np.maximum(1e-9, n)[:, None]); G = G.copy(); G[:, I['hand' + S]] = qm(np.concatenate([np.cos(ov / 2)[:, None], np.sin(ov / 2)[:, None] * ax], 1), G[:, I['hand' + S]]); done = True
        if done: e['q'] = tolocal(G)
    def _face(s, r, tt):
        u = {}; one = np.ones(len(tt)); M_ = sorted(r.moods, key=lambda x: x[0]) or [(-1e9, 'calmo', 1., .1)]
        for t, n, k, f in M_:
            w = ramp(tt, t, f); d = MOOD[n] if isinstance(n, str) else n
            for a in set(u) | set(d): u[a] = u.get(a, 0 * one) * (1 - w) + d.get(a, 0) * k * w
        for l in s.lines:
            if (l['who'] == r.name or r.name in l.get('also', ())) and not l['off'] and l['t1'] > tt[0] and l['t0'] < tt[-1]:
                m = mouth(l, tt); e = m.pop('InnerE'); on = (e > .02).astype(float); on = smooth(on[:, None], 1)[:, 0]
                for a in ('JawDrop', 'lowerLipUp', 'UpperLipUp', 'lowerLipDown'):
                    if a in u: u[a] = u[a] * (1 - .75 * on)
                for a, v in m.items(): u[a] = u.get(a, 0 * one) + v * getattr(r, 'jaw', 1.)
                sm = smooth(e[:, None], 4)[:, 0]; u['LeftOuterBrowUp'] = u.get('LeftOuterBrowUp', 0 * one) + sm * .22; u['RightOuterBrowUp'] = u.get('RightOuterBrowUp', 0 * one) + sm * .22; u['LeftInnerBrowUp'] = u.get('LeftInnerBrowUp', 0 * one) + sm * .18; u['RightInnerBrowUp'] = u.get('RightInnerBrowUp', 0 * one) + sm * .18
        bl = np.zeros(len(tt)); rg = np.random.default_rng(hash_(r.name) + 5); t = rg.uniform(0, 3); B = []
        while t < tt[-1] + 1: B.append((t, .17)); t += rg.uniform(1.9, 5.2) if rg.random() > .12 else .34
        if getattr(r, 'noblink', False): B = []
        B += [(a, .15) for a, *_ in r.gaze if rg.random() < .45]
        for a, d in B: x = (tt - a) / d; bl = np.maximum(bl, np.where((x > 0) & (x < 1), np.minimum(1, np.minimum(x * 4, (1 - x) * 2.2)), 0))
        for x in r.blinks: a, d = x[0], x[1]; bl = np.maximum(bl, st((tt - a) / .12) * st((a + d - tt) / .16))
        if getattr(r, 'wink', None): a, b_, S = (*r.wink, 'Right')[:3]; k_ = f'{S}UpperLidClosed'; u[k_] = np.maximum(u.get(k_, 0 * one), 1.12 * st((tt - a) / .1 + 1) * st((b_ - tt) / .2)) # one eye stays shut
        H = sorted(r.hand, key=lambda x: x[0]); cur = ['molle', 'molle']; ts = [(-1e9, .1), (-1e9, .1)]; prev = ['molle', 'molle']
        for t, L, R, f in H:
            for i, v in enumerate((L, R)):
                if v and t <= tt[-1]:
                    if t + f < tt[0]: cur[i] = prev[i] = v; ts[i] = (-1e9, .1)
                    else: prev[i], cur[i], ts[i] = cur[i], v, (t, f)
        return u, bl, fingers(*[(prev[i], cur[i], ramp(tt, *ts[i])) for i in (0, 1)])

# ================================================================ frames
from .camera import shot as aim
class Ctx:
    """what a set or a prop sees while a frame is drawn"""
    def __init__(s, **k): s.__dict__.update(k)
    def on(s, n): return n in s.ev and s.ev[n]['r'].on(s.t) # really there now, not only somewhere in this shot
    def hand(s, n, S='R'): # the 3x4 matrix of a fist: z along the handle, y away from the palm
        e = s.ev[n]; return grip(e['a'].b, e['pl']['M'][s.i], S)
_gr = {}
def grip(b, M, S):
    k = (id(b), S)
    if k not in _gr:
        h = lambda n: b.h[BN[f'{n}.{S}']]; k_ = nz(h('finger3-1') - h('wrist')); ac = nz(h('finger2-1') - h('finger5-1')); pn = nz(np.cross(k_, ac)); pn = pn if pn[1] < 0 else -pn; pc = (h('finger3-1') + h('wrist')) / 2 + (h('finger3-1') - h('wrist')) * .30 + pn * .034 * b.height / 1.75; z = nz(ac - pn * (ac @ pn)); y = -pn; x = np.cross(y, z); X = np.eye(4); X[:3, :3] = np.stack([x, y, z], 1); X[:3, 3] = pc; _gr[k] = X
    m = np.eye(4); m[:3] = M[BN[f'wrist.{S}']]; return m @ _gr[k]
def stira(b, M, tt, S, to, k, sag=.10):
    """Mister Fantastic: past the elbow the arm goes on for metres, the hand where he wants it. to: f(tt) -> n x 3; k: f(tt) -> 0..1. Changes M in place"""
    k = np.asarray(k(tt), float).reshape(-1, 1)
    if k.max() <= 0: return
    w = BN[f'wrist.{S}']; ch = [i for i in range(NB) if _sotto(i, w)]; h = b.h[w]; P = np.asarray(to(tt), float).reshape(-1, 3); W = M[:, w, :, :3] @ h + M[:, w, :, 3]; D = (P - W) * k; L_ = np.linalg.norm(D, axis=1)[:, None]; up = np.array([0, 1., 0]); u = np.arange(len(ch))
    for n, q in ((f'upperarm02.{S}', .06), (f'lowerarm01.{S}', .34), (f'lowerarm02.{S}', .70)): M[:, BN[n], :, 3] += D * q - up * np.sin(np.pi * q) * L_ * sag
    M[:, ch, :, 3] += D[None]
def _sotto(i, w):
    from .body import BP
    while i >= 0 and i != w: j = int(BP[i]); i = j if j != i else -1
    return i == w
def bone(e, i, name): m = np.eye(4); m[:3] = e['pl']['M'][i][BN[name]]; return m
def TR(x=0, y=0, z=0, r=None, s=1.):
    m = np.eye(4); m[:3, :3] = (np.eye(3) if r is None else qmat(np.asarray(r, float))) * s; m[:3, 3] = (x, y, z); return m
def fuori(sc, x, ev):
    """nobody dresses who is not in the picture: whoever is out of it, shadow included, leaves the shot"""
    if 'cam_' not in x or x.get('tutti'): return
    eye, at, fov = x['cam_']; N = len(eye); ii = np.unique(np.linspace(0, N - 1, min(N, 13)).astype(int)); E_, d = eye[ii], nz(at[ii] - eye[ii]); tn = np.tan(np.radians(np.asarray(fov)[ii]) / 2) * 1.147 * 1.32; keep = {str(x.get(k)).split(':')[0] for k in ('who', 'to')}
    so = getattr(sc.stage, 'sole', None); so = so(x['f0'] / 24) if callable(so) else so; so = None if so is None else np.asarray(so, float)
    def sees(P_, R): v = P_ - E_; z = (v * d).sum(1); lat = np.linalg.norm(v - z[:, None] * d, axis=1); return bool(((z > -R) & (lat - R * np.sqrt(1 + tn * tn) < np.maximum(z, 0) * tn)).any())
    for n in list(ev):
        e = ev[n]; b = e['a'].b; h = b.height; X = e['X'][ii]
        if n in keep or sees(X[:, I['hips']] + [0, .05 * h, 0], .62 * h + (1.3 if getattr(e['a'], 'wings', None) or 'ali' in e['a'].role else .25)): continue
        if so is not None and so[1] > .05: g = X[:, [I['toeL'], I['toeR']]].mean(1); L = h * np.linalg.norm(so[[0, 2]]) / so[1]; s_ = -nz(so * [1, 0, 1]) * min(L, 6.) / 2; near = np.linalg.norm(g - E_, axis=1).min() < 22
        else: near = False
        if near and sees(g + s_, min(L, 6.) / 2 + .35): continue
        del ev[n]
def sopra_la_schiena(a, M, Xs, gap=.016):
    """a cloak never lets the back it lies on come through, however it bends: what the torso has passed is put outside it again"""
    over = [i for i, s in enumerate(a.sheets) if getattr(s, 'over', False) and getattr(s, 'host', None) is None]
    if not over: return Xs
    from scipy.spatial import cKDTree
    k = a.b.height / 1.75; y0, y1 = a.b.h[BN['spine04']][1] - .10 * k, a.b.h[BN['neck01']][1] + .02 * k
    sel = [(pt, (np.abs(pt.m.P[:, 0]) < .21 * k) & (pt.m.P[:, 1] > y0) & (pt.m.P[:, 1] < y1) & (pt.m.P[:, 2] < .02 * k)) for pt, *_ in a.parts]; sel = [(pt, ok) for pt, ok in sel if ok.sum() > 8]
    if not sel: return Xs
    for t in range(len(M)):
        D = [(pt.pose(M[t]), ok) for pt, ok in sel]; P = np.concatenate([d.P[ok] for d, ok in D]); N = np.concatenate([d.N[ok] for d, ok in D]); T = cKDTree(P)
        for i in over:
            s = a.sheets[i]; X = Xs[i][t]; d, j = T.query(X, k=1); e = ((X - P[j]) * N[j]).sum(1); f = np.where((d < .075) & (e > -.07) & (s.w > 0), np.maximum(0, gap - e), 0).reshape(s.nu, s.nv); f[1:-1] = np.maximum(f[1:-1], (f[:-2] + f[2:]) * .4); f[:, 1:-1] = np.maximum(f[:, 1:-1], (f[:, :-2] + f[:, 2:]) * .4); Xs[i][t] = (X + N[j] * f.reshape(-1)[:, None]).astype(Xs[i].dtype)
    return Xs
def simulate(sc, x, ev, warm=26):
    """every cloth of every one on stage for a whole shot"""
    out = {}; fuori(sc, x, ev)
    for n, e in ev.items():
        a = e['a']; r = e['r']
        if not getattr(a, 'sheets', None): continue
        M = e['pl']['M']; T_ = len(M); w = sc.wind if not callable(sc.wind) else sc.wind(x['f0'] / 24); Xs = []
        fl = getattr(sc, 'clothfloor', None)
        for s in a.sheets: Xs.append(s.run(a.b, M, wind=w, gust=getattr(r, 'gust', sc.gust), floor=float(e['X'][:, [I['toeL'], I['toeR']], 1].min()) - .03 if fl is None else fl, warm=warm)[-T_:])
        Xs = layers(a.sheets, Xs); out[n] = sopra_la_schiena(a, M, Xs)
    return out
def frame(sc, x, ev, cl, cam, i, pg):
    f = x['f0'] + i; x['cam_'] = cam; pg.begin(); eye, at, fov, roll, sh = (c[i] for c in cam); pg.camera(eye, at, float(fov), roll=float(roll), shift=sh, near=x.get('near', .06)); C = Ctx(pg=pg, t=max(f / 24, x['f0'] / 24 + .022), f=f, i=i, ev=ev, sc=sc, x=x, eye=eye, at=at, tt=float(clock(x['f0'], x['f1'], i)), u=i / max(1, x['f1'] - x['f0'] - 1)); hide = x.get('hide', ()); pg.fig = 128
    al = getattr(sc.stage, 'ali', None) or {}
    for n, e in ev.items():
        r = e['r']
        if n in hide or not r.on(C.t): continue
        o = pg.newid(); C.oid = o; e['oid'] = o
        if n in al and hasattr(e['a'], 'wingk'): e['a'].wingk, e['a'].flap = al[n](C.t) # the wings open before they are drawn, not after
        if not x.get('noact'):
            e['a'].ink(pg, e['pl'], i, oid=o, eyemat=r.eyemat)
            if n in cl:
                for s, X in zip(e['a'].sheets, cl[n]): s.draw(pg, X[i], o)
        for fn in r.fx: fn(C, n, e)
    pg.fig = 0; sty, sk = sc.stage.dress(C)
    for a, b, fn in sc.fx:
        if (a is None or C.t >= a - 1e-6) and (b is None or C.t < b): fn(C)
    fl_ = getattr(sc.stage, 'fill', 0) * x.get('fill', 1.); lu_ = x.get('luce', 0.)
    if fl_ or lu_: # against the sun the page keeps its colours: fewer blacks, some light from the ground
        from .core import STYLE, SKYS; a_ = SKYS['sundir'][0]; d_ = np.asarray(sk[a_:a_ + 3], float); d_ = d_ / (np.hypot(d_[0], d_[2]) + 1e-6); w_ = pg.Rc[2]; q_ = float(np.clip((w_[0] * d_[0] + w_[2] * d_[2]) / (np.hypot(w_[0], w_[2]) + 1e-6) * 1.15 + .25, 0, 1)) * fl_; q_ = max(q_, lu_); sty = sty.copy(); sty[STYLE['tb'][0]] -= .62 * q_; sty[STYLE['cast'][0]] *= 1 - .85 * q_; sty[STYLE['ao'][0]] *= 1 - .45 * q_; i_ = STYLE['shade'][0]; sty[i_:i_ + 3] = sty[i_:i_ + 3] * (1 + .16 * q_)
    sty = figura(sc, x, C, cam, pg, sty); k = x.get('style')
    if k: from .core import STYLE, hexc; sty = sty.copy(); [sty.__setitem__(slice(STYLE[q][0], STYLE[q][0] + STYLE[q][1]), hexc(v) if isinstance(v, str) else v) for q, v in k.items()]
    im = pg.render(sty, sk, seed=(x['f0'] // 2 + i // 2) % 997 if not x.get('live') else f, glow=True); x['_C'] = C; return finish(sc, x, C, im)
FUOCO = dict(ecu=11, cu=9, mcu=6.5, ots=6.5, ins=6, ms=4, two=3.2, mls=1.6)
AMPIO = dict(ecu=.34, cu=.46, mcu=.80, ms=1.15, ots=1.5, two=1.9, mls=1.7, ins=.7, ls=2.8)
def figura(sc, x, C, cam, pg, sty):
    """the light an animator gives to people: a bright side and a dark side cut clean, whatever the sun does; and the focus on who we are looking at"""
    from .core import STYLE; N = len(cam[0]); put = lambda q, v: sty.__setitem__(slice(STYLE[q][0], STYLE[q][0] + STYLE[q][1]), v); sty = sty.copy(); w = x['who'].split(':')[0] if isinstance(x.get('who'), str) else None; e = C.ev.get(w)
    if 'fk' not in x:
        j = N // 2; R = look(cam[0][j], cam[1][j]); f = nz(R[2] * [1, .3, 1]); r = nz(R[0] * [1, 0, 1]); l = pg.lights[0][0] if pg.lights else None; at = cam[1][j]; d = np.zeros(3) if l is None else nz(np.asarray(l['v'], float)) if l['type'] == 0 else nz(np.asarray(l['v'], float) - at); a = float(d @ r); g = float(e['fw'][min(j, len(e['fw']) - 1)] @ r) if e else 0.
        sg = np.sign(a) if abs(a) > .30 else (np.sign(g) if abs(g) > .12 else 1.); b = max(0., float(d @ -f)); x['fk'] = nz(-f * .52 + r * .74 * sg + np.array([0, .56, 0]) + d * .45 * b)
    here = [q['X'][C.i, I['head']] for n, q in C.ev.items() if n not in x.get('hide', ()) and q['r'].on(C.t) and (q['X'][C.i, I['head']] - pg.eye) @ pg.Rc[2] > .1]
    if here:
        k = x['kind']; h = AMPIO.get(k); c = e['X'][C.i, I['head']] - [0, h * .38, 0] if e and h else None
        if c is None: H = np.array(here); D = np.linalg.norm(H - pg.eye, axis=1); q = H[D < max(9., 1.6 * D.min())]; c = q.mean(0) - [0, .7, 0]; h = float(np.clip(np.abs(q - q.mean(0)).max() + 1.1, 1.2, 9))
        put('fk', x['fk']); put('fks', x.get('figura', getattr(sc.stage, 'figura', 1.))); put('fsh', pg.shadow_fig(x['fk'], c, h * (1.25 if k in ('two', 'ots') else 1.)))
        q = x.get('luce', 0.); q and put('flt', np.asarray(sty[STYLE['flt'][0]:STYLE['flt'][0] + 3]) * (1 + .22 * q))
    F = x.get('fuoco', FUOCO.get(x['kind'], 0) * getattr(sc.stage, 'fuoco', 1.) * (1 if e or x['kind'] == 'ins' else 0))
    if F: put('dfr', F); put('dfz', x.get('fuoco_z') or max(.12, float((C.at - pg.eye) @ pg.Rc[2])))
    return sty
def finish(sc, x, C, im):
    fd = getattr(sc, 'fades', None)
    if fd: im = fade_(im, fd, C.f / 24)
    post = getattr(sc, 'post', None)
    if post: im = post(C, im)
    if x.get('post'): im = x['post'](C, im)
    return im
def seen(sc, x, ev, pg, im):
    """is the face of whoever the shot is about really there? -> (share of the face in view, share of it that is black)"""
    w = x.get('chi') or (x['who'].split(':')[0] if isinstance(x.get('who'), str) and x['kind'] in ('ecu', 'cu', 'mcu', 'ms', 'mls', 'ls', 'ots', 'two') else None); r = []
    if not w: return r
    ids = pg.ids(); lum = np.asarray(im, float) @ [.3, .59, .11]; i = x.get('i_', 0)
    for n in ([w] if x['kind'] != 'two' else [w, x['to']]):
        if n not in ev or 'oid' not in ev[n]: r.append((n, 0., 0.)); continue
        e = ev[n]; c = e['X'][i, I['head']] + e['fw'][i] * .06 + np.array([0, .05, 0]); u, v, z = pg.project(c); R = max(2., pg.f * .085 / max(z, .05)); y0, y1, x0, x1 = (int(q) for q in (v - R, v + R + 1, u - R, u + R + 1))
        if z < .05: r.append((n, 0., 0.)); continue
        tot = max(1, (y1 - y0) * (x1 - x0)); a = ids[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] == e['oid']; k = im.shape[0] / pg.H; ly = np.clip((np.arange(max(0, y0), min(pg.H, max(0, y1))) * k).astype(int), 0, im.shape[0] - 1); lx = np.clip((np.arange(max(0, x0), min(pg.W, max(0, x1))) * k).astype(int), 0, im.shape[1] - 1); L_ = lum[np.ix_(ly, lx)] if len(ly) and len(lx) else np.zeros((0, 0)); r.append((n, float(a.sum() / tot), float((L_[a] < 26).mean()) if a.any() else 1.))
    return r
KIN = ('ecu', 'cu', 'mcu', 'ms', 'ots', 'two', 'mls')
def operatore(sc, x, ev, cl, cam, pg):
    """the camera operator: if somebody or something stands before the face, first they are asked to step aside, then the camera moves"""
    if x['kind'] not in KIN or x.get('fisso') or not isinstance(x.get('who'), str): return
    w = x['who'].split(':')[0]; W_ = [w] + ([x['to']] if x['kind'] == 'two' else [])
    if any(n not in ev for n in W_): return
    N = x['f1'] - x['f0']; I_ = sorted({min(2, N - 1), max(0, N - 3)}); post, fades = getattr(sc, 'post', None), sc.fades; sc.post = None; sc.fades = None
    def judge():
        b, block = 9., []
        for i in I_:
            im = frame(sc, x, ev, cl, cam, i, pg); x['i_'] = i; ids = pg.ids()
            for n, a, _ in seen(sc, x, ev, pg, im):
                e = ev[n]
                if not e['r'].on((x['f0'] + i) / 24): continue
                f = float(e['fw'][i] @ nz(cam[0][i] - e['eye'][i])); b = min(b, a * (1. if f > -.25 else .55))
                if a < .45:
                    u, v, z = pg.project(e['X'][i, I['head']] + e['fw'][i] * .06 + np.array([0, .05, 0])); R = max(2, int(pg.f * .085 / max(z, .05))); q = ids[max(0, int(v) - R):int(v) + R + 1, max(0, int(u) - R):int(u) + R + 1]
                    for m, g in ev.items():
                        if m not in W_ and 'oid' in g and q.size and (q == g['oid']).mean() > .15: block.append(m)
        return b, block
    def put(y): c = aim(sc, y, ev); [np.copyto(o, n) for o, n in zip(cam, c)]
    try:
        s0, block = judge()
        if s0 < .45 and block: x['hide'] = tuple(x.get('hide', ())) + tuple(set(block)); s0, block = judge()
        if s0 >= .45: return
        y0 = x.get('yaw', 30 if x['kind'] != 'two' else 0); best = (s0 + .08, {})
        for c in (dict(yaw=y0 * .3), dict(pitch=x.get('pitch', 0) + 14), dict(yaw=y0 * 1.7 + 8), dict(side=-x['side']), dict(side=-x['side'], pitch=x.get('pitch', 0) + 12), dict(yaw=y0 * .3, zoom=.78 * x.get('zoom', 1.)), dict(kind='mcu', yaw=20) if x['kind'] == 'ots' else dict(yaw=-y0 * .3, pitch=8)):
            put({**x, **c}); s, _ = judge()
            if s > best[0]: best = (s, c)
            if s > .55: break
        x.update(best[1]); put(x); x['mosso'] = best[1]
    finally: sc.post, sc.fades = post, fades
def expose(sc, x, ev, cl, cam, pg=None):
    """the bounce board: how much light must come back on the face the shot is about before one can read it. 0 = the sun is enough"""
    pg = pg or Page(480, 270, 1.8); operatore(sc, x, ev, cl, cam, pg)
    if 'luce' in x: return x['luce']
    x['luce'] = 0.; w = x.get('chi') or (x['who'].split(':')[0] if isinstance(x.get('who'), str) and x['kind'] in ('ecu', 'cu', 'mcu', 'ms', 'ots', 'two') else None); top = getattr(sc.stage, 'viso', .40)
    if not w or w not in ev or x.get('noluce'): return 0.
    N = x['f1'] - x['f0']; I_ = sorted({min(2, N - 1), N // 2, max(0, N - 3)}); post, fades = getattr(sc, 'post', None), sc.fades; sc.post = None; sc.fades = None; R = {}
    try:
        for q in (0., .5, 1.):
            x['luce'] = q; b = []
            for i in I_: im = frame(sc, x, ev, cl, cam, i, pg); x['i_'] = i; b += [k for _, a, k in seen(sc, x, ev, pg, im) if a > .3]
            R[q] = float(np.mean(b)) if b else 0.
            if R[q] <= top: break
        g = max(top, min(R.values()) + .05); x['luce'] = min(q for q, v in R.items() if v <= g)
    finally: sc.post, sc.fades = post, fades
    return x['luce']
def fade_(im, K, t):
    """K: [(time, value, colour)] value 0 = all colour, 1 = the picture"""
    Q = sorted(((K[i], K[i + 1]) for i in range(0, len(K) - 1, 2)), key=lambda q: q[0][0]); q = next((q for q in reversed(Q) if q[0][0] <= t + 1e-6), None); v = Q[0][0][1] if q is None else float(np.interp(t, [q[0][0], q[1][0]], [q[0][1], q[1][1]])); # between two fades the last value holds
    
    if v > .999: return im
    c = next((k[2] for k in reversed(K) if len(k) > 2 and k[0] <= t + 1e-6), (0, 0, 0)); c = np.array(hexc(c) if isinstance(c, str) else c) * 255; return np.clip(im * v + c * (1 - v), 0, 255).astype('u1')
def same(sc, x, ev, cam, i):
    """is this drawing the one before?"""
    if i % 2 == 0 or x.get('live') or getattr(sc.stage, 'live', False): return False
    if not sc.twos or any(not e['r'].twos for n, e in ev.items() if n not in x.get('hide', ())): return False
    return all(np.abs(c[i] - c[i - 1]).max() < 2e-5 for c in cam)
def between(sc, x, ev, cam, i, pg):
    """the odd drawing of a pair: people hold their pose, only the camera has moved. The page just drawn is carried along, each thing by its depth; None if it would tear"""
    if i % 2 == 0 or x.get('live') or getattr(sc.stage, 'live', False) or '_C' not in x or not sc.twos or any(not e['r'].twos for n, e in ev.items() if n not in x.get('hide', ())): return None
    im, big, tear = pg.warp(cam[0][i], cam[1][i], float(cam[2][i]), float(cam[3][i]), cam[4][i]); k = pg.w / 1920
    if tear > 3.4 * k or big > 16 * k: return None
    C = x['_C']; C.f = x['f0'] + i; C.i = i; C.t = max(C.f / 24, x['f0'] / 24 + .022); C.u = i / max(1, x['f1'] - x['f0'] - 1); return finish(sc, x, C, im)
def takes(sc, only=None):
    S = sc.times(); return S if only is None else [x for x in S if x['n'] in only]
def prepare(sc, x):
    """everything about a shot that is decided once: poses, camera, cloth, light on the faces"""
    ev = sc.evaluate(x['f0'], x['f1']); cam = aim(sc, x, ev); cl = simulate(sc, x, ev); expose(sc, x, ev, cl, cam); return ev, cam, cl
def render_shot(sc, x, out, w=1920, h=1080, ss=1.34, a=0, b=None, crf=15, every=1, pg=None, ready=None):
    ev, cam, cl = ready or prepare(sc, x); n = x['f1'] - x['f0']; b = n if b is None else min(b, n); pg = pg or Page(w, h, ss); im = None
    if out is None: return [frame(sc, x, ev, cl, cam, i, pg) for i in range(a, b, every)]
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '24', '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-threads', '1', '-x264-params', 'keyint=48:scenecut=0', out], stdin=subprocess.PIPE); k = 0
    for i in range(a, b):
        if im is None or not same(sc, x, ev, cam, i):
            q = between(sc, x, ev, cam, i, pg) if im is not None else None; k += q is None; im = frame(sc, x, ev, cl, cam, i, pg) if q is None else q
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); return k