"""SCORE – a tiny composing language: notes written as text, timed in seconds, played by a sampled orchestra (any General MIDI soundfont) through FluidSynth."""
import os, struct, subprocess, tempfile
import numpy as np
from dsp import SR, read

#            program, stem, pan, volume (balanced by loudness on MuseScore_General_Full.sf3)
BAND = dict(
    vln=(48, 's', -.42, 67), vln2=(48, 's', -.18, 63), vla=(48, 's', .16, 68), vc=(48, 's', .36, 67), cb=(43, 's', .46, 77), trem=(44, 's', -.2, 63), pizz=(45, 's', -.05, 112), pizzb=(45, 's', .3, 98), harp=(46, 's', -.5, 70), svln=(40, 's', -.2, 62), svla=(41, 's', .05, 65), svc=(42, 's', .22, 62), spic=(48, 's', -.25, 77), spicl=(48, 's', .3, 88),
    fl=(73, 'w', -.12, 51), ob=(68, 'w', .02, 45), cl=(71, 'w', .1, 57), bsn=(70, 'w', .18, 55), hn=(60, 'w', -.22, 64), tp=(56, 'w', .16, 58), tb=(57, 'w', .3, 49), tuba=(58, 'w', .36, 54), brass=(61, 'w', .06, 67), choir=(52, 'w', 0, 77), ooh=(53, 'w', -.06, 68), org=(19, 'w', 0, 57), choirl=(52, 'w', .12, 80),
    cel=(8, 'k', .24, 73), glock=(9, 'k', .34, 60), mbox=(10, 'k', .08, 124), vib=(11, 'k', -.2, 64), mar=(12, 'k', -.24, 66), xyl=(13, 'k', .2, 96), bells=(14, 'k', .1, 72), pno=(0, 'k', -.08, 83), pnol=(0, 'k', .08, 94),
    timp=(47, 'p', .1, 87), taiko=(116, 'p', 0, 103), rev=(119, 'p', 0, 71), drum=(0, 'p', 0, 86))
STEP = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
KIND = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'maj7': (0, 4, 7, 11), 'add9': (0, 2, 4, 7), 'madd9': (0, 2, 3, 7), 'sus4': (0, 5, 7), '7sus4': (0, 5, 7, 10), 'sus2': (0, 2, 7), 'dim': (0, 3, 6), 'dim7': (0, 3, 6, 9), 'aug': (0, 4, 8), '5': (0, 7), '6': (0, 4, 7, 9), 'm6': (0, 3, 7, 9), 'mmaj7': (0, 3, 7, 11), 'b5': (0, 4, 6)}


def pitch(s):
    p = STEP[s[0]]; i = 1
    while s[i] in '#b': p += 1 if s[i] == '#' else -1; i += 1
    return p + 12 * (int(s[i:]) + 1)
def chord(s):
    """'Bbmaj7/D' -> bass pitch class, pitch classes"""
    s, _, b = s.partition('/'); f = lambda q: (STEP[q[0]] + sum(1 if c == '#' else -1 for c in q[1:])) % 12; i = 2 if len(s) > 1 and s[1] in '#b' else 1; r = f(s[:i]); return (f(b) if b else r), [(r + k) % 12 for k in KIND[s[i:]]]
def items(txt):
    for w in txt.split(): a, _, d = w.rpartition(':'); yield a, eval(d)


