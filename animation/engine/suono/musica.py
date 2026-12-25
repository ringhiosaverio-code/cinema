"""The score of episode 1. Every piece is a function of what happens in the scene: lines, noises and marks give it its times.
Themes  NINNA   the false peace of Battleworld: a lullaby in F with one note too high (B natural): "e noi dormiamo"
        DOOM    D, E flat, D: three low notes that never go anywhere
        STEVE   a horn call that stops one step before home; it gets there only when somebody helps him
        TONY    pizzicato and marimba, always half a beat early
        CASA    Reed and Sue: piano and viola, never closer than a seventh
        HELIOS  drums and low brass in C phrygian
The note that goes up belongs to Kristoff: the orchestra never plays it."""
import os, sys
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools', 'audio')))
from score import *

NINNA = 'C5:1.5 B4:.5 A4:1 G4:1.5 A4:.5 E4:1 F4:1.5 G4:.5 A4:1 G4:3'
NINNA2 = 'C5:1.5 D5:.5 E5:1 D5:1.5 B4:.5 G4:1 A4:1.5 G4:.5 E4:1 F4:3'
NCH, NCH2 = 'Fmaj7:3 C/E:3 Dm7:3 C:3', 'Am7:3 G/B:3 Dm7:3 Fmaj7:3'
DOOM = 'D3:2 Eb3:1.5 D3:2.5'
STEVE = 'G3:1.5 D4:.5 E4:2 D4:1 B3:.5 D4:.5 A3:3'
CASA_ = 'G3:1.5 G3:.5 D4:1 E4:2 G4:.5 A4:.5 G4:3'      # the same call, at last with its end
TONY = 'E4:.5 G4:.5 A4:.75 B4:.25 r:.5 D5:.5 B4:.5 A4:.5 r:.25 G4:.25 A4:.5 E4:1'
CASA = 'E4:1 D5:2 C5:1 B4:2 A4:1 G5:2 F#5:3'
STR, LOW, BR = ['vla', 'vln2', 'vln'], ['vc', 'cb'], ['tb', 'hn', 'tp']
FALL_ = lambda t, d, a=.75, b=.0: ((t, a), (t + d, b))

class When:
    """the times of a scene, by name"""
    def __init__(s, d): s.d = d; s.L = {l['id']: (l['t0'], l['t1']) for l in d['lines']}; s.K = {}; [s.K.setdefault(c['name'], []).append(c['t']) for c in d['cues']]; s.M = d.get('marks') or {}; s.M.update({k: v for m in d.get('music', []) for k, v in (m.get('marks') or {}).items()}); s.end = d['dur']
    def a(s, id_): return s.L[id_][0]
    def z(s, id_): return s.L[id_][1]
    def k(s, name, i=0): return s.K[name][i]
    def m(s, name): return s.M[name]

def hit(s, t, ch, v=100, d=.4, low=36, crash=True, choir=False):
    s.pad(['tb', 'hn', 'tp'], t, 1, f'{ch}:{d}', v, 56, 3, ['tuba', 'vc', 'cb'], low, v, 1); s.pad(STR, t, 1, f'{ch}:{d}', v - 6, 62, 3, None, leg=1); s.note('timp', t, 1.2, 36 + (chord(ch)[0] % 12), min(124, v + 10)); s.note('taiko', t, 1, 45, min(124, v + 8))
    if crash: s.note('drum', t, 1.6, 49, v - 16)
    if choir: s.pad(['choir'], t, 1, f'{ch}:{d}', v, 60, 4, None, leg=1)
def hold(s, insts, t, d, ps, v=52, pts=((0, .25), (.4, .8), (1, 0))):
    """a long quiet chord that breathes"""
    for i, p in zip(insts if len(insts) == len(ps) else [insts[k % len(insts)] for k in range(len(ps))], ps): s.note(i, t, d, p, v)
    for i in set(insts): s.dyn(i, *[(t + a * d, x) for a, x in pts])

# ================================================================ 1 · l'alba
def alba(s, w, t0):
    T = w.k('fruscio') + 1.6; bake = w.k('pala') - .5; out = w.k('campane'); reed, rz = w.L['1.3']; cz = w.z('1.4'); son = w.a('1.5'); scia = w.k('scia'); up = w.k('decollo')
    hold(s, ['svc', 'vln'], T, bake - T - .6, ['D3', 'A5'], 40)                                                    # a clean finger
    q = (out - bake) / 13.2; b = bake + .2; s.line('cl', b, q, NINNA, 58); s.dyn('cl', (b, .4), (b + 5 * q, .8), (b + 12 * q, .3)); s.arp('harp', b, q, NCH, [0, 2, 3, 4, 3, 2], .5, 40, 45); s.pad(['vla', 'vln2'], b + 6 * q, q, 'Dm7:3 C:3.4', 36, 57, 3, 'vc', 36, 38)
    a = out - .25; q = max(.52, (reed - a) / 5.6); s.run('harp', a - .5, a + .1, [53, 57, 60, 64, 67, 72, 76, 81, 84], 44, 74, 3); s.line(['vln', 'vln2'], a, q, 'C6:1.5 B5:.5 A5:1 G5:1.5 A5:.5 E5:1.2', 74); s.line('fl', a, q, 'C6:1.5 B5:.5 A5:1 G5:1.5 A5:.5 E5:1.2', 60); s.pad(['hn', 'vla', 'hn'], a, q, 'Fmaj7:3 C/E:3', 58, 55, 3, ['vc', 'cb'], 36, 62); s.line('glock', a, q, 'C6:1.5 B5:.5 A5:1 G5:1.5 A5:.5 E5:1', 46); s.dyn(['vln', 'vln2', 'vla', 'hn', 'fl'], (a, .55), (a + 2 * q, 1), (reed - .2, .45), (reed + .6, .3))
    d = rz - reed; k = d / 16; s.pad(['ooh', 'vla', 'vln2'], reed + .1, k, 'Fmaj7:4 C/E:4 Dm7:3 Bbmaj7:3 Bbm6/Db:2.4', 40, 57, 3, ['vc'], 36, 42); s.dyn(['ooh', 'vla', 'vln2', 'vc'], (reed + .1, .3), (reed + d * .5, .55), (rz - 1, .62), (rz + .3, .4)); s.pad(['ooh', 'vla', 'vln2'], rz + .25, 1, 'Fmaj7:3.2', 46, 57, 4, ['vc', 'cb'], 36, 48); s.dyn(['ooh', 'vla', 'vln2', 'vc', 'cb'], (rz + .3, .6), (rz + 3.4, 0)); s.line('cel', rz + .3, .42, 'A5:1 C6:1 B5:2', 44)
    b = cz + .9; q = (scia - b - .4) / 12; s.line('ob', b, q, NINNA2, 54); s.dyn('ob', (b, .35), (b + 5 * q, .7), (b + 12 * q, .15)); s.arp('harp', b, q, NCH2, [0, 2, 3, 4, 3, 2], .5, 36, 45); s.pad(['vla', 'vln2'], b + 3 * q, q, 'G/B:3 Dm7:3 Fmaj7:3', 34, 57, 3, 'vc', 36, 36)
    # a line of fire, and everybody saying the same thing
    t = scia + .15; s.roll('timp', t, t + 1.7, 38, 18, 100); s.note('rev', t + .5, 1.3, 60, 74); hold(s, ['trem', 'trem', 'trem'], t, 3.8, ['D5', 'Eb5', 'A5'], 78, ((0, .1), (.45, 1), (1, .12))); s.line(['tb', 'tuba', 'cb'], t + 1.55, .62, 'D2:2 Eb2:1.5 D2:2.5', 86); s.line('hn', t + 1.55, .62, 'D3:2 Eb3:1.5 D3:2.5', 78); s.dyn(['tb', 'tuba', 'hn', 'cb'], (t + 1.5, 1), (t + 4.6, .1)); s.note('drum', t + 1.65, 2, 49, 74)
    n0 = w.a('1.8'); hold(s, ['vln', 'vln2'], n0 - 1.2, up - n0 + 1.2, ['B5', 'F5'], 38, ((0, 0), (.3, .5), (.8, .35), (1, 0))); s.line('cel', w.k('mormorio_niente') + .4, .62, 'C6:1.5 B5:.5 A5:1 G5:1.5 A5:.5 Eb5:2', 46); s.note('cb', n0 + .2, up - n0 - .4, 'D2', 42)
    # off the ground
    e = w.end; q = .115; k = int((e - up) / q); sc_ = [62, 65, 69, 72, 71, 69, 72, 76]; [s.note(i, up + j * q, q * .9, sc_[j % 8] + o + 12 * (j > k * .62) , 52 + 46 * j / k) for j in range(k) for i, o in (('spic', 0), ('spicl', -12))]; s.line(['hn', 'tp'], e - 2.9, .48, 'D4:1.5 A4:.5 G4:1 D5:3', 84); s.dyn(['hn', 'tp'], (e - 2.9, .5), (e, 1)); s.pad(STR, e - 2.9, .48, 'Dm:3 Bbmaj7:3', 74, 57, 3, LOW, 36, 82); s.dyn(STR + LOW, (up, .4), (e, 1)); s.roll('timp', e - 1.6, e - .05, 38, 24, 108); s.beat(up + 1, .46, int((e - up - 1) / 1.84), .25, taiko='X..x..x.x..x..x.'); s.note('rev', e - 1.3, 1.3, 60, 88)

