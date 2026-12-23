#!/usr/bin/env python3
"""MOODS – the music the app can use by itself: ten original pieces for orchestra, one per mood, built on the themes of the series.
Every piece is a circle (it can be repeated without a seam) made of sections of whole bars, plus an ending: the mixer enters where it
likes, stays as long as the scene lasts and lands on the ending.
  python tools/audio/moods.py --out public/audio [--only battaglia,triste] [--wav DIR]     needs numpy, scipy, FluidSynth, ffmpeg
A file holds: a click at 0.05 s (tells the player how much silence the decoder has added), the circle from 0.2 s, 0.6 s more of it, a rest, the ending."""
import argparse, json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
from score import Score, chord

LUL = 'A4:1 G4:.5 F4:.5 C5:1 Bb4:1 A4:.5 G4:.5 D5:1 C5:1 A4:.5 Bb4:.5 G4:1 F4:3'
LCH = 'F:3 Gm7:3 C7:3 F:3'
LULm = 'F4:1 E4:.5 D4:.5 A4:1 G4:1 F4:.5 E4:.5 Bb4:1 A4:1 F4:.5 G4:.5 E4:1 D4:3'
MAIN = 'D4:1 A4:1.5 G4:.5 F4:.5 C5:.5 Bb4:1.5 A4:.5 G4:1 D5:1 C5:1.5 A4:.5 Bb4:.5 G4:.5 A4:1 D5:1.5 C5:.5 Bb4:1 A4:1 G4:1 A4:1 D5:2'
MCH = 'Dm:4 Gm:4 F:2 C:2 Bb:4 A:2 D:2'
KING = 'C3:2 G3:1 Ab3:1 F#3:2 G3:2'
VESNA = 'B4:.5 E5:.5 G5:1 F#5:.5 D#5:.5 B4:1 C5:.5 E5:.5 A5:1 G5:.5 E5:.5 B4:1'
RIFF = 'A4 E5 D5 E5 C5 D5 A4 G4 A4 E5 D5 E5 G5 E5 D5 C5 D5 A5 G5 A5 F#5 G5 D5 C5 F5 C5 F5 A5 G5 D5 G5 B5'
T8 = lambda s, d='.5': ' '.join(f'{x}:{d}' for x in s.split())
rep = lambda s, k: ' '.join([s] * k)
STR, LOW, BR = ['vla', 'vln2', 'vln'], ['vc', 'cb'], ['tb', 'hn', 'tp']
ALL = STR + LOW + BR + ['tuba', 'choir', 'choirl', 'ooh', 'trem', 'svc', 'svla', 'svln', 'org', 'fl', 'cl', 'ob', 'bsn']
MOODS = {}
def mood(beat, per, bars, sections, gain=0.0, name=''):
    """beat = seconds of a beat, per = beats in a bar, sections = bars where the music may enter"""
    def w(f): MOODS[f.__name__] = dict(f=f, beat=beat, per=per, bars=bars, sections=sections, gain=gain, name=name); return f
    return w


class Piece(Score):
    def swell(s, insts, *pts): s.dyn(insts, *pts)
    def hit(s, t, ch, v=104, d=0.4, low=36, crash=True, choir=False):
        """whole orchestra on one chord"""
        s.pad(BR, t, 1, f'{ch}:{d}', v, 58, 3, ['tuba', 'vc', 'cb'], low, v, 1); s.pad(STR, t, 1, f'{ch}:{d}', v - 6, 65, 3, None, leg=1); s.note('timp', t, 1, 36 + chord(ch)[0] % 12, v + 8)
        if crash: s.note('drum', t, 1, 49, v - 14)
        if choir: s.pad(['choir'], t, 1, f'{ch}:{d}', v, 60, 4, None, leg=1)


