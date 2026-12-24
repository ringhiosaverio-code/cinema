"""Cuts named moves out of the CMU motion capture database -> data/moves.npz
The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."""
import sys, os, glob, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink.rig import *; from ink.moves import *; from ink.body import Body
B = Body(); OFF = B.off / B.leg; ANK = B.ankle / B.leg
def load(f, a=0, b=None): g = glob.glob(f'{CMU}/*/{f}.bvh') or glob.glob(f'{CMU}/**/{f}.bvh', recursive=True); return bvh(g[0], 24, a, b)
def take(f, a=0, b=None):
    q, p = load(f, a, b); y = np.median(np.unwrap(yaw_of(q[:8, 0]))); R = qy(-y); q = q.copy(); q[:, 0] = qm(R, q[:, 0]); o = p[0] * [1, 0, 1]; p = qr(R, p - o); q = cont(q); 
    for j in range(NJ): q[:, j] = qn(smooth(q[:, j], .7))
    p = smooth(p, .7); mid = (OFF[I['legL']] + OFF[I['legR']]) / 2; hip = p - qr(q[:, 0], mid); hip[:, 1] -= settle(q, hip, OFF, ANK); return q, hip
if __name__ == '__main__':
    from list_moves import MOVES, GAITS
    out = {}
    for n, v in MOVES.items(): q, p = take(*v); out['q:' + n] = np.round(q * 32767).astype('i2'); out['p:' + n] = p.astype('f4')
    for n, v in GAITS.items(): q, p = take(*v[:3]); Q, P_, d, b = cycle(q, p, *(v[3] if len(v) > 3 else ())); print(n, 'errore %.3f da %.2f durata %.2f passo %.2f' % (b[0], b[1] / 24, b[2] / 24, d)); out['q:' + n] = np.round(Q * 32767).astype('i2'); out['p:' + n] = P_.astype('f4'); out['d:' + n] = np.float32(d)
    np.savez_compressed(FILE, **out); print(len(out), os.path.getsize(FILE) // 1024, 'KB')