# ================================================================ 3 · la Bilancia
def bilancia(s, w, t0):
    A = w.a; Z = w.z; M = w.m; E = w.end; uno, due, tre = M('uno'), M('due'), M('tre'); q = .5
    def drums(a, b, q, pat='X..x..x.x..x....', low=None):
        n = int((b - a) / (4 * q)); s.beat(a, q, max(1, n), .25, taiko=pat, **({'timp': low} if low else {}))
    # the machine
    a = .4; drums(a, A('3.2') - 3.6, 1.05, 'X.......x.......'); s.line(['cb', 'tuba'], a, 1.05, 'C2:3 Db2:1 C2:3 Bb1:1 C2:3', 60); s.line('bsn', a + 2.1, 1.05, 'C3:1.5 Db3:.5 C3:1 G2:3', 50); s.dyn(['cb', 'tuba', 'bsn'], (a, .2), (a + 4, .7), (a + 11, .4)); s.note('bells', a + .2, 5, 48, 46); s.note('bells', a + 5.6, 5, 49, 40)
    t = 9.4; s.line('hn', t, .62, 'G3:1.5 D4:.5 E4:2 D4:1.5', 50); s.dyn('hn', (t, .3), (t + 2, .7), (t + 4, 0))
    a = A('3.2') - .15; s.line(['tp', 'tb'], a, .42, 'C4:1 C4:.5 C4:.5 Db4:1 C4:1 F4:1.5 Eb4:.5 Db4:1 C4:1.6', 86); s.pad(['hn', 'hn'], a, .42, 'C5:2 Db:1 C5:1 Fm:2 Db:1 C5:1.6', 74, 48, 2, ['tuba', 'cb'], 36, 84); drums(a, a + 3.3, .42, 'X.x.X.x.X.xxX.X.')
    # M'Baku: the ground answers him
    b = Z('3.2') + .2; e = A('3.3') - .5; drums(b, e, .60, 'X..xX.x.X..xX.xx'); s.pad(['choirl', 'choir'], b, .6, 'Cm:4 Bb:2 Cm:2', 62, 46, 2, ['cb'], 36, 66)
    # ten names
    b = A('3.5') - .1; e = Z('3.5'); k = (e - b) / 16; s.line('mar', b, k / 2, 'C4:1 G4:1 Eb4:1 G4:1 ' * 7, 40, .9); s.pad(['vla', 'vln2'], b, k, 'Cm:4 Ab:4 Eb/G:4 Fm:2 Cm:2', 40, 55, 3, ['vc'], 36, 42); s.dyn(['vla', 'vln2', 'vc'], (b, .2), (b + 8 * k, .6), (e, .2)); s.line('mbox', b + 6.1 * k, .3, 'G5:1 Eb5:1 C6:2', 44)
    b = e + .3; s.line('svla', b, .8, 'C4:1.5 Bb3:.5 Ab3:1 G3:2', 46); s.dyn('svla', (b, .3), (b + 1.6, .7), (b + 3.8, 0))
    # the rule, the crane
    b = A('3.6'); s.roll('drum', b - .1, Z('3.6'), 38, 10, 70, .07); hit(s, A('3.7'), 'C5', 88, .5, 36); g = M('show'); n = 5.6 / .28; [s.note(i, g + j * .28, .22, (36, 36, 37, 36, 43, 36, 41, 37)[j % 8] + o, 48 + 26 * j / n) for j in range(int(n)) for i, o in (('spicl', 12), ('cb', 0))]; s.line('tb', g + .3, .56, 'C3:3 Db3:3 F3:2 E3:2', 58); s.dyn('tb', (g, .2), (g + 5.4, .9))
    b = g + 5.8; hold(s, ['vln', 'vln2'], b, 4.6, ['G5', 'Ab5'], 34); s.note('cb', b, 4.4, 'C2', 44)
    # a child laughs in the box of honour
    b = w.k('risata_bimbo') - .5; s.line('cel', b + .2, .30, 'G5:1 C6:1 B5:1 E6:2', 46); s.line('hn', b + 2.1, .7, 'G3:1.5 D4:.5 E4:1.6', 42); s.dyn('hn', (b + 2, .2), (b + 3.4, .55), (b + 4.4, 0))
    # they fight
    def fight(a, b, q=.42, lift=0, v=70):
        P = (36, 36, 43, 36, 41, 37, 36, 40); n = int((b - a) / (q / 2)); [s.note(i, a + j * q / 2, q * .42, P[j % 8] + o + lift, v + 14 * (j % 8 == 0) + 5 * (j % 2 == 0)) for j in range(n) for i, o in (('spicl', 12), ('spic', 24), ('cb', 0))]; drums(a, b, q, 'X..x..X.x.x.X.xx', 'x.......x.....x.'); s.dyn(['spicl', 'spic', 'cb'], (a, .7), (b, 1))
    h1 = w.k('colpo_corpo') if 'colpo_corpo' in w.K else uno - 1.7; hit(s, h1, 'Db', 98, .35); hit(s, uno, 'C5', 104, 1.2, 36, True, True); up_ = uno + 3.9; tst = w.k('testata'); thr = w.k('sforzo'); talk = A('3.9') - .5
    fight(up_, thr + .7, .42); s.line(['tb', 'hn'], up_ + .84, .42, 'C3:2 Db3:1 C3:1 F3:2 Eb3:1 Db3:1', 82); hit(s, thr + .1, 'Ab', 96, .5); hold(s, ['trem', 'trem'], thr + .8, 1.4, ['C5', 'Db5'], 70, ((0, .9), (1, .2)))
    b = talk; s.note('cb', b, tst - b, 'C2', 46); s.line('bsn', b + .4, .5, 'C3:1 r:1 Db3:.5 C3:.5 r:2 C3:1 r:1 Bb2:.5 C3:.5', 44); hit(s, tst, 'Db', 100, .3); hit(s, w.k('tonfo', 1), 'C5', 86, .3, 36, False); hit(s, due, 'C5', 108, 1.4, 36, True, True)
    # "Nandi ha sei anni"
    b = due + 2.4; e = Z('3.17') + 1.5; s.pad(['vla', 'vln2'], b, (e - b) / 14, 'Cm:4 Ab:3 Fm:3 G:2 Cm:2', 40, 53, 3, ['vc', 'cb'], 36, 44); s.dyn(['vla', 'vln2', 'vc', 'cb'], (b, .15), (A('3.17'), .6), (e, .1)); s.line('svc', A('3.17') - .6, .62, 'G3:1.5 Ab3:.5 G3:1 Eb3:2', 50); s.line('mbox', Z('3.17') + .1, .34, 'G5:1 Eb5:1 C6:3', 40)
    # a limping waltz: one of them cannot fall, the other must not
    b = w.k('fischi') - .3; e = M('zitti') if 'zitti' in w.M else b + 7; q = .36; n = max(2, round((e - b) / (3 * q))); ch = ['Cm:3', 'G7/D:3', 'Cm:3', 'Fm:3', 'Cm/G:3', 'G7:3', 'Ab:3', 'G7:3'] * 3
    for i in range(n): r_, pc = chord(ch[i].split(':')[0]); s.note('pizzb', b + 3 * i * q, .3, 36 + (r_ % 12), 92); [s.note('pizz', b + (3 * i + j) * q, .2, 60 + (p - 60) % 12, 60) for j in (1, 2) for p in pc[:3]]
    s.line('bsn', b, q, 'C3:1.5 D3:.5 Eb3:1 G3:2 F3:1 Eb3:1.5 D3:.5 C3:1 Ab3:2.6 r:.4 G3:1.5 F3:.5 Eb3:1 D3:2 B2:1 C3:3', 68, .8); s.line('cl', b + 6 * q, q, 'r:1 G4:.5 Ab4:.5 G4:1 F4:1.5 Eb4:.5 D4:1 Eb4:2 C5:1 B4:3', 54, .8)
    s.line('pizz', e + .2, .55, 'Eb4:3 D4:3 C4:4', 48); s.note('harp', e + 2.2, 3, 48, 40)
    # the hook, the run
    b = M('cerca'); r_ = M('corre'); v_ = M('vuoto'); hold(s, ['trem', 'trem'], b, r_ - b, ['G4', 'Ab4'], 60, ((0, .1), (1, .8))); [s.note('spicl', b + j * .30, .2, 48 + (0, 0, 1, 0)[j % 4], 40 + 30 * j / max(1, (r_ - b) / .3)) for j in range(int((r_ - b) / .30))]; fight(r_, v_ - .1, .36, 0, 78); s.line(['hn'], r_ + .1, .36, 'G3:1.5 D4:.5 E4:2 G4:1 A4:1 B4:1.5 A4:.5 G4:1 D4:1', 90); s.line('tp', r_ + 2.9, .36, 'G4:1.5 D5:.5 E5:2', 84); s.dyn(['hn', 'tp'], (r_, .6), (v_, 1)); s.note('drum', v_ - .05, .8, 49, 84)
    # nothing at all while he kneels; then a chain
    p = M('prende'); hold(s, ['vln'], v_ + 2, p - v_ - 2.4, ['A6'], 26, ((0, 0), (.5, .4), (1, 0))); [s.note('spicl', p + j * .24, .18, 48 + (0, 1, 0, 3)[j % 4], 46 + 5 * j) for j in range(11)]; s.roll('timp', p + 1.2, p + 2.9, 36, 16, 96); h3 = w.k('colpo_corpo', 1) if len(w.K.get('colpo_corpo', [])) > 1 else p + 3.1; hit(s, h3, 'Db', 100, .3); s.roll('drum', A('3.20') - .1, tre, 38, 14, 96, .06); hit(s, tre, 'C5', 104, .7, 36)
    # it holds
    hv = w.k('mano_pietra'); hold(s, ['cb', 'vc'], tre + 1.2, hv - tre - 1.6, ['C2', 'G2'], 40, ((0, .5), (1, .1))); s.line('svc', hv - .7, .75, 'C3:1 D3:1 Eb3:1 G3:2.4', 52); s.dyn('svc', (hv - .7, .1), (hv + 1.8, .8), (hv + 3.2, .2)); s.arp('harp', hv + 2.6, .4, 'Ab:3 Eb/G:3', [0, 1, 2, 3, 4, 5], .5, 44, 56); s.line('cel', hv + 3.2, .4, 'G5:1 C6:1 Eb6:2', 42)
    # "Adesso puoi anche cadere": the call finds its last note
    b = A('3.21') - .2; q = .66; s.line('hn', b, q, CASA_, 62); s.dyn('hn', (b, .4), (b + 5 * q, .85), (b + 9 * q, .2)); s.pad(['vla', 'vln2', 'vln'], b, q, 'G5:2 Em7:2 C:2 G/B:1 C:1.5 G:2', 46, 55, 3, ['vc', 'cb'], 36, 50); s.dyn(['vla', 'vln2', 'vln', 'vc', 'cb'], (b, .2), (b + 5 * q, .75), (b + 10.4 * q, 0))
    b = M('posa'); s.note('taiko', b, 1, 45, 60); s.line('bsn', b + 1.4, .52, 'G2:1 r:.5 B2:.5 C3:1 r:1 D3:.5 C3:.5 B2:1 G2:2', 50, .8); s.line('pizz', b + 1.4, .52, 'r:1 D4+G4:1 r:1 E4+G4:1 r:1 D4+F#4:1 r:1 D4+G4:1', 50); s.line('pizz', A('3.22') - .2, .52, 'r:1 D4+G4:1 r:1 E4+G4:1 r:1 D4+A4:1', 42); s.line('hn', Z('3.23') - .1, .6, 'D4:.5 E4:.5 G4:2.4', 44)
    # two claps, three; and then permission
    b = w.k('boato'); s.line(['tp', 'hn'], b, .44, 'C4:.5 C4:.5 G4:2 F4:.5 Eb4:.5 Db4:2', 96); s.pad(['tb', 'hn', 'choir'], b, .44, 'Cm:3 Ab:1 Db:2', 88, 52, 3, ['tuba', 'cb', 'vc'], 36, 96); drums(b, b + 2.7, .44, 'X.xxX.x.X.xxX.X.', 'X...X...X...X.X.'); hit(s, b, 'Cm', 100, .6)
    b = b + 2.65; s.line(['cb', 'tuba'], b + .2, .9, 'D2:2 Eb2:1.5 D2:3', 58); s.dyn(['cb', 'tuba'], (b, .2), (b + 1.6, .8), (E - .1, 0)); hold(s, ['vln', 'vln2'], b + .2, E - b - .3, ['A5', 'Eb5'], 38)