# ------------------------------------------------------------------ the pieces: s = score, T(bar, beat) = seconds, q = beat
@mood(0.4286, 4, 40, [0, 8, 16, 32], 1.0, 'Battaglia')
def battaglia(s, T, q, E):
    s.dyn(ALL, (0, 0.95), (T(40), 0.95)); g1, g2 = 'D3 D3 F3 D3 G3 D3 Ab3 G3', 'D3 D3 F3 D3 C3 D3 Bb2 C3'
    for b in range(0, 24, 2): s.line('spicl', T(b), q, T8(g1 + ' ' + g2), 92, 0.65); s.line('spic', T(b), q, T8(g1 + ' ' + g2), 72, 0.6, 12)
    s.beat(T(0), q, 24, 0.25, taiko='X.....x.....x.x.', kick='X.....x...x.....', hat='x.x.x.x.x.x.x.x.', shk='xoxoxoxoxoxoxoxo'); s.beat(T(4), q, 20, 0.25, snare='....X..o....X.oo', tom='..............xx')
    for b, c in ((0, 'Dm'), (2, 'Bb'), (4, 'Dm'), (6, 'Gm'), (7, 'A')): s.hit(T(b), c, 100, 0.34, 33)
    s.line(['hn', 'tb'], T(1), q, 'D3:1.5 F3:.5 G3:1 A3:1 r:4 D3:1.5 F3:.5 A3:1 Bb3:1 r:4 Bb3:1.5 A3:.5 G3:1 A3:1', 92, 0.9); s.run('vln', T(7, 2), T(8), [69, 71, 73, 74, 76, 77, 79, 81, 82, 85], 74, 106)
    # the theme of the series, brass and violins
    s.line(['hn', 'tp'], T(8), q, MAIN, 100); s.line('vln', T(8), q, MAIN, 94, 0.96, 12); s.pad(['vla', 'vln2', 'tb'], T(8), q, MCH, 80, 57, 3, ['cb', 'tuba', 'vc'], 36, 98); s.pad(['choir'], T(10), q, 'F:2 C:2 Bb:4 A:2 D:2', 84, 60, 4, None)
    for b in (8, 10, 12): s.note('drum', T(b), 2, 49, 100); s.note('timp', T(b), 1, 38, 114)
    s.line(['tp', 'vln'], T(13), q, 'F5:1.5 E5:.5 D5:1 C5:1 D5:3 A4:1 Bb4:1.5 C5:.5 D5:1 E5:1', 94); s.pad(['vla', 'vln2', 'tb'], T(13), q, 'Bb:4 Dm:4 Gm:4', 84, 57, 3, ['cb', 'tuba', 'vc'], 36, 98); s.roll('timp', T(15, 2), T(16), 45, 30, 116); s.roll('drum', T(15, 2), T(16), 38, 16, 100, 0.05)
    # blows by minor thirds
    for i, c in enumerate(('Dm', 'Fm', 'Abm', 'Bm', 'Dm', 'Fm', 'Bb', 'A')): s.hit(T(16 + i), c, 98 + i, 0.3, 33); s.hit(T(16 + i, 1.5), c, 92, 0.2, 33, False); s.line(['tb', 'tuba'], T(16 + i, 2.5), q, 'C3:.5 C3:.5 D3:.5', 88, 0.7, {'Dm': 0, 'Fm': 3, 'Abm': 6, 'Bm': 9, 'Bb': 8, 'A': 7}[c] - (12 if c in ('Abm', 'Bm', 'Bb', 'A') else 0))
    s.line('trem', T(16), q, 'D5:4 F5:4 Ab5:4 B5:4 D6:8 F6:4 E6:4', 74); s.roll('timp', T(23), T(24), 45, 24, 118); s.note('rev', T(23) + 0.2, 4 * q - 0.2, 60, 108)
    # the enemy stops: half time, choir
    s.note('drum', T(24), 3, 49, 112); s.note('timp', T(24), 2, 38, 120); s.beat(T(24), q, 8, 0.5, taiko='X..x..x.', timp='x.......'); s.pad(['choir', 'choirl'], T(24), q, 'Dm:8 Bb:8 Gm:8 A:8', 86, 58, 4, ['cb', 'tuba', 'vc'], 33, 92); s.pad(['trem'], T(24), q, 'Dm:8 Bb:8 Gm:8 A:8', 66, 65, 3, None); s.line(['hn', 'tb'], T(24), q, 'D3:2 A3:3 G3:1 F3:1 C4:1 Bb3:4 A3:2 G3:2 D4:4 C4:2 Bb3:2 A3:6 C#4:2', 92)
    s.line('spicl', T(28), q, rep(T8('D3 D3 D3 D3', '.25'), 4), 60, 0.6); s.roll('drum', T(31), T(32), 38, 14, 108, 0.05)
    # everybody
    for b in range(32, 40, 2): s.line('spicl', T(b), q, T8(g1 + ' ' + g2), 96, 0.65); s.line('spic', T(b), q, T8(g1 + ' ' + g2), 82, 0.6, 12)
    s.beat(T(32), q, 8, 0.25, taiko='X.....x.x.x.x.x.', kick='X.....x...x.x...', snare='....X..o....X.oo', hat='x.x.x.x.x.x.x.x.', tamb='x.x.x.x.x.x.x.x.'); s.line(['tp', 'hn'], T(32), q, 'D5:1.5 A4:.5 D5:1 F5:1 E5:1.5 C5:.5 A4:2 Bb4:1.5 A4:.5 Bb4:1 D5:1 A4:4', 100); s.line('vln', T(32), q, 'D6:1.5 A5:.5 D6:1 F6:1 E6:1.5 C6:.5 A5:2 Bb5:1.5 A5:.5 Bb5:1 D6:1 A5:4', 92); s.pad(['vla', 'vln2', 'tb'], T(32), q, 'Dm:4 Am:4 Gm:4 Dm:4', 88, 57, 3, ['cb', 'tuba', 'vc'], 36, 100)
    s.line(['tp', 'hn'], T(36), q, 'F5:1.5 E5:.5 D5:1 C5:1 D5:1.5 Bb4:.5 G4:2 A4:2 C#5:2 E5:4', 100); s.line('vln', T(36), q, 'F6:1.5 E6:.5 D6:1 C6:1 D6:1.5 Bb5:.5 G5:2 A5:2 C#6:2 E6:4', 92); s.pad(['vla', 'vln2', 'tb'], T(36), q, 'Bb:4 Gm:4 A:8', 90, 57, 3, ['cb', 'tuba', 'vc'], 33, 102); s.pad(['choir'], T(36), q, 'Bb:4 Gm:4 A:8', 90, 60, 4, None); s.note('drum', T(32), 2, 49, 110); s.note('drum', T(36), 2, 57, 104); s.roll('timp', T(39), T(40), 45, 30, 120); s.run('harp', T(39, 2), T(40), [57, 61, 64, 69, 73, 76, 81, 85, 88], 60, 96, 3)
    s.hit(E, 'Dm', 114, 0.5, 38, True, True); s.hit(E + 1.5 * q, 'Bb', 110, 0.3, 34, False, True); s.hit(E + 2.5 * q, 'Dm', 120, 1.6, 38, True, True); s.note('taiko', E, 1, 40, 118); s.note('taiko', E + 2.5 * q, 1, 40, 122); s.note('bells', E + 2.5 * q, 3, 62, 90); s.dyn(ALL, (E - 0.02, 1), (E + 2.6 * q, 1), (E + 2.6 * q + 1.5, 0.15))


@mood(0.4412, 4, 40, [0, 8, 16, 24, 32], 1.0, 'Epico')
def epico(s, T, q, E):
    s.dyn(ALL, (0, 0.7), (T(8), 0.85), (T(16), 1), (T(40), 0.95))
    for i, c in enumerate(('D3 A3 D4 A3', 'Bb2 F3 Bb3 F3', 'F3 C4 F4 C4', 'C3 G3 C4 G3') * 2): s.line('spicl', T(i), q, T8(rep(c, 4), '.25'), 70 + 2 * i, 0.7)
    s.beat(T(0), q, 8, 0.25, taiko='X.....x.....x...', shk='xoXoxoXoxoXoxoXo'); s.line('hn', T(0), q, 'D4:3 A4:1 F4:3 D4:1 C4:3 F4:1 E4:4 D4:3 A4:1 Bb4:3 A4:1 A4:2 F4:2 G4:4', 84); s.pad(['vla', 'vln2'], T(0), q, 'Dm:4 Bb:4 F:4 C:4 Dm:4 Bb:4 F:4 C:4', 64, 57, 3, ['cb', 'vc'], 36, 80); s.roll('timp', T(7), T(8), 36, 20, 112); s.run('vln', T(7, 2), T(8), [72, 74, 76, 77, 79, 81, 83, 84], 70, 104)
    for a in (8, 24):
        s.line(['hn', 'tp'], T(a), q, MAIN, 100); s.line('vln', T(a), q, MAIN, 96, 0.96, 12); s.pad(['vla', 'vln2', 'tb'], T(a), q, MCH, 84, 57, 3, ['cb', 'tuba', 'vc'], 36, 98); s.pad(['choir'], T(a), q, MCH, 82, 60, 4, None)
        for i, c in enumerate(('D3 A3 D4 A3 D3 A3 D4 A3', 'G2 D3 G3 D3 G2 D3 G3 D3', 'F3 C4 F4 C4 C3 G3 C4 G3', 'Bb2 F3 Bb3 F3 Bb2 F3 Bb3 F3', 'A2 E3 A3 E3 D3 A3 D4 F#4')): s.line('spicl', T(a + i), q, T8(rep(c, 2), '.25'), 88, 0.7)
        s.beat(T(a), q, 8, 0.25, taiko='X.....x.x.....x.', kick='X.......X.......', snare='....X..o....X.oo', tamb='x.x.x.x.x.x.x.x.')
        for b in (0, 2, 5): s.note('drum', T(a + b), 2, 49, 102); s.note('timp', T(a + b), 1, 38, 114)
        s.line(['hn', 'tp'], T(a + 5), q, 'F5:2 E5:1 D5:1 C5:3 A4:1 D5:4', 98); s.line('vln', T(a + 5), q, 'F6:2 E6:1 D6:1 C6:3 A5:1 D6:4', 94); s.pad(['vla', 'vln2', 'tb', 'choir'], T(a + 5), q, 'Bb:4 F:4 G:2 A:2', 86, 57, 3, ['cb', 'tuba', 'vc'], 36, 98); s.line('spicl', T(a + 5), q, T8(rep('Bb2 F3 Bb3 F3', 4) + ' ' + rep('F2 C3 F3 C3', 4) + ' ' + rep('G2 D3 G3 D3', 2) + ' ' + rep('A2 E3 A3 E3', 2), '.25'), 86, 0.7)
    # the lullaby, turned into a hymn
    s.line(['vln', 'hn'], T(16), q, 'A4:2 G4:1 F4:1 C5:4 Bb4:2 A4:1 G4:1 D5:4 C5:2 A4:1 Bb4:1 G4:2 E4:2 F4:8', 96); s.line('tp', T(16), q, 'A4:2 G4:1 F4:1 C5:4 Bb4:2 A4:1 G4:1 D5:4 C5:2 A4:1 Bb4:1 G4:2 E4:2 F4:8', 84); s.pad(['choir', 'vla', 'vln2'], T(16), q, 'F:4 Am:4 Bb:4 Gm:4 F/C:4 C7:4 F:4 A:4', 90, 58, 4, ['cb', 'tuba', 'vc'], 36, 96); s.arp('harp', T(16), q, 'F:4 Am:4 Bb:4 Gm:4 F:4 C7:4 F:4 A:4', [0, 1, 2, 3, 4, 5, 6, 5], 0.5, 72, 53, 2.2); s.beat(T(16), q, 8, 0.5, taiko='X...x...', timp='x.......', snare='..x...xx'); s.note('drum', T(16), 2, 49, 108); s.note('bells', T(16), 3, 65, 84); s.roll('timp', T(23), T(24), 45, 24, 116)
    # the last hill
    for i, c in enumerate(('Dm', 'C/E', 'F', 'G', 'Bb', 'C', 'Asus4', 'A')): s.pad(BR, T(32 + i), q, f'{c}:3.6', 90 + i, 57, 3, ['cb', 'tuba', 'vc'], 36, 98); s.pad(STR + ['choir'], T(32 + i), q, f'{c}:3.9', 84 + i, 64, 4, None); s.note('timp', T(32 + i), 1, 36 + chord(c)[0] % 12, 108); s.note('drum', T(32 + i), 2, 49 if i % 2 == 0 else 57, 90)
    s.line('vln', T(32), q, 'F5:2 A5:2 G5:4 A5:2 C6:2 B5:4 D6:2 F6:2 E6:4 D6:4 C#6:4', 96); s.beat(T(32), q, 8, 0.25, taiko='X..x..x.X..x..x.', snare='x.xxx.x.x.xxx.x.', tamb='x.x.x.x.x.x.x.x.'); s.run('harp', T(39, 2), T(40), [57, 61, 64, 69, 73, 76, 81, 85, 88], 60, 98, 3); s.roll('timp', T(39), T(40), 45, 24, 118)
    for i, v in (('hn', 104), ('tp', 102), ('tb', 96)): s.line(i, E, q * 0.8, 'D4:.7 A4:1.3 G4:.5 F4:.5 C5:4', v, 1)
    s.line(['tp', 'vln'], E, q * 0.8, 'D5:.7 A5:1.3 G5:.5 F5:.5 C6:4', 98, 1); s.pad(['choir', 'vla', 'vln2'], E, q * 0.8, 'Dm:2 Bb:1 F:4', 98, 60, 4, ['cb', 'vc', 'tuba'], 36, 104)
    for t, p in ((0, 38), (2, 34), (3, 41)): s.note('timp', E + t * q * 0.8, 1, p, 118); s.note('drum', E + t * q * 0.8, 2, 49 if t != 2 else 57, 108); s.note('taiko', E + t * q * 0.8, 1, 45, 116)
    s.note('bells', E + 3 * q * 0.8, 3, 77, 90); s.dyn(ALL, (E - 0.02, 1), (E + 5 * q * 0.8, 0.95), (E + 7.4 * q * 0.8, 0.1))


