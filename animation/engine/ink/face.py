"""What makes a face drawn: eyes, lids, brows, lips, wrinkles. Strokes live on the skin, so they follow every expression."""
import numpy as np
from .core import *; from .body import *; from .rig import *
# ---- the map of the face: a neutral head seen from the front, millimetres from the head joint
_nb = Body(); BODYQ = quads('body'); _vi = np.unique(BODYQ); _mp = np.full(NV, -1); _mp[_vi] = np.arange(len(_vi)); SKQ = _mp[BODYQ]; SKV = _vi; SUB = Sub(SKQ, len(_vi)); FT_ = tri2(SUB.Q)
MAP = (SUB.smooth(_nb.V[_vi]) - _nb.h[BN['head']]) * 1000                      # neutral coordinates of every fine vertex
_hw = unpackw(D['wi'][_vi], D['ww'][_vi]); ISHEAD = SUB.linear(_hw[:, [b for b in range(NB) if DRV[b][0] == 'head']].sum(1)[:, None])[:, 0]
_ht = FT_[(MAP[FT_][:, :, 1] > -90).all(1) & (np.abs(MAP[FT_][:, :, 0]) < 110).all(1)]
def anchor(xy, back=False, side=0):
    """points on the map -> triangle and weights on the skin. side: look from +x (1) or -x (-1) instead: xy is then (z, y)"""
    xy = np.atleast_2d(np.asarray(xy, float)); t = _ht; X = MAP[t]; a = 0 if not side else 2; o = X[:, :, 2 if not side else 0] * (-1 if back else 1) * (side or 1); U = X[:, :, [a, 1]]; e1, e2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; den = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; ok = np.abs(den) > 1e-9; r = []
    for p in xy:
        w = p - U[:, 0]; u = np.where(ok, (w[:, 0] * e2[:, 1] - w[:, 1] * e2[:, 0]) / np.where(ok, den, 1), -9); v = np.where(ok, (e1[:, 0] * w[:, 1] - e1[:, 1] * w[:, 0]) / np.where(ok, den, 1), -9); inn = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); z = np.where(inn, o[:, 0] * (1 - u - v) + o[:, 1] * u + o[:, 2] * v, -1e9); k = int(z.argmax())
        if z[k] < -1e8: k = int(((U.mean(1) - p) ** 2).sum(1).argmin()); r.append((t[k], (1 / 3, 1 / 3, 1 / 3)))
        else: r.append((t[k], (1 - u[k] - v[k], u[k], v[k])))
    return np.array([a for a, _ in r]), np.array([b for _, b in r])