# ================================================================ 2 · il volo
def volo(s, w, t0):
    be, od, di, fine = w.k('bestia'), w.k('ordine'), w.k('disco'), w.k('tonfo'); a, z = w.L['2.1']; q = .112; SQ = [62, 65, 69, 74, 72, 69, 65, 69]; UP = (0, 1, 3, 5, 7, 8, 10, 12)
    for j in range(int((fine - .25) / q)):
        t = .08 + j * q; k = 0 if t < be else -2 if t < di else UP[min(7, int((t - di) / .42))]; v = 46 + 9 * min(3, t) if t < a - .3 else 42 if t < z else 60 + 44 * (t - z) / (fine - z); [s.note(i, t, q * .85, SQ[j % 8] + o + k, v) for i, o in (('spic', 0), ('spicl', -12))]
    s.dyn(['spic', 'spicl'], (0, .35), (2.5, .85), (a - .4, .8), (a - .05, .4), (z, .45), (fine - .3, 1)); s.line(['hn', 'tp'], 1.05, .40, 'D4:1.5 A4:.5 G4:1 D5:3 C5:.5 D5:2', 80); s.dyn(['hn', 'tp'], (1, .7), (3, 1), (4.6, .5)); s.pad(STR, 1.05, .40, 'Dm:3 Bbmaj7:3 C:2', 62, 57, 3, LOW, 36, 70); s.dyn(STR + LOW, (1, .6), (3, .9), (4.4, .1), (be - .1, .2), (be, .9))
    hit(s, be, 'Dm', 82, .3, 38, False); b = od + .55; n = max(1, round((di - b) / 1.68)); s.beat(b, .42, n, .25, taiko='X..xX.x.X..xX.xx', timp='X.......X...X...'); s.line(['tb', 'tuba'], b, .42, 'C3:2 Db3:1 C3:1 F3:2 Eb3:1 Db3:1', 84)
    [s.note(i, c, 2.2, (60, 61, 65, 67, 68, 72, 73, 77, 79, 80, 84, 85, 89, 91, 92, 96)[j % 16] - o, 46 + 2.4 * j) for j, c in enumerate(w.K['disco']) for i, o in (('bells', 0), ('glock', -12 if j < 6 else 0))]
    s.run('vln', fine - 1.75, fine - .06, [93, 91, 89, 86, 84, 81, 79, 77, 74, 72, 69, 67, 65, 62], 70, 104); s.roll('timp', fine - 1.8, fine - .05, 38, 20, 116); s.note('rev', fine - 1.5, 1.45, 60, 80)