@mood(0.6522, 4, 28, [0, 8, 16, 20], 0.5, 'Tensione')
def tensione(s, T, q, E):
    s.dyn(ALL, (0, 0.55), (T(8), 0.65), (T(14), 0.85), (T(16), 0.5), (T(24), 0.85), (T(28), 0.55))
    # clock, string harmonics, a low step
    s.beat(T(0), q, 28, 0.5, wood='x.o.x.o.'); s.line('trem', T(0), q, 'G5:8 Ab5:8 G5:4 F#5:4 G5:8', 44); s.line('trem', T(0), q, 'C5:8 C5:8 C5:8 B4:8', 40); s.line('pizzb', T(0), q, rep('C2:1.5 C2:.5 r:1 G1:1 C2:1.5 Eb2:.5 r:1 Db2:1', 4), 88, 0.6); s.line('bsn', T(1), q, 'r:2 C3:.5 Eb3:.5 D3:1 r:6 C3:.5 Eb3:.5 F#3:1 r:6 C3:.5 Eb3:.5 D3:1 r:2 Ab2:2 G2:2', 72, 0.9); s.pad(['choirl'], T(4), q, 'Cm:8 Fm/C:4 G7/C:4', 42, 52, 3, 'cb', 36, 48)
    s.line('spicl', T(8), q, rep(T8('C3 C3 Db3 C3 C3 C3 F#3 F3'), 8), 66, 0.55); s.pad(['trem'], T(8), q, 'Cm:4 Db/C:4 Cm:4 Ddim/C:4 Ab/C:4 F#dim/C:4 G7/B:4 G7/B:4', 56, 62, 3, LOW, 36, 60); s.line('cl', T(8), q, 'r:1 G3:1 Ab3:1 G3:1 r:1 F3:1 Ab3:1 F3:1 r:1 G3:1 C4:1 B3:1 r:1 D4:1 F4:1 Ab4:1', 66); s.line(['hn', 'tb'], T(12), q, 'C3:2 G3:1 Ab3:1 F#3:3 F#3:1 G3:4 B3:4', 80); s.beat(T(8), q, 8, 0.5, taiko='x..o..x.', timp='x.......'); s.roll('timp', T(15), T(16), 43, 12, 96); s.note('rev', T(15) + 0.4, 4 * q - 0.4, 60, 92)
    # everything holds its breath
    s.note('taiko', T(16), 2, 38, 100); s.line('vln', T(16), q, 'C6:8 Db6:4 C6:4', 34); s.line('svc', T(16, 1), q, 'C3:2 Eb3:1 F#3:2 F3:1 D3:2 Eb3:1 C3:4', 66); s.pad(['ooh'], T(16), q, 'Cm:8 Abmaj7:4 G:4', 44, 58, 4, 'cb', 36, 50); s.line('pno', T(16), q, 'C2+G2:4 r:4 Ab1+Eb2:4 G1+D2:4', 64, 1.2); s.line('cel', T(17), q, 'G5:.5 Ab5:.5 F#5:2 r:5 Eb5:.5 F5:.5 D5:2', 50, 1.6)
    s.line('spicl', T(20), q, rep(T8('C3 C3 Db3 C3 Eb3 C3 F#3 F3'), 4) + ' ' + rep(T8('C3 Db3 C3 Eb3 C3 F#3 F3 Eb3 C3 Db3 C3 Eb3 G3 F#3 F3 Eb3', '.25'), 4), 74, 0.55); s.pad(['trem'], T(20), q, 'Cm:4 Dbmaj7/C:4 Cdim7:4 Cdim7:4 Fm/C:4 Ddim7/C:4 G7:4 G7:4', 64, 62, 4, LOW, 36, 70); s.line(['hn', 'tb'], T(20), q, 'C3:2 G3:1 Ab3:1 F#3:4 C3:2 Eb3:1 F#3:1 A3:4 Ab3:2 C4:1 F4:1 D4:4 G3:4 r:4', 86); s.beat(T(20), q, 7, 0.5, taiko='X..x..x.', timp='x...x...', snare='......oo'); s.line('vln', T(24), q, 'C5:4 D5:4 F5:4 r:4', 74); s.run('vla', T(26), T(27), [55, 56, 58, 59, 61, 62, 64, 65, 67, 68, 70, 71], 60, 96); s.roll('timp', T(26), T(27), 43, 14, 110); s.hit(T(27), 'G7', 84, 0.25, 31, False)
    s.hit(E, 'Cm', 100, 0.24, 36, False); s.line('cb', E, 1, 'C2:2.6', 74); s.line('trem', E, 1, 'G5+Ab5:2.4', 58); s.note('taiko', E, 2, 36, 112); s.line('pnol', E, 1, 'C1+C2:3', 88); s.dyn(ALL, (E - 0.02, 0.9), (E + 0.3, 0.55), (E + 2.5, 0))


