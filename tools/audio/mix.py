#!/usr/bin/env python3
"""MIX – one finished sound track for a whole episode: treated voices, synthesised noises, orchestral score, ducking, loudness.
  python tools/audio/mix.py --timeline timeline.json --voices DIR --episode ep01 --out ep01.wav [--font FILE.sf3] [--stems DIR]
timeline.json comes from the directed scenes (Director.export): what is said, what makes noise and when. Needs numpy, scipy and FluidSynth."""
import argparse, importlib, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
from sfx import fx

LEVEL = dict(shout=-14.8, whisper=-20, memory=-17, speaker=-16.5, angry=-15.5, cold=-17)
ap = argparse.ArgumentParser(); [ap.add_argument('--' + k, default=v) for k, v in dict(timeline=None, voices=None, episode='ep01', out='mix.wav', font='/usr/share/sounds/sf3/MuseScore_General_Full.sf3', stems=None, music='0', score=None).items()]


def voice(x, kind):
    """microphone, small corrections and character of the line; loudness is set at the end"""
    x = hp(x, 75); x = peak(peak(x, 280, -2, 0.9), 3300, 2.2, 0.8); x = comp(norm(x, 0.7), -20, 3.2)
    if kind == 'speaker': x = np.tanh(norm(bp(x, 330, 3600)) * 2.2)
    if kind == 'memory': x = hp(x, 160); fit = lambda y: np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]; x = 0.88 * x + 0.1 * fit(resample(x, 1.004)) + 0.1 * fit(resample(x, 0.997))
    if kind == 'whisper': x = shelf(hp(x, 180), 5200, 3)
    if kind == 'voice-over': x = shelf(x, 170, 1.8, False)
    if kind == 'shout': x = np.tanh(norm(x) * 1.5)
    return x * db(LEVEL.get(kind, -16) - lufs(np.stack([x, x], 1)))


def score(a):
    ep, tl, font, tail = a; M = importlib.import_module(ep); s, dur = M.compose(tl); st = s.render(font, dur + tail)
    # the hall of the orchestra: strings and winds far, bells and piano nearer, drums dry in the lows
    H = dict(s=(2.1, -8.5), w=(2.3, -8), k=(2.0, -9), p=(1.8, -12)); out = {}
    for k, x in st.items():
        x = shelf(x, 6500, 1.5) if k == 's' else x; w = reverb(hp(x, 160), H[k][0], H[k][1], 0.024, 6500)[:len(x)]; out[k] = (x + np.pad(w, ((0, len(x) - len(w)), (0, 0)))).astype(np.float32)
    return out, {k: round(float(lufs(v)), 1) for k, v in st.items()}


def scene(a):
    """voices, rooms, noises and air of one scene (with its tail)"""
    s, ep, raw, walla = a; M = importlib.import_module(ep); sc = s['scene'].split('-', 1)[1]; N = n(s['duration'] + 7); V, W, F, A = (np.zeros((N, 2)) for _ in range(4)); plan = M.ROOMS[sc]; place = lambda t: M.PLACES[[p for q, p in plan if q <= t + 0.02][-1]]; say = []
    for l in s['lines']:
        k = l['fx'] or ''; y = stereo(voice(raw[l['id']], k), l.get('pan') or 0); rt, wet, pre, br = place(l['t']); at = l['t']; put(V, y, at); say.append((l['id'], at, len(y) / SR))
        if k == 'speaker':
            for d, g in ((0.17, -8), (0.36, -13), (0.62, -19)): put(W, lp(y, 2400)[:, ::-1] * db(g), at + d)
            wet += 4
        if k == 'voice-over': rt, wet = 2.2, -20
        if k == 'whisper': wet -= 3
        if k == 'memory':  # a dream: the room is silent under the words and opens in the pauses
            w = reverb(hp(y, 200), 2.8, -6, 0.03, 5200); e = env(np.abs(y).max(1), 0.02, 0.16); e = np.pad(np.clip(e / (e.max() * 0.3), 0, 1), (0, max(0, len(w) - len(y))))[:len(w)]; put(W, w * db(-12 * e)[:, None], at); continue
        put(W, reverb(hp(y, 180), rt, wet, pre, br), at)
    for i, e in enumerate(s['sfx']):
        d = next((v for (x, b, c), v in M.LASTS.items() if x == sc and b == e['id'] and abs(c - e['t']) < 0.12), None); y = fx(e['id'], d, e.get('rate') or 1, i, walla) * (e.get('gain') or 1); p = e.get('pan') or 0; y = y * np.array([[1 - max(0, p) * 0.7, 1 + min(0, p) * 0.7]]); put(F, y, e['t']); rt, wet, pre, br = place(e['t'])
        if e['id'] not in ('hall', 'wind', 'crowd', 'rift'): put(F, reverb(hp(y, 120), rt, wet + 3, pre, br), e['t'])
    for x, f0, f1, id, g in M.BEDS:
        if x == sc: put(A, fx(id, min(f1, s['duration']) - f0, 1, 17, walla) * db(g), f0)
    return [x.astype(np.float32) for x in (V, W, F, A)], say