# ================================================================ 10 · Reed e Sue
def veglia(s, w, t0):
    b = w.z('10.3') + 1.55; s.line('pno', b, .62, 'E4:1 D5:2 C5:1 B4:2', 40); s.note('pno', b + .62, 3.2, 'A2', 30); e = w.m('riprende')
    b = w.a('10.4') - .3; hold(s, ['svla'], b, e - b + .6, ['E4'], 34, ((0, 0), (.35, .5), (1, .05))); s.line('svla', e + .8, .74, 'D4:2 C4:1 B3:3', 34); s.dyn('svla', (e + .7, .1), (e + 2.4, .5), (e + 5, 0))
    b = w.a('10.9') + .6; s.pad(['vla', 'vln2'], b, .82, 'Am7:3 Fmaj7:3', 30, 55, 3, ['vc'], 36, 32); s.dyn(['vla', 'vln2', 'vc'], (b, .1), (b + 2.4, .5), (b + 4.9, 0))
    b = w.z('10.13') + .15; q = (w.end - b - .1) / 5.4; s.line('pno', b, q, 'A4:1 G5:1.6 F#5:2.8', 38); hold(s, ['svla'], b + q, w.end - b - q, ['G4'], 32, ((0, 0), (.5, .5), (1, 0)))

# ================================================================ 12 · le quattro note della sera, e una stella in meno
def veglia2(s, w, t0):
    a, z = w.L['12.8']; q = (z - a - 1) / 16; s.pad(['vla', 'vln2'], a + .8, q, 'Am7:4 Fmaj7:4 C/E:4 G:4', 28, 53, 3, ['vc'], 36, 34); s.dyn(['vla', 'vln2', 'vc'], (a + .8, .08), (a + 6, .42), (z - 3, .5), (z + .6, 0)); s.line('svc', a + .8 + 8 * q, q, 'G3:1.5 D4:.5 E4:2 D4:1 B3:.5 D4:.5 A3:2', 36); s.dyn('svc', (a + 8 * q, .1), (a + 11 * q, .55), (z + .4, 0))
    b, e = w.m('alza') + .2, w.m('spegne'); q = (e - b) / 11.5; s.pad(['ooh', 'choirl'], b, q, 'Fmaj7:3 C/E:3 Dm7:3 C:3', 40, 57, 3, ['vc'], 36, 34); s.line('harp', b, q, 'C5:1.5 B4:.5 A4:1 G4:1.5 A4:.5 E4:1 F4:1.5 G4:.5 A4:1', 34); s.dyn(['ooh', 'choirl', 'vc'], (b, .1), (b + 3, .55), (e - .25, .5), (e, 0))

# ================================================================ 14 · mezzogiorno in cucina
def mezzogiorno(s, w, t0):
    T1, do, cl, fv = w.m('tonfo'), w.m('doom'), w.m('clic'), w.m('fine_voce'); st, fi = w.k('strappo_su'), w.k('fischi'); a, z = w.L['14.3']
    s.line(['cb', 'vc'], a - .6, .86, 'D2:3 Eb2:1.5 D2:3.5 C2:2 D2:3', 44); s.dyn(['cb', 'vc'], (a - .6, .1), (a + 2, .55), (z - 1, .5), (st - .6, .15)); s.pad(['vla', 'vln2'], a + 4.2, .9, 'Dm:4 Bbmaj7:3 Gm:3', 28, 53, 3, None); s.dyn(['vla', 'vln2'], (a + 4, .05), (a + 7, .45), (st - .5, .7)); s.roll('timp', st - 1.5, st - .04, 38, 10, 92)
    hit(s, st, 'Eb', 92, .35, 36, True); s.line('pizz', fi + .3, .30, 'E4:.5 G4:.5 A4:.75 B4:.25 r:.5 D5:.5 B4:.5 A4:.5 r:.5 Eb5:.5 r:.5 D5:.5', 60, .6)
    hold(s, ['trem', 'trem'], w.a('14.6') - .2, T1 - w.a('14.6') - .1, ['D4', 'Eb4'], 48, ((0, .1), (1, .9))); hit(s, T1, 'D5' if False else 'Dm', 94, .3, 38, False)
    b = w.a('14.14') - .3; hold(s, ['cb', 'vc'], b, do - b - .6, ['D2', 'A2'], 40, ((0, .1), (.5, .6), (1, .25))); s.line(['tb', 'tuba', 'hn'], do - .55, .60, 'D2:2 Eb2:1.5 D2:3', 88); s.dyn(['tb', 'tuba', 'hn'], (do - .6, .8), (do + 1.4, 1), (cl - 1.2, .15)); hold(s, ['choir', 'choirl'], do - .4, cl - do, ['D4', 'Eb4'], 56, ((0, .3), (.3, .9), (1, 0)))
    hold(s, ['cb'], cl + .4, fv - cl, ['D2'], 40, ((0, .3), (1, .3))); b = fv + .3; s.line('svc', b, .92, 'D3:2 F3:1 E3:2 C3:1 D3:4', 40); s.dyn('svc', (b, .1), (b + 2, .6), (b + 8.6, .1))
    k = w.k('sussurri'); hold(s, ['trem', 'trem', 'trem'], k - 1.0, w.end - k + .8, ['D5', 'Eb5', 'A5'], 62, ((0, .05), (.8, 1), (.985, 1), (1, 0))); s.roll('timp', k + .6, w.end - .1, 38, 14, 108); s.note('rev', w.end - 1.9, 1.8, 60, 72)

# ================================================================ 16 · una voce
def voce(s, w, t0):
    cr, fu, fi, cl, mo = w.m('crepa'), w.m('fuori'), w.m('fili'), w.m('clic'), w.m('morta'); a, z = w.L['16.2']; hold(s, ['cb', 'vc'], a + 1, z - a - .5, ['D2', 'A2'], 34, ((0, .1), (.5, .5), (1, .25)))
    hit(s, cr, 'Dm', 84, .4, 38, True); a, z = w.L['16.6']; hold(s, ['vc', 'vla'], a + .5, z - a, ['D3', 'F3'], 34, ((0, .05), (.4, .5), (1, 0)))
    a, z = w.L['16.12']; q = (z - a) / 13; s.pad(['vla', 'vln2'], a + .6, q, 'Em7:4 Cmaj7:4 Am7:3 B7:2', 28, 55, 3, ['vc'], 36, 34); s.dyn(['vla', 'vln2', 'vc'], (a + .6, .05), (a + 5, .5), (z + .4, .05)); s.line('pno', a + 1.2, q, 'E4:1.5 G4:.5 A4:2 B4:2 r:1 D5:1 B4:1 A4:2', 36)
    # wire after wire: half a beat early, as always
    b = fi + .6; q = .30; n = int((cl - .15 - b) / (6 * q)) + 1; T_ = 'E4:.5 G4:.5 A4:.75 B4:.25 r:.5 D5:.5 B4:.5 A4:.5 r:.25 G4:.25 A4:.5 E4:1'
    for i in range(n):
        for j, (p_, d_) in enumerate(items(T_)):
            t = b + 6 * q * i + q * sum(d for _, d in list(items(T_))[:j]); p_ != 'r' and t < cl - .1 and [s.note(k_, t, .22, pitch(p_) + o, 34 + 30 * (t - b) / (cl - b)) for k_, o in (('mar', 0), ('pizz', 0)) + ((('xyl', 12),) if t > b + .55 * (cl - b) else ())]
    b2 = b + .5 * (cl - b); s.pad(['vla', 'vln2', 'vln'], b2, (cl - b2) / 6, 'Em7:2 Cmaj7:2 D:1.98', 44, 55, 3, ['vc'], 36, 44); s.dyn(['vla', 'vln2', 'vln', 'vc'], (b2, .05), (cl - .2, .9), (cl - .04, .9), (cl, 0))
    # while she speaks, nothing. Afterwards, the chord she left
    b = mo + .7; hold(s, ['vla', 'vln2', 'vc'], b, w.m('torna') - b + .4, ['G3', 'B3', 'E3'], 38, ((0, 0), (.45, .6), (1, .1))); s.line('pno', b + 1.0, .72, 'E5:1 D5:1 B4:3', 36)