def catmull(p, n=3):
    """a smooth curve through the points (n steps between two)"""
    p = np.asarray(p, float); q = np.vstack([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o = [.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t ** 2 + (-q[i - 1] + 3 * q[i] - 3 * q[i + 1] + q[i + 2]) * t ** 3) for i in range(1, len(q) - 2)]; return np.vstack(o + [p[-1:]])
class Line:
    """a stroke drawn on the map: points (x, y) in mm, half widths in mm"""
    def __init__(s, pts, w, n=3, **k): p = catmull(np.asarray(pts, float), n); s.t, s.b = anchor(p, **k); s.w = catmull(np.asarray(w, float)[:, None], n)[:, 0].clip(0) / 1000
    def on(s, P_): return (P_[s.t] * s.b[:, :, None]).sum(1)
def both(pts, w, **k): p = np.asarray(pts, float); return Line(p, w, **k), Line(p * [-1, 1], w, **k)
_eL = {k: np.unique(quads(f'helper-{k}')) for k in ('l-eyelashes-1', 'l-eyelashes-2', 'r-eyelashes-1', 'r-eyelashes-2')}
def _mir(ids):
    r = []; pool = np.concatenate([_eL['r-eyelashes-1'], _eL['r-eyelashes-2']]); X = _nb.V[pool]
    for i in ids: r.append(int(pool[((X - _nb.V[i] * [-1, 1, 1]) ** 2).sum(1).argmin()]))
    return r
UPL = [14750, 14785, 14773, 14774, 14775, 14794, 14795, 14791, 14790, 14789, 14788, 14787, 14786, 14797, 14847, 14810]; LOL = [14776, 14767, 14777, 14778, 14779, 14780, 14781, 14782, 14783, 14768, 14784]; LIDU = (UPL, _mir(UPL)); LIDL = (LOL, _mir(LOL)); LIDV = np.array(LIDU[0] + LIDU[1] + LIDL[0] + LIDL[1]); EYEV = {k: np.unique(quads(f'helper-{k}-eye')) for k in 'lr'}
LN = dict(crease=both([(21.5, 41.2), (26, 44), (32, 45.3), (38, 44), (43, 41), (46, 38.8)], [.1, .45, .5, .5, .45, .1]),
          wing=both([(14.6, 5.5), (17.2, 1.5), (17.4, -2.8), (14.4, -5.2)], [.1, .55, .7, .2]), nostril=both([(4.2, -7.6), (8, -5.6), (12.6, -6.2)], [.2, 1.25, .3]),
          lipu=Line([(-25.2, -33), (-22, -31.9), (-15, -31.0), (-7, -30.6), (0, -31.3), (7, -30.6), (15, -31.0), (22, -31.9), (25.2, -33)], [.15, .75, .65, .5, .75, .5, .65, .75, .15]), lipl=Line([(-20, -33.0), (-12, -32.9), (0, -33.0), (12, -32.9), (20, -33.0)], [.05, .4, .45, .4, .05]),
          under=Line([(-10.5, -41.3), (-5, -43.2), (1, -43.8), (7.5, -42.2)], [.05, .7, .8, .1]), naso=both([(18.2, -1.5), (23.5, -9), (28.4, -19), (31, -30)], [.15, .65, .75, .1]),
          bag=both([(18.5, 31.5), (23, 28), (30, 26.6), (37, 28.2)], [.1, .45, .5, .05]), frown=both([(5.2, 45.5), (4.2, 51), (5.2, 58)], [.2, .75, .05]),
          fore1=Line([(-30, 72), (-15, 75), (0, 73.4), (15, 75), (30, 72)], [.05, .55, .4, .55, .05]), fore2=Line([(-26, 82), (-12, 85), (0, 83.5), (12, 85), (26, 82)], [.05, .5, .3, .5, .05]), fore3=Line([(-16, 92), (0, 93.4), (16, 92)], [.05, .4, .05]),
          crow1=both([(51, 39.5), (57, 43.5)], [.5, .05]), crow2=both([(51.5, 36.5), (59, 36.5)], [.5, .05]), crow3=both([(50.5, 33.5), (57, 29.5)], [.45, .05]), hollow=both([(53, -4), (47, -18), (42.5, -31)], [.1, .8, .05]), corner=both([(27.6, -33), (29.6, -37.5)], [.6, .05]))
BROWP = np.array([(10.5, 46), (15, 48.5), (22, 50.6), (30, 52.2), (38, 51.2), (45, 47.6), (50.5, 43.2)]); BROWW = np.array([1.1, 2.6, 3.0, 2.9, 2.4, 1.5, .2])
def poly(P2, pts):
    """signed distance (mm) to a closed outline on the map: positive inside"""
    v = np.asarray(pts, float); w = np.roll(v, -1, 0); d = np.full(len(P2), 1e9); c = np.zeros(len(P2), bool)
    for a, b in zip(v, w):
        e = b - a; t = np.clip(((P2 - a) @ e) / max(1e-9, e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(P2 - a - t[:, None] * e, axis=1)); k = (a[1] > P2[:, 1]) != (b[1] > P2[:, 1]); x = (b[0] - a[0]) * (P2[:, 1] - a[1]) / (b[1] - a[1] if b[1] != a[1] else 1e-9) + a[0]; c ^= k & (P2[:, 0] < x)
    return np.where(c, d, -d)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
FRONT = MAP[:, 2] > 20
_lip = [(-26, -32.6), (-17, -28.4), (-8, -25.6), (-4, -25.2), (0, -26.4), (4, -25.2), (8, -25.6), (17, -28.4), (26, -32.6), (18, -37.6), (9, -41), (0, -42), (-9, -41), (-18, -37.6)]
LIPS = np.where(FRONT & (ISHEAD > .5), ss(-.6, .8, poly(MAP[:, :2], _lip)), 0)
_th = np.degrees(np.arctan2(np.abs(MAP[:, 0]), MAP[:, 2] - 22))                                    # 0 front, 90 ear, 180 nape
def hairline(pts):
    """height (mm) above which there is hair, given at angles round the head: a mask on the skin"""
    a, h = np.asarray(pts, float).T; return np.where(ISHEAD > .4, MAP[:, 1] - np.interp(_th, a, h), -99)
HAIRM = hairline([(0, 108), (22, 106), (36, 97), (48, 84), (58, 74), (66, 58), (70, 24), (77, 20), (81, 44), (92, 50), (108, 40), (116, 12), (130, -8), (150, -22), (180, -26)])
BEARD = np.where((MAP[:, 2] > -8) & (ISHEAD > .3), np.minimum(np.interp(np.abs(MAP[:, 0]), [0, 9, 20, 28, 34, 44, 56, 66, 75], [-14, -14, -18, -22, -20, -10, 2, 16, 26]) - MAP[:, 1], np.maximum(MAP[:, 1] + 92, 0)), -99); BEARD = np.where(np.abs(MAP[:, 0]) > 82, -99, BEARD)

# ---- expression: sixty small muscles, the MakeHuman pose units
_fr = np.stack([matq(D['frot'][i]) for i in range(len(FU))]); FBI = D['fbones']
def units(w):
    """{unit: amount, number or one per frame} -> {bone: local rotation(s)}"""
    v = None
    for n, k in w.items():
        k = np.asarray(k, float)
        if np.abs(k).max() < 1e-3: continue
        q = _fr[FU[n]]; q = np.where(q[:, :1] < 0, -q, q); a = np.arccos(np.clip(q[:, 0], -1, 1)); s = np.sin(a); r = np.where(s[:, None] > 1e-6, q[:, 1:] / np.maximum(1e-6, s)[:, None], 0) * a[:, None] * k[..., None, None]; v = r if v is None else v + r
    if v is None: return {}
    a = np.linalg.norm(v, axis=-1); on = a.reshape(-1, a.shape[-1]).max(0) > 1e-5; q = np.concatenate([np.cos(a)[..., None], v * (np.sin(a) / np.maximum(1e-9, a))[..., None]], -1); return {int(FBI[i]): q[..., i, :] for i in np.nonzero(on)[0]}
def LR(n, k, k2=None): return {f'Left{n}': k, f'Right{n}': k if k2 is None else k2}
def ML(n, k, k2=None): return {f'MouthLeft{n}': k, f'MouthRight{n}': k if k2 is None else k2}
# moods: what the muscles do
MOOD = dict(calmo={}, serio={**LR('BrowDown', .35), 'lowerLipUp': .15}, duro={**LR('BrowDown', .9), **LR('UpperLidClosed', .12), **LR('LowerLidUp', .3), 'lowerLipUp': .35, 'NoseWrinkler': .15}, ira={**LR('BrowDown', 1.15), **LR('UpperLidOpen', .25), **LR('LowerLidUp', .4), 'NoseWrinkler': .8, 'UpperLipUp': .35, **ML('PullDown', .4)},
            sorriso={**ML('PullUp', .75), **ML('PullSide', .35), **LR('CheekUp', .7), **LR('LowerLidUp', .35)}, ride={**ML('PullUp', 1.), **ML('PullSide', .6), **LR('CheekUp', 1.), **LR('LowerLidUp', .7), **LR('OuterBrowUp', .25), 'JawDrop': .3, 'UpperLipUp': .3}, mezzo={'MouthLeftPullUp': .65, 'MouthLeftPullSide': .3, **LR('LowerLidUp', .2), 'LeftOuterBrowUp': .25},
            triste={**LR('InnerBrowUp', .9), **LR('BrowDown', .15), **ML('PullDown', .7), **LR('UpperLidClosed', .22), 'lowerLipUp': .2}, dolore={**LR('InnerBrowUp', .8), **LR('BrowDown', .8), **LR('UpperLidClosed', .45), **LR('LowerLidUp', .5), 'NoseWrinkler': .4, **ML('PullSide', .5), 'UpperLipUp': .3}, paura={**LR('InnerBrowUp', 1.), **LR('OuterBrowUp', .55), **LR('UpperLidOpen', .9), 'JawDrop': .22, **ML('PullSide', .35)},
            stupore={**LR('InnerBrowUp', .8), **LR('OuterBrowUp', .9), **LR('UpperLidOpen', .75), 'JawDrop': .35}, stanco={**LR('UpperLidClosed', .38), **LR('InnerBrowUp', .25), **ML('PullDown', .2)}, dubbio={'LeftBrowDown': .7, 'RightOuterBrowUp': .8, 'MouthLeftPullSide': .35, 'lowerLipUp': .2}, dolce={**LR('InnerBrowUp', .45), **ML('PullUp', .35), **LR('CheekUp', .3), **LR('UpperLidClosed', .12)}, vuoto={**LR('UpperLidClosed', .08)}, sforzo={**LR('BrowDown', 1.2), **LR('LowerLidUp', .7), **LR('UpperLidClosed', .3), 'NoseWrinkler': .7, 'UpperLipUp': .55, 'lowerLipDown': .5, **ML('PullSide', .8)})
# mouth shapes for speech (amounts at full voice)
VIS = dict(sil={}, a={'JawDrop': .62, 'lowerLipDown': .15}, e={'JawDrop': .36, **ML('PullSide', .35), 'UpperLipUp': .1, 'lowerLipDown': .15}, i={'JawDrop': .17, **ML('PullSide', .7), 'lowerLipDown': .3, 'UpperLipUp': .12}, o={'JawDrop': .42, 'LipsKiss': .75, 'UpperLipForward': .2, 'lowerLipForward': .2}, u={'JawDrop': .2, 'LipsKiss': 1.1, 'UpperLipForward': .35, 'lowerLipForward': .35},
           m={'lowerLipUp': .55, 'UpperLipBackward': .15}, f={'lowerLipUp': .45, 'lowerLipBackward': .6, 'UpperLipUp': .3, 'JawDrop': .08}, l={'JawDrop': .3, 'TongueUp': .8, 'TonguePointUp': .7}, s={'JawDrop': .1, **ML('PullSide', .35), 'lowerLipDown': .4, 'UpperLipUp': .15}, c={'JawDrop': .16, 'LipsKiss': .5, 'lowerLipDown': .35, 'UpperLipUp': .2}, k={'JawDrop': .26, 'lowerLipDown': .2}, r={'JawDrop': .24, 'TongueUp': .4, 'lowerLipDown': .2})
def blend(*ws):
    r = {}
    for w, k in ws:
        for n, v in w.items(): r[n] = r.get(n, 0) + v * k
    return r