def main():
    o = ap.parse_args(); t_ = time.time(); TL = json.load(open(o.timeline)); off = []; T = 0.0
    for s in TL: off.append(T); T += s['duration']
    N = n(T); V, W, F, A = (np.zeros((N, 2)) for _ in range(4)); raw = {l['id']: read(f"{o.voices}/{l['id']}.wav") for s in TL for l in s['lines']}; raw.update({k: raw[a][:n(z)] * np.minimum(1, (n(z) - np.arange(n(z))) / n(0.05)) for k, (a, z) in getattr(importlib.import_module(o.episode), 'AGAIN', {}).items()}); walla = [resample(v, 1) for v in list(raw.values())[::4]]; say = []
    with ProcessPoolExecutor(4) as pool:
        ready = o.score and os.path.exists(o.score); job = None if ready else pool.submit(score, (o.episode, TL, o.font, 2.0))
        for t0, (B, sy) in zip(off, pool.map(scene, [(s, o.episode, {l['id']: raw[l['id']] for l in s['lines']}, walla) for s in TL])):
            for x, y in zip((V, W, F, A), B): put(x, y, t0)
            say += [(i, t0 + t, d) for i, t, d in sy]
        mus, ls = (dict(np.load(o.score)), 'gia` suonata') if ready else job.result()
        if o.score and not ready: np.savez(o.score, **mus)
    B = importlib.import_module(o.episode).BALANCE; mus = sum(x[:N].astype(np.float64) * db(B[k]) for k, x in mus.items()) * db(float(o.music)); print('partitura', ls, f'{time.time() - t_:.0f}s')
    mus, F, A = level(mus, -17.5), level(F, -20.5, 2), A * db(4)
    # the voice leads: everything else makes room for it, a little before it starts
    e = env(np.abs(V).max(1), 0.03, 0.42); e = np.clip((20 * np.log10(e + 1e-6) + 44) / 20, 0, 1); k = n(0.09); e = np.concatenate([e[k:], np.zeros(k)]); duck = lambda x, d: x * db(-d * e)[:, None]
    mus, F, A = duck(mus, 9.5), duck(F, 3.5), duck(A, 4)
    # rider: if a line is still too close to what surrounds it, the background goes down for that line
    ride = np.zeros(N); rep = []; CLEAR = getattr(importlib.import_module(o.episode), 'CLEAR', {})
    for id, a, d in say:
        i, j = n(a), min(N, n(a + d)); lv = lufs(V[i:j]); bg = mus[i:j] + F[i:j] + A[i:j]; m = lv - lufs(bg); need = max(0, CLEAR.get(id, 9.5) - m); rep.append((round(float(m), 1), id)); need = min(need, 11); i0, j0 = max(0, i - n(0.12)), min(N, j + n(0.1)); ride[i0:j0] = np.maximum(ride[i0:j0], need)
    w = np.hanning(n(0.22)); ride = np.convolve(ride, w / w.sum(), 'same')[:N]; g = db(-ride)[:, None]; mix = V + W * 0.95 + (mus + F + A) * g; mix = hp(mix, 28); mix = comp(mix, -15, 1.7, 0.02, 0.25); 
    fo = n(0.5); mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
    for _ in range(3): mix = limit(mix * db(-15 - lufs(mix)))
    write(o.out, mix); rep.sort(); print('voce sopra il resto (dB, prima del ritocco):', rep[:14]); print(f"{T:.2f} s, {lufs(mix):.1f} LUFS, picco {20 * np.log10(np.abs(mix).max()):.1f} dBFS, {time.time() - t_:.0f}s")
    if o.stems:
        os.makedirs(o.stems, exist_ok=True)
        for k, x in dict(voci=V + W, musica=mus * g, effetti=F * g, ambienti=A * g).items(): write(f'{o.stems}/{k}.wav', x); print(k, round(float(lufs(x)), 1), end='  ')
        print()
if __name__ == '__main__': main()