# ================================================================ 17 e 18 · la cresta, la sala, i conti
def cresta(s, w, t0):
    M, A, Z = w.m, w.a, w.z; heli, sala, lam, pie, pre, fila_, lume, chi, nie = (M(k) for k in ('helios', 'sala1', 'lampade', 'pietra', 'prende', 'fila', 'lume', 'chiusa', 'niente'))
    # out of the dark, and somebody was waiting
    q = .50; s.line('hn', .25, q, STEVE, 58); s.dyn('hn', (.2, .35), (2.5, .85), (4.8, .2)); s.pad(['vla', 'vln2', 'vln'], .25, q, 'G:4 Em7:2 C:1 D:2.4', 48, 55, 3, ['vc', 'cb'], 36, 50); s.dyn(['vla', 'vln2', 'vln', 'vc', 'cb'], (.2, .3), (2.6, .75), (5.2, .1)); s.line('pizz', 1.9, .22, 'G4:1 B4:1 D5:1 E5:1 D5:1 B4:1 D5:1 G5:2', 60, .7)
    b = Z('17.3') + .1; s.pad(['vla', 'vln2'], b, .62, 'C:2 G/B:1.5 Am7:1.5', 34, 55, 3, ['vc'], 36, 36); s.dyn(['vla', 'vln2', 'vc'], (b, .15), (b + 1.6, .5), (heli - .1, .1)); s.line('cl', Z('17.4') - 1.0, .52, 'E5:.5 D5:.5 B4:1.4', 40)
    # the city, whole, at supper time: the lullaby with its wrong note
    e = sala - .5; q = (e - heli) / 13.4; s.line(['fl', 'cl'], heli + .1, q, NINNA, 46); s.dyn(['fl', 'cl'], (heli, .3), (heli + 5 * q, .75), (e, .2)); s.arp('harp', heli + .1, q, NCH, [0, 2, 3, 4, 3, 2], .5, 40, 45); s.pad(['vla', 'vln2'], heli + .1, q, NCH, 36, 57, 3, ['vc'], 36, 38); s.dyn(['vla', 'vln2', 'vc'], (heli, .2), (heli + 6 * q, .6), (e, .1))
    # big as a coin
    s.line(['vc', 'cb'], sala + .1, 1.05, 'D2:3 Eb2:2 D2:4', 42); s.dyn(['vc', 'cb'], (sala, .1), (sala + 2, .6), (A('17.6'), .4), (Z('17.6'), .12)); hold(s, ['choirl'], A('17.6') - .2, Z('17.6') - A('17.6'), ['D3'], 30, ((0, 0), (.4, .4), (1, .1)))
    a, z = w.L['17.7']; q = (z - a - 1.0) / 8.4; s.line('cel', a + .7, q, 'C6:1.5 B5:.5 A5:1 G5:1.5 A5:.5 E5:1.6', 34); s.pad(['vln2', 'vla'], a + .7, q, 'Fmaj7:3 C/E:3 Dm7:2.2', 26, 57, 3, None); s.dyn(['vln2', 'vla'], (a + .6, .1), (a + 4, .5), (z + .2, .05))
    a, z = w.L['17.9']; hold(s, ['cb', 'vc'], a - .2, z - a + 2.4, ['D2', 'Eb3'], 36, ((0, .05), (.5, .55), (1, .1))); a, z = w.L['17.11']; s.line('svc', a + .2, (z - a) / 9.4, 'D3:1.5 Eb3:.5 D3:2 Bb2:2 A2:3', 40); s.dyn('svc', (a, .1), (a + 3, .6), (z, .1))
    a, z = w.L['17.13']; q = (z - a) / 12; s.pad(['vla', 'vln2', 'choirl'], a + .2, q, 'Dm:3 Bbmaj7:3 Gm:3 Dm:3', 36, 53, 3, ['vc', 'cb'], 36, 40); s.dyn(['vla', 'vln2', 'choirl', 'vc', 'cb'], (a, .1), (a + 5, .65), (z - .4, .4), (lam, .1))
    # a small hand says no to the hill
    q = (fila_ - .2 - lam) / 9.4; s.line('hn', lam + .2, q, STEVE, 44); s.dyn('hn', (lam, .2), (lam + 4 * q, .7), (fila_, .1)); s.pad(['vla', 'vln2'], lam + .2, q, 'G:3 Em7:2 C:2 D:2', 38, 55, 3, ['vc'], 36, 38); s.dyn(['vla', 'vln2', 'vc'], (lam, .1), (pre, .7), (fila_, .1))
    # wait
    n = int((lume - fila_ - .4) / .98); [s.note('taiko', fila_ + .2 + .98 * i + d_, .5, 41, v_ + 1.6 * i) for i in range(n) for d_, v_ in ((0, 30), (.24, 20))]; hold(s, ['trem', 'trem'], fila_ + .2, lume - fila_ - .3, ['D5', 'Eb5'], 40, ((0, .05), (.8, .8), (1, .2))); hold(s, ['cb'], fila_ + .2, lume - fila_ - .2, ['D2'], 42, ((0, .1), (.8, .8), (1, .1)))
    # the last of the line
    q = (chi - lume) / 9.9; s.line('svc', lume + .15, q, STEVE, 46); s.dyn('svc', (lume, .2), (lume + 4 * q, .8), (chi - .3, .1)); s.arp('harp', lume + .15, q, 'G:3 Em7:3 C:3', [0, 2, 3, 4, 3, 2], .5, 32, 48); hold(s, ['vln'], lume + 5 * q, chi - lume - 5 * q, ['A5'], 26, ((0, 0), (.6, .4), (1, .1)))
    # as one closes somebody's eyes
    hold(s, ['cb', 'vc', 'choir', 'trem', 'trem'], chi + .1, nie - chi - .16, ['D2', 'A2', 'D4', 'D5', 'Eb5'], 60, ((0, .05), (.9, 1), (.99, 1), (1, 0)))
    # there is nothing there, and the orchestra has never known it either
    b = M('chiavi') + .7; s.line('mbox', b, .52, 'G5:1 Eb5:1 C6:2.6', 30); hold(s, ['svla'], M('chiavi_via') + .3, M('pianura') - M('chiavi_via') - .2, ['G3'], 30, ((0, 0), (.5, .5), (1, 0))); s.line('hn', M('pianura') + 1.3, .78, 'G3:1.5 D4:2.2', 34); s.dyn('hn', (M('pianura') + 1.2, .2), (M('pianura') + 2.4, .55), (M('conti'), 0))
    # sums
    c0, c1, c2, dt_, ma, ch, so = (M(k) for k in ('c0', 'c1', 'c2', 'dita', 'margine', 'chiude', 'soffia')); [s.note('pno', c + .1, 1.6, p_, 38) for c, ps in ((c0, ('E4', 'A2')), (c1, ('D5', 'G2')), (c2, ('C5', 'F2'))) for p_ in ps]; hold(s, ['svla'], c0 + .2, dt_ - c0, ['E4'], 26, ((0, 0), (.5, .4), (1, .1)))
    q = (ma - dt_) / 7.6; s.line('pno', dt_ + .1, q, 'B4:2 A4:1 G5:2 F#5:2.6', 40); s.pad(['vla', 'vln2'], dt_ + .1, q, 'Am7:3 Fmaj7:2 B7:2.6', 28, 55, 3, ['vc'], 36, 30); s.dyn(['vla', 'vln2', 'vc'], (dt_, .1), (dt_ + 4 * q, .55), (ma, .4), (ch, .25), (so, 0)); hold(s, ['vln'], M('cerchia'), so - M('cerchia'), ['F#6'], 26, ((0, 0), (.4, .5), (.98, .4), (1, 0)))

