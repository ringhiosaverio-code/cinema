"""Riduce i dati CC0 di MakeHuman (mesh, scheletro, pesi, morph, unità del volto) a due file compatti.

    python -I compact_body.py <cartella makehuman/data> <cartella engine/data>

Tutti i file letti dichiarano licenza CC0 (pubblico dominio). Non si usa codice di MakeHuman.
"""
import sys, os, json, re, numpy as np
src, dst = sys.argv[1], sys.argv[2]

# ---- mesh
V, VT, F, FT, G, names = [], [], [], [], [], []
g = -1
for l in open(f'{src}/3dobjs/base.obj'):
    if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('vt '): VT.append([float(x) for x in l.split()[1:3]])
    elif l.startswith('g '):
        n = l[2:].strip()
        if n not in names: names.append(n)
        g = names.index(n)
    elif l.startswith('f '):
        q = [x.split('/') for x in l.split()[1:]]
        if len(q) == 3: q.append(q[2])
        F.append([int(x[0]) - 1 for x in q]); FT.append([int(x[1]) - 1 if len(x) > 1 and x[1] else 0 for x in q]); G.append(g)
V = np.array(V, 'f4') * .1; nv = len(V)                                  # decimetres -> metres
out = dict(V=V, VT=np.array(VT, 'f4'), F=np.array(F, 'i4'), FT=np.array(FT, 'i4'), G=np.array(G, 'u1'), groups=np.array(names))

# ---- skeleton: every joint is the mean of a few vertices, so it follows the morphs by itself
r = json.load(open(f'{src}/rigs/default.mhskel')); assert r['license'] == 'CC0'
bones, order = r['bones'], []
def add(b):
    if b in order: return
    p = bones[b]['parent']
    if p: add(p)
    order.append(b)
for b in bones: add(b)
jn = list(r['joints']); ji = [r['joints'][j] for j in jn]
out['bones'] = np.array(order); out['parent'] = np.array([order.index(bones[b]['parent']) if bones[b]['parent'] else -1 for b in order], 'i4')
out['head'] = np.array([jn.index(bones[b]['head']) for b in order], 'i4'); out['tail'] = np.array([jn.index(bones[b]['tail']) for b in order], 'i4')
out['jstart'] = np.cumsum([0] + [len(x) for x in ji]).astype('i4'); out['jverts'] = np.concatenate([np.array(x) for x in ji]).astype('i4'); out['jnames'] = np.array(jn)
pl = r['planes']; out['plane'] = np.array([[jn.index(k) for k in pl[bones[b]['rotation_plane']]] if isinstance(bones[b]['rotation_plane'], str) and bones[b]['rotation_plane'] in pl else [0, 0, 0] for b in order], 'i4')
w = json.load(open(f'{src}/rigs/default_weights.mhw')); assert w['license'] == 'CC0'
W = [[] for _ in range(nv)]
for b, l in w['weights'].items():
    for v, x in l: W[int(v)].append((float(x), order.index(b)))
K = 6; wi = np.zeros((nv, K), 'i4'); ww = np.zeros((nv, K), 'f4')
for v, l in enumerate(W):
    l = sorted(l, reverse=True)[:K]
    if not l: l = [(1., 0)]
    s = sum(x for x, _ in l) or 1
    for k, (x, b) in enumerate(l): wi[v, k] = b; ww[v, k] = x / s
out['wi'] = wi.astype('u1'); out['ww'] = ww

# ---- face units: rotations of the facial bones, one frame each
m = json.load(open(f'{src}/poseunits/face-poseunits.json')); assert m['license'] == 'CC0'
L = open(f'{src}/poseunits/face-poseunits.bvh').read().split('\n'); i = 0; jb, ch, stack = [], [], []
for i, l in enumerate(L):
    s = l.split()
    if not s: continue
    if s[0] in ('ROOT', 'JOINT'): stack.append(s[1]); 
    elif s[0] == 'End': stack.append(None)
    elif s[0] == 'CHANNELS': jb.append(stack[-1]); ch.append(s[2:])
    elif s[0] == '}': stack.pop()
    elif s[0] == 'Frames:': nf = int(s[1])
    elif s[0] == 'Frame': break
rows = np.array([[float(x) for x in l.split()] for l in L[i + 1:] if l.strip()]); print('face units', rows.shape, nf, len(jb))
fb, fr, c = [], [], 0
for b, cc in zip(jb, ch):
    rot = [k for k, x in enumerate(cc) if 'rotation' in x]; a = rows[:, [c + k for k in rot]]; ax = ''.join(cc[k][0] for k in rot); c += len(cc)
    if np.abs(a).max() > 1e-6 and b in order: fb.append(order.index(b)); fr.append((ax, a))
def mat(ax, a):
    a = np.radians(a); R = np.tile(np.eye(3), (len(a), 1, 1))
    for k, x in enumerate(ax):
        c, s = np.cos(a[:, k]), np.sin(a[:, k]); M = np.tile(np.eye(3), (len(a), 1, 1)); p, q = {'X': (1, 2), 'Y': (2, 0), 'Z': (0, 1)}[x]
        M[:, p, p] = c; M[:, q, q] = c; M[:, p, q] = -s; M[:, q, p] = s; R = R @ M
    return R
out['fbones'] = np.array(fb, 'i4'); out['frot'] = np.stack([mat(ax, a) for ax, a in fr], 1).astype('f4'); out['fnames'] = np.array(m['framemapping'])

# ---- morphs
keep = []
for d, _, fs in os.walk(f'{src}/targets'):
    for f in fs:
        if not f.endswith('.target'): continue
        p = os.path.relpath(os.path.join(d, f), f'{src}/targets')[:-7]
        if p.startswith(('genitals', 'asym')): continue
        if p.startswith('macrodetails/proportions') and not re.search('averageweight', p): continue
        if p.startswith('macrodetails/height') and not re.search('averageweight', p): continue
        if '-baby-' in p and not re.search('averagemuscle-averageweight|(african|asian|caucasian)-', p): continue
        if p.startswith('breast/') and re.search('female-|male-', p) and not re.search('female-(young|old)-averagemuscle-averageweight-(min|max|average)cup-averagefirmness', p): continue
        if p.startswith('expression'): continue
        keep.append(p)
keep.sort(); tn, ts, ti, td = [], [0], [], []
for p in keep:
    a = []
    for l in open(f'{src}/targets/{p}.target'):
        if l[0] == '#' or not l.strip(): continue
        s = l.split(); a.append([float(x) for x in s[:4]])
    if not a: continue
    a = np.array(a); d = np.round(a[:, 1:] * .1 * 1e4).astype('i4'); on = np.abs(d).sum(1) > 0
    if not on.any(): continue
    assert np.abs(d).max() < 32767, p
    tn.append(p); ti.append(a[on, 0].astype('u2')); td.append(d[on].astype('i2')); ts.append(ts[-1] + int(on.sum()))
idx = np.concatenate(ti); D = np.concatenate(td)
np.savez_compressed(f'{dst}/body.npz', **out)
np.savez_compressed(f'{dst}/morphs.npz', names=np.array(tn), start=np.array(ts, 'i4'), idx=np.diff(idx.astype('i4'), prepend=0).astype('i4'), dx=D[:, 0], dy=D[:, 1], dz=D[:, 2])
print(len(tn), 'morphs', len(idx)); print({f: os.path.getsize(f'{dst}/{f}') // 1024 for f in os.listdir(dst)})