class Score:
    def __init__(s, seed=5): s.N = []; s.C = []; s.g = np.random.default_rng(seed); s.loose = 0.006
    def note(s, inst, t, d, p, v=80):
        p = pitch(p) if isinstance(p, str) else p; soft = BAND[inst][1] != 'p'; s.N.append((inst, max(0, t + (s.g.normal(0, s.loose) if soft else s.g.normal(0, 0.002))), max(0.04, d), int(p), int(np.clip(v + s.g.normal(0, 3), 8, 127))))
    def dyn(s, inst, *pts):
        """swell: (time, 0..1) points of the bow or of the breath"""
        for i in ([inst] if isinstance(inst, str) else inst):
            for (a, x), (b, y) in zip(pts, pts[1:]):
                k = max(1, int((b - a) / 0.05)); s.C += [(i, a + (b - a) * j / k, x + (y - x) * j / k) for j in range(k)]
            s.C.append((i, pts[-1][0], pts[-1][1]))
    def line(s, inst, t, q, txt, v=80, leg=0.96, tr=0, acc=()):
        """melody: 'A4:1 G4:.5 r:1' (beats of q seconds). inst may be a list: they play in unison"""
        for a, d in items(txt):
            if a != 'r':
                for i in ([inst] if isinstance(inst, str) else inst):
                    for k in a.split('+'): s.note(i, t, d * q * leg, pitch(k) + tr, v)
            t += d * q
        return t
    def pad(s, insts, t, q, txt, v=62, lo=55, n=3, bass='vc', boct=36, bv=None, leg=1.03):
        """chords 'Dm:4 Bb:2 ...' with the least movement of the parts; the bass goes to its own instrument"""
        prev = None
        for name, d in items(txt):
            b, pcs = chord(name); tones = [p for p in range(lo - 5, lo + 26) if p % 12 in pcs]; best = None
            for i in range(len(tones) - n + 1): c = tones[i:i + n]; e = abs(np.mean(c) - (lo + 7)) * 1.2 + (sum(abs(x - y) for x, y in zip(c, prev)) if prev else 0); best = min(best, (e, c)) if best else (e, c)
            prev = best[1]
            for j, p in enumerate(prev): s.note(insts[min(j, len(insts) - 1)], t, d * q * leg, p, v)
            if bass:
                B = boct + (b - boct) % 12
                for i in ([bass] if isinstance(bass, str) else bass): s.note(i, t, d * q * leg, B, bv or v + 6)
            t += d * q
        return t
    def arp(s, inst, t, q, txt, pat, step=0.5, v=60, lo=57, leg=1.0, span=None):
        """broken chords: pat = indexes of the notes of the chord, going up from lo"""
        i = 0
        for name, d in items(txt):
            pcs = chord(name)[1]; T = [p for p in range(lo, lo + 40) if p % 12 in pcs]; m = int(round(d / step))
            for j in range(m): k = pat[(i + j) % len(pat)]; s.note(inst, t + j * step * q, (span or step * leg) * q, T[k], v + (6 if j == 0 else 0)) if k is not None else None
            i += m; t += d * q
        return t
    def beat(s, t, q, bars, step, **rows):
        """drum grid: name='x..x..x.' ; X = accent"""
        K = dict(kick=36, snare=38, rim=37, clap=39, hat=42, shk=70, tamb=54, bongo=60, bongl=61, congah=62, conga=64, crash=49, ride=51, tri=81, wood=76, woodl=77, tom=45, stick=31)
        for b in range(bars):
            for k, r in rows.items():
                inst, key = (k, None) if k in ('timp', 'taiko') else ('drum', K[k.rstrip('_')]); L = len(r); 
                for j, c in enumerate(r):
                    if c in '.| ': continue
                    s.note(inst, t + (b * L + j) * step * q, 0.3, key if key else (36 if inst == 'timp' else 45), dict(x=62, X=100, o=40)[c])
    def roll(s, inst, a, b, p, v0=20, v1=100, gap=0.058):
        t = a
        while t < b: s.note(inst, t, 0.12, p, v0 + (v1 - v0) * ((t - a) / (b - a)) ** 1.5); t += gap
    def run(s, inst, a, b, notes, v0=70, v1=95, leg=0.95):
        k = len(notes); w = (b - a) / k
        for i, p in enumerate(notes): s.note(inst, a + i * w, w * leg, p, v0 + (v1 - v0) * i / k)

    # ------------------------------------------------------------ playing
    def _midi(s, stem):
        ch = {}; ev = []
        for i in sorted({x[0] for x in s.N if BAND[x[0]][1] == stem}): ch[i] = 9 if i == 'drum' else next(c for c in range(16) if c != 9 and c not in ch.values())
        for i, c in ch.items(): pr, _, pan, vol = BAND[i]; ev += [(0, 0, bytes([0xC0 | c, pr])), (0, 1, bytes([0xB0 | c, 7, vol])), (0, 1, bytes([0xB0 | c, 10, int(64 + 63 * pan)])), (0, 1, bytes([0xB0 | c, 11, 100])), (0, 1, bytes([0xB0 | c, 91, 0])), (0, 1, bytes([0xB0 | c, 93, 0]))]
        for i, t, v in s.C:
            if i in ch: ev.append((int(t * 1000), 1, bytes([0xB0 | ch[i], 11, int(np.clip(24 + 103 * v, 0, 127))])))
        on = {}
        for i, t, d, p, v in sorted((x for x in s.N if x[0] in ch), key=lambda x: x[1]):
            a, b, k = int(t * 1000), int((t + d) * 1000), (i, p)
            if k in on and on[k][0] > a: on[k][0] = max(a - 2, on[k][1] + 1)        # the same key again: lift it first
            on[k] = [b, a]; ev.append((a, 3, bytes([0x90 | ch[i], p, v]))); off = [0, 2, None]; s_ = on[k]; ev.append((s_, 2, bytes([0x80 | ch[i], p, 0])))
        ev = sorted(((e[0][0] if isinstance(e[0], list) else e[0]), e[1], e[2]) for e in ev); out = b'\x00\xff\x51\x03' + (1000000).to_bytes(3, 'big'); last = 0
        for t, _, m in ev:
            d = t - last; last = t; q = [d & 127]; d >>= 7
            while d: q.append(128 | d & 127); d >>= 7
            out += bytes(reversed(q)) + m
        out += b'\x00\xff\x2f\x00'; return b'MThd' + struct.pack('>IHHH', 6, 0, 1, 1000) + b'MTrk' + struct.pack('>I', len(out)) + out
    def render(s, font, dur, stems='swkp'):
        """dry stems: {letter: (n, 2)}"""
        o = {}; jobs = []; tmp = tempfile.mkdtemp()
        for k in stems:
            if any(BAND[x[0]][1] == k for x in s.N): open(f'{tmp}/{k}.mid', 'wb').write(s._midi(k)); jobs.append((k, subprocess.Popen(['fluidsynth', '-ni', '-F', f'{tmp}/{k}.wav', '-r', str(SR), '-g', '0.5', '-R', '0', '-C', '0', '-o', 'synth.dynamic-sample-loading=1', font, f'{tmp}/{k}.mid'], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)))
        for k, p in jobs:
            _, e = p.communicate(); w = f'{tmp}/{k}.wav'
            if p.returncode or not os.path.exists(w): raise RuntimeError(e.decode()[-400:])
            x = read(w); y = np.zeros((int(dur * SR), 2)); m = min(len(x), len(y)); y[:m] = x[:m]; o[k] = y; os.remove(w); os.remove(f'{tmp}/{k}.mid')
        os.rmdir(tmp); return o