# ================================================================ 19 · una direzione
def direzione(s, w, t0):
    M, A, Z = w.m, w.a, w.z; luc, ios, inc, sof, man, vg, rig, ent, ner = (M(k) for k in ('luce', 'iosi', 'incide', 'soffia', 'mano', 'veglia', 'riga', 'entra', 'nero'))
    s.pad(['vla', 'vln2'], .9, 1.0, 'Em7:3 Cmaj7:3.4', 28, 55, 3, ['vc'], 36, 30); s.dyn(['vla', 'vln2', 'vc'], (.8, .05), (3.5, .5), (7.4, .05))
    s.pad(['vla', 'vln2', 'vln'], luc + .05, .7, 'G:2.6', 44, 55, 3, ['vc', 'cb'], 36, 44); s.dyn(['vla', 'vln2', 'vln', 'vc', 'cb'], (luc, .15), (luc + .9, .75), (luc + 2.2, .1))
    a = A('19.2') + .4; s.line('pizz', a, .52, TONY + ' r:1.5 G4:.5 B4:.5 A4:1', 36, .6); a = A('19.4') + .3; s.line('cl', a, .60, 'B4:1 D5:1.5 B4:.5 A4:2 G4:2', 34); s.dyn('cl', (a, .2), (a + 2.4, .55), (a + 4.6, .05))
    a, z = w.L['19.7']; q = (z - a) / 12.6; s.line('svla', a + .3, q, 'E4:2 D4:1 B3:3 C4:2 B3:1 A3:3', 40); s.dyn('svla', (a, .1), (a + 4 * q, .65), (z, .1)); s.pad(['vc', 'vla'], a + .3, q, 'Am:3 Em:3 C:3 Am:3', 26, 48, 2, None); s.dyn(['vc', 'vla'], (a, .1), (a + 5, .4), (z, .05))
    a, z = w.L['19.8']; hold(s, ['vla', 'vln2'], a + 1.4, z - a - .9, ['C4', 'E4'], 28, ((0, 0), (.6, .5), (1, 0)))
    a = A('19.10'); s.line('bsn', a + .2, .62, DOOM, 36); s.dyn('bsn', (a, .3), (a + 2, .6), (a + 4, .05)); a, z = w.L['19.11']; s.line('pno', a + 2.6, .62, 'E4:1 G4:1 A4:2 B4:2 E4:2.6', 34)
    # he had a friend with that face
    a, z = A('19.13') - .1, Z('19.18'); q = (z - a) / 14.5; s.pad(['vla', 'vln2'], a, q, 'G:3 D/F#:3 Em7:3 Cmaj7:3 G/B:2.5', 34, 55, 3, ['vc'], 36, 36); s.dyn(['vla', 'vln2', 'vc'], (a, .1), (a + 6 * q, .6), (z, .15)); s.line('hn', a + 3 * q, q, 'D4:1 G4:2 F#4:1 E4:2 D4:1 E4:3', 38); s.dyn('hn', (a + 3 * q, .15), (a + 6 * q, .6), (z - .4, .05))
    s.pad(['vla', 'vln2', 'vln'], ios + .1, .8, 'G:2.8', 38, 55, 3, ['vc'], 36, 40); s.dyn(['vla', 'vln2', 'vln', 'vc'], (ios, .1), (ios + .9, .65), (inc, .2))
    # six letters: his tune, no longer in a hurry
    q = (man - inc) / 16.5; s.line('mar', inc + .1, q, 'E4:.5 G4:.5 A4:.75 B4:.25 r:.5 D5:.5 B4:.5 A4:.5 r:.25 G4:.25 A4:.5 E4:1 E4:.5 G4:.5 A4:.75 B4:.25 r:.5 D5:.5 E5:.5 D5:.5 r:.25 B4:.25 D5:.5 G5:1.4', 40, .7); s.line('hn', inc + 6.2 * q, q, STEVE, 40); s.dyn('hn', (inc + 6 * q, .1), (inc + 10 * q, .55), (man, .3)); s.pad(['vla', 'vln2'], inc + 6 * q, q, 'Em7:3 Cmaj7:3 G/B:2 D:2.4', 34, 55, 3, ['vc'], 36, 36); s.dyn(['vla', 'vln2', 'vc'], (inc + 6 * q, .05), (man - 1, .55), (man, .4))
    # a name, a hand: the call finds its last note
    h = w.k('presa'); q = (A('19.28') - .3 - h) / 11; s.line(['hn', 'svc'], h, q, CASA_, 60); s.dyn(['hn', 'svc'], (h, .4), (h + 5 * q, .9), (h + 10.4 * q, .2)); s.pad(['vla', 'vln2', 'vln'], h, q, 'G5:2 Em7:2 C:2 G/B:1 C:1.5 G:2.4', 50, 55, 3, ['vc', 'cb'], 36, 52); s.dyn(['vla', 'vln2', 'vln', 'vc', 'cb'], (h, .3), (h + 5.5 * q, .85), (h + 11 * q, .1)); s.arp('harp', h + 5 * q, q, 'C:2 G/B:1 C:2 G:2', [0, 1, 2, 3, 4, 5], .25, 36, 50)
    a = A('19.28') + .2; s.line('hn', a, .42, 'D4:1 G4:1 A4:2.2', 52); s.dyn('hn', (a, .5), (a + 1, .8), (vg + .4, 0))
    # late, and paler than yesterday
    e = Z('19.29'); q = (e - vg) / 9.6; s.pad(['ooh', 'choirl'], vg + .2, q, 'Fmaj7:3 C/E:3 Dm7:3', 34, 57, 3, ['vc'], 36, 30); s.dyn(['ooh', 'choirl', 'vc'], (vg, .05), (vg + 2, .5), (e + .4, .1)); s.line('harp', vg + .3, q, 'C5:1.5 B4:.5 A4:1 G4:1.5 A4:.5 E4:1 F4:1.5 G4:.5 A4:1', 30)
    a, z = e + .3, rig - .3; [s.note('cel', a + .42 * i, .5, 'B5', 26) for i in range(int((z - a) / .42))]
    # a line, thin and white and straight
    hold(s, ['vln', 'vln2'], rig + .05, ner - rig - .12, ['A6', 'Bb6'], 34, ((0, 0), (.15, .35), (.6, .5), (.985, 1), (1, 0))); hold(s, ['cb', 'org'], rig + 1.5, ner - rig - 1.57, ['D1', 'D2'], 46, ((0, 0), (.6, .4), (.985, 1), (1, 0))); a = Z('19.34') - .25; s.roll('timp', a, ner - .05, 38, 14, 112); s.note('rev', max(a - .4, ner - 1.8), min(1.7, ner - a + .3), 60, 84); hold(s, ['trem', 'trem', 'trem'], Z('19.33'), ner - Z('19.33') - .06, ['D5', 'Eb5', 'Ab5'], 60, ((0, .05), (.7, .5), (.98, 1), (1, 0)))
    # black: only a child, asleep, and the note that goes up

