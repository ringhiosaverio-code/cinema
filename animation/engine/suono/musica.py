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

PIECES = dict(alba=alba, bilancia=bilancia)
def compose(d):
    s = Score(); w = When(d)
    for m in d.get('music') or []:
        if m['name'] in PIECES: PIECES[m['name']](s, w, m['t'])
    return s