@mood(0.7059, 4, 24, [0, 8, 16], 0.5, 'Oscuro')
def oscuro(s, T, q, E):
    s.dyn(ALL, (0, 0.6), (T(8), 0.75), (T(15), 1), (T(16), 0.6), (T(23), 1), (T(24), 0.6)); prog = 'Cm:4 Ab:2 G:2 Cm:4 Db:2 G:2 Fm:4 Cm:4 Ab:2 F#dim:2 G:4'
    s.beat(T(0), q, 16, 0.5, timp='X..x....', taiko='x.......'); s.pad(['org', 'choirl'], T(0), q, prog, 58, 52, 3, ['cb', 'tuba'], 36, 66); s.line('tb', T(0), q, KING + ' C4:2 Eb4:1 D4:1 Db4:2 B3:2 C4:3 Ab3:1 G3:4 Ab3:2 A3:2 B3:4', 76); s.note('bells', T(0), 3, 60, 88); s.note('bells', T(4), 3, 53, 80)
    s.pad(['choir', 'vla', 'vln2'], T(8), q, prog, 76, 58, 4, ['cb', 'tuba', 'vc'], 36, 84); s.line(['hn', 'tb'], T(8), q, 'C4:2 G4:1 Ab4:1 F#4:2 G4:2 C5:2 Eb5:1 D5:1 Db5:2 B4:2 C5:3 Ab4:1 G4:4 Ab4:2 A4:2 B4:4', 86); s.line('spicl', T(8), q, rep(T8('C3 C3 G3 C3 Ab3 G3 F#3 G3'), 4) + ' ' + rep(T8('F2 F2 C3 F2 C3 G2 Eb3 C3'), 2) + ' ' + rep(T8('Ab2 Ab2 Eb3 Ab2 G2 G2 D3 G2'), 2), 74, 0.6); s.beat(T(8), q, 8, 0.25, snare='o.o.ooo.o.o.o.oo'); s.note('drum', T(8), 2, 49, 92); s.roll('timp', T(15), T(16), 43, 20, 112); s.arp('harp', T(12), q, 'Fm:4 Cm:4 Ab:2 F#dim:2 G:4', [0, 1, 2, 3, 4, 5, 6, 7], 0.25, 58, 48, 3)
    # the throne is empty: one voice
    s.line('ob', T(16), q, 'G4:1.5 Ab4:.5 G4:1 Eb4:1 F4:2 D4:2 Eb4:1.5 F4:.5 Eb4:1 C4:1 B3:4', 62); s.pad(['vla', 'choirl'], T(16), q, 'Cm:4 Bb/D:4 Ab:4 G:4', 46, 53, 3, LOW, 36, 50); s.line('pno', T(16), q, 'C3+G3:4 D3+Bb3:4 C3+Ab3:4 B2+G3:4', 46, 1.1); s.pad(['org', 'choir', 'tb'], T(20), q, 'Fm:4 Db:4 F#dim:4 G7:4', 78, 55, 4, ['cb', 'tuba', 'vc'], 36, 88); s.line('hn', T(20), q, 'C4:2 F4:1 Ab4:1 Ab4:2 F4:2 F#4:2 C5:2 B4:4', 82); s.beat(T(20), q, 4, 0.5, timp='X..x..x.', taiko='X...x...'); s.roll('timp', T(23), T(24), 43, 20, 114); s.note('rev', T(23) + 0.5, 4 * q - 0.5, 60, 100)
    s.hit(E, 'Cm', 108, 2.2, 36, True, True); s.pad(['org'], E, 1, 'C5:2.6', 74, 48, 3, ['cb'], 36, 84); s.note('bells', E, 3, 60, 100); s.note('taiko', E, 2, 38, 118); s.dyn(ALL, (E - 0.02, 1), (E + 1.2, 0.8), (E + 2.8, 0))


@mood(0.9091, 3, 28, [0, 8, 16, 20], 0.0, 'Triste')
def triste(s, T, q, E):
    ch = 'Dm:3 A/C#:3 Dm/C:3 Bb:3 Gm:3 Dm/A:3 E7/G#:3 A:3'; s.dyn(ALL, (0, 0.4), (T(6), 0.55), (T(8), 0.45), (T(14), 0.75), (T(16), 0.4), (T(20), 0.55), (T(25), 0.8), (T(28), 0.4))
    s.line('pno', T(0), q, 'D3:.5 A3:.5 D4:.5 F4:.5 D4:.5 A3:.5 C#3:.5 A3:.5 C#4:.5 E4:.5 C#4:.5 A3:.5 C3:.5 A3:.5 D4:.5 F4:.5 D4:.5 A3:.5 Bb2:.5 F3:.5 Bb3:.5 D4:.5 Bb3:.5 F3:.5 G2:.5 D3:.5 G3:.5 Bb3:.5 G3:.5 D3:.5 A2:.5 D3:.5 F3:.5 A3:.5 F3:.5 D3:.5 G#2:.5 D3:.5 E3:.5 B3:.5 E3:.5 D3:.5 A2:.5 E3:.5 A3:.5 C#4:.5 A3:.5 E3:.5', 50, 1.5); s.line('svc', T(0), q, 'F4:1 E4:.5 D4:.5 A4:1 G4:2 E4:1 F4:1 E4:.5 D4:.5 Bb4:1 A4:3 G4:1 F4:.5 E4:.5 D4:1 F4:2 D4:1 E4:1 D4:.5 B3:.5 E4:1 C#4:3', 80, 1, -12)
    s.pad(STR, T(8), q, ch, 58, 57, 3, LOW, 38, 58); s.line('svln', T(8), q, 'A4:1.5 G4:.5 F4:1 E4:2 A4:1 D5:1.5 C5:.5 A4:1 Bb4:3 Bb4:1 A4:1 G4:1 F4:2 A4:1 G#4:1 B4:1 D5:1 C#5:3', 74); s.arp('harp', T(8), q, 'Dm:3 A:3 Dm:3 Bb:3 Gm:3 Dm:3 E7:3 A:3', [0, 1, 2, 3, 4, 3], 0.5, 40, 50, 2.4)
    # the lullaby comes back in the minor, alone
    s.line('pno', T(16), q, 'F4:1 E4:.5 D4:.5 A4:1 G4:1 F4:.5 E4:.5 Bb4:1 A4:1 F4:.5 G4:.5 E4:1 D4:3', 62, 1.4); s.pad(['ooh'], T(16), q, 'Dm:3 Gm:3 A7:3 Dm:3', 38, 57, 4, 'cb', 38, 44); s.line('pnol', T(16), q, 'D2+A2:3 G2+D3:3 A2+E3:3 D2+A2:3', 44, 1)
    s.pad(STR, T(20), q, 'Bb:3 C:3 F/A:3 Dm:3 Gm:3 A7:3 Dm:3 A7:3', 66, 58, 3, LOW, 36, 66); s.line(['svc'], T(20), q, 'D4:1.5 Eb4:.5 D4:1 C4:1.5 Bb3:.5 G3:1 A3:1.5 C4:.5 F4:1 E4:1 D4:2 D4:1 Bb3:1 G3:1 A3:1 C#4:1 E4:1 D4:3 C#4:3', 82); s.line('ob', T(22), q, 'C5:2 A4:1 F4:3 Bb4:2 G4:1 A4:2 G4:1 F4:3 E4:3', 56); s.line('hn', T(20), q, 'F3:3 E3:3 F3:3 A3:3 Bb3:3 G3:3 F3:3 E3:3', 54)
    s.pad(STR, E, q, 'Dm:3', 54, 57, 3, LOW, 38, 56); s.line('pno', E, q, 'D3:.5 A3:.5 D4:.5 F4:.5 A4:1.6', 52, 2); s.line('svc', E, q, 'D3:3', 64); s.dyn(ALL, (E - 0.02, 0.6), (E + 1, 0.55), (E + 3, 0))


