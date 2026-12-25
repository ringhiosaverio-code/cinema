"""Episode 2, third part: a mask without a face in it, a house on a lake, half a diner, the place where the world has not been drawn yet"""
from .film import *; from .regista import *; from .ep2b import *; from .ep2b import _B, _ball
from . import fx as FX, luoghi as Lu
V3 = lambda *a: np.array(a, float); nz_ = lambda v: np.asarray(v, float) / np.linalg.norm(v)
# ================================================================ 301 · what he looks like when he is not looking
def mascherina(c='#ea4a2c', d='#8a2230'): # a spider's mask, empty, held by its top: it hangs down -y, its eyes to +z. Returns fn(C, X)
    n, m_ = 15, 22; u = np.linspace(0, 1, n); a = np.linspace(0, 2 * np.pi, m_); q = np.random.default_rng(3); r = .078 * np.sin(np.pi * np.clip(u * .86 + .10, 0, 1)) ** .62; r[0] = .012
    P_ = np.stack([np.stack([r[i] * np.cos(a) * (1 + .10 * np.sin(3 * a + 5 * u[i])), np.full(m_, -.215 * u[i]), r[i] * .36 * np.sin(a) * (1 + .30 * np.sin(2 * a + 7 * u[i])) + .012 * np.sin(9 * u[i])], 1) for i in range(n)]); P_[:, -1] = P_[:, 0]; g = ground_(P_[..., 0], P_[..., 1], P_[..., 2]); L = []
    fr = lambda x, y: V3(x, y, .036 + .004 * np.cos(20 * x)); 
    for k in np.linspace(.12, .92, 6): L.append(rope([tuple(P_[int(k * (n - 1)), j] * [1.01, 1, 1.04]) for j in range(1, m_ // 2)], .0009, 4))
    for j in range(2, m_ // 2 - 1, 2): L.append(rope([tuple(P_[i, j] * [1.01, 1, 1.05]) for i in range(1, n - 1)], .0009, 4))
    occ = lambda g_, k: prism([(g_ * (.012 + .040 * k * x), .040 * k * y) for x, y in ((.05, -.55), (.35, -.95), (.80, -.60), (1.05, .10), (1.10, .85), (.70, .62), (.25, .10))][::g_], .003)
    E_ = join([move(occ(g_, 1.18), (0, -.088, .030), r=RX(90) @ RX(0)) for g_ in (1, -1)]); W = join([move(occ(g_, .86), (g_ * .003, -.088, .0335), r=RX(90)) for g_ in (1, -1)])
    CO = mat('flat', c, d, two=1, rim=.4, hatch=.4); FI = mat('flat', '#1c1d26', rim=0, line=0); BI = mat('flat', '#f4f6fa', '#b4bccc', rim=0, two=1); lin = join(L)
    return lambda C, X: (C.pg.draw(g, CO, xf=X), C.pg.draw(lin, FI, xf=X), C.pg.draw(E_, mat('flat', '#1c1d26', rim=0, two=1), xf=X), C.pg.draw(W, BI, xf=X))
