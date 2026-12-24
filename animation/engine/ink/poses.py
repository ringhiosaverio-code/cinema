"""Poses made by hand, for what nobody captured: sitting on the ground, lying, propped on an elbow. They breathe."""
import numpy as np
from .rig import *
SPN = [I[n] for n in ('low', 'mid', 'chest')]
def nz1(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def handq(S, point, palm):
    x = 1 if S == 'L' else -1; f = nz1(point); pl = np.asarray(palm, float); pl = nz1(pl - f * (f @ pl)); A = np.stack([[x, 0, 0], [0, -1, 0], np.cross([x, 0, 0], [0, -1, 0])], 1); B = np.stack([f, pl, np.cross(f, pl)], 1); return matq(B @ A.T)
def make(hips=(0, 0, 0), h=.11, spine=(0, 0, 0), neck=(0, 0, 0), feet={}, hands={}, n=192, br=1., sway=.8, seed=1, hq=None):
    """metres of a person 1.75 tall. feet: S -> (ankle, knee points to, foot pitch, yaw, roll); hands: S -> (wrist, fingers, palm, elbow points to)"""
    from .stage import _nb0 as b, ANK_
    from .moves import Clip, cont
    t = np.arange(n) / 24; r = np.random.default_rng(seed); w = np.sin(2 * np.pi * t / 3.7); d = lambda a: a * sum(np.sin(2 * np.pi * t * f + r.uniform(0, 6)) / 2 for f in (.11, .23)); q = np.tile(ID, (n, NJ, 1)); q[:, 0] = qe(hips[0], hips[1], hips[2]) if hq is None else hq
    for j in SPN: q[:, j] = qe(spine[0] / 3 + d(sway) * .4 - (w * .9 * br if j == SPN[2] else 0), spine[1] / 3 + d(sway), spine[2] / 3 + d(sway) * .5)
    for j in (I['neck'], I['head']): q[:, j] = qe(neck[0] / 2 + w * .45 * br, neck[1] / 2 + d(1.6 * sway), neck[2] / 2 + d(sway))
    k = b.height / 1.75; p = np.zeros((n, 3)); p[:, 1] = h * k + .0015 * w * br; G, X = fk(q, p, b.off)
    for S, (a, pole, fp, fy, fr) in feet.items(): fq = qe(fp, fy, fr); G, X = ik2(G, X, b.off, (f'leg{S}', f'shin{S}', f'foot{S}'), np.asarray(a, float) * k, pole, np.tile(fq, (n, 1))); G[:, I[f'toe{S}']] = G[:, I[f'foot{S}']]
    for S, (a, f, pl, pole) in hands.items(): G, X = ik2(G, X, b.off, (f'arm{S}', f'fore{S}', f'hand{S}'), np.asarray(a, float) * k + np.stack([0 * w, w * .003 * br, 0 * w], 1), pole, np.tile(handq(S, f, pl), (n, 1)))
    p[:, 1] = (p[:, 1] - b.ankle) / b.leg + ANK_; return Clip(cont(tolocal(G)), p)
A_ = .072
LIE = lambda roll=0: qm(qa((0, 0, 1), roll), qa((1, 0, 0), -90))
POSES = dict(
    terra=dict(hips=(-14, 0, 0), h=.115, spine=(40, 0, 0), neck=(-14, 0, 0), feet=dict(L=((.16, A_, .50), (.25, 1, .2), 0, 8, 0), R=((-.17, A_, .55), (-.25, 1, .2), 0, -10, 0)), hands=dict(L=((.17, .50, .45), (-.25, -.55, .8), (-.3, -.8, -.5), (.9, -.2, -.3)), R=((-.18, .49, .48), (.3, -.6, .75), (.3, -.8, -.5), (-.9, -.2, -.3)))),
    terra2=dict(hips=(-8, 0, 0), h=.125, spine=(26, 0, 0), neck=(-8, 0, 0), feet=dict(L=((-.10, .075, .33), (1, .30, .35), 20, -62, 0), R=((.10, .080, .44), (-1, .30, .35), 20, 62, 0)), hands=dict(L=((.10, .235, .22), (-.9, -.1, .4), (0, 1, -.1), (.9, -.3, -.4)), R=((-.08, .250, .24), (.9, -.1, .4), (0, 1, -.1), (-.9, -.3, -.4)))),
    terra3=dict(hips=(-24, 0, 0), h=.115, spine=(20, 6, 0), neck=(2, 0, 0), feet=dict(L=((.13, .075, .92), (.2, 1, 0), -72, 14, 0), R=((-.17, A_, .46), (-.2, 1, .2), 0, -8, 0)), hands=dict(L=((.30, .055, -.30), (.35, -.1, -1), (0, -1, .1), (.6, .2, -.8)), R=((-.17, .545, .37), (.25, -.6, .8), (.2, -.8, -.5), (-.9, -.2, -.3)))),
    sdraiato=dict(hq=LIE(0), h=.115, spine=(4, 0, 0), neck=(10, 8, 0), feet=dict(L=((.13, .075, .87), (.35, 1, 0), -68, 24, 0), R=((-.12, .075, .89), (-.3, 1, 0), -70, -22, 0)), hands=dict(L=((.33, .055, .02), (.2, -.05, 1), (0, -1, .1), (1, .3, 0)), R=((-.35, .055, -.02), (-.25, -.05, 1), (0, -1, .1), (-1, .3, 0))), sway=.3),
    gomito=dict(hips=(-62, 0, -10), h=.125, spine=(30, -10, -6), neck=(18, -14, 0), feet=dict(L=((.17, A_, .62), (.45, 1, .1), 0, 16, 0), R=((-.13, .075, .86), (-.3, 1, 0), -62, -18, 0)), hands=dict(L=((.37, .052, -.10), (.15, -.05, 1), (0, -1, .1), (.5, -.6, -.8)), R=((-.03, .335, -.13), (.85, .1, .3), (0, -.6, -.7), (-.9, .5, .2))), br=2.4, sway=.7),
    fianco=dict(hq=LIE(82), h=.175, spine=(20, 0, 0), neck=(14, 0, 4), feet=dict(L=((-.24, .16, .60), (-1, .1, -.1), -64, -80, 0), R=((-.12, .07, .66), (-1, .0, -.1), -66, -84, 0)), hands=dict(L=((-.34, .10, -.36), (-.5, -.2, -.8), (0, -1, .1), (-.5, .6, .4)), R=((-.26, .05, -.54), (-.3, 0, -1), (0, 1, 0), (-.8, 0, .5))), sway=.25))
def pose(name): return make(**POSES[name], seed=sum(map(ord, name)))