@mood(0.8333, 3, 28, [0, 4, 12, 20], 0.0, 'Tenero')
def tenero(s, T, q, E):
    s.dyn(ALL, (0, 0.35), (T(4), 0.5), (T(12), 0.6), (T(18), 0.8), (T(20), 0.5), (T(28), 0.35)); s.line('mbox', T(0), q, LUL, 66, 2, 12); s.pad(['ooh'], T(0), q, LCH, 36, 60, 3, 'cb', 41, 40); s.line('vib', T(0), q, 'F4+A4:3 G4+Bb4:3 E4+Bb4:3 F4+A4:3', 40, 1)
    s.line('pno', T(4), q, LUL, 72, 1.3); s.pad(STR, T(4), q, LCH, 50, 60, 3, LOW, 41, 54); s.arp('harp', T(4), q, LCH, [0, 2, 3, 5, 3, 2], 0.5, 48, 53, 2.2); s.line('svc', T(5), q, 'D4:2 F4:1 E4:1.5 F4:.5 G4:1 A4:3', 66)
    s.line('fl', T(8), q, 'C5:1.5 D5:.5 F5:1 E5:2 C5:1 D5:1.5 C5:.5 A4:1 G4:3', 66); s.pad(STR, T(8), q, 'Dm:3 Am:3 Bb:3 C:3', 54, 60, 3, LOW, 36, 56); s.arp('harp', T(8), q, 'Dm:3 Am:3 Bb:3 C:3', [0, 2, 3, 4, 3, 2], 0.5, 48, 53, 2.2); s.line('pno', T(8), q, 'D4+F4:3 C4+E4:3 Bb3+D4:3 C4+E4:3', 44, 1)
    s.line('svln', T(12), q, 'A5:1.5 G5:.5 F5:1 E5:1 F5:1 G5:1 A5:1.5 Bb5:.5 C6:1 A5:3 D6:1.5 C6:.5 Bb5:1 A5:2 F5:1 G5:1.5 A5:.5 G5:1 G5:3', 74, 1, -12); s.pad(STR, T(12), q, 'F:3 C/E:3 Dm:3 Am:3 Bb:3 F/A:3 Gm7:3 C7:3', 60, 60, 3, LOW, 36, 62); s.line('hn', T(12), q, 'F3:3 G3:3 A3:3 C4:3 D4:3 C4:3 Bb3:3 E4:3', 58); s.arp('harp', T(12), q, 'F:3 C:3 Dm:3 Am:3 Bb:3 F:3 Gm7:3 C7:3', [0, 1, 2, 3, 4, 5], 0.5, 52, 53, 2.4)
    s.line('vln', T(20), q, LUL, 72, 1, 12); s.line('cl', T(20), q, LUL, 58); s.pad(['vla', 'vln2'], T(20), q, LCH, 56, 57, 3, LOW, 41, 58); s.arp('harp', T(20), q, LCH, [0, 2, 3, 5, 3, 2], 0.5, 50, 53, 2.2); s.line('cel', T(24), q, 'C6:1 A5:.5 G5:.5 F5:1 D6:2 Bb5:1 C6:1 G5:1 E5:1 F5:3', 54, 1.5); s.pad(['ooh', 'vla'], T(24), q, 'F/A:3 Bb:3 C7:3 F:3', 46, 58, 3, LOW, 36, 48); s.line('pno', T(24), q, 'A3+C4:3 Bb3+D4:3 Bb3+E4:3 A3+C4:3', 46, 1)
    s.line('mbox', E, q * 0.9, 'C6:.5 A5:.5 F5:2.4', 58, 2.4); s.pad(STR, E, q, 'Fadd9:3', 48, 60, 3, LOW, 41, 50); s.arp('harp', E, q, 'F:1.5', [0, 2, 3, 4, 5, 7], 0.25, 50, 53, 5); s.dyn(ALL, (E - 0.02, 0.55), (E + 1.2, 0.5), (E + 3, 0))


@mood(0.75, 4, 24, [0, 8, 16], 0.0, 'Meraviglia')
def meraviglia(s, T, q, E):
    c1 = 'Bb:4 C/Bb:4 Am7:4 Dm:4 Gm7:4 C7:4 F:4 F:4'; s.dyn(ALL, (0, 0.35), (T(7), 0.7), (T(8), 0.6), (T(15), 1), (T(16), 0.75), (T(20), 0.9), (T(24), 0.35))
    s.arp('harp', T(0), q, c1, [0, 1, 2, 3, 4, 5, 6, 7, 8, 7, 6, 5, 4, 3, 2, 1], 0.25, 56, 46, 3); s.arp('cel', T(0), q, c1, [4, None, 6, None, 5, None, 7, None], 0.5, 52, 60, 2); s.pad(['ooh', 'vln2', 'vln'], T(0), q, c1, 48, 62, 3, LOW, 34, 48); s.line('hn', T(2), q, 'C4:2 E4:1 G4:1 F4:3 D4:1 Bb3:2 D4:1 F4:1 E4:4 A4:3 G4:1 F4:4', 64); s.line('glock', T(0, 2), q, 'F5:1 D6:1 r:2 E5:1 C6:1 r:2 E5:1 A5:1 r:2 F5:1 A5:1', 46, 2)
    c2 = 'F:4 Db:4 Ab:4 Eb:4 Bb:4 F/A:4 Gm7:4 C:4'; s.pad(['choir', 'vla', 'vln2'], T(8), q, c2, 74, 60, 4, ['cb', 'vc', 'tuba'], 34, 76); s.line(['vln'], T(8), q, 'C5:3 F5:1 F5:2 Ab5:2 C6:3 Bb5:1 G5:4 F5:2 Bb5:2 A5:3 C6:1 Bb5:2 D6:2 E6:4', 84); s.line('hn', T(8), q, 'C4:3 F4:1 F4:2 Ab4:2 Eb4:4 G4:2 Bb4:2 D4:2 F4:2 C5:4 D4:2 Bb4:2 G4:4', 80); s.arp('harp', T(8), q, c2, [0, 1, 2, 3, 4, 5, 6, 7], 0.25, 62, 48, 3); s.note('drum', T(8), 2, 49, 74); s.note('timp', T(8), 1, 41, 96); s.roll('timp', T(15), T(16), 36, 14, 108); s.roll('drum', T(15), T(16), 49, 8, 64); s.run('fl', T(15, 2), T(16), [72, 74, 76, 77, 79, 81, 83, 84], 60, 84)
    s.line(['vln', 'fl'], T(16), q, 'A5:2 G5:1 F5:1 C6:4 Bb5:2 A5:1 G5:1 D6:4 C6:2 A5:1 Bb5:1 G5:4 F5:8', 82); s.pad(['choir', 'vla', 'vln2'], T(16), q, 'F:4 Am:4 Bb:4 Gm:4 F/C:4 C7:4 Dbmaj7:4 Eb:4', 70, 58, 4, ['cb', 'vc', 'tuba'], 36, 74); s.arp('harp', T(16), q, 'F:4 Am:4 Bb:4 Gm:4 F:4 C7:4 Dbmaj7:4 Eb:4', [0, 1, 2, 3, 4, 5, 6, 7], 0.25, 58, 48, 3); s.line('hn', T(16), q, 'F4:4 E4:4 D4:4 G4:4 A4:4 E4:4 F4:4 G4:4', 72); s.note('timp', T(16), 1, 41, 104); s.note('drum', T(16), 2, 49, 84); s.arp('glock', T(20), q, 'F:4 C7:4 Dbmaj7:4 Eb:4', [2, 4, 5, 7], 0.5, 42, 65, 2)
    s.pad(['choir', 'vla', 'vln2', 'vln'], E, 1, 'F:3', 74, 60, 4, ['cb', 'vc', 'tuba'], 41, 78); s.run('harp', E, E + 0.8, [53, 57, 60, 65, 69, 72, 77, 81, 84, 89], 60, 86, 5); s.note('bells', E, 3, 77, 74); s.note('glock', E + 0.8, 2, 96, 50); s.note('timp', E, 1, 41, 96); s.dyn(ALL, (E - 0.02, 0.85), (E + 1, 0.75), (E + 3, 0))