# ================================================================ 15 · la fuga
def fuga(s, w, t0):
    """a drum in D, with the wrong step right above it. It stops three times: for a plan, for a name, for a child"""
    M, A, Z = w.m, w.a, w.z; ane, por, cer, prs, pos, hel, fin, cat, asc, gra, lam, dor, lev, fuo, acq, vap, la2, ben, rot, man, ide, cre, mad, agg, lan, sil, via, rin, cas, gd, fv, spe, crl, cod = (M(k) for k in 'anello porta cerchio preso posato helios fine_bocca catena asce grata lama dorso_ leva_ fuoco acqua vapore lama_ ben scudo_rotto mano idea crepa madre aggancio lancio silenzio via rintocco casa gradino fuoco_v spegne crollo coda_'.split())
    def corsa(a, b, v=60, up=0, q=.36, dr=True):
        P = (0, 0, 12, 0, 1, 0, 12, 0, 3, 0, 12, 1, 0, 0, 10, 1); H = (0, 3, 1, 0, 7, 3, 1, 0); n = int((b - a) / (q / 2))
        for i in range(n):
            t = a + i * q / 2; k = v + 14 * i / max(1, n); s.note('spicl', t, .15, 38 + up + P[i % 16], k + 10 * (i % 4 == 0) - 6 * (i % 2)); i % 2 == 0 and s.note('spic', t, .15, 62 + up + H[(i // 2) % 8], k - 14)
        dr and s.beat(a, q, max(1, int((b - a) / (4 * q))), .25, taiko='X..x..X.X.x.X.x.', timp='X.......X...X...')
    # the ring closes
    hold(s, ['cb', 'vc'], .1, ane - .2, ['D2', 'Eb2'], 50, ((0, .1), (.6, .5), (1, .9))); s.line('bsn', .3, .55, DOOM, 40); s.roll('timp', ane - 1.8, ane - .05, 38, 16, 84); hit(s, ane, 'Dm', 92, .8); corsa(ane + .35, por - .15, 58); hit(s, por, 'D5', 104, 1.0, 26, True); hold(s, ['trem', 'trem'], cer, 2.6, ['D5', 'Eb5'], 58, ((0, .2), (.35, .9), (1, .1)))
    b = cer + 2.0; [s.note('taiko', b + 1.44 * i + d, .5, 41, v) for i in range(int((A('15.9') - b) / 1.44)) for d, v in ((0, 40), (.30, 26))]; hold(s, ['cb'], b, A('15.9') - b, ['D2'], 38, ((0, .3), (.5, .5), (1, .3))); s.line('bsn', A('15.6') + .2, .62, DOOM, 36); s.line('hn', A('15.8') + 1.2, .66, 'D3:1.5 A3:.5 G3:2 F3:1 D3:2', 34); s.dyn('hn', (A('15.8') + 1, .2), (A('15.8') + 3, .5), (Z('15.8'), .1))
    # heads together
    a = A('15.9') + .2; q = .44; n = int((prs - a) / (4 * q)); seq = ('D3', 'A3', 'Eb3', 'A3'); [s.note('pizz', a + (4 * i + j) * q, .3, seq[j], 40 + 14 * i / max(1, n) + 6 * (j == 0)) for i in range(n) for j in range(4)]; [s.note('pizzb', a + 4 * i * q, .4, ('D2', 'D2', 'Bb1', 'C2')[i % 4], 54) for i in range(n)]; hold(s, ['trem'], a + 6, prs - a - 6, ['A4'], 30, ((0, 0), (.7, .4), (1, .9))); s.line('cl', A('15.12') + 1.0, .5, 'E4:1 F4:.5 E4:.5 D4:2 r:2 E4:1 F4:.5 G4:.5 A4:2', 36); s.line('mar', A('15.16') + .1, .42, TONY, 42, .7)
    s.run('harp', prs - .5, prs, [50, 53, 57, 62, 65, 69], 40, 70); hit(s, prs, 'Dm', 74, .3, 26, False); hit(s, pos, 'Bb', 70, .3, 26, False)
    # to everybody
    a, z = hel, fin; q = (z - a) / 16; s.pad(['vla', 'vln2', 'vln'], a + .1, q, 'Dm:4 Bb:4 F:4 C:3 D5:1', 58, 55, 3, ['vc', 'cb'], 36, 62); s.dyn(['vla', 'vln2', 'vln', 'vc', 'cb'], (a, .15), (a + 8 * q, .5), (z - .1, 1)); s.line(['hn', 'tp'], a + 6 * q, q * .92, 'D3:1.5 A3:.5 B3:2 A3:1 F3:.5 A3:.5 G3:1 A3:1.5 D4:2.2', 66); s.dyn(['hn', 'tp'], (a + 6 * q, .25), (z, .95)); [s.note('taiko', a + 4 * q + i * q * 1.0, .5, 41, 40 + 5 * i) for i in range(12)]; s.roll('timp', z - 1.4, z - .02, 38, 20, 100)
    # hand to hand
    hit(s, cat, 'D5', 100, .9, 26, True, True); corsa(cat + .4, asc - .1, 54); s.line('hn', cat + 1.0, .36, 'D3:1.5 A3:.5 B3:2 A3:1 F3:.5 A3:.5 E3:2', 66); hit(s, asc, 'Dm', 92, .3); s.run('vln', gra, gra + .85, [81, 79, 77, 75, 74, 72, 70, 69, 67, 65, 63, 62], 60, 88); hit(s, gra + .92, 'D', 100, .7, 26, True)
    corsa(gra + 1.7, lam - .05, 44, dr=False); corsa(lam, dor - .1, 66, 1); [hit(s, w.k('metallo_taglio', i), c, 90, .2) for i, c in ((0, 'Eb'), (1, 'Dm'))]; s.line('pizz', dor + .15, .30, 'D4:1 r:1 Eb4:1 r:1 D4:1.5', 46); hold(s, ['trem', 'trem', 'vc'], lev, fuo - lev, ['A4', 'Bb4', 'D3'], 60, ((0, .3), (.95, 1), (1, .2)))
    hit(s, fuo, 'Bb', 104, 1.0, 26, True); corsa(fuo + .5, acq - .7, 50, dr=False); s.line(['tp', 'hn'], fuo + .15, .36, 'F4:1 Bb4:1.5 A4:.5 F4:2', 70)
    # the water arrives
    s.run('harp', acq - .3, acq + .7, [38, 45, 50, 54, 57, 62, 66, 69, 74, 78, 81, 86], 60, 92); s.pad(['vla', 'vln2', 'vln', 'choir'], acq + .55, .62, 'D:2.4 Bb:2.4', 70, 55, 3, ['vc', 'cb', 'tb'], 36, 74); s.dyn(['vla', 'vln2', 'vln', 'choir', 'vc', 'cb', 'tb'], (acq + .5, .5), (vap, 1), (la2 - .1, .35)); hit(s, la2, 'Eb', 100, .4); hit(s, w.k('statua'), 'D5', 96, .8, 26, False)
    # a mountain that does as it is told
    [s.note(i_, ben + .72 * k, .6, p_, 72 + 4 * k) for k in range(int((rot - ben) / .72)) for i_, p_ in (('tuba', 'D2'), ('timp', 38), ('cb', 'D2'))]; s.line(['tb'], ben + .1, .72, 'D3:2 Eb3:1 D3:1.6', 70); hit(s, rot, 'D5', 108, 1.0, 26, True); hold(s, ['trem'], rot + .5, 1.0, ['Eb5'], 40, ((0, .8), (1, .1))); corsa(w.k('colonna') + .1, man - .15, 62, 0, .40); hit(s, w.k('colpo_corpo', 1), 'Eb', 98, .4)
    hold(s, ['cb', 'vc', 'trem'], man, ide - man, ['D2', 'A2', 'A5'], 56, ((0, .9), (1, .4))); s.line('glock', ide + .1, .22, 'E5:1 G5:1 A5:1.5 B5:2', 36); hold(s, ['trem', 'trem'], ide + .5, w.k('passo_gigante') - ide - .6, ['D5', 'Eb5'], 44, ((0, .1), (1, .9)))
    for i in range(4):
        t = w.k('passo_gigante', i); [s.note(i_, t, .55, p_, 80 + 5 * i) for i_, p_ in (('tuba', 'D2'), ('timp', 38), ('cb', 'D2'))]
    # to the man inside the stone
    a = A('15.29') + .5; q = (cre - .2 - a) / 9.2; s.line('svc', a, q, 'G3:1.5 D4:.5 E4:2 D4:1 B3:.5 D4:.5 A3:3', 48); s.dyn('svc', (a, .2), (a + 4 * q, .8), (cre - .1, .05)); s.pad(['vla', 'vln2'], a, q, 'G:3 Em7:2 C:2 D:2', 32, 55, 3, ['vc'], 36, 32); s.dyn(['vla', 'vln2', 'vc'], (a, .05), (a + 5 * q, .55), (cre - .1, 0)); s.note('cel', cre + .1, 1.2, 'F#6', 34) # and for his question there is no music
    corsa(mad + .05, lan - .1, 74, 0, .30); s.roll('timp', agg, lan, 38, 40, 112); hit(s, lan, 'D5', 112, .5, 26, True); s.run('vln', lan, sil - .05, [62, 65, 69, 72, 74, 77, 81, 84, 86, 89, 93], 84, 100)
    # the door, and home
    d = w.k('porta_cade'); hit(s, d, 'D', 116, 2.0, 26, True, True); q = (gd - cas + .4) / 9.4; s.line(['hn', 'tp', 'vln'], cas, q, CASA_, 88); s.line(['tb'], cas, q, 'G2:2 E2:2 C3:2 B2:1 C3:1.2 G2:1', 78); s.pad(['vla', 'vln2', 'choir'], cas, q, 'G5:2 Em7:2 C:2 G/B:1 C:1.2 G:1', 74, 55, 3, ['vc', 'cb'], 36, 78); s.dyn(['hn', 'tp', 'vln', 'tb', 'vla', 'vln2', 'choir', 'vc', 'cb'], (cas, .75), (cas + 5 * q, 1), (gd + .1, .15)); s.beat(cas, q, 2, .25, taiko='X..xX.x.X..xX.x.'); s.arp('harp', cas, q, 'G:2 Em7:2 C:2 G/B:1 C:1.2', [0, 1, 2, 3, 4, 5], .25, 52, 50)
    # one small person on a step, and all that fire
    s.line('ob', gd + .5, .62, 'C5:1.5 B4:.5 A4:1 G4:1.2', 34); s.dyn('ob', (gd + .4, .3), (fv - .3, .4)); hold(s, ['trem', 'trem', 'cb', 'choir'], fv, spe - fv - .05, ['D5', 'Eb5', 'D2', 'D4'], 62, ((0, .1), (.5, .6), (.985, 1), (1, 0))); s.line(['tb'], fv + .3, (spe - fv - .5) / 6., DOOM, 54); s.dyn('tb', (fv, .3), (spe - .1, .95))
    hold(s, ['vln'], spe + .5, w.k('presa', 2) - spe - .6, ['A6'], 22, ((0, 0), (.4, .4), (1, 0))); s.note('cel', spe + .9, 1.4, 'E6', 26)
    hit(s, crl, 'D5', 112, 1.6, 26, True); s.roll('timp', crl + .2, cod, 38, 84, 14); a, e = cod, w.end; hold(s, ['cb', 'vc'], a, e - a, ['D2', 'A2'], 44, ((0, .5), (.7, .35), (1, 0))); s.line('bsn', A('15.35') + .1, .62, DOOM, 34); hold(s, ['vln', 'vln2'], A('15.36'), e - A('15.36'), ['Eb5', 'D5'], 28, ((0, 0), (.6, .5), (1, 0))); s.note('timp', e - .7, .6, 38, 40)

# ================================================================ titles and credits
def titolo(s, w, t0):
    """after the bread: five seconds and a half. The call, without its last note, and the wrong step of whoever thinks he is in charge"""
    q = .46; hit(s, .25, 'Dm', 78, 1.2, 26, False, True); s.line(['hn', 'tb'], .3, q, 'D3:2 Eb3:1.5 D3:1.5', 76); s.line(['hn', 'tp'], .3 + 5 * q, q, 'G3:1.5 G3:.5 D4:1 E4:3', 70); s.dyn(['hn', 'tb', 'tp'], (.2, .55), (2.6, .8), (4.3, .75), (w.end - .1, .1))
    s.pad(['trem', 'vla'], .3, q, 'Dm:5 G5:2 C:2.4', 46, 55, 3, ['vc', 'cb'], 36, 54); s.dyn(['trem', 'vla', 'vc', 'cb'], (.2, .3), (3, .75), (w.end - .1, 0)); s.roll('timp', 1.2, 2.55, 38, 18, 80); s.line('cel', .3 + 7.2 * q, q * .7, 'C6:1.5 B5:.5 A5:1 G5:2', 34)
def titoli(s, w, t0):
    """the lullaby at full size, with the people who learned it in between; it stops one step short, because the last note belongs to a child"""
    E = w.end; q = E / 52.; a = .5; ch = NCH + ' ' + NCH2
    s.arp('harp', a, q, ch, [0, 2, 3, 4, 3, 2], .5, 44, 50); s.line(['cl', 'fl'], a, q, NINNA, 54); s.line(['vln', 'cl'], a + 12 * q, q, NINNA2, 56); s.pad(['vla', 'vln2'], a, q, ch, 42, 55, 3, ['vc'], 36, 44); s.dyn(['vla', 'vln2', 'vc'], (0, .15), (a + 6 * q, .55), (a + 12 * q, .7), (a + 24 * q, .75))
    b = a + 24 * q; s.pad(['vla', 'vln2', 'vln'], b, q, 'G:3 Em7:2 C:2 D:2 Em7:3 G/B:3', 50, 55, 3, ['vc', 'cb'], 36, 52); s.line('hn', b, q, STEVE, 62); s.line('mar', b + 9 * q, q * .55, TONY, 48, .7); s.line('pizz', b, q, 'G3:1 D4:1 G4:1 E3:1 B3:1 C4:1 G4:1 D4:1 A4:1 E3:1 B3:1 E4:1 B3:1 D4:1 G4:1', 40, .6); s.dyn('hn', (b, .5), (b + 4 * q, .85), (b + 9 * q, .3)); s.dyn(['vln', 'cb'], (b, .4), (b + 9 * q, .8), (b + 15 * q, .4))
    c = b + 15 * q; s.pad(['vla', 'vln2', 'choirl'], c, q, 'Fmaj7:3 C/E:3 Dm7:3', 40, 55, 3, ['vc'], 36, 40); s.dyn(['vla', 'vln2', 'choirl', 'vc'], (c, .55), (c + 4 * q, .5), (E - .3, .03)); s.line('cel', c, q, 'C6:1.5 B5:.5 A5:1 G5:1.5 A5:.5 E5:1 F5:1.5 G5:.5 A5:2', 40)

PIECES = dict(alba=alba, bilancia=bilancia, volo=volo, veglia=veglia, veglia2=veglia2, mezzogiorno=mezzogiorno, voce=voce, cresta=cresta, direzione=direzione, titolo=titolo, titoli=titoli, fuga=fuga)
def compose(d):
    s = Score(); w = When(d); import musica2; P_ = {**PIECES, **musica2.PIECES2}
    for m in d.get('music') or []:
        if m['name'] in P_: P_[m['name']](s, w, m['t'])
        else: print('  MUSICA CHE MANCA:', m['name'], flush=True)
    return s
