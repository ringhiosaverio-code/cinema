"""The cutter: films a dialogue by itself. Who speaks, to whom, how hot it is, where the breath falls: the rest follows.
p = Parla(sc, 'steve', 'mbaku'); p('7.1>mbaku 7.2 7.3/cu 7.4:ira+.6 7.5! 7.6~')
>name addressee · /kind of shot · :mood · +s of silence after · ! no cut · ~ heard over the listener · ^ overlaps the next one · *n gesture (0 none)"""
import re
from .film import *
MOODS = dict(calm='calmo', sad='triste', cold='serio', wry='mezzo', tense='dubbio', warm='dolce', joy='sorriso', fear='paura', angry='ira')
HOT = dict(paura=2, ira=2, dolore=2, triste=1.6, duro=1.3, sforzo=2)
class Parla:
    def __init__(s, sc, *cast, side=1, sizes=('ots', 'mcu', 'ots', 'cu', 'mcu', 'ots', 'cu', 'two'), gap=.10, tone=None, kk=None, far=3.6, near=None):
        s.sc, s.cast, s.side, s.sizes, s.gap, s.tone, s.kk, s.far, s.near = sc, list(cast), side, sizes, gap, tone or {}, kk or {}, far, near; s.i = 0; s.n_ = {}; s.on = s.kind = None; s.pair = {}; s.r = np.random.default_rng(int(float(sc.num) * 7) + 3); s.wide = 0
        if len(cast) == 2: s.pair = {cast[0]: cast[1], cast[1]: cast[0]}
    def dist(s, a, b): return float(np.linalg.norm((s.sc.point(a) - s.sc.point(b)) * [1, 0, 1]))
    def cut(s, kind, who, to, t, **k):
        d = dict(cu=dict(push=.05, yaw=22), mcu=dict(push=.05, yaw=30), ms=dict(push=.04, yaw=34), mls=dict(yaw=36), ls=dict(yaw=40), ecu=dict(push=.04, yaw=16), ots=dict(push=.05), two=dict(push=.05)).get(kind, {}); own = s.kk.get(who, {})
        if kind in ('cu', 'mcu', 'ms', 'ecu') and 'yaw' not in k and 'yaw' not in own: q = s.n_[who] = s.n_.get(who, -1) + 1; d['yaw'] = d['yaw'] + (0, 12, -9, 19)[q % 4]; k.setdefault('pitch', own.get('pitch', 0) + (0, -5, 4, -8)[q % 4]) # never twice the same picture
        if kind in ('cu', 'mcu', 'ecu') and isinstance(to, str) and 'hide' not in k and 'hide' not in own: k['hide'] = (to,) # a single is a single: nobody's shoulder in front of it
        r_ = s.sc.roles.get(who) if isinstance(who, str) else None; b_ = [q for q in r_.base if q['t'] <= t + .05][-1:] if r_ else []
        if b_ and str(b_[0].get('c', '')).startswith('seduto') and kind in ('ecu', 'cu', 'mcu', 'ms', 'mls') and not {'az', 'abs', 'yaw'} & ({*k} | {*own}) and to is not None: # who sits is seen from in front of the chair, a little on the side of the one they talk to
            y0 = float(b_[0].get('yaw', r_.yaw)); p_, q_ = np.asarray(r_.pos, float), np.asarray(s.sc.point(to), float) if isinstance(to, str) else np.asarray(to, float); dl = float(np.clip((np.degrees(np.arctan2(q_[0] - p_[0], q_[2] - p_[2])) - y0 + 180) % 360 - 180, -52, 52)); d['az'] = y0 + .7 * dl - (np.sign(dl) if abs(dl) > 14 else s.side) * d['yaw']
        s.sc.cut(kind, who, to, t=t, side=k.pop('side', s.side), **{**d, **s.kk.get(who, {}), **k}); s.on, s.kind = who, kind; s.wide = 0 if kind in ('two', 'ls', 'mls') else s.wide + 1
    def held(s, t): return t - s.sc.shots[-1]['t'] if s.sc.shots else 99
    def pick(s, w, o, dur, hot):
        z = s.sizes; k = z[s.i % len(z)]; s.i += 1; two = isinstance(o, str) and o in s.sc.roles; d = s.dist(w, o) if two else 99
        if k == 'ots' and (not two or d > s.far or d < .5): k = 'mcu'
        if k == 'two' and (not two or d > 3.0 or dur > 4): k = 'mcu'
        if hot >= 1.6 and k in ('mcu', 'ots', 'two') and s.kind != 'cu': k = 'cu'
        if k == s.kind == 'cu' and s.on != w: k = 'mcu' if hot < 1.6 else 'cu'
        if s.wide > 7 and dur < 3 and two and d < 3.2: k = 'two'
        return k
    def __call__(s, txt, **kw):
        l = None
        for tok in txt.split():
            i = re.match(r'[\d.]+\d', tok).group(); f = tok[len(i):]; m = dict(re.findall(r'([>:/+*])([^>:/+!~^*]+)', f)); l = s.line(i, m.get('>'), m.get(':'), m.get('/'), float(m.get('+', s.gap)), '!' in f, '~' in f, '^' in f, int(m['*']) if '*' in m else None, **kw)
        return l
    def line(s, i, to=None, mood=None, kind=None, gap=.1, stay=False, off=False, over=False, gest=None, who=None, **k):
        sc = s.sc; d = COPY[i]; w = who or d['role']; T_ = TIMES.get(i, {}); dur = T_.get('dur') or guess(d['text']); t0 = sc.t; has = lambda n: isinstance(n, str) and n in sc.roles; o = to or (d.get('to') if has(d.get('to')) else None) or s.pair.get(w) or (sc.last if sc.last != w and has(sc.last) else None); s.pair[w] = o
        if has(o): s.pair.setdefault(o, w)
        mood = mood or s.tone.get(w, {}).get(d['mood']) or MOODS[d['mood']]; hot = HOT.get(mood, 1); held = s.held(t0); auto = False
        if off:
            if has(o) and (s.on != o or held > 4): s.cut(kind or 'cu', o, w if has(w) else None, t0, **k)
        elif not stay and (kind or not ((w == s.on and held < 5.5 and s.kind != 'ls') or (held < 1.0 and dur < 1.2 and s.kind in ('two', 'ots', 'ls')))):
            auto = kind is None; s.cut(kind or s.pick(w, o, dur, hot), w, o if has(o) or o is not None else None, t0, **k)
        l = sc.say(i, to=o, gap=gap, mood=mood, gest=gest, over=over, off=off, who=who)
        for n in s.cast:
            if n != w and has(n) and has(w) and n != o: sc.roles[n].look(w, t=t0 + .15 + .3 * s.r.random())
        if has(o) and not off and dur > 1.6 and s.r.random() < .6: sc.roles[o].blink(t0 + dur * s.r.uniform(.3, .9))
        if dur > 4.4 and has(o) and not off and not stay and s.on == w: # the one who listens, seen while a breath falls
            e = np.asarray(T_.get('env') or [0]); z = np.r_[0, (e < .02).astype(int), 0]; a, b = np.nonzero(np.diff(z) == 1)[0], np.nonzero(np.diff(z) == -1)[0]; P_ = [x / 24 for x, y in zip(a, b) if y - x > 3 and .28 * dur < x / 24 < .82 * dur] or [dur * .55]; seq = [min(P_, key=lambda x: abs(x - dur * f)) for f in ((.5,) if dur < 9.5 else (.36, .72))]; last = -9
            for q in seq:
                if q - last < 3: continue
                last = q; s.cut('cu' if s.kind != 'cu' or hot > 1.5 else 'mcu', o, w, t0 + q - .02); r = min(1.5, max(1.1, dur * .14))
                if dur - q - r > 1.: s.cut('cu' if s.i % 2 else 'mcu', w, o, t0 + q + r); s.i += 1
        return l
    def re(s, who, to=None, kind='cu', dur=1., mood=None, **k):
        """a silent answer"""
        t = s.sc.t; s.cut(kind, who, to if to is not None else s.pair.get(who), t, **k)
        if mood: s.sc.roles[who].mood(mood, t=t - .05)
        s.sc.t += dur; return s