@mood(0.4225, 4, 40, [0, 8, 16, 24, 32], 0.0, 'Allegro')
def allegro(s, T, q, E):
    s.dyn(ALL, (0, 0.75), (T(40), 0.8)); riff = T8(RIFF); bass = 'A2:1 r:1 A2:1 E2:1 A2:1 r:1 C3:1 A2:1 D3:1 r:1 D3:1 A2:1 F2:1 F3:1 G2:1 G3:1'; chs = 'Am Am Am Am Am Am Am Am D D D D F F G G'.split()
    for a in (0, 4, 16, 32, 36):
        s.line('mar', T(a), q, riff, 82, 0.8); s.line('pizz', T(a), q, riff, 66, 0.7, -12); s.line('pizzb', T(a), q, bass, 94, 0.8)
        for b, c in enumerate(chs): s.pad(['spic'], T(a, b + 0.5), q, f'{c}:.3', 58, 62, 3, None, leg=1)
    s.beat(T(0), q, 8, 0.25, shk='xoXoxoXoxoXoxoXo', bongo='x..x..x...x.x.x.', conga='....x.......x.xx'); s.beat(T(4), q, 4, 0.25, clap='....x.......x...', kick='x.......x.x.....'); s.line('fl', T(4), q, 'r:8 A5:1.5 G5:.5 F#5:1 D5:1 F5:.5 A5:.5 C6:1 B5:.5 G5:.5 D6:1', 74)
    # clarinet and bassoon tell a joke
    s.line('cl', T(8), q, 'E4:.5 A4:.5 C5:1 B4:.5 A4:.5 E4:1 F4:.5 A4:.5 C5:1 r:2 D4:.5 F4:.5 A4:1 G4:.5 F4:.5 D4:1 E4:.5 G#4:.5 B4:1 r:2 E4:.5 A4:.5 C5:1 E5:.5 D5:.5 C5:1 D5:.5 C5:.5 A4:1 r:2 F4:.5 A4:.5 D5:1 C5:.5 B4:.5 G#4:1 A4:3 r:1', 76, 0.85); s.line('bsn', T(8), q, 'r:6 F2:.5 A2:.5 C3:1 r:6 E2:.5 G#2:.5 B2:1 r:6 D3:.5 F3:.5 A3:1 r:4 A2:1 E2:1 A2:1 r:1', 80, 0.8); s.line('pizzb', T(8), q, 'A2:1 E3:1 A2:1 E3:1 F2:1 C3:1 F2:1 C3:1 D3:1 A2:1 D3:1 A2:1 E3:1 B2:1 E2:1 E3:1 A2:1 E3:1 A2:1 E3:1 D3:1 A2:1 D3:1 A2:1 F2:1 D3:1 E2:1 E3:1 A2:1 E2:1 A2:1 r:1', 82, 0.7); s.beat(T(8), q, 8, 0.5, shk='oxoxoxox', rim='..x...x.', wood_='......xo')
    for i, c in enumerate('Am Am F F Dm Dm E7 E7 Am Am Dm Dm F E7 Am Am'.split()): s.pad(['pizz'], T(8, 2 * i + 0.5), q, f'{c}:.4', 52, 60, 3, None, leg=1); s.pad(['pizz'], T(8, 2 * i + 1.5), q, f'{c}:.4', 48, 60, 3, None, leg=1)
    s.beat(T(16), q, 4, 0.25, shk='xoXoxoXoxoXoxoXo', bongo='x..x..x...x.x.x.', conga='....x.......x.xx', clap='....x.......x...', kick='X.......x.x.....'); s.line(['tp'], T(16), q, 'A4:.5 r:.5 A4:.5 r:.5 C5:1 A4:1 G4:.5 r:.5 A4:.5 r:2.5 A4:.5 r:.5 A4:.5 r:.5 D5:1 C5:1 A4:2 r:2', 70, 0.7)
    # strings with a big smile
    s.line(['vln'], T(20), q, 'C5:1.5 D5:.5 E5:2 G5:1.5 E5:.5 D5:2 F5:1.5 E5:.5 D5:1 C5:1 D5:4', 84); s.line('cl', T(20), q, 'C5:1.5 D5:.5 E5:2 G5:1.5 E5:.5 D5:2 F5:1.5 E5:.5 D5:1 C5:1 D5:4', 62); s.pad(['vla', 'vln2'], T(20), q, 'F:4 C:4 Dm:4 G:4', 62, 57, 3, None); s.line('pizzb', T(20), q, 'F2:1 C3:1 F2:1 A2:1 C3:1 G2:1 C3:1 E3:1 D3:1 A2:1 D3:1 F3:1 G2:1 D3:1 G2:1 B2:1', 92, 0.8); s.beat(T(20), q, 12, 0.25, shk='xoXoxoXoxoXoxoXo', clap='....x.......x...', kick='X.....x.X.......')
    s.line(['vln'], T(24), q, 'C5:1.5 D5:.5 E5:2 G5:1.5 A5:.5 C6:2 A5:1.5 G5:.5 F5:1 E5:1 D5:2 E5:2', 86); s.line('fl', T(24), q, 'C6:1.5 D6:.5 E6:2 G6:1.5 A6:.5 G6:2 A5:1.5 G5:.5 F5:1 E5:1 D5:2 E5:2', 58); s.pad(['vla', 'vln2'], T(24), q, 'F:4 C/E:4 Dm:4 E7:4', 64, 57, 3, None); s.line('pizzb', T(24), q, 'F2:1 C3:1 F2:1 A2:1 E2:1 G2:1 C3:1 E3:1 D3:1 A2:1 D3:1 F3:1 E2:1 B2:1 E3:1 E2:1', 92, 0.8)
    s.line('xyl', T(28), q, riff, 66, 0.6); s.line('pizzb', T(28), q, bass, 90, 0.7); s.line('bsn', T(28), q, bass, 66, 0.7); s.beat(T(32), q, 8, 0.25, shk='xoXoxoXoxoXoxoXo', bongo='x..x..x...x.x.x.', conga='....x.......x.xx', clap='....x.......x...', kick='X.......x.x.....'); s.line(['tp', 'vln'], T(36), q, 'E5:1.5 D5:.5 C5:1 A4:1 C5:.5 D5:.5 E5:1 G5:2 F#5:1.5 E5:.5 D5:1 A4:1 C5:2 D5:2', 78)
    s.line(['pizz', 'mar'], E, q, 'E4+G#4:.5 A4+C5:.5 r:.5 A4+E5:.6', 96, 0.8); s.line('pizzb', E, q, 'E2:.5 A2:.5 r:.5 A2:.6', 100, 0.8); s.line(['cl', 'fl'], E, q, 'B4:.5 C5:.5 r:.5 A4:.8', 74, 0.8); s.note('drum', E + 1.5 * q, 1, 81, 76); s.note('drum', E + 1.5 * q, 0.4, 36, 100)


