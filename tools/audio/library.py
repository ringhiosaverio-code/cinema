#!/usr/bin/env python3
"""LIBRARY – every noise of the studio in one small file (public/audio/suoni.mp3) plus the air of the places, all synthesised by sfx.py.
  python tools/audio/library.py --out public/audio [--voices DIR]     (DIR: some spoken lines, to make the crowd; needs numpy, scipy, ffmpeg)
suoni.json says where each noise starts; the click at 0.05 s tells the player how much silence the decoder has added."""
import argparse, glob, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
from sfx import fx

# noise -> how many different takes, seconds (for the ones that last)
TAKES = dict(run=(2, 1.5), step=(3, 0), whoosh=(2, 0), swing=(3, 0), jump=(1, 0), land=(2, 0), grab=(2, 0), cloth=(2, 0), flap=(1, 1.5), swoop=(1, 0), fall=(1, 1.3), snap=(1, 0), chain=(1, 0.9), clang=(3, 0), shatter=(2, 0), boom=(1, 0), title=(1, 0), thunder=(1, 0), mask=(1, 0), knock=(1, 0), door=(1, 0), glassstep=(1, 1.4),
             ting=(1, 0), fork=(1, 0), bigfork=(1, 0), memory=(1, 0), drain=(1, 0), seam=(1, 0), gather=(1, 1.6), grip=(1, 1.8), drone=(1, 3.5), rift=(1, 3), wind=(1, 3), crowd=(1, 3), gasp=(1, 0), hush=(1, 0), cheer=(1, 2.6), roar=(2, 0))
AIR = dict(wind=-3, crowd=-6, hall=0, rift=-6); GAP = 0.08
def trim(x, floor=-62):
    """no silence kept at the end"""
    m = np.abs(x).max(1); k = np.nonzero(m > db(floor))[0]; return fade(x[:min(len(x), (k[-1] if len(k) else 0) + n(0.03))], 0.0008, 0.03)
def loop(x, d, over):
    """a circle: the end melts into the beginning"""
    y = x[:n(d)].copy(); k = n(over); u = np.linspace(0, 1, k)[:, None]; y[:k] = x[:k] * np.sqrt(u) + x[n(d):n(d) + k] * np.sqrt(1 - u); return y
def mp3(x, path, rate='128k'):
    write(path + '.wav', x); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path + '.wav', '-c:a', 'libmp3lame', '-b:a', rate, '-id3v2_version', '0', path + '.mp3'], check=True); os.remove(path + '.wav')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default='public/audio'); ap.add_argument('--voices'); o = ap.parse_args(); os.makedirs(o.out, exist_ok=True)
    vo = [resample(read(f), g) for f in sorted(glob.glob(f'{o.voices}/*.wav'))[::4] for g in (0.94,)] if o.voices else None; mark = np.zeros((n(0.2), 2)); mark[n(0.05):n(0.05) + 24] = 0.5; parts, idx, at = [mark], {}, n(0.2)
    for k, (many, d) in TAKES.items():
        for i in range(many):
            x = trim(fx(k, d or None, 1, 7 * i + (2 if k == 'cheer' else 0), vo)); idx.setdefault(k, []).append([round(at / SR, 5), round(len(x) / SR, 4)]); z = np.zeros((n(GAP), 2)); parts += [x, z]; at += len(x) + len(z)
    mp3(np.clip(np.concatenate(parts), -1, 1), f'{o.out}/suoni'); parts, air, at = [mark], {}, n(0.2)
    for k, g in AIR.items():
        L, over = 12.0, 1.5; x = fx(k, L + over + 0.6, 1, 17, vo); x = loop(x[n(0.45):], L, over); x = x * db(-30 + g - lufs(x)); x = np.concatenate([x, x[:n(0.4)]]); air[k] = [round(at / SR, 5), L]; z = np.zeros((n(GAP), 2)); parts += [x, z]; at += len(x) + len(z)
    mp3(np.concatenate(parts), f'{o.out}/aria', '64k'); json.dump(dict(sfx=idx, air=air), open(f'{o.out}/suoni.json', 'w'), separators=(',', ':'))
    for f in ('suoni.mp3', 'aria.mp3', 'suoni.json'): print(f, os.path.getsize(f'{o.out}/{f}') // 1000, 'kB')
    print(len(idx), 'rumori,', sum(len(v) for v in idx.values()), 'versioni,', round(sum(q[1] for v in idx.values() for q in v), 1), 's')
