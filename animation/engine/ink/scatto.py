"""A photograph taken inside the film: one frame of a shot, kept on disk, to be hung in a mirror or on a wall."""
import os, numpy as np
from PIL import Image
from .film import *
from .crowd import CACHE as _C
_ORA = set()
def scatto(key, sc, n, u=.5, w=640, h=360, crop=None, flip=True, shape=None):
    """frame at u of shot n of sc. crop = (cx, cy, side) in fractions of the width; shape 'oval' cuts the mirror's outline -> RGBA picture"""
    d = os.path.join(_C, 'scatti'); f = os.path.join(d, key + '.png')
    if not os.path.exists(f):
        if key in _ORA: raise RuntimeError('a picture that looks at itself: ' + key)
        _ORA.add(key)
        os.makedirs(d, exist_ok=True); x = [x for x in takes(sc) if x['n'] == n][0]; ev, cam, cl = prepare(sc, x); im = frame(sc, x, ev, cl, cam, int(u * (x['f1'] - x['f0'] - 1)), Page(w, h, 1.5)); t = f'{f}.{os.getpid()}.png'; Image.fromarray(np.asarray(im)).save(t); os.replace(t, f)
    im = Image.open(f).convert('RGB'); W, H = im.size
    if crop: cx, cy, a = crop; r = 1.34 if shape == 'oval' else 1.; im = im.crop((int((cx - a / 2) * W), int(cy * W - a * r / 2 * W), int((cx + a / 2) * W), int(cy * W + a * r / 2 * W))).resize((360, int(360 * r)), Image.LANCZOS)
    a = np.asarray(im)[:, ::-1] if flip else np.asarray(im); a = np.dstack([a, np.full(a.shape[:2], 255, 'u1')]).copy()
    if shape == 'oval': y, x = np.mgrid[-1:1:a.shape[0] * 1j, -1:1:a.shape[1] * 1j]; r = np.hypot(x, y); a[..., 3] = 255 * (r < .985); k = np.clip((r - .55) / .45, 0, 1)[..., None] ** 2; a[..., :3] = a[..., :3] * (1 - .45 * k) + np.array([92, 104, 122]) * .45 * k; s = np.clip(1 - np.abs(x * .8 + y + .35) / .10, 0, 1)[..., None] * (r < .9)[..., None]; a[..., :3] = a[..., :3] + (255 - a[..., :3]) * s * .28
    return Image.fromarray(a.astype('u1'))