@mood(0.7895, 4, 24, [0, 8, 16], 0.0, 'Mistero')
def mistero(s, T, q, E):
    s.dyn(ALL, (0, 0.4), (T(8), 0.55), (T(15), 0.75), (T(16), 0.45), (T(23), 0.7), (T(24), 0.4)); s.line('cel', T(0), q, VESNA + ' ' + VESNA.replace('G5:.5 E5:.5 B4:1', 'F#5:.5 A5:.5 B5:1'), 64, 1.6); s.line('vib', T(0), q, 'E4:4 E4:4 D#4:4 E4:4', 40, 1); s.pad(['vla', 'vln2'], T(0), q, 'Em:4 Am/E:4 B7/E:4 Em:4', 42, 55, 3, 'cb', 40, 56); s.beat(T(0), q, 8, 0.5, tri='x.......', wood='....o..o')
    s.line('bsn', T(4), q, 'E2:1 r:1 G2:.5 F#2:.5 E2:1 C3:1 r:1 B2:.5 A2:.5 F#2:1 G2:1 r:1 A2:.5 B2:.5 C3:1 B2:4', 72, 0.8); s.line('pizz', T(4), q, rep('r:1 E4+G4:.5 r:.5 r:1 E4+G4:.5 r:.5', 1) + ' ' + rep('r:1 E4+A4:.5 r:.5 r:1 E4+A4:.5 r:.5', 1) + ' ' + rep('r:1 E4+G4:.5 r:.5 r:1 E4+C5:.5 r:.5', 1) + ' ' + rep('r:1 D#4+A4:.5 r:.5 r:1 D#4+B4:.5 r:.5', 1), 52, 0.6); s.line('cl', T(4, 2), q, 'B3:.5 E4:.5 G4:1 r:2 A3:.5 C4:.5 E4:1 r:2 G3:.5 C4:.5 E4:1 r:2 F#3:.5 B3:.5 D#4:1', 60)
    s.pad(['trem'], T(8), q, 'Em:4 C/E:4 Am6/E:4 F#dim/E:4 Em:4 Fmaj7/E:4 B7/D#:4 B7:4', 54, 62, 3, LOW, 40, 58); s.line('svla', T(8), q, 'B3:1.5 E4:.5 G4:1 F#4:1 E4:3 C4:1 C4:1.5 E4:.5 A4:1 G4:1 F#4:4 G4:1.5 F#4:.5 E4:1 B3:1 C4:2 A4:2 F#4:2 D#4:2 B3:4', 74); s.line('cel', T(8), q, 'r:2 B5:.5 G5:.5 E5:1 r:2 C6:.5 G5:.5 E5:1 r:2 A5:.5 F#5:.5 E5:1 r:2 A5:.5 F#5:.5 C5:1 r:2 B5:.5 G5:.5 E5:1 r:2 A5:.5 E5:.5 C5:1 r:2 A5:.5 F#5:.5 D#5:1 r:4', 54, 1.8); s.beat(T(8), q, 8, 0.5, timp='x.......', wood='..o..o..'); s.line('hn', T(12), q, 'E3:3 G3:1 F3:2 A3:2 B3:4 A3:2 F#3:2', 62); s.note('rev', T(15) + 1, 4 * q - 1, 60, 84)
    s.pad(['choirl', 'ooh'], T(16), q, 'Em:4 Cm/Eb:4 Em:4 Bbm/Db:4', 46, 55, 4, 'cb', 36, 52); s.line('cel', T(16), q, 'B4:.5 E5:.5 G5:3 C5:.5 Eb5:.5 G5:3 B4:.5 E5:.5 G5:3 Bb4:.5 Db5:.5 F5:3', 62, 1.4); s.line('fl', T(17, 2), q, 'G5:.5 F#5:.5 Eb5:1 r:6 F5:.5 E5:.5 Db5:1', 50); s.line('pnol', T(16), q, 'E1+E2:4 Eb1+Eb2:4 E1+E2:4 Db1+Db2:4', 56, 1)
    s.line(['cel', 'pizz'], T(20), q, VESNA + ' ' + VESNA, 60, 1.2); s.pad(['vla', 'vln2', 'vln'], T(20), q, 'Em:4 Am/E:4 F#dim7:4 B7:4', 56, 57, 3, LOW, 36, 62); s.line('bsn', T(20), q, 'E2:1 r:1 E2:1 D#2:1 A2:1 r:1 C3:1 A2:1 F#2:1 r:1 A2:1 C3:1 B2:1 A2:1 F#2:1 D#2:1', 72, 0.7); s.roll('timp', T(22), T(23), 47, 8, 62); s.beat(T(20), q, 4, 0.5, wood='x..x..x.', tri='x...x...')
    s.line('cel', E, 0.6, 'B4:.5 E5:.5 A#5:3', 60, 2); s.pad(['choirl', 'vla'], E, 1, 'Em:2.6', 46, 52, 3, 'cb', 40, 60); s.line('pnol', E, 1, 'E1+E2:2.6', 66); s.dyn(ALL, (E - 0.02, 0.6), (E + 1, 0.5), (E + 2.8, 0))


@mood(0.6818, 4, 24, [0, 8, 16], 0.0, 'Calmo')
def calmo(s, T, q, E):
    p1 = 'F:4 Bb/F:4 F:4 Gm7:2 C:2 Dm:4 Bb:4 F/C:2 C7:2 F:4'; s.dyn(ALL, (0, 0.45), (T(8), 0.55), (T(14), 0.7), (T(16), 0.5), (T(24), 0.45)); s.arp('harp', T(0), q, p1.replace('/F', '').replace('/C', ''), [0, 2, 3, 4, 5, 4, 3, 2], 0.5, 50, 50, 2.2); s.line('cl', T(0), q, 'r:1 C4:1 F4:1 G4:1 A4:3 G4:1 F4:1 D4:1 C4:1 A3:1 Bb3:2 C4:2 F4:1 E4:.5 F4:.5 D4:2 D4:1 F4:1 Bb4:2 A4:1 F4:1 G4:2 F4:4', 66); s.pad(['vla', 'vln2'], T(0), q, p1, 42, 57, 3, LOW, 41, 46)
    p2 = 'Bb:4 F/A:4 Gm7:4 F:4 Bb:4 C:4 Am7:2 Dm:2 Gm7:2 C7:2'; s.pad(STR, T(8), q, p2, 52, 58, 3, LOW, 34, 54); s.line('ob', T(8), q, 'D5:2 C5:1 Bb4:1 A4:3 C5:1 Bb4:1.5 A4:.5 G4:1 Bb4:1 A4:4 D5:2 F5:1 D5:1 E5:2 G5:2 E5:1 C5:1 F5:2 D5:2 E5:2', 62); s.line('pizz', T(8), q, rep('D4:.5 F4:.5 Bb4:.5 F4:.5 D4:.5 F4:.5 Bb4:.5 F4:.5', 1) + ' ' + rep('C4:.5 F4:.5 A4:.5 F4:.5', 2) + ' ' + rep('Bb3:.5 D4:.5 G4:.5 D4:.5', 2) + ' ' + rep('A3:.5 C4:.5 F4:.5 C4:.5', 2) + ' ' + rep('D4:.5 F4:.5 Bb4:.5 F4:.5', 2) + ' ' + rep('E4:.5 G4:.5 C5:.5 G4:.5', 2) + ' C4:.5 E4:.5 A4:.5 E4:.5 D4:.5 F4:.5 A4:.5 F4:.5 Bb3:.5 D4:.5 G4:.5 D4:.5 Bb3:.5 E4:.5 G4:.5 E4:.5', 56, 0.8); s.line('hn', T(12), q, 'F3:4 G3:4 A3:2 A3:2 Bb3:2 Bb3:2', 52)
    s.line('pno', T(16), q, 'A4:1.5 G4:.5 F4:1 C4:1 D4:3 F4:1 C5:1.5 Bb4:.5 A4:1 F4:1 G4:4 A4:1.5 Bb4:.5 C5:1 A4:1 D5:2 C5:1 Bb4:1 A4:2 G4:2 F4:4', 62, 1.2); s.arp('harp', T(16), q, 'F:4 Bb:4 F:4 C:4 Dm:4 Bb:4 F:2 C7:2 F:4', [0, 2, 3, 4, 3, 2, 3, 2], 0.5, 44, 50, 2.2); s.pad(['vla', 'vln2'], T(16), q, 'F:4 Bb/D:4 F/C:4 C:4 Dm:4 Bb:4 F/C:2 C7:2 F:4', 44, 57, 3, LOW, 36, 46); s.line('fl', T(20), q, 'r:4 F5:2 E5:1 D5:1 C5:2 Bb4:2 A4:4', 50)
    s.pad(STR, E, q, 'Fadd9:4', 48, 58, 3, LOW, 41, 50); s.arp('harp', E, q, 'F:2', [0, 2, 3, 4, 5, 6, 7, 8], 0.25, 50, 50, 6); s.line('cl', E, q, 'C5:4', 50); s.dyn(ALL, (E - 0.02, 0.55), (E + 1, 0.5), (E + 2.8, 0))


# ------------------------------------------------------------------ playing them
HALL = dict(s=(2.1, -8.5), w=(2.3, -8), k=(2.0, -9), p=(1.8, -12)); BALANCE = dict(s=10.5, w=9, k=12.5, p=9); LEAD, OVER, REST, END = 0.2, 0.6, 0.35, 5.2
def play(a):
    name, font, out, wav = a; t_ = time.time(); m = MOODS[name]; q, per, bars = m['beat'], m['per'], m['bars']; L = q * per * bars; E = L + 6.0; s = Piece(seed=len(name)); m['f'](s, lambda b, k=0.0: (b * per + k) * q, q, E); st = s.render(font, E + END + 3)
    mix = np.zeros((n(E + END + 3), 2))
    for k, x in st.items():
        x = shelf(x, 6500, 1.5) if k == 's' else x; w = reverb(hp(x, 160), HALL[k][0], HALL[k][1], 0.024, 6500)[:len(x)]; x = x + np.pad(w, ((0, len(x) - len(w)), (0, 0))); mix[:len(x)] += x[:len(mix)] * db(BALANCE[k])
    mix = hp(mix, 30); body, end = mix[:n(E - 0.03)].copy(), mix[n(E):n(E + END)].copy(); l = n(L); circle = body[:l].copy(); tail = body[l:]; circle[:len(tail)] += tail     # what still rings at the end is heard at the beginning: a perfect circle
    circle = np.concatenate([circle, circle[:n(OVER)]]); circle = level(circle, -16.5, 2.2); w = n(0.5); circle[:w] = circle[:w] * np.linspace(0, 1, w)[:, None] + circle[:w] * np.linspace(1, 0, w)[:, None]; g = db(-18 + m['gain'] - lufs(circle)); circle, end = circle * g, fade(end * g, 0.0005, 1.4); end = end * db(min(0, lufs(circle) + 2.5 - lufs(end)))
    circle[l:] = circle[:n(OVER)][:len(circle) - l]; y = np.zeros((n(LEAD) + len(circle) + n(REST) + len(end), 2)); y[n(0.05):n(0.05) + 24] = 0.5; y[n(LEAD):n(LEAD) + len(circle)] = circle; e0 = n(LEAD) + len(circle) + n(REST); y[e0:] = end; pk = np.abs(y).max(); y = limit(y, -1.5) if pk > db(-1.5) else y
    p = f'{wav or out}/{name}.wav'; write(p, y); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-c:a', 'libmp3lame', '-b:a', '112k', '-joint_stereo', '1', '-id3v2_version', '0', f'{out}/{name}.mp3'], check=True)
    if not wav: os.remove(p)
    seam = float(np.abs(circle[l] - circle[l - 1]).max()); return name, dict(name=m['name'], file=f'{name}.mp3', bar=round(q * per, 6), bars=bars, at=LEAD, len=round(L, 6), sections=m['sections'], end=round(e0 / SR, 4), endLen=round(len(end) / SR, 3)), f'{name:11s} {L:5.1f}s {lufs(circle):6.1f} LUFS finale {lufs(end):6.1f} picco {20 * np.log10(np.abs(y).max()):.1f} giunta {seam:.4f} {os.path.getsize(f"{out}/{name}.mp3") / 1e6:.2f} MB {time.time() - t_:.0f}s'


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default='public/audio'); ap.add_argument('--font', default='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'); ap.add_argument('--only'); ap.add_argument('--wav'); o = ap.parse_args(); d = f'{o.out}/musica'; os.makedirs(d, exist_ok=True)
    if o.wav: os.makedirs(o.wav, exist_ok=True)
    names = o.only.split(',') if o.only else list(MOODS); J = f'{d}/musica.json'; idx = json.load(open(J)) if os.path.exists(J) else {}
    with ProcessPoolExecutor(3) as pool:
        for k, v, msg in pool.map(play, [(x, o.font, d, o.wav) for x in names]): idx[k] = v; print(msg, flush=True)
    json.dump({k: idx[k] for k in MOODS if k in idx}, open(J, 'w'), ensure_ascii=False, indent=1)
