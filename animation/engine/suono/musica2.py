"""The score of episode 2: every scene is a short recipe of a few gestures, hung on its lines, noises and marks.
New themes  ALI      the winged captain: Steve's call going up instead of coming home
            MARCIA   two thousand people walking: a bass that never stops
            MANO     who takes your memory and calls you "zucchero": a slow blue slide
            CONTI    Reed at a blackboard: seven even notes, and one that does not come out
            NOMI     the names of who sleeps: one bell each"""
from musica import *
ALI = 'G4:1 C5:1.5 D5:.5 E5:2 D5:.5 C5:.5 G5:3'; MARCIA = 'D3:2 A3:1 C4:1.5 B3:.5 G3:1 A3:3'; MANO = 'E4:.5 G4:.5 Bb4:1.5 A4:.5 G4:.5 E4:2'; CONTI = 'B4:.5 E5:.5 F#5:.5 G5:.5 D5:.5 B4:.5 A4:1'
tot = lambda txt: sum(d for _, d in items(txt)); L_ = lambda x: [x] if isinstance(x, str) else list(x or [])
def letto(s, a, b, txt, v=34, top=.5, ins=('vla', 'vln2'), bass='vc', lo=55, n=3, p=.45, z=.02):
    """a bed: these chords between a and b, one breath"""
    if b - a < .4: return
    s.pad(L_(ins), a, (b - a) / tot(txt), txt, v, lo, n, L_(bass) or None, 36, v + 4); s.dyn(L_(ins) + L_(bass), (a, .05), (a + (b - a) * p, top), (b - .05, z))
def canto(s, ins, a, q, txt, v=50, tr=0, top=.75, leg=.96, z=.08):
    e = s.line(L_(ins), a, q, txt, v, leg, tr); s.dyn(L_(ins), (a, .3), (a + (e - a) * .45, top), (e + .1, z)); return e
def polso(s, a, b, q, txt, v0=36, v1=60, ins='spic', pat=(0, 2, 1, 2), lo=50, step=.5):
    """the same figure over and over, growing"""
    t, k = a, 0
    while t < b - .06:
        for name, d in items(txt):
            T = [p for p in range(lo, lo + 30) if p % 12 in chord(name)[1]]
            for _ in range(int(round(d / step))):
                if t >= b - .06: return
                [s.note(i, t, step * q * .85, T[pat[k % len(pat)]], v0 + (v1 - v0) * (t - a) / (b - a) + (6 if k % len(pat) == 0 else 0)) for i in L_(ins)]; t += step * q; k += 1
def tamburi(s, a, b, q, step=.25, **r): n = int((b - a) / (max(map(len, r.values())) * step * q)); n > 0 and s.beat(a, q, n, step, **r)
def colpo(s, t, ch='Dm', v=80, d=.35, low=38, crash=False, choir=False): hit(s, t, ch, v, d, low, crash, choir)
def salita(s, a, b, ps=('D5', 'Eb5', 'A5'), v=62, timp=38):
    """something is coming"""
    hold(s, ['trem'] * len(ps), a, b - a, list(ps), v, ((0, .05), (.85, 1), (1, .9))); s.roll('timp', a + .3 * (b - a), b - .04, timp, 12, 96); s.note('rev', max(a, b - 1.6), 1.55, 60, 66)
def fondo(s, a, b, ps=('D2', 'A2'), v=38, ins=('cb', 'vc'), top=.55): b - a > .5 and hold(s, L_(ins), a, b - a, list(ps), v, ((0, .08), (.4, top), (1, .03)))

def pane(s, w, t0): # 101
    z = w.z('101.1'); hold(s, ['ooh', 'choirl'], .3, z - .2, ['F3', 'C4'], 34, ((0, .1), (.3, .5), (.9, .45), (1, 0))); s.arp('harp', 1.0, .98, NCH, [0, 2, 3, 4, 3, 2], .5, 32, 45); canto(s, 'cl', 1.0, .98, NINNA, 34, top=.5)
    b = w.a('101.6'); fondo(s, b - .2, w.end, ('D2', 'A2'), 40); e = s.line('cel', w.z('101.6') + .35, .62, 'C5:1.5 B4:.5 A4:1 G4:1.5 A4:.5', 36); s.line(['cb', 'pizzb'], e + .1, .6, 'D2:2 Eb2:1.5 D2:2', 52)
def consiglio(s, w, t0): # 102
    A, Z = w.a, w.z; i = '102.'; s.line(['tb', 'tuba'], .4, .62, 'D2:2 Eb2:1.5 D2:3', 58); hold(s, ['choirl', 'choir'], .3, 4.2, ['D3', 'A3'], 40, ((0, .1), (.5, .7), (1, .05)))
    polso(s, A(i + '2'), Z(i + '13') - .4, .64, 'Dm:4 Gm:4 Bb:4 A7:4', 30, 40, 'pizz', (0, 2, 3, 2, 1, 2, 3, 2), 45); polso(s, A(i + '6'), Z(i + '7'), .64, 'Dm:2 A7:2', 34, 40, 'bsn', (0, 1, 0, 2), 38, 1.)
    hold(s, ['trem', 'trem', 'vln'], A(i + '14'), A(i + '19') - A(i + '14'), ['D5', 'Eb5', 'A5'], 40, ((0, .03), (.6, .6), (.96, .75), (1, 0))); s.line(['cb', 'vc'], A(i + '19') - .1, .6, 'D2:2 Eb2:1.5 D2:3', 56)
    # the harbour
    a, b = A(i + '20'), Z(i + '27'); letto(s, a + .5, b, 'Dm:6 Bbmaj7:5 Gm:5 A7:4 Dm:4', 34, .5); tamburi(s, A(i + '25'), A(i + '26'), .62, .5, timp='x..x....'); fondo(s, A(i + '28') - .3, Z(i + '30'), ('D2', 'Eb2'), 42); a, b = A(i + '31'), Z(i + '34'); letto(s, a, b, 'Gm:6 Ebmaj7:6 Cm7:6 D7:4', 34, .5)
    a, b = A(i + '35') - .4, Z(i + '41') + .6; letto(s, a, b, 'Gm:4 Bbmaj7:4 Ebmaj7:4 F:3 Gm:4 Cm7:4 D7:3 G:4', 38, .62, ('vla', 'vln2', 'vln')); canto(s, 'svc', a + 1., (b - a) / 26., 'G3:2 D4:1 F4:2 Eb4:1 D4:2 C4:1 Bb3:3 r:1 G3:2 A3:1 Bb3:4', 40)
    # the elders, and who sells them
    a, b = A(i + '42'), Z(i + '49'); polso(s, a, A(i + '44') - .3, .58, 'Cm:4 G7:4', 32, 38, ('pizz', 'bsn'), (0, 1, 2, 1), 43, 1.); letto(s, A(i + '44') - .2, b, 'Cm:5 Abmaj7:4 Fm:4 G7:4 Cm:4', 34, .5); canto(s, 'cl', A(i + '47'), .60, 'C4:1 Eb4:.5 D4:.5 G3:2 Ab3:1 G3:2', 34, top=.45)
    # the man who fell
    a, b = A(i + '50') - .2, Z(i + '57'); hold(s, ['trem', 'trem'], a, b - a, ['D4', 'Eb4'], 40, ((0, .05), (.5, .7), (1, .1))); s.line(['tb', 'tuba', 'cb'], Z(i + '50') + .2, .62, 'D2:2 Eb2:1.5 D2:3', 62); s.line('bells', A(i + '57'), .8, 'D4:1 Eb4:2', 44); s.roll('timp', A(i + '55') + .4, Z(i + '55'), 38, 10, 54)
    # the last to rise
    a, b = A(i + '58') - .5, w.end; letto(s, a, A(i + '61') - .8, 'Gm:4 Ebmaj7:4 Cm7:4 D:4 Gm:4 Eb:4 Am7:3 D7:3', 38, .65, ('vla', 'vln2', 'vln'), ('vc', 'cb')); canto(s, ['hn'], a + .6, .86, 'G3:1.5 D4:1.5 Eb4:1 D4:2 Bb3:1 C4:1 D4:3', 44, top=.55); s.line('bells', A(i + '60'), .9, 'G4:2 D4:2', 38); fondo(s, A(i + '61') - .5, b, ('G2', 'D3'), 38)
def cura(s, w, t0): # 103
    i = '103.'; letto(s, .5, w.z(i + '7'), 'Dmadd9:4 Bbmaj7:4 Gm:4 Dmadd9:3', 28, .42, ('svla', 'vla'), 'vc'); s.line('pno', w.a(i + '5') + .5, .9, 'A4:1 D5:1 C5:2 F4:1 A4:3', 28); a = w.a(i + '8') - .6; canto(s, 'cel', a, .55, 'D5:1 Eb5:1.5 D5:2 A4:3', 32); fondo(s, w.a(i + '10'), w.a(i + '14') - .2, ('D3', 'A3'), 34, ('svc', 'vla')); a = w.a(i + '14') - .1; hold(s, ['choirl', 'choir', 'trem'], a, w.end - a, ['Eb4', 'A4', 'D5'], 38, ((0, .05), (.6, .65), (1, 0)))
def mano(s, w, t0): # 104
    A, Z, i = w.a, w.z, '104.'; fondo(s, .4, Z(i + '4'), ('A2', 'E3'), 36); s.line('mbox', .8, .74, 'E5:1 C5:1 B4:1 A4:2 r:1 E5:1 C5:1 B4:1 G#4:2', 26); letto(s, A(i + '5') - .3, Z(i + '5') + .5, 'Am:4 Fmaj7:4 Dm7:3 E7:3', 34, .5); k = w.k('persiane'); salita(s, k - .9, k + 1.2, ('A4', 'Bb4'), 40); a = A(i + '6') - 2.4
    canto(s, ['cl'], a, .74, MANO, 42); s.line('pizzb', a, .74, 'A2:2 r:1 E2:1 A2:2', 46); letto(s, A(i + '7'), Z(i + '9'), 'Am:4 Bbmaj7:3', 32, .45, ('vla', 'svla')); a, b = A(i + '10') - .2, Z(i + '10') + .2; q = (b - a) / 12; s.arp('harp', a, q, NCH, [0, 2, 3, 4, 3, 2], .5, 30, 45); s.line('cel', a + q * 6, q, 'F5:1.5 G5:.5 A5:1 G5:2', 28); letto(s, a, b, NCH, 28, .4)
    t = w.m('tocca'); hold(s, ['vln', 'vln2'], A(i + '11'), t - A(i + '11'), ['E5', 'F5'], 40, ((0, .03), (.9, .8), (1, 0))); s.note('rev', t - 1.5, 1.45, 60, 62); hold(s, ['ooh', 'choirl'], t, A(i + '13') - t + 1, ['C5', 'B4'], 44, ((0, .8), (.3, .4), (1, 0))); q = .60; s.line('mbox', A(i + '13') + .2, q, 'C5:1.5 B4:.5 A4:1 G4:1.5 A4:.5 E4:1', 32); a = Z(i + '14') + .5; canto(s, 'svc', a, .86, MANO, 42, -12); letto(s, a, w.end, 'Am:4 F:3 Am:3', 34, .55, ('vla', 'vln2'), ('vc', 'cb')); hold(s, ['trem'], A(i + '15'), w.end - A(i + '15'), ['Bb4'], 34, ((0, 0), (.7, .7), (1, 0)))
def marcia(s, w, t0): # 105
    A, Z, i, m = w.a, w.z, '105.', w.m; q = .78; s.line(['vc', 'cb'], .5, q, MARCIA, 46); s.dyn(['vc', 'cb'], (.4, .4), (4, .75), (9, .25)); s.beat(.5, q, 5, .5, taiko='o...o.o.'); canto(s, 'cl', 1.2, q, 'A3:2 D4:1 F4:1.5 E4:.5 D4:1 C4:2', 36, top=.5)
    a = m('mano') - .4; canto(s, 'ob', a, .70, NINNA2, 40, top=.55); s.arp('harp', a, .70, NCH2, [0, 2, 3, 4, 3, 2], .5, 32, 45); letto(s, A(i + '8'), Z(i + '10') + .2, 'C/E:3 Dm7:3 Fmaj7:3', 32, .45)
    a, b = A(i + '11') - .2, A(i + '15') - .1; letto(s, a, A(i + '14') - .3, 'Dm:6 Bbmaj7:6 Gm:4 A7:4', 32, .5); hold(s, ['trem', 'trem'], A(i + '14'), b - A(i + '14'), ['D4', 'A4'], 34, ((0, .02), (.7, .65), (.97, .85), (1, 0))); t = Z(i + '16'); hold(s, ['vln', 'svc'], t + .2, A(i + '17') - t, ['A5', 'D3'], 38, ((0, .3), (.4, .6), (1, .1)))
    a, b = A(i + '17'), Z(i + '21'); letto(s, a, b, 'Bbmaj7:4 F:3 Gm:4 Dm:3', 34, .5); a, b = A(i + '22') - .4, Z(i + '23') + .3; letto(s, a, b, 'Fmaj7:4 Am7:4 Dm7:4 Gm:3 C:3', 36, .6, ('vla', 'vln2', 'vln')); canto(s, 'svc', a + .8, (b - a) / 15., 'C4:2 A3:1 F3:2 G3:1 A3:3 r:1 D4:1 C4:3', 38, top=.55)
    a = m('chiavi'); s.line('hn', a + 1.0, .84, STEVE, 40); s.dyn('hn', (a + 1, .3), (a + 4, .6), (a + 9, .1)); letto(s, a + .8, A(i + '26'), 'G5:4 Em7:3 C:3', 32, .45, bass=('vc', 'cb')); a = A(i + '27'); fondo(s, a - .3, w.end, ('D2', 'A2'), 44); s.line('vc', a + 1.5, q, MARCIA, 42); s.beat(a + 1.5, q, 1, .5, taiko='o...o.o.')
def barattoli(s, w, t0): # 106
    A, Z, i = w.a, w.z, '106.'; polso(s, .6, Z(i + '5') - .5, .50, 'F:3 C/E:3 Dm7:3 C:3', 30, 36, 'mar', (0, 2, 3, 2, 4, 2), 57); s.line('cel', .6, .50, 'C6:1.5 B5:.5 A5:1 G5:1.5 A5:.5 E5:1', 32); s.line('pizz', A(i + '1'), .5, 'C4:1 F4:1 A4:2', 36); k = w.k('passo_ferro'); s.line(['cb', 'vc'], k - .2, .62, 'D2:2 Eb2:1.5 D2:3', 44); s.dyn(['cb', 'vc'], (k - .2, .2), (k + 2, .6), (k + 4.4, .05))
    a, b = A(i + '7') - .5, Z(i + '13') + .2; letto(s, a, b, 'Dm:4 Bbmaj7:4 Fmaj7:4 Gm:3', 30, .48, ('vla', 'svla')); canto(s, 'svc', a + .6, (b - a) / 15, 'D3:2 F3:1 A3:2 G3:1 F3:3 r:1 E3:1 D3:3', 34, top=.5); t = A(i + '14'); s.run('glock', t + .1, t + 1.0, [77, 81, 84, 88, 91, 96], 34, 46); hold(s, ['choir', 'vln'], t, 3.4, ['A4', 'C6'], 36, ((0, .1), (.3, .6), (1, 0))); a = A(i + '15') - .5; s.note('pno', Z(i + '16') + .25, 3, 'D2', 44); s.note('pno', Z(i + '16') + .25, 3, 'Eb4', 26); fondo(s, a, w.end, ('D2',), 34, 'cb')
def cortile(s, w, t0): # 107
    A, Z, i = w.a, w.z, '107.'; polso(s, .4, A(i + '5') - .4, .46, 'C:4 F:4 G:4 C:4', 30, 36, 'pizz', (0, 2, 1, 2), 55); canto(s, ['fl', 'cl'], .5, .50, ALI, 38, top=.6); s.line('cl', A(i + '3') - .3, .60, 'E4:1 G4:1 A4:2', 30); t = w.k('passi_corsa'); hold(s, ['hn', 'vla'], t, A(i + '6') - t + 1, ['G3', 'D4'], 38, ((0, .1), (.6, .6), (1, 0))); letto(s, A(i + '6') + 1, Z(i + '10') + .2, 'Am:4 F:4 Dm:4 E5:3', 32, .5); tamburi(s, A(i + '6'), Z(i + '6'), .56, .25, snare='x..x.x..x.......')
    a, b = A(i + '11') - 1.6, Z(i + '13') + .3; letto(s, a, b, 'Fmaj7:4 G:4 C/E:4 F:3', 38, .65, ('vla', 'vln2', 'vln')); canto(s, 'hn', a + .2, (b - a) / 12., ALI, 46, -12, .7); g = w.k('gancio'); canto(s, 'svc', g - 1.5, .62, STEVE, 38, top=.6); hold(s, ['vln'], g - .5, 3, ['G5'], 28); a = A(i + '14') - .3; hold(s, ['choirl', 'trem'], a, Z(i + '16') - a, ['Eb4', 'A4'], 36, ((0, .05), (.6, .6), (1, .05))); a = Z(i + '16') + .15; canto(s, 'hn', a, .60, 'G3:1.5 D4:.5 E4:3', 42, top=.6); letto(s, a, w.end, 'G5:3 Em7:3', 32, .5, bass=('vc', 'cb'))
def termine(s, w, t0): # 108
    A, Z, i, m = w.a, w.z, '108.', w.m; q = .52
    def conti(a, b, v=30, ch='Em7:4 Cmaj7:4 Am7:4 B7:4'): polso(s, a, b, q, ch, v, v + 8, 'pno', (0, 2, 3, 4, 3, 2, 1, 2), 52)
    conti(.5, Z(i + '3'), 30); s.line('mar', 1.0, q, CONTI, 34); fondo(s, A(i + '4') - .4, Z(i + '5'), ('E2', 'B2'), 34); a, b = A(i + '6') - .6, m('meno'); letto(s, a, b, 'Am7:4 Fmaj7:4 Dm7:4 E7:3', 32, .5); canto(s, 'svc', a + .8, (b - a) / 15, 'E3:1 A3:2 C4:1 B3:2 A3:1 E3:3', 34, top=.5); t = m('meno'); s.line('pno', t + .1, q, 'E5:1 D#5:2', 34)
    conti(A(i + '9'), A(i + '12') - .5, 28); a, b = A(i + '12') - .3, Z(i + '14') + .8; letto(s, a, b, 'Am:5 Fmaj7:4 C/E:4 G:3 Dm7:4 Am7:3 E:3', 36, .62, ('vla', 'vln2', 'vln')); canto(s, 'svla', a + 1.2, (b - a) / 24, CASA + ' r:1 E4:1 D5:2 C5:1 A4:4', 36, -5, .55); conti(A(i + '15'), A(i + '16') - .4, 30); t = A(i + '16'); s.line(['cb', 'vc'], t, .6, 'D2:2 Eb2:1.5 D2:2', 48); x = m('x'); s.line('mar', A(i + '17'), q, 'B4:.5 E5:.5 F#5:.5 G5:.5', 32); s.line('cel', x + .1, .8, 'D#5:4', 40)
    a, b = A(i + '19') - .3, Z(i + '22'); hold(s, ['trem', 'trem'], a, b - a, ['E4', 'B4'], 34, ((0, .02), (.6, .5), (1, .1))); conti(a + .8, Z(i + '19'), 26, 'Em:4 F:4'); k = w.k('metallo_vibra'); fondo(s, k - .4, A(i + '23'), ('D2', 'A2'), 44); canto(s, 'svc', k + .3, .80, 'D3:2 Eb3:1.5', 40); a = Z(i + '24') + .1; s.line(['cb', 'tuba'], a, .66, 'D2:2 Eb2:1.5 D2:3', 50); s.line('cel', a + .3, .66, 'C5:1.5 B4:.5 A4:1 G4:2', 30)
def neve(s, w, t0): # 109: the note that goes up is the boy's, the orchestra waits for it
    A, Z, i = w.a, w.z, '109.'; fondo(s, .5, w.k('nota_su') - .3, ('F2', 'C3'), 30); a = A(i + '1') - .6; letto(s, a, Z(i + '4') + .3, 'Fmaj7:4 C/E:3 Dm7:4 Am7:3', 30, .45); canto(s, 'svc', A(i + '2'), .9, 'G3:1.5 D4:.5 E4:2 D4:1 B3:2', 32, top=.45); t = w.m('neve'); s.run('harp', t, t + 1.6, [53, 60, 64, 67, 72, 76, 79, 84, 88, 91], 26, 44, 3); hold(s, ['vln', 'vln2', 'choir'], t, A(i + '5') - t + 1.2, ['C6', 'E5', 'G4'], 36, ((0, .02), (.6, .7), (1, .15))); s.line('cel', t + 1.4, .46, 'C6:1 G5:1 E5:1 B5:1 A5:2', 28)
    a, b = A(i + '7') - .3, w.end; letto(s, a, b, 'Am7:3 Fmaj7:4 C:3 G:3 C5:3', 38, .65, ('vla', 'vln2', 'vln'), ('vc', 'cb')); canto(s, 'hn', a + .5, (b - a) / 13, 'A3:1 C4:1 E4:3 D4:1 C4:1 G3:3', 42, top=.6); s.beat(a, .8, 2, .5, taiko='o...o...')
def ali(s, w, t0): # 110
    A, Z, i, m = w.a, w.z, '110.', w.m; fondo(s, .3, 4.4, ('A2', 'E3'), 34); s.beat(.4, .8, 1, .5, taiko='o...o.o.'); a = Z(i + '2') + .05; polso(s, a, a + 2.1, .23, 'C:4 F:4 G:4', 44, 70, ('spic', 'spicl'), (0, 2, 3, 2), 55); canto(s, ['hn', 'tp'], a, .32, ALI, 66, top=.95); s.roll('timp', a + .8, a + 2., 43, 16, 84); colpo(s, a + 2.45, 'C5', 66, .3, 38)
    a, b = A(i + '3') - .4, Z(i + '5') + .2; letto(s, a, b, 'C:4 Fmaj7:4 Am7:3 G:3 C/E:4 Fmaj7:3 Dm7:3 G:3', 34, .5); canto(s, 'hn', A(i + '4'), .56, 'G4:1 C5:1.5 D5:.5 E5:2', 34, top=.5); t = Z(i + '6') + .2; canto(s, 'svc', t, .70, STEVE, 38, top=.6); letto(s, t, Z(i + '10') + .2, 'G5:4 Em7:4 C:3 D:3', 32, .5); salita(s, A(i + '11'), m('uno') - .5, ('D5', 'A5'), 40)
    q = .34; u, d, c5, sei, sette = m('uno'), m('due'), m('cinque'), m('sei'), m('sette'); D = dict(taiko='X..x..X...x.X...', timp='X.......X.......'); s.beat(u - .5, q, max(1, int((d + .7 - u + .5) / (4 * q))), .25, **D); polso(s, u - .5, d + .7, q, 'Dm:4 Bb:4', 52, 66, ('spicl', 'spic'), (0, 2, 1, 2), 50, .5); [colpo(s, x, c, 78, .25, 38) for x, c in ((u, 'Dm'), (d + .24, 'Bb'), (m('quattro'), 'Gm'))]; polso(s, d + .9, c5 - .1, q, 'Gm:4 Eb:4 Dm:4', 54, 78, ('spicl', 'spic'), (0, 2, 1, 2), 50, .5); s.beat(d + .9, q, max(1, int((c5 - d - 1.) / (4 * q))), .25, **D); s.line(['tb', 'tuba'], d + .95, q, 'D2:3 F2:1 G2:2 Bb2:2', 66); colpo(s, c5, 'Dm', 92, .4, 38, True)
    letto(s, A(i + '14') - .1, sei - .5, 'Fmaj7:4 C/E:3', 32, .45); salita(s, sei - 1.1, sei, ('A5',), 36); t = sei + .34; canto(s, 'hn', t, .74, STEVE, 44, top=.7); hold(s, ['vln', 'vln2'], t, 4.2, ['G5', 'D5'], 32, ((0, .1), (.4, .55), (1, .05))); fondo(s, A(i + '15'), A(i + '16'), ('G2', 'D3'), 34); t = A(i + '16') + .3; letto(s, t, sette - .5, 'C:3 G/B:3 Am7:3', 38, .65, ('vla', 'vln2', 'vln'), ('vc', 'cb')); canto(s, 'svc', t, .66, 'E3:1.5 G3:.5 D4:2 C4:3', 40)
    colpo(s, sette, 'Dm', 104, .5, 36, True, True); a, b = sette + .9, A(i + '19') - .2; hold(s, ['trem', 'trem', 'trem'], a, b - a, ['D4', 'Eb4', 'A4'], 46, ((0, .1), (.35, .8), (.75, .5), (1, 0))); s.roll('timp', a, a + 2.2, 38, 8, 58); a = Z(i + '19') + .3; letto(s, a, Z(i + '22') + .2, 'Am7:4 Fmaj7:4 C/E:3 G:3', 34, .55); canto(s, 'hn', a + .4, .62, STEVE, 40, top=.55); t = m('chiude'); s.note('rev', t - 1.4, 1.4, 60, 60); s.note('timp', t, 2, 36, 74); a = t + .8; canto(s, 'svc', a, .72, 'G3:1.5 D4:.5 E4:2 D4:1 B3:1', 40, top=.6); fondo(s, a, w.end, ('G2', 'D3'), 38)
def nomi(s, w, t0): # 111
    A, Z, i, m = w.a, w.z, '111.', w.m; hold(s, ['ooh', 'choirl', 'cb'], .6, A(i + '3') - .8, ['E4', 'B3', 'E2'], 34, ((0, .02), (.4, .5), (1, .05))); s.line('fl', 4.3, .32, 'B5:.5 E6:.5 D6:1 r:1 B5:.5 G5:1', 28); k = m('sale'); s.line('pizz', k, .42, 'E4:1 G4:1 B4:1 r:.2 E5:.6 E5:.6 F5:.8', 36); t = Z(i + '3') + .1; hold(s, ['vln'], t, 1.6, ['B5'], 26)
    a, z = A(i + '4'), Z(i + '4'); [s.note(x, a + (z - a) * j / 4, 3.2, p, 34) for j, p in enumerate(('E4', 'G4', 'B4', 'D5')) for x in ('bells', 'harp')]; a, z = A(i + '5'), Z(i + '5'); [s.note(x, a + (z - a) * u, 3.6, p, 36 + 2 * j) for j, (u, p) in enumerate(((0, 'E4'), (.17, 'A4'), (.33, 'C5'), (.5, 'E5'), (.88, 'F#5'))) for x in ('bells', 'harp')]; fondo(s, a - 1.5, A(i + '6') + 1.2, ('E2', 'B2'), 38); b = Z(i + '6') + .3; hold(s, ['trem', 'trem', 'ooh'], b, w.end - b, ['E5', 'F5', 'B4'], 44, ((0, .03), (.55, .6), (.93, 1), (1, .9)))
    [s.note('glock', x, .8, p, 46) for x, p in zip(w.K['vetro_tic'], ('E6', 'F6', 'B6'))]; t = m('apre'); s.roll('timp', t - 1.3, t, 40, 8, 76); colpo(s, t, 'Em', 96, .5, 40, True, True); s.line(['tb', 'tuba', 'cb'], t, .5, 'E2:2', 80)
# ================================================================ part 2 · four chairs
#   FILO     the one who still jumps: a kite, always about to fall and never landing where one thinks
#   TAVOLA   a kitchen waltz with a chair missing: it comes back to the first note, never past it
FILO = 'D5:.5 F#5:.5 A5:1 G5:.5 F#5:.5 B4:1 r:.5 E5:.5 F#5:.5 A5:1.5'; TAVOLA = 'C5:1 F5:1 A5:1 G5:2 E5:1 F5:1 D5:1 Bb4:1 C5:3'; VALZER = 'F:3 C/E:3 Dm7:3 Bbmaj7:3 F:3 Gm7:3 C7:3 F:3'
def ladri(s, a, b, q, ch, v=34, ins='pizz', pat=(0, 2, 1, 3, 2, 1), lo=52, **dr):
    """on tiptoe: a bass that walks, a figure over it"""
    polso(s, a, b, q, ch, v, v + 7, ins, pat, lo); polso(s, a, b, q, ch, v + 10, v + 16, 'pizzb', (0, 2, 1, 2), 28, 1.); dr and tamburi(s, a, b, q, .5, **dr)
def zuffa(s, a, b, q, ch, v, bassi='E2:3 G2:1 F2:2 E2:2', lo=40): polso(s, a, b, q, ch, v, v + 14, ('spicl', 'spic'), (0, 2, 1, 2), lo, .5); s.beat(a, q, max(1, int((b - a) / (4 * q) + .4)), .25, taiko='X..x..X...x.X...', timp='X.......X.......', hat='..x...x...x...x.'); s.line(['tb', 'tuba'], a, q, bassi, v + 6)
def AZ(w, n): return (lambda k: w.a(f'{n}.{k}')), (lambda k: w.z(f'{n}.{k}')), w.m
def orario(s, w, t0): # 201: the round of the guards is a clock, and two men who can hear it
    A, Z, m = AZ(w, 201); g, c, d, r, l = m('giro'), m('cade'), m('due'), m('rotto'), m('luce')
    [s.note('mar', .5 + .98 * k, .25, 'B4' if k % 4 == 0 else 'E4', 34 if k % 4 == 0 else 26) for k in range(int((g - .9) / .98))]; fondo(s, .3, A(4), ('E2', 'B2'), 32); letto(s, A(3) - .3, Z(5) + .4, 'Em7:4 Cmaj7:4 Am7:3 B7:3', 30, .45, ('svla', 'vla')); salita(s, g - 1.2, c - .05, ('B5', 'C6'), 46, 40); colpo(s, c, 'Em', 86, .35, 40)
    ladri(s, A(7) + .4, d - .9, .46, 'Em:4 C:4 Am:4 B7:4', 34, rim='..x...x.'); colpo(s, d, 'Am', 70, .25, 40); a, b = m('foto') - .2, m('via_foto') + .2; letto(s, a, b, 'Cmaj7:4 G/B:3 Am7:4 Em7:3', 32, .5); s.line('cel', a + .4, (b - a) / 13, 'E5:1 G5:1 B5:2 A5:1 G5:1 D5:3 E5:3', 32)
    t = w.k('statua'); s.line(['tuba', 'cb'], t, .60, 'E2:2 F2:1.5 E2:3', 56); ladri(s, A(17), Z(18), .52, 'Em:4 F:4', 30); s.line('bsn', Z(19) + .2, .46, 'E3:.5 G3:.5 B3:1 Bb3:1 A3:.5 G3:.5 E3:2', 36); hold(s, ['trem'], A(21), Z(22) - A(21), ['B4'], 28, ((0, .05), (.6, .4), (1, .05)))
    a, b = w.k('marcia'), m('scudo') - .1; polso(s, a, b, .5, 'Em:4 F:4', 38, 52, 'spicl', (0, 0, 2, 0), 28); tamburi(s, a, b, .5, .5, timp='x...x...', taiko='..o...o.'); salita(s, A(26), b, ('B4', 'C5'), 44, 40); zuffa(s, m('scudo') + .4, r - .1, .34, 'Em:4 F:4', 54); colpo(s, r, 'Em', 96, .4, 40, True)
    ladri(s, A(27) + .2, Z(30) - .2, .46, 'Am:4 Em:4 F:4 B7:4', 32); k, f = w.k('cuore'), w.k('colpo_ferro', 3); s.roll('timp', k, k + 1.1, 40, 14, 74); zuffa(s, k + 1.15, f, .34, 'Em:4 F:4', 60); colpo(s, f + .15, 'Em', 92, .4, 40, True); fondo(s, f + 1.1, A(31) + .3, ('E2', 'F2'), 36)
    # the ones who stay
    a, b = A(32) - .6, Z(34) + .5; letto(s, a, b, 'Am:4 Fmaj7:4 Dm7:3 E7:3', 34, .55); canto(s, 'svc', a + .8, (b - a) / 13, 'A3:1 C4:1 E4:2 D4:1 C4:1 B3:3', 38, top=.55); a, b = A(35) - .3, Z(38) + .5; letto(s, a, b, 'Am7:4 C/E:4 Fmaj7:4 G:3', 34, .55, ('vla', 'vln2', 'vln')); canto(s, 'svla', a + 1., (b - a) / 13, 'E4:1 A4:2 C5:1 B4:2 A4:1 E4:3', 38, top=.55)
    hold(s, ['trem', 'vln'], A(39) - .2, l - A(39) + .1, ['B5', 'E6'], 28, ((0, .03), (.8, .5), (1, 0))); hold(s, ['choirl', 'ooh'], l, 7.6, ['C4', 'G4'], 36, ((0, .1), (.35, .6), (.8, .45), (1, 0))); letto(s, l + .2, l + 7.6, 'Cmaj7:4 G/B:4 Am7:4', 28, .5, ('svla', 'vla')); s.line('mbox', l + 1.1, .44, 'E6:.5 G6:.5 C7:1 B6:.5 G6:.5 A6:1 r:.5 F6:.5 A6:.5 G6:2', 30)
    s.line('vc', Z(41) + .2, .6, 'A2:2 E2:3', 34); s.line(['pizzb', 'pizz'], Z(43) + .15, .4, 'B2:1 E2:2', 42); fondo(s, A(44) - .3, m('torna') + .3, ('E2', 'B2'), 32); s.line('fl', m('torna') + .2, .34, 'B5:.5 E6:.5 D6:1 B5:2', 30)
def rogo(s, w, t0): # 202: somebody burns a library and remembers it
    A, Z, m = AZ(w, 202); s.arp('harp', .4, .60, 'Dm:4 Bbmaj7:4', [0, 2, 3, 4, 3, 2], .5, 30, 45); s.line('cl', .6, .60, 'A4:1.5 Bb4:.5 A4:1 F4:1 G4:2 r:1', 34); hold(s, ['choirl'], w.k('fiamma_arriva') - 1, 2., ['A3'], 34, ((0, .05), (.6, .6), (1, 0))); s.line(['bsn', 'pizzb'], w.k('tonfo') + .35, .40, 'D3:.5 F3:.5 A3:.5 Ab3:.5 D3:1', 42); ladri(s, A(2), Z(5) - .3, .50, 'Dm:4 Gm:4 A7:4 Dm:4', 28)
    a, b = A(6) - .2, Z(9) + .3; letto(s, a, b, 'Bbmaj7:4 F/A:4 Gm7:4 Dm:3 Bbmaj7:4 C:3 Dm:3', 34, .58, ('vla', 'vln2', 'vln')); canto(s, 'svla', A(7) - .2, (Z(7) - A(7)) / 12, 'F4:1 A4:2 C5:1 Bb4:1 A4:1 G4:2 F4:1 D4:3', 40, top=.6); s.line('cel', Z(8) + .1, .5, 'A5:1 D5:2', 28)
    k, a, e = w.k('marcia'), m('sotto'), m('etci'); polso(s, k, a, .46, 'Dm:4 Eb:4', 34, 48, 'spicl', (0, 0, 2, 0), 38); tamburi(s, k, a, .46, .5, timp='x...x...'); polso(s, a + .3, e - .3, .50, 'Dm:4 Gm:4', 28, 34, 'pizz', (0, 2, 3, 2), 50, 1.); hold(s, ['trem'], a + 1, e - a - 1.1, ['A5'], 26, ((0, .05), (.9, .6), (1, 0))); s.note('pizzb', Z(14) + .2, .4, 'D2', 54)
    a = A(15) - .4; hold(s, ['trem', 'trem', 'choirl'], a, w.end - a, ['D5', 'Eb5', 'A4'], 34, ((0, .04), (.55, .6), (.9, .75), (1, 0))); s.line(['cb', 'vc'], Z(16) + .1, .62, 'D2:2 Eb2:1.5 D2:3', 44)
def fattura(s, w, t0): # 203: from "segnale" to "tace" the sky has the floor, nobody plays
    A, Z, m = AZ(w, 203); ladri(s, .5, Z(5) - .2, .56, 'Am7:4 D7:4 F7:4 E7:4', 28, 'vib', (0, 2, 3, 1), 57, rim='....x...'); s.line('cl', .8, .56, 'E4:1.5 G4:.5 A4:1 C5:.5 B4:.5 A4:1', 36); a = A(6) - .4; canto(s, 'cl', a, .80, MANO, 40, top=.55); letto(s, a, Z(6) + .8, 'Am:4 Fmaj7:4', 30, .45, ('svla', 'vla'))
    a, b = Z(6) + .9, Z(14) + .5; s.arp('harp', a, .62, 'Dsus2:6 Gsus2:6 Dsus2:6 Asus4:6 Gsus2:6', [0, 1, 2, 3, 2, 1], 1., 30, 50); canto(s, 'fl', a + .3, .62, 'A5:2 D6:1 B5:1 A5:2 F#5:1 E5:3', 30, top=.55); letto(s, A(7) - .3, b, 'Dsus2:5 Gsus2:5 Bm7:4 Asus4:4 Dsus2:4', 28, .45, ('svla', 'vla')); a = Z(12) + .4; canto(s, 'fl', a, .62, 'D5:1 E5:1 A5:2 B5:1 A5:3', 28, top=.5)
    n = m('notte'); letto(s, n, m('fermo') - .1, 'Gmaj7:4 D/F#:4 Em7:3', 28, .45, ('svla', 'vla')); s.line('pno', n + .5, .85, 'D5:1 B4:1 A4:2 F#4:1 E4:2', 28)
    a, b = A(23) + .8, Z(24) + .7; letto(s, a, b, 'Bm7:5 Gmaj7:5 Em7:4 Asus4:4 Bm7:4', 30, .5, ('svla', 'vla')); canto(s, 'svc', a + .6, (b - a) / 18, 'B3:2 D4:1 E4:2 F#4:1 E4:2 D4:1 B3:2 A3:1 B3:4', 36, top=.55); a = A(25); hold(s, ['trem', 'choirl'], a - .2, Z(25) - a + .7, ['F#5', 'B4'], 30, ((0, .03), (.7, .6), (1, 0)))
    a, b = m('giorno'), Z(29) + .2; s.beat(a, .62, int((Z(28) - a) / 2.48), .5, taiko='x..o.oo.'); letto(s, a, b, 'D:4 G:4 Bm:4 A:4 D:4 Em7:4 A:3', 34, .55, ('vla', 'vln2', 'vln'), ('vc', 'cb')); canto(s, 'hn', a + .3, .62, 'D3:1 A3:2 B3:1 A3:1 F#3:1 G3:1 A3:3', 42, top=.6); canto(s, 'hn', A(28) - .1, .62, 'D3:1 A3:2 D4:1 B3:1 A3:3', 42, top=.6); canto(s, 'svc', A(29) + .3, .66, 'G3:1.5 D4:.5 E4:2 D4:1', 38, top=.55)
    ladri(s, A(31), Z(32) - .3, .50, 'Bm:4 G:4 Em:4 F#7:4', 31, rim='..x...x.'); t = Z(34); s.line(['pizz', 'pizzb'], t + .12, .36, 'F#3:.5 B2:1', 44); canto(s, 'cl', t + .8, .66, 'E4:.5 G4:.5 Bb4:1.5 A4:1', 36, top=.5)
def miele(s, w, t0): # 204: three in a bar; the horn has the last word and does not finish it
    A, Z, m = AZ(w, 204); V_ = 'G:3 D/F#:3 Em7:3 Cmaj7:3 G/B:3 Am7:3'; s.arp('harp', .4, .48, 'G:3 D/F#:3 Em7:3 Cmaj7:3 G/B:3', [0, 2, 3, 4, 3, 2], .5, 30, 50); canto(s, 'ob', .7, .48, 'D5:2 G5:1 F#5:2 E5:1 D5:1 B4:1 G4:1 A4:3', 38, top=.6); letto(s, .3, A(1) - .2, 'G:3 D/F#:3 Em7:3 Cmaj7:3 G/B:3', 28, .5)
    letto(s, A(3) - .2, Z(6) + .5, 'Em7:4 Cmaj7:4 G/B:3 Am7:3', 30, .5, ('vla', 'svla')); k = w.k('legno_geme'); s.arp('harp', k, .48, 'G:3 Cmaj7:3 D:3', [0, 2, 3, 4, 3, 2], .5, 28, 50); canto(s, 'cl', k + .2, .52, 'G4:1 B4:1 D5:1 C5:2 A4:1 B4:2', 34, top=.5); polso(s, A(7), Z(12) + .4, .50, 'G:3 Cmaj7:3 Am7:3 D:3', 27, 31, 'pizz', (0, 2, 3), 50, 1.)
    a = m('su'); b = A(13) - .1; s.arp('harp', a, .48, 'G:3 D/F#:3 Em7:3 Cmaj7:3', [0, 2, 3, 4, 3, 2], .5, 32, 50); canto(s, ['ob'], a + .2, .48, 'B4:1 D5:1 G5:1 A5:2 F#5:1 G5:3 D5:2', 40, top=.65); letto(s, a, b, 'G:3 D/F#:3 Em7:3 Cmaj7:3', 32, .55, ('vla', 'vln2', 'vln')); letto(s, b, Z(16) + .2, 'G/B:4 Em7:4 Am7:4', 28, .45, ('svla', 'vla'))
    a, b = A(17), Z(18) + .2; letto(s, a, b, 'Em:4 Cmaj7:4 Am7:4 B7:3', 32, .52, ('svla', 'vla'), ('vc', 'cb')); canto(s, 'svc', a + .8, (b - a) / 14, 'E3:1 G3:1 B3:2 A3:1 G3:1 E3:2 F#3:1 G3:3', 36, top=.5); a, b = A(19) + .1, m('ape'); letto(s, a, b, 'G:4 D/F#:4 Cmaj7:4 G/B:3', 30, .5); s.line('pno', a + .4, .80, 'D5:1 B4:1 G4:2 A4:1 B4:1 E4:2', 28); hold(s, ['vln'], b, A(21) - b, ['D6'], 24, ((0, .05), (.5, .5), (1, 0)))
    letto(s, A(23) - .2, Z(24) + .8, 'Cmaj7:3 G/B:3 Am7:3', 28, .45, ('svla', 'vla')); a, b = A(25) - .5, Z(28) + .4; letto(s, a, b, 'G:3 Em7:3 Am7:3 D:3', 30, .5); canto(s, 'cl', a + .2, .52, 'D4:1 G4:1 B4:1 A4:2 G4:1 E4:3', 32, top=.45); fondo(s, A(29) - .2, Z(30), ('G2', 'D3'), 32); t = Z(30) + .3; letto(s, t, w.end, 'G5:4 Em7:3 C:3', 34, .55, bass=('vc', 'cb')); canto(s, 'hn', t, .70, STEVE, 42, top=.65)
def prezzo(s, w, t0): # 205: a night club with nobody in it
    A, Z, m = AZ(w, 205); p, r, k = m('posa'), m('rompe'), m('tre'); fondo(s, .3, A(2), ('C2', 'G2'), 36); s.line('vib', .6, .70, 'G4:1 Eb5:1 D5:1 Ab4:2', 30); ladri(s, A(2) + .2, Z(7) - .4, .66, 'Cm7:4 Abmaj7:4 Fm7:4 G7:4', 27, 'vib', (0, 2, 3, 1), 55, rim='....x...'); letto(s, A(5), Z(7) + .3, 'Cm:4 Abmaj7:4 Ddim:4 G7:4', 30, .5, ('svla', 'vla'), ('vc', 'cb')); s.line('bsn', Z(3) - .1, .60, 'C3:1 Eb3:.5 D3:.5 G2:2', 36)
    s.line(['tuba', 'bsn'], A(8) - .2, .62, 'C2:2 Db2:1.5 C2:2', 46); hold(s, ['trem', 'trem'], p + .1, r - p - .15, ['C5', 'Db5'], 42, ((0, .02), (.8, .85), (1, 0))); colpo(s, r, 'Cm', 90, .4, 36, True); hold(s, ['vln'], r + .9, A(12) - r - .5, ['Ab5'], 28, ((0, .05), (.6, .5), (1, .05))); s.line('vc', A(13) + .4, .7, 'G2:1 Ab2:2', 36)
    hold(s, ['choirl', 'trem', 'trem'], k - .1, w.end - k, ['G4', 'Ab4', 'D5'], 36, ((0, .05), (.5, .6), (.92, .8), (1, 0))); s.line(['cb', 'tuba'], Z(14) + .1, .62, 'C2:2 Db2:1.5 C2:3', 54)
def filo(s, w, t0): # 206
    A, Z, m = AZ(w, 206); q = .33; lu, cr, ti, vo, re, mu, sc, le, ur, ta, si, tu, pr, fe, vi, ra = [m(x) for x in 'lume crash tira volo rete muro scarpe lenzuolo urto taglia silenzio tuffo preso fermi vicolo radio'.split()]
    ladri(s, .4, Z(8), .37, 'Bm:4 G:4 D:4 A:4', 31, 'mar', (0, 2, 3, 2, 4, 2), 59, rim='..x...x.'); canto(s, 'cl', m('scende') - .3, .37, FILO, 38, -12, .55); hold(s, ['trem', 'vln'], lu, A(9) - lu + 1.2, ['F#5', 'B5'], 32, ((0, .05), (.8, .7), (1, .4))); salita(s, Z(9) + .1, cr - .05, ('F#5', 'G5'), 52, 35); colpo(s, cr, 'Bm', 100, .4, 35, True)
    zuffa(s, cr + .6, ti - .1, q, 'Bm:4 G:4 Em:4 F#7:4', 50, 'B1:3 D2:1 E2:2 F#2:2 G2:3 F#2:1', 47); s.note('rev', vo - 1.5, 1.45, 60, 66)
    def aria(a, b, ch, v): polso(s, a, b, q, ch, v, v + 10, ('spic', 'spicl'), (0, 2, 3, 2), 50); s.beat(a, q, max(1, int((b - a) / (4 * q) + .3)), .25, taiko='X..x..x.X..x..x.', hat='x.x.x.x.x.x.x.x.', timp='X...............')
    aria(vo, re, 'D:4 A/C#:4 Bm:4 G:4', 48); canto(s, ['vln', 'hn'], vo + .1, q * 1.12, FILO, 60, top=.85); colpo(s, re + .25, 'G', 74, .25, 43); aria(re + .5, sc - .1, 'Em:4 F#7:4 Bm:4', 54); s.line(['tb', 'tuba'], mu, q, 'E2:3 G2:1 F#2:4 B1:2', 58); colpo(s, sc, 'D', 84, .3, 38); aria(sc + .1, le, 'D:4 G:4', 52); canto(s, ['tp', 'vln'], sc + .1, .26, FILO, 62, top=.9)
    colpo(s, ur, 'Em', 92, .35, 40, True); salita(s, ur + .5, ta - .04, ('E5', 'F5'), 58, 40); colpo(s, ta, 'F#7', 90, .3, 42); s.run('spic', ta + .12, si, list(range(88, 54, -2)), 66, 40); s.run('cel', ta + .12, si, list(range(95, 71, -2)), 44, 24); hold(s, ['choirl'], si + .3, tu - si - .3, ['F#4'], 30, ((0, .05), (.8, .6), (1, .1)))
    salita(s, tu, pr - .03, ('D5', 'F#5', 'B5'), 66, 35); colpo(s, pr, 'Bm', 108, .5, 35, True, True); hold(s, ['hn', 'tb', 'vln', 'vln2'], pr, 1.7, ['D4', 'B2', 'B5', 'F#5'], 82, ((0, 1), (.4, .7), (1, 0)))
    a, b = fe + .7, vi - .3; letto(s, a, b, 'Gmaj7:4 D/F#:4 Em7:3 A:3', 32, .6, ('vla', 'vln2', 'vln')); canto(s, 'svla', a + .9, .74, 'F#4:1 B4:2 A4:1 D5:3', 40, top=.6)
    # who has already gone home
    a, b = A(20) - .4, Z(20) + .4; letto(s, a, b, 'Bm7:4 Gmaj7:4 Em7:3 F#7:3', 30, .5, ('svla', 'vla')); s.line('cel', a + 1.2, .74, 'F#5:1 D5:1 C#5:2 B4:3', 28); a, b = A(22) - .2, Z(22) + .5; letto(s, a, b, 'Em7:4 Gmaj7:4 F#m7:4', 30, .5, ('svla', 'vla')); canto(s, 'svc', a + .6, .76, 'B3:1 D4:1 F#4:2 E4:3', 34, top=.5); a, b = A(23) - .3, ra - .2; letto(s, a, b, 'Gmaj7:4 F#m7:4 Em7:4 Bm:3', 32, .55); canto(s, 'cl', a + 1., .70, 'D4:1 F#4:1 A4:2 G4:1 F#4:2', 32, top=.45)
    fondo(s, ra + .1, A(29), ('B1', 'F#2'), 40); a = A(30); hold(s, ['trem', 'trem'], a, Z(30) - a + .2, ['F#5', 'G5'], 34, ((0, .05), (.85, .75), (1, 0))); a = A(31) - .2; letto(s, a, w.end, 'Gmaj7:4 F#m7:4 Bm:4', 30, .55, ('svla', 'vla')); canto(s, 'svc', a + .5, .78, 'D4:.5 F#4:.5 A4:1 G4:.5 F#4:.5 B3:2', 36, top=.55)
def quattro(s, w, t0): # 207
    A, Z, m = AZ(w, 207); q = .36; sm, sca, ap, vo, ch, le, st, se, sl, sd, ve = [m(x) for x in 'smette scatto apre voce chiude legno strappa sedia scale scende verdi'.split()]
    def valzer(a, b, v): polso(s, a, b, q, VALZER, v, v + 3, 'pizz', (0, 2, 3), 53, 1.); polso(s, a, b, q, VALZER, v + 10, v + 12, 'pizzb', (0,), 29, 3.)
    valzer(.4, sm - .1, 29); canto(s, 'cl', .5, q, TAVOLA, 34, top=.5); canto(s, 'cel', A(4) + .2, q, TAVOLA, 32); canto(s, 'ob', A(5) + .3, .44, 'A4:1 D5:1 C5:2 A4:1 G4:3', 32, top=.45); s.note('pizz', sm, .3, 'F4', 40)
    hold(s, ['vln'], sm + .5, sca - sm - .6, ['A5'], 26, ((0, .02), (.5, .45), (1, .3))); hold(s, ['trem'], A(9), sca - A(9) - .1, ['Bb5'], 24, ((0, .02), (.8, .5), (1, .1)))
    fondo(s, ap, A(16) - .3, ('D2', 'A2'), 32); letto(s, A(13) + .3, Z(15) + .3, 'Dm7:4 Gm7:4 Bbmaj7:4 A7:4', 28, .42, ('svla', 'vla')); s.line('cel', Z(15) + .75, .36, 'E5:1 F5:1 B4:2', 30)
    a, b = vo + .1, Z(19) + .3; letto(s, a, b, 'Am7:4 Fmaj7:4 C/E:3 Dm7:3', 30, .5, ('vla', 'svla')); canto(s, 'svc', a, .80, 'E3:.5 G3:.5 A3:.75 B3:.25 r:.5 D4:.5 B3:.5 A3:1 G3:.5 A3:.5 E3:2', 40, top=.6)
    k = w.k('risata_cena', 1) - .15; valzer(k, Z(22), 21); s.line('cl', k, q, 'C5:1 F5:1 A5:1 G5:2 E5:1 F5:1 D5:1', 24); letto(s, A(23) - .1, ch + 1.3, 'Bbmaj7:4 A7:3', 30, .5, ('svla', 'vla')); a = le + .3; canto(s, 'svc', a, .78, 'A3:1 D4:1 C4:1 F3:2 G3:1', 36, top=.5)
    s.note('pizz', st, .3, 'D3', 62); hold(s, ['trem', 'trem'], st, 1.9, ['A5', 'Bb5'], 34, ((0, .7), (1, 0))); canto(s, 'cl', se + .2, .42, 'C5:1 F5:1 A5:1 G5:2 E5:1 F5:1', 32, top=.5); a, b = A(27) - .1, sl - .3; letto(s, a, b, 'Bbmaj7:4 F/A:4 Gm7:4 Dm:4', 32, .55, ('vla', 'vln2')); s.line('pno', Z(27) + .5, .85, 'F4:1 A4:1 C5:1', 32)
    fondo(s, sl, A(29) - .1, ('D2', 'A2'), 34); letto(s, A(29) - .1, Z(29) + .5, 'G5:4 Em7:3', 30, .45, bass=('vc', 'cb')); canto(s, 'hn', A(29), .58, 'G3:1.5 D4:.5 E4:2 D4:1', 36, top=.5); s.line(['pizz', 'xyl'], sd + .1, .29, FILO, 36)
    [s.note('bells', ve + .32 + .217 * i, 2.4, p, 38) for i, p in enumerate(('F#4', 'G4', 'C5', 'C#5', 'F#5', 'G5'))]; hold(s, ['trem', 'trem', 'choirl'], ve, w.end - ve, ['F#5', 'G5', 'C4'], 40, ((0, .05), (.85, .9), (1, 0))); s.line(['cb', 'tuba'], ve + .2, .60, 'C2:2 Db2:1.5 C2:1.5', 52)
GIU = 'D5:.5 B4:.5 G4:1 A4:.5 B4:.5 F#5:1 r:.5 C#5:.5 B4:.5 G4:1.5'; GWEN = 'F#5:1.5 E5:.5 D5:1 A4:2 B4:.5 C#5:.5 D5:3' # the tune of the threads turned upside down, and the one of somebody who is not there
def cervicale(s, w, t0): # 301: he hangs from the ceiling and so does his tune
    A, Z, m = AZ(w, 301); q = .34; ap, ch, bi, po, pi, a2, ab = [m(x) for x in 'apre chiude bicchiere posa piano apre2 abbraccio'.split()]
    ladri(s, .7, ap - .3, q, 'Dm:4 Bb:4 Gm:4 A7:4', 30, 'pizz', (0, 2, 1, 3, 2, 1), 50, rim='..x...x.'); hold(s, ['trem'], Z(3), ap - Z(3), ['A5'], 26, ((0, .02), (.9, .6), (1, 0))); s.line(['pizz', 'xyl'], ap + .15, .27, GIU, 36); canto(s, 'bsn', A(5) - .2, .36, GIU, 40, -12, .5)
    s.note('pizz', Z(6) + .02, .3, 'G3', 38); a = A(8) + .2; polso(s, a, Z(10), q, VALZER, 26, 29, 'pizz', (0, 2, 3), 53, 1.); polso(s, a, Z(10), q, VALZER, 36, 38, 'pizzb', (0,), 29, 3.); Z(10) > a + 1 and canto(s, 'cl', a, q, TAVOLA, 32, top=.5)
    a, b = A(11) - .5, Z(13) + .2; polso(s, a, b, .42, 'Em7:4 Cmaj7:4 Am7:4 B7:4', 30, 36, 'mar', (0, 2, 3, 2), 52); fondo(s, a, b, ('E2', 'B2'), 32); s.beat(a, .42, max(1, int((b - a) / (4 * .42))), .25, rim='x...x...x...x...')
    a, b = A(14) - .2, A(19) - .1; letto(s, a, b, 'Am7:4 Fmaj7:4 Dm7:4 E7:3', 31, .5, ('svla', 'vla')); canto(s, 'ob', a + .8, .62, 'E4:1 A4:1 G4:1 E4:2 F4:1 D4:2', 30, top=.45); hold(s, ['trem'], Z(19) + .1, A(20) - Z(19) - .15, ['E5', 'F5'], 28, ((0, .04), (.9, .7), (1, 0)))
    s.line(['cel', 'pizz'], Z(20) + .05, .24, FILO[:23], 36); [s.note('pizz', Z(k) + .04, .25, n, 40) for k, n in ((21, 'A3'), (22, 'D4'), (23, 'G3'))]; ladri(s, A(24), bi - .1, .30, 'D:4 G:4 A7:4', 28, 'pizz', (0, 2, 1, 2), 54); s.run('cel', bi, bi + .5, [86, 83, 79, 74, 71, 67], 40, 30); s.note('bells', po, 1.8, 'D5', 34)
    letto(s, A(26) - .2, pi + .8, 'D:3 Bm7:3 Gmaj7:3 A:2', 30, .5, ('svla', 'vla')); canto(s, 'cl', A(26), .48, FILO, 32, -12, .5); hold(s, ['trem', 'cb'], A(28) - .3, a2 - A(28), ['D5', 'D2'], 30, ((0, .04), (.8, .7), (1, .05)))
    # the third is slower: the same tune, twice as long, an octave and a half down
    a, b = a2 + .4, Z(32) + .3; letto(s, a, b, 'Gmaj7:4 D/F#:4 Em7:4 Bm7:4 Gmaj7:3 A:2', 32, .6, ('svla', 'vla')); canto(s, 'svc', a + .3, .74, FILO, 40, -24, .6); canto(s, 'cel', A(32) + .2, .5, 'F#5:1 A5:1 D5:2', 28)
    colpo(s, ab, 'D', 58, .5, 38); letto(s, ab - .5, A(35) - .1, 'G:2 A:2 D:3', 46, .85, ('vln2', 'vla', 'vln')); canto(s, ['hn', 'vln'], ab, .40, FILO, 50, top=.85); s.line(['pizz', 'xyl'], A(35), .22, 'D5:1 F#5:1 A5:1', 38); s.note('pizzb', Z(36), .3, 'D2', 46)
    ladri(s, A(37) + .1, Z(39), .32, 'G:4 D:4 Em7:4 A7:4', 27, 'pizz', (0, 2, 3, 2), 55); canto(s, 'cel', A(37) + .4, .40, 'D5:1 G5:1 B5:1 A5:2 F#5:1 D5:2', 28); a = A(40) - .3; letto(s, a, A(43) - .1, 'Bm7:3 Gmaj7:4 Em9:4 F#7:2'.replace('Em9', 'Em7'), 30, .55, ('svla', 'svln')); canto(s, 'svc', a + .8, .78, 'B3:1 D4:1 F#4:2 E4:1 C#4:2', 34, top=.5)
    s.note('pno', Z(44) + .12, 2.2, 'F#5', 40); hold(s, ['svln', 'svla', 'vc'], Z(44) + .1, w.end - Z(44) - .1, ['B5', 'D4', 'G2'], 34, ((0, .2), (.4, .7), (1, 0)))
def serratura(s, w, t0): # 302: a kitchen in the dark. Where they tell the thing itself, nobody plays
    A, Z, m = AZ(w, 302); q = .5; sca, fer, mat_, sme, sia, ape = [m(x) for x in 'scatto ferma mattoni smette siamo apre'.split()]
    polso(s, .4, Z(4) + .1, q, 'Dm:4 Bb:4 Gm:4 A7:4', 26, 32, 'mar', (0, 2, 1, 2), 45); fondo(s, .3, Z(4), ('D2', 'A2'), 32); s.beat(.4, q, int((Z(4) - .4) / (4 * q)), .25, rim='x.......x.......'); s.note('pizzb', Z(4) + .08, .3, 'D2', 44); s.line('pno', A(5) + .2, .55, 'A4:1 F4:1 r:1 D4:2', 30)
    a, b = A(8) - .4, Z(12) + .2; letto(s, a, b, 'Dm7:4 Bbmaj7:4 Gm7:4 Am7:4', 28, .5, ('svla', 'vla')); canto(s, 'cl', A(11) + .1, .52, 'C4:1 F4:1 A4:1 G4:2 E4:1 F4:1 D4:2', 30, top=.45); s.note('pizz', Z(15) + .06, .3, 'A3', 34)
    # the clock tower
    a, b = A(16) + .3, A(17) - .2; letto(s, a, b, 'Bm7:4 Gmaj7:4 D/F#:4 Em7:4', 28, .5, ('svla', 'vla')); canto(s, 'svc', a + 1.2, .84, 'F#3:1 B3:1 D4:2 C#4:1 A3:1 B3:3', 32, top=.5); s.note('cel', Z(17) + .10, 2.4, 'F#5', 30); a, b = A(18), Z(19) - .4; letto(s, a, b, 'D:4 A/C#:4 Bm7:4 F#m7:3 Gmaj7:4 D/F#:4 Em7:4 A:3', 30, .6, ('vla', 'vln2')); canto(s, 'fl', a + .9, .86, GWEN, 34, top=.5); canto(s, 'svla', A(19) + .6, .80, GWEN, 32, -12, .5)
    a, b = A(21) - .2, Z(22) + .7; letto(s, a, b, 'Gmaj7:4 F#m7:4 Em7:4 D:4', 31, .6, ('svla', 'vla', 'svln')); canto(s, 'svln', A(21) + .4, .94, GWEN, 34, top=.6); s.line('harp', Z(22) + .1, .4, 'D5:1 A4:1 F#4:2', 28)
    a, b = A(23) - .1, Z(27) + .2; polso(s, a, b, .58, 'Em7:4 Cmaj7:4 Am7:4 B7:4', 25, 31, 'pno', (0, 2, 3, 4, 3, 2), 50); fondo(s, a, b, ('E2', 'B2'), 31); s.line('cel', A(25) + .2, .58, CONTI, 26); a, b = A(28), A(30) - .2; letto(s, a, b, 'Am7:4 Fmaj7:4 E7:3', 29, .5, ('svla', 'vla')); s.note('pizz', A(30) - .05, .3, 'E3', 36)
    # a chair falls
    colpo(s, sca, 'Dm', 62, .25, 38); hold(s, ['trem', 'trem', 'vc'], sca + .3, Z(31) - sca - .35, ['D5', 'Eb5', 'D2'], 34, ((0, .15), (.55, .45), (.97, 1.), (1, 0))); s.line(['cb', 'bsn'], sca + .5, .56, 'D2:2 F2:1 E2:1 D2:2 G2:2 F2:1 E2:1 Eb2:2 D2:2', 42); polso(s, sca + 1., Z(31) - .1, .28, 'Dm:8 Gm:8 Bb:8 A7:8', 30, 46, 'spic', (0, 1, 0, 2), 50)
    a, b = A(34) - .1, Z(36) + .2; letto(s, a, b, 'Gm7:4 Dm/F:4 Bbmaj7:4 A7:4', 29, .5, ('svla', 'vla')); canto(s, 'svc', a + .5, .80, 'D4:1 Bb3:1 A3:2 G3:1 A3:2', 32, top=.5); hold(s, ['svln'], fer, A(40) - fer + .4, ['A5'], 24, ((0, .02), (.3, .45), (1, .02)))
    # what he never told her: one hand on the piano, and then not even that
    s.line('pno', A(42) + 1.1, .98, 'D4:1 F4:1 A4:2 G4:1.5 E4:.5 F4:2', 26); s.note('pno', Z(44) + .5, 3., 'D4', 24); a, b = A(47) + .2, Z(51); letto(s, a, b, 'F:4 C/E:4 Dm7:4 Bbmaj7:4 Gm7:4 C:3', 29, .55, ('svla', 'vla')); canto(s, 'cl', A(48) - .1, .60, TAVOLA, 28, -12, .5); a, b = A(52), Z(53) + .8; letto(s, a, b, 'Bbmaj7:4 F/A:4 Gm7:4 A7:2', 32, .6, ('vla', 'vln2')); canto(s, 'svla', a + .6, .82, 'F4:1 G4:1 A4:2 G4:1 D4:2', 34, top=.55)
    hold(s, ['trem', 'trem'], mat_, A(55) - mat_ - .1, ['F#5', 'G5'], 27, ((0, .03), (.8, .6), (1, 0))); fondo(s, mat_, A(55), ('C2', 'G2'), 32)
    a, b = A(55) - .1, sme; letto(s, a, b, 'Bbmaj7:4 C:4 Am7:4 Dm:4 Gm7:4 C:4', 38, .95, ('vla', 'vln2', 'svla', 'vln')); canto(s, ['vln', 'hn'], a + .5, .80, TAVOLA, 46, top=.9); s.line('harp', a + .3, .40, 'F4:1 A4:1 C5:1 F5:1 E5:1 C5:1 G4:1 E4:1 D4:1 F4:1 A4:1 D5:1', 28)
    # still here
    a = A(59) + .3; polso(s, a, A(60) - .9, .40, VALZER, 24, 27, 'pizz', (0, 2, 3), 53, 1.); polso(s, a, A(60) - .9, .40, VALZER, 33, 35, 'pizzb', (0,), 29, 3.); canto(s, 'cl', a, .40, TAVOLA, 31, top=.5); a, b = A(61), Z(63) + .3; letto(s, a, b, 'Dm:4 Bbmaj7:4 F:3', 28, .5, ('svla', 'vla')); canto(s, 'hn', a + .7, .62, 'A3:1 D4:1.5 C4:.5 A3:2', 32, top=.45)
    a, b = A(65), Z(67) + .4; letto(s, a, b, 'Gm7:4 C7:4 Fmaj7:4', 29, .5, ('svla', 'vla')); canto(s, 'ob', a + .6, .56, 'D5:1 C5:1 A4:2 Bb4:1 G4:2', 29, top=.45); a, b = A(68), Z(71) + .2; letto(s, a, b, 'Dm7:4 Bbmaj7:4 F/A:3', 28, .5, ('svla', 'vla')); s.line('cel', Z(71) + .15, .42, 'C5:1 F5:1 A5:2', 28); a, b = A(72), Z(74) + .3; letto(s, a, b, 'Bbmaj7:4 F/A:4 Gm7:3 C:3 F:3', 32, .65, ('vla', 'vln2', 'svla')); canto(s, 'cl', a + .3, .46, TAVOLA, 33, top=.55)
    hold(s, ['trem', 'trem', 'cb'], sia - .6, w.end - sia + .6, ['F#5', 'G5', 'C2'], 38, ((0, .05), (.55, .55), (.96, 1.), (1, 0))); s.line(['tb', 'tuba'], Z(75) + .2, .5, 'C2:2 Db2:2', 40); colpo(s, ape + .15, 'C', 66, .3, 36)
def piudiuno(s, w, t0): # 303: a window comes in, a hand that is not his own, and a tune that is at last sung by three
    A, Z, m = AZ(w, 303); q = .33; ve, te, ti, pr, sco, sce, fe, re, ro, scr, ri, ca, vi, vu, ul = [m(x) for x in 'vetro tetto tira presa scoppio scende ferma rete rosso scritta riga casa vicolo vuota ultima'.split()]
    hold(s, ['trem', 'cb'], .3, A(2) - .2, ['A5', 'D2'], 28, ((0, .05), (.8, .6), (1, 0))); [s.note(i, Z(k) + .03, .3, n, 42) for k, n in ((2, 'D4'), (3, 'F4'), (4, 'A4')) for i in ('pizz', 'xyl')]; s.note('pizzb', Z(5) + .04, .5, 'D2', 50)
    colpo(s, ve, 'Dm', 80, .3, 40, True); zuffa(s, ve + .45, A(6) - .1, .30, 'Dm:4 Bb:4 Gm:4 A7:4', 46, 'D2:3 F2:1 G2:2 A2:2', 47); s.line(['pizz', 'xyl'], Z(6) + .02, .15, 'A5:1 F5:1 D5:1', 40); s.line(['pizz', 'xyl'], Z(7) + .02, .14, 'D5:1 F5:1 A5:1', 40); colpo(s, Z(8) + .02, 'A7', 58, .2, 40)
    polso(s, te, A(12) - .3, q, 'Bm:4 G:4 Em:4 F#7:4', 34, 44, ('spic', 'spicl'), (0, 2, 3, 2), 50); canto(s, 'hn', A(9), q * 1.12, FILO, 50, -12, .8); fondo(s, A(12) - .4, Z(12), ('B1', 'F#2'), 38); hold(s, ['trem'], A(12), Z(12) - A(12), ['F#5'], 26, ((0, .05), (.9, .6), (1, 0)))
    ladri(s, A(13) - .05, Z(15) + .2, .37, 'Bm:4 G:4 D:4 A:4', 27, 'pizz', (0, 2, 1, 2), 54)
    hold(s, ['trem', 'trem', 'cb'], ti - 2.5, 2.5, ['B4', 'C5', 'B1'], 36, ((0, .04), (.7, .5), (1, 1))); s.note('rev', pr - 1.0, .98, 60, 50); salita(s, pr, sco - .03, ('D5', 'F#5', 'B5'), 62, 38); colpo(s, sco, 'G', 108, .6, 31, True, True); hold(s, ['hn', 'vln', 'vln2'], sco, 1.8, ['D4', 'B5', 'G5'], 74, ((0, 1), (.4, .7), (1, 0)))
    def aria(a, b, ch, v): polso(s, a, b, q, ch, v, v + 10, ('spic', 'spicl'), (0, 2, 3, 2), 50); s.beat(a, q, max(1, int((b - a) / (4 * q) + .3)), .25, taiko='X..x..x.X..x..x.', hat='x.x.x.x.x.x.x.x.')
    a = sco + 1.6; aria(a, A(17) - .3, 'D:4 A/C#:4 Bm:4 G:4', 48); canto(s, ['vln', 'hn'], a + .05, q, FILO, 60, top=.85); s.note('pizz', Z(17) + .1, .3, 'F#4', 40); s.note('pizz', Z(18) + .04, .3, 'D4', 42)
    # the one who stops things
    s.line(['tb', 'tuba', 'cb'], Z(18) + .15, .62, 'D2:2 E2:1 F#2:2 A2:2', 50); canto(s, 'svc', A(19) - .3, .62, FILO, 38, -24, .6); salita(s, sce, fe - .12, ('E5', 'F5'), 56, 40); hold(s, ['svln'], fe, Z(21) - fe, ['B5'], 24, ((0, .4), (.7, .3), (1, 0)))
    a, b = A(22) - .2, Z(23) + .5; letto(s, a, b, 'Em7:4 Gmaj7:4 F#m7:4 Bm:4', 30, .55, ('svla', 'vla')); s.line('cel', a + 1.6, .74, 'F#5:1 D5:1 C#5:2 B4:3', 26); hold(s, ['trem', 'cb'], Z(23) + .1, A(24) - Z(23), ['C5', 'B1'], 30, ((0, .05), (.9, .8), (1, 0)))
    zuffa(s, A(24), ro - .1, .31, 'Bm:4 G:4 Em:4 F#7:4', 48, 'B1:3 D2:1 E2:2 F#2:2', 47); [colpo(s, t, c, 60, .15, 40) for t, c in ((ro, 'D'),)]
    # red
    a = ro + .3; aria(a, A(29) - .2, 'D:4 A/C#:4 Bm:4 G:4 D/F#:4 G:4 A:4', 46); canto(s, ['tp', 'hn', 'vln'], a + q, q, FILO, 56, top=.9); canto(s, ['vln', 'fl'], ri, q, FILO, 54, 12, .8); colpo(s, A(29) - .15, 'D', 70, .4, 40)
    canto(s, 'cl', Z(30), .34, GIU, 32, top=.5); letto(s, A(29), Z(31) + .3, 'Gmaj7:4 D/F#:4 Em7:4', 28, .5, ('svla', 'vla')); a, b = A(32) - .1, ca - .3; polso(s, a, b, .42, 'Em7:4 Cmaj7:4 Am7:4 B7:4', 25, 32, 'pno', (0, 2, 3, 4, 3, 2), 52); s.line('cel', a + .4, .42, CONTI, 27)
    salita(s, ca, ca + .85, ('E5', 'G5', 'B5'), 56, 40); aria(ca + .85, A(34) - .25, 'C:4 D:4', 46); s.line(['pizz', 'xyl'], Z(34) + .03, .2, 'B4:1 G4:1', 36); hold(s, ['trem', 'trem', 'cb'], Z(34) + .1, vi - Z(34) - .1, ['F#5', 'G5', 'B1'], 30, ((0, .1), (.8, .6), (1, 0)))
    # oranges
    a, b = vi, Z(39) + .8; letto(s, a, b, 'Gmaj7:4 D/F#:4 Em7:4 Bm7:4', 28, .5, ('svla', 'vla')); canto(s, 'cel', vi + .3, .52, FILO, 28); canto(s, 'cl', Z(39), .50, TAVOLA, 31, top=.5); a = A(43) - .1; polso(s, a, Z(43), .40, VALZER, 26, 29, 'pizz', (0, 2, 3), 53, 1.); polso(s, a, Z(43), .40, VALZER, 34, 36, 'pizzb', (0,), 29, 3.)
    a, b = A(45) - .2, m('tram') - .1; letto(s, a, b, 'F:4 C/E:4 Dm7:4 Bbmaj7:4 Gm7:4 C:3', 32, .8, ('svla', 'vla', 'vln2')); canto(s, 'ob', A(45) + .6, .66, TAVOLA, 30, top=.5); canto(s, ['svln', 'svc'], Z(47), .70, TAVOLA, 40, top=.75)
    a = m('tram'); letto(s, a, vu + .3, 'Gmaj7:4 D/F#:4 Em7:4 A:3', 30, .6, ('svla', 'vla')); canto(s, 'svc', a + .3, .74, FILO, 36, -24, .6)
    hold(s, ['trem', 'cb'], vu + .2, w.end - vu, ['F#5', 'B1'], 26, ((0, .03), (.6, .4), (.93, .7), (1, 0))); s.line('mbox', vu + .5, .66, 'A4:1 D5:1 C5:2 A4:1', 26); s.line('mbox', ul + .3, .8, 'A4:1 D5:1 C5:2', 24); s.note('pizzb', Z(49) + .15, .6, 'B1', 44)
LEZ = 'G4:1 B4:1 D5:1 E5:2 D5:1 C5:1 B4:1 G4:1 A4:3 G4:1 A4:1 B4:1 D5:2 B4:1 A4:1 F#4:1 A4:1 G4:3' # something eleven children can learn
def lato_pari(s, w, t0): # 307: a man who shouts addresses, and what one hears when he stops
    A, Z, m = AZ(w, 307); ma, ch, ca, mo = [m(x) for x in 'matita chiude canta monte'.split()]
    letto(s, .3, A(5) - .1, 'G:4 Em7:4 Cmaj7:4 Am7:4', 27, .5, ('svla', 'vla')); s.line('cel', .5, .46, 'G4:1 B4:1 D5:1', 26); s.line('cel', Z(1) + .1, .40, 'E5:2 D5:1 C5:1', 26); s.line('cel', Z(3) + .02, .42, 'B4:1 G4:1 A4:3', 25)
    hold(s, ['svln'], A(5) - .2, Z(7) - A(5) + .4, ['E5'], 25, ((0, .04), (.5, .5), (1, 0))); hold(s, ['cb', 'vc'], A(7) + .4, 2.6, ['E2'], 27, ((0, 0), (.8, .6), (1, 0)))
    # what is under there: it goes in, it goes out
    for a, b in [(w.k('monte_dentro', i), w.k('monte_fuori', i)) for i in (0, 1)]: hold(s, ['cb', 'cb'], a, 3.5, ['E1', 'B1'], 34, ((0, .02), (.82, .9), (1, .1))); hold(s, ['cb', 'org'], b, 4.0, ['D1'], 28, ((0, .5), (.25, .6), (1, 0)))
    hold(s, ['trem'], A(8) - .4, Z(9) - A(8) + .5, ['E4'], 23, ((0, .02), (.6, .5), (1, 0)))
    # louder, and then nothing comes
    q = .40; canto(s, 'pno', A(10) + .05, q, 'G4:1 B4:1 D5:1 E5:2 D5:1 C5:1 B4:1 G4:1', 31, top=.6); letto(s, A(10), A(10) + 4.6, 'G:3 Em7:3', 27, .5, ('svla', 'vla')); b = A(10) + .60 * (Z(10) - A(10)); s.line('pno', b, .62, 'A4:1 A4:1', 28); s.note('pno', Z(10) + .12, 1.2, 'F#4', 26)
    letto(s, A(11) - .1, ch + 1.0, 'G:3 Em7:3 Cmaj7:4 D:2 G:3', 29, .6, ('svla', 'vla', 'svc')); s.line('pno', A(11) + .1, .34, 'F#4:1 A4:1 G4:3', 30); s.line('cel', Z(13) + .25, .5, 'D5:1 B4:1 A4:1 G4:2', 26); s.line('pno', Z(15) + .15, .46, 'F#4:1 A4:1 G4:3', 27)
    # somebody sings, very far
    canto(s, 'ooh', ca + .35, .62, NINNA, 25, top=.55); letto(s, ca + .3, mo + 1.6, 'Am:4 F:4 C/E:4 Em:4', 22, .4, ('svla',)); hold(s, ['trem', 'vla'], mo + 1.2, 6.2, ['E4', 'B3'], 24, ((0, .02), (.35, .5), (.7, .35), (1, 0)))

def cornice(s, w, t0): # 304: two tunes that begin and end on the same note
    A, Z, m = AZ(w, 304); po, ve, tac, so, on, ri = [m(x) for x in 'porta vetro tac sopra onde rimette'.split()]; EFE = 'E3:2 F3:1.5 E3:2.5'
    # outside: a cello, and water
    hold(s, ['cb', 'cb'], .2, po - .1, ['E1', 'B1'], 27, ((0, .05), (.5, .7), (1, .1))); s.line('vc', .7, .60, EFE, 35); hold(s, ['svln'], po - .8, 3.6, ['E5'], 22, ((0, .02), (.5, .5), (1, 0)))
    # what has been left on the table
    s.line('cel', po + 2.55, .52, 'C5:1.5 B4:.5 A4:1 G4:1.5 A4:.5 E4:2', 28); letto(s, po + 2.5, ve - .2, 'Am:3 Fmaj7:3 Em:3', 23, .5, ('svla', 'svc'))
    # the photograph: one on top of the other
    s.line('pno', ve + .35, .60, 'E4:.5 G4:.5 A4:.75 B4:.25 r:.5 D5:.5 B4:.5 A4:.5 r:.25 G4:.25 A4:.5 E4:1.6', 35); s.line('vc', ve + .35, .60, 'E3:2 F3:1.5 E3:3.2', 33); hold(s, ['svla', 'svln'], ve + .8, Z(1) - ve + .3, ['B3', 'E5'], 21, ((0, .02), (.4, .5), (.8, .4), (1, 0)))
    c = A(1) + .50 * (Z(1) - A(1)); s.note('pno', c, 2.2, 'E4', 30); s.note('vc', c, 2.4, 'E3', 30); s.line('vc', A(2) - .05, .55, 'F3:1.5 E3:2.5', 30)
    s.note('pno', tac + .40, 1.9, 'B4', 27); s.note('cel', tac + .40, 1.6, 'E5', 22)
    # upstairs somebody is awake
    hold(s, ['trem'], so - .1, A(4) - so + .2, ['E5'], 20, ((0, .02), (.6, .6), (1, 0))); s.line('cel', Z(3) + .10, .46, 'C5:1.5 B4:.5 A4:1', 25); letto(s, A(4) - .1, on + .3, 'Fmaj7:3 Em:3', 23, .5, ('svla', 'svc')); s.line('cel', Z(5) + .02, .46, 'C5:1.5 B4:.5', 24)
    # he always has an answer
    hold(s, ['cb', 'vc'], on + .1, A(6) - on - .15, ['E1', 'B2'], 28, ((0, .02), (.7, .8), (1, 0))); s.line('pno', on + 1.0, .74, 'E4:.5 G4:.5 A4:1', 28); s.line('vc', Z(6) + .10, .50, EFE, 32); hold(s, ['cb'], Z(6) + .1, 3.2, ['E1'], 26, ((0, .4), (.4, .6), (1, 0)))
    # two bare feet, and everything as it was
    t = Z(6) + 1.35; s.line('cel', t, .50, 'C5:1.5 B4:.5 A4:1 G4:1.5 A4:.5 E4:1 F4:1.5 G4:.5 A4:1', 29); letto(s, t, w.end - .4, 'Am:3 Em:3 Fmaj7:3 G:3 Am:4', 25, .5, ('svla', 'svc')); s.line('pno', ri + .55, .56, 'B4:.5 A4:.5 r:.25 G4:.25 A4:.5 E4:2.5', 32); s.note('vc', ri + .55 + 2. * .56, 2.6, 'E3', 30)

def lezione(s, w, t0): # 305: half a school, and a street by heart
    A, Z, m = AZ(w, 305); ba, scu, ca, co, cl_, ri, fe, ar, sp, fi, iv, so, bn, nu = [m(x) for x in 'batte scuola campana corrono classe ridono ferma arrivano spezza fiume intervallo sole banchi numeri'.split()]
    polso(s, .4, A(4) + .2, .5, 'Em:4 C:4 Am:4 B7:4', 25, 30, 'mar', (0, 2, 1, 2), 47); fondo(s, .3, A(4), ('E2', 'B2'), 31); a, b = A(4) + .3, ba - .1; letto(s, a, b, 'Em7:4 Cmaj7:4 G/B:4 Am7:4', 29, .5, ('svla', 'vla')); canto(s, 'svc', a + .6, .82, FILO, 32, -24, .5); s.line('bells', ba, .40, 'E4:1 B4:1', 30)
    # half a school
    letto(s, scu - .1, A(5) - .2, 'Gmaj7:3 D/F#:3 Em7:3 Cmaj7:3', 37, .8, ('svla', 'vla', 'svln')); canto(s, 'ob', scu + .3, .56, LEZ, 34, top=.6); s.line('harp', scu, .28, 'G3:1 D4:1 G4:1 B4:1 D5:1 G5:1', 30); hold(s, ['trem'], A(5) - .1, ca - A(5) - .2, ['B5'], 24, ((0, .04), (.6, .5), (1, .02))); s.note('pno', Z(6) + .1, 2., 'E4', 28)
    q = .26; a = ca + .5; ladri(s, a, cl_ - .05, q, 'G:3 C:3 G/B:3 D7:3', 32, 'pizz', (0, 2, 3), 55); s.line(['xyl', 'pizz'], a, q, LEZ[:59], 33); canto(s, 'pno', cl_ + .1, .46, LEZ, 32, top=.6); letto(s, cl_, A(9) - .1, 'G:3 Em7:3 C:3 D:3', 28, .5, ('svla', 'vla'))
    # the register
    a, b = Z(9) + .05, Z(12) + .1; letto(s, a, b, 'Em7:4 Cmaj7:4 G:4 D:3', 28, .5, ('svla', 'vla')); s.line('cel', Z(11) + .02, .30, 'B5:1 D6:1', 28); s.line('pno', Z(12) + .1, .38, 'D4:1 G4:1 B4:2', 28)
    # by heart
    q = .33; W = 'G:3 D/F#:3 Em:3 C:3 G/B:3 Am7:3 D7:3 G:3'; a, b = A(13) + .3, ri - .05; polso(s, a, b, q, W, 25, 28, 'pizz', (0, 2, 3), 55, 1.); polso(s, a, b, q, W, 35, 37, 'pizzb', (0,), 31, 3.); canto(s, 'cl', a, q, LEZ, 31, top=.5); canto(s, 'fl', A(17), q, LEZ, 29, 12, .5); s.run('xyl', ri, ri + .5, [79, 83, 86, 91, 86, 83, 79], 34, 28); s.beat(ri + .5, q, 1, .25, rim='x.x.x...')
    hold(s, ['svln', 'svla'], fe, A(23) - fe - .3, ['D6', 'B4'], 27, ((0, .04), (.2, .5), (.8, .5), (1, .02))); s.note('pno', Z(22) + .08, 2.4, 'G4', 32)
    # at the window
    a, b = A(23) - .8, ar + .1; letto(s, a, b, 'Em:4 Cmaj7:4 Am7:4', 27, .5, ('ooh', 'svla')); canto(s, 'ooh', a + 1.0, .70, 'B4:2 E5:1 D5:1 B4:3', 26, top=.4)
    hold(s, ['trem', 'trem', 'cb'], ar + .1, sp - ar - .12, ['E5', 'F5', 'E2'], 32, ((0, .04), (.9, 1.), (1, 0))); s.note('pizz', sp, .2, 'B5', 46); s.note('pno', sp + 1.5, 3., 'E3', 26)
    # and he finishes the street
    a, b = A(24) - .1, Z(24) + .5; letto(s, a, b, 'Em7:3 Cmaj7:3 G/B:3 Am7:3 D:3 G:2', 34, .85, ('svla', 'vla', 'vln2')); canto(s, 'svc', a + .3, .50, LEZ, 36, -12, .7); [s.run('harp', fi + .7 * k, fi + .7 * k + .55, [67, 71, 74, 79, 83, 86, 91][::1 - 2 * (k % 2)], 26, 34) for k in range(3)]
    a, b = A(25) - .1, Z(25) + .6; letto(s, a, b, 'Cmaj7:3 G/B:3 Am7:3 D:2', 34, .7, ('svla', 'vla')); canto(s, 'hn', A(25) + 1.1, .48, 'G3:1 B3:1 D4:1 E4:2 D4:1', 34, top=.6)
    q = .42; a, b = Z(25) + .7, A(26) - .1; polso(s, a, b, q, 'G:4 Em7:4 C:4 D7:4', 26, 28, 'pizz', (0, 2, 1, 2), 48); canto(s, 'bsn', a, q, LEZ, 34, -12, .5); s.line('cel', Z(26) + .1, .30, 'D5:1 G5:1 B5:2', 28); a = A(27) - .1; letto(s, a, iv - .1, 'G:3 D/F#:3 Em7:3 C:3', 30, .6, ('svla', 'vla')); canto(s, 'pno', a, .44, LEZ, 34, top=.7)
    # at playtime they stand still
    ladri(s, iv, iv + 1.7, .26, 'G:3 C:3 D7:3', 30, 'pizz', (0, 2, 3), 55); hold(s, ['trem'], iv + 1.7, A(28) - iv - 1.7, ['F#5'], 25, ((0, .04), (.7, .5), (1, .02))); a, b = Z(29) + .1, Z(30) + .1; letto(s, a, b, 'Am7:4 Fmaj7:4 C:4', 34, .7, ('svla', 'vla')); canto(s, 'hn', a, .50, 'E3:1 A3:1 C4:1 B3:2', 34, top=.6)
    a, b = A(31), Z(32) + .1; letto(s, a, b, 'Am:4 Fmaj7:4 Dm7:4 E7:4', 29, .5, ('svla', 'vla')); fondo(s, a, b, ('A1', 'E2'), 32); a, b = A(33), so - .3; polso(s, a, b, .5, 'Am:4 F:4 Dm:4 E7:4', 26, 36, 'mar', (0, 2, 1, 2), 45); fondo(s, a, b, ('A1', 'E2'), 34); s.line('bsn', a + 2.6, .62, 'A2:1 C3:1 B2:1 F2:2 E2:2', 34); hold(s, ['trem'], Z(33) - 2.6, so - Z(33) + 2.4, ['E5', 'F5'], 27, ((0, .04), (.9, .9), (1, 0)))
    hold(s, ['svln', 'svla', 'cel'], so, bn - so + .5, ['B5', 'F5', 'B5'], 33, ((0, .2), (.4, .8), (1, 0)))
    # they were tired
    a, b = bn + .4, A(36) - .5; polso(s, a, b, .56, 'Em:4 Cmaj7:4 Am7:4 B7:4', 24, 28, 'pno', (0, 2, 3, 2), 52); canto(s, 'svc', A(35) + .2, .80, 'B3:1 G3:1 E3:2 F#3:1 B2:2', 32, top=.5); hold(s, ['trem', 'cb'], Z(35), A(36) - Z(35) + .1, ['B4', 'E2'], 34, ((0, .03), (.95, 1.), (1, 0)))
    a, b = A(36) + .1, Z(38) + .05; colpo(s, a, 'Em', 48, .3, 40); polso(s, a + .3, b, .27, 'Em:8 C:8 Am:8 B7:8', 30, 46, 'spic', (0, 0, 2, 0), 52); polso(s, a + .3, b, .54, 'Em:4 C:4 Am:4 B7:4', 32, 44, 'spicl', (0,), 33, 2.); canto(s, ['hn', 'vla'], A(38) + .2, .54, FILO, 40, -12, .9)
    s.note('pno', Z(39) + .15, 3., 'G3', 30); a, b = Z(40) + .1, nu; letto(s, a, b, 'Em7:3 Cmaj7:3 G/B:3', 28, .5, ('svla', 'vla')); canto(s, 'pno', A(41) + .1, .62, LEZ, 30, top=.5)
    s.line('cel', nu + .3, .95, 'G4:1 B4:1 D5:2', 34); hold(s, ['svla', 'svln', 'vc'], nu, w.end - nu, ['B4', 'D5', 'G2'], 32, ((0, .1), (.5, .8), (1, 0)))
SOR = 'E5:1 G5:1 F#5:1 E5:1 B4:2 C5:1 E5:1 D5:1 C5:1 A4:2 B4:1 D5:1 C5:1 B4:1 G4:1 A4:1 B4:3' # two sisters: each a bar behind the other
def aritmetica(s, w, t0): # 306: half a diner, an egg in two, a machine that counts
    A, Z, m = AZ(w, 306); ta, pr, po, en, bo, cl_, es, ma, pi, via, ch, sm, sp = [m(x) for x in 'taglio prende posa entra bocca clic esce mappa piega via chiude smette spinge'.split()]
    q = .30; ladri(s, .5, pr - .25, q, 'Em:3 C:3 Am:3 B7:3 Em:3 G/B:3 Am:3 B7:3', 27, 'pizz', (0, 2, 1, 3, 2, 1), 52); canto(s, 'cl', .8, q, SOR, 32, -12, .6); canto(s, 'fl', .8 + 6 * q, q, SOR, 28, 0, .5); canto(s, 'bsn', .8 + 22 * q, q, SOR, 31, -24, .6); canto(s, 'cl', .8 + 28 * q, q, ' '.join(SOR.split()[:11]), 29, 0, .5)
    # half an egg, and a look that lasts too long
    s.line('harp', po, .26, 'E4:1 B4:1 E5:1 G5:1', 30); hold(s, ['svln'], pr - .1, A(8) - pr, ['B5'], 21, ((0, .04), (.5, .5), (1, .02))); canto(s, 'svc', po + .5, .60, 'E5:1 G5:1 F#5:1 E5:1 B4:3', 32, -24, .5); letto(s, A(8) - .1, en + .3, 'Cmaj7:3 Am7:3 B7:2', 26, .45, ('svla', 'vla')); s.line('cl', Z(10) + .05, .22, 'G4:1 E4:2', 28)
    # he forgets the end of a step, and so does his tune
    letto(s, en + .4, bo + .1, 'G5:4 Em7:4 Cmaj7:4 Am7:3', 28, .5, ('svla', 'vla')); canto(s, 'hn', en + 1.0, .50, ' '.join(STEVE.split()[:5]), 35, top=.55); s.note('pno', Z(12) + .1, 2.2, 'D4', 27); canto(s, 'svc', A(14) + .55 * (Z(14) - A(14)), .54, 'D5:1 B4:1 G4:1 E4:3', 31, -12, .5)
    # a thing that counts
    fondo(s, bo, cl_, ('E2', 'B2'), 28); q = .205; mb = lambda a, b, ac, v=26, v1=29: polso(s, a, b, q, ac, v, v1, 'mbox', (0, 1, 2, 3), 64, 1.); K = 'Am:4 E/G#:4 G6:4 D/F#:4 Fmaj7:4 C/E:4 Dm7:4 E7:4'
    mb(cl_ + .35, es + .1, K); fondo(s, cl_, es, ('A1', 'E2'), 29); polso(s, A(17), es, q, K, 24, 27, 'pizzb', (0,), 33, 4.); [s.note('bells', Z(k) + .12, .8, n_, 22) for k, n_ in ((17, 'E6'), (19, 'A5'))]
    letto(s, es, ma + .1, 'Fmaj7:3 Dm7:3 E7:2', 27, .5, ('svla', 'vla')); s.run('harp', es + .1, es + 1.7, [57, 60, 64, 65, 69, 72, 76, 77, 81], 24, 30)
    a, b = ma + .1, A(27) - .2; D = Z(23) - A(23); mb(a, b, K, 25, 29); polso(s, a, b, q, K, 25, 29, 'pizzb', (0,), 33, 4.); fondo(s, a, A(25), ('A1', 'E2'), 28); [s.note(i_, A(23) + D * f_, 1.6, n_, 34) for f_, n_ in ((.062, 'E5'), (.215, 'A5'), (.35, 'C6')) for i_ in ('cel', 'harp')]; letto(s, A(25) - .1, A(27) - .3, 'Cmaj7:3 G/B:3 Am7:3', 27, .5, ('svla', 'vla', 'svln'))
    # without: a chord with nothing wrong in it. Three men listen to it
    hold(s, ['ooh', 'svla', 'svln'], A(27) - .1, Z(27) - A(27) + 1.2, ['C4', 'G4', 'D5', 'E5'], 26, ((0, .05), (.4, .6), (1, .02))); [s.note('pno', Z(27) + .55 + .55 * k, 1.8, n_, 29) for k, n_ in enumerate(('F#5', 'D5', 'A4'))]
    # a finger, and where it stops
    a = A(28); D = Z(28) - a; s.line('pizzb', a, .34 * D / 5, 'A3:1 B3:1 C4:1 D4:1 E4:1', 34); s.line('mar', a, .34 * D / 5, 'A4:1 B4:1 C5:1 D5:1 E5:1', 28); s.line('pizzb', a + .40 * D, .32 * D / 4, 'F4:1 G4:1 A4:1 G#4:1', 34); hold(s, ['trem', 'cb'], Z(28) - .2, A(30) - Z(28) + .1, ['G#5', 'E2'], 25, ((0, .04), (.45, .8), (.9, .5), (1, .02)))
    # ten of them
    a = A(31) - .1; mb(a, Z(33) + .2, K, 24, 27); polso(s, a, Z(33), q, K, 25, 28, 'pizzb', (0,), 33, 4.); f = A(31) + .575 * (Z(31) - A(31)); letto(s, f, pi, 'Am:3 F:3 Dm7:3 E7:3', 29, .6, ('svla', 'vla')); s.beat(f, .52, 1, .28, taiko='o...o.'); s.line('hn', A(32), .5, 'A3:1 E3:2', 29)
    # he folds it. For the boys
    a, b = pi + .3, ch - .1; letto(s, a, b, 'Am7:3 F:3 G5:4 Em7:3 C:3 G/B:3', 32, .75, ('svla', 'vla', 'vln2')); canto(s, 'hn', A(34) - .2, .56, STEVE, 40, top=.7)
    mb(Z(36) + .15, ch + .52, K, 22, 22) # and it is shut in the middle of a bar
    letto(s, A(37) - .1, sm, 'Am7:4 Fmaj7:4 Dm7:4 E7:4', 27, .5, ('svla', 'vla')); polso(s, A(37), sm, .30, 'Em:3 C:3 Am:3 B7:3', 23, 25, 'pizz', (0, 2, 1), 52)
    s.note('pno', sm + .15, 3., 'E4', 27); hold(s, ['svln'], sm + .1, A(39) - sm, ['B5'], 21, ((0, .04), (.5, .5), (1, .02))); letto(s, A(39) - .1, Z(40) + .3, 'Em7:4 Cmaj7:4 G/B:3', 27, .5, ('svla', 'vla')); canto(s, 'svc', A(40) + .1, .50, 'B4:1 G4:1 A4:1 E4:3', 32, -12, .5)
    # and you
    hold(s, ['svln', 'svla'], Z(41) + .1, A(42) - Z(41) + .3, ['E5', 'B4'], 23, ((0, .04), (.5, .6), (1, .02))); q = .36; t = A(42) + .15; canto(s, 'svc', t, q * 1.3, 'E5:1 G5:1 F#5:1 E5:1 B4:2', 34, -24, .6); t = sp + .5; letto(s, t - .1, w.end, 'Em7:3 Cmaj7:3 G:2 Em:3', 28, .6, ('svla', 'vla')); canto(s, 'cl', t, q, 'C5:1 E5:1 D5:1 C5:1 A4:2 B4:3', 32, -12, .6); canto(s, 'fl', t + 2 * q, q, 'C5:1 E5:1 D5:1 C5:1 A4:2 B4:3', 28, 0, .5)
AVA = 'D5:1.5 E5:.5 G5:1 B4:1 A4:2 r:.5 B4:.5 D5:1 E5:.5 D5:.5 G4:3' # a school among the stones: it asks, and does not push
def decima(s, w, t0): # 401: a bed nobody slept in, a cry under all thoughts, ten who give something back, and a fog that does not obey
    A, Z, m = AZ(w, 401); q = .62; po, ce, do, sa, ne, sc, ch = [m(x) for x in 'porta cerchio dodici sale nebbia scheggia chiude'.split()]
    letto(s, .3, A(4) - .2, 'G:4 Em7:4 Cadd9:4 D:4', 32); canto(s, 'fl', .9, q, AVA, 44, 0, .6); s.line('harp', .5, q / 2, 'G3:1 D4:1 B4:1 D4:1 E3:1 B3:1 G4:1 B3:1 C3:1 G3:1 E4:1 G3:1 D3:1 A3:1 F#4:1 A3:1', 38); s.note('cel', Z(2) + .1, 1.2, 'B5', 34); canto(s, 'cl', Z(2) + .3, q, 'G4:1 A4:1 B4:2 D5:1 B4:1 A4:3', 38, 0, .5)
    polso(s, A(4) - .35, Z(4) + .4, .34, 'Em:4 C:4', 30, 40, ('spic',), (0, 2, 1, 2), 50); fondo(s, A(5) - .3, Z(8) + .3, ('E2', 'B2'), 34); hold(s, ['trem'], A(6) - .4, Z(8) - A(6) + .8, ['B5'], 24, ((0, .05), (.6, .6), (1, .05))); s.note('glock', A(6) + .5, 1.4, 'E6', 28); s.note('glock', Z(6) + .1, 1.4, 'D#6', 26); s.note('pno', Z(8) + .12, 2., 'E3', 36)
    letto(s, ce, A(11) - .1, 'Em:4 C:4 G:4 D/F#:4 Am:4 B7sus4:4', 36, .6); canto(s, 'hn', ce + .3, .72, 'E4:2 G4:1 B4:1 A4:3 G4:1 F#4:2 D4:2 E4:4', 46, 0, .65); [s.note('timp', ce + .1 + 2.2 * k, .8, 'E2', 34) for k in range(3)]; canto(s, 'ob', A(9) + .2, .66, 'B4:2 D5:1 E5:1 D5:3', 34, 0, .45)
    s.note('cel', Z(11) + .15, 1., 'G5', 32); hold(s, ['vla', 'vln2'], A(12) - .2, max(.6, sa - A(12) + 1.2), ['E4', 'B4'], 32, ((0, .08), (.5, .5), (1, .05)))
    hold(s, ['trem', 'trem', 'cb'], ne - .3, sc - ne + .2, ['B4', 'F5', 'E2'], 34, ((0, .04), (.6, .45), (1, 1))); s.note('rev', sc - 1., .98, 60, 40); polso(s, A(13) - .2, sc - .1, .30, 'Em:4 F:4', 30, 52, ('spicl',), (0, 0, 1, 0), 40); colpo(s, sc + .12, 'Em', 66, .4, 28, False); s.note('glock', sc + .15, 2., 'B6', 34); hold(s, ['cb', 'vc'], sc, 1.8, ['E1', 'E2'], 44, ((0, .8), (1, .1)))
def ragioni(s, w, t0): # 402: two marches one over the other, and then one voice that stops both
    A, Z, m = AZ(w, 402); q = .30; scu, pal, tuo, ti, fi, ali, sas, art, ri, pi, to, la = [m(x) for x in 'scudo palo tuono tiene fili ali sassi artigli rientra pianto tocco lascia'.split()]
    polso(s, .1, scu, q, 'Em:4 F:4', 34, 48, ('spicl',), (0, 0, 1, 0), 40); s.line(['hn'], A(1) - .2, .42, 'E4:2 G4:1 A4:2', 48); s.line(['tb'], A(2) - .1, .42, 'B2:2 C3:1 F#3:2', 46); colpo(s, scu + .9, 'Em', 84, .35, 28, True); hold(s, ['trem', 'cb'], scu + .9, A(3) - scu - .7, ['B4', 'E2'], 34, ((0, .5), (.5, .3), (1, .1)))
    fondo(s, A(3) - .3, Z(4) + .1, ('E2', 'B2'), 40); s.line('hn', A(4) + .2, .5, 'E3:2 F3:2 G3:1 F3:1 B2:3', 42); salita(s, Z(4) - .9, pal + .28, ('E5', 'F5', 'B5'), 52, 40)
    colpo(s, pal + .5, 'Em', 104, .5, 28, True, True); zuffa(s, pal + .6, tuo - .05, q, 'Em:4 F:4 Em:4 G:4 F#7:4 B7:4', 50); s.line(['hn', 'vln'], pal + .7, q, 'B4:1.5 C5:.5 B4:1 F#5:3 E5:2 D#5:1 B4:3', 58); colpo(s, tuo, 'F', 92, .3, 29, True)
    hold(s, ['trem', 'vla'], ti - .1, fi - ti, ['B5', 'F#4'], 32, ((0, .3), (.4, .5), (1, .05))); s.note('pno', ti + .3, 1.4, 'D4', 38); a = fi; polso(s, a, A(9) - 2.6, q, 'D:4 A/C#:4 Bm:4 G:4 Em:4 F#7:4', 44, 60, ('spic', 'spicl'), (0, 2, 3, 2), 50); s.beat(a, q, max(1, int((A(9) - 2.6 - a) / (4 * q) + .3)), .25, taiko='X..x..x.X..x..x.', hat='x.x.x.x.x.x.x.x.'); canto(s, ['vln', 'hn'], a + .05, q, FILO, 60, 0, .85); colpo(s, ali - .75, 'Bm', 82, .3, 35, True); colpo(s, sas + .44, 'F#7', 84, .3, 30, True)
    colpo(s, art + .08, 'Gm', 88, .4, 31, True); hold(s, ['trem', 'cb'], art + .7, A(9) - art - .3, ['D6', 'G1'], 30, ((0, .6), (1, .15))); canto(s, 'vc', A(9) + .2, .74, 'D4:2 Bb3:1 A3:3 r:1 G3:2 Bb3:1 D4:3', 48, 0, .7); letto(s, A(10) - .2, Z(13) + .3, 'Gm:4 Ebmaj7:4 Cm7:4 D:4', 34, .5); canto(s, 'ob', A(12) + .1, .70, 'D5:2 C5:1 Bb4:2 A4:1 G4:3', 38, 0, .5)
    hold(s, ['vln', 'vln2'], A(14) - .7, pi - A(14) + .75, ['D5', 'G5'], 48, ((0, .05), (.9, 1), (1, 0)))
    hold(s, ['choir'], pi + .9, 5.4, ['D4', 'A4'], 30, ((0, .02), (.5, .5), (1, .02))); s.line('cel', pi + 1.4, 1.15, 'A5:1 F5:1 D5:1.5 A5:1 E5:1', 26)
    fondo(s, A(15) - .4, Z(16) + .5, ('D2', 'A2'), 34); s.note('pno', Z(16) + .1, 2., 'D3', 38); letto(s, A(17) - .3, Z(20) + .2, 'Bb:4 F/A:4 Gm7:4 C:4 F:4', 36, .55); hold(s, ['harp'], to + .7, 1., ['C6'], 34, ((0, 1), (1, .5))); s.line('harp', to + .7, .11, 'F4:1 A4:1 C5:1 F5:1 A5:1 C6:1', 42); canto(s, 'hn', to + 1.3, .56, ALI, 54, 5 - 12, .8); canto(s, 'fl', A(19) - .1, .56, 'C5:1 F5:1.5 G5:.5 A5:3', 40, 0, .5)
    s.line('pizz', Z(21) + .1, .3, 'F4:1 A4:1 C5:1', 42); s.note('pizzb', Z(22) + .1, .5, 'F2', 50); s.note('timp', Z(22) + .62, .6, 'F2', 46); canto(s, ['hn'], Z(22) + .5, .5, ALI, 46, 5 - 12, .6)
    letto(s, A(23) - .4, A(26) - .1, 'Dm:4 Bb:4 Gm:4 A7sus4:4 Dm:4', 38, .6); canto(s, 'vc', A(23) + .2, .74, 'A3:2 F3:1 D3:2 E3:1 F3:3 A3:1 G3:3', 46, 0, .65); s.line(['pizz', 'xyl'], Z(26) + .06, .16, 'D5:1 A4:1 F4:1', 42)
    b = A(27) - 1.9; hold(s, ['trem', 'cb'], b, Z(27) + 1.6 - b, ['E5', 'D2'], 34, ((0, .04), (.6, .7), (1, .1))); s.note('glock', Z(27) + .5, 1.6, 'G#5', 32); s.note('timp', Z(27) + .3, 1., 'D2', 44)
def cambio(s, w, t0): # 403: ten seats and one girl; then a god who shortens his step, and a thread of light under a door
    A, Z, m = AZ(w, 403); giu, fi = m('giu'), m('filo')
    letto(s, .3, giu - .3, 'Am:4 F:4 Dm:4 E7:4', 28, .45); s.note('pno', 1.2, 2.4, 'A3', 34); s.note('pno', 3.4, 2.4, 'E4', 30); canto(s, 'cl', 4.2, .7, 'E4:2 F4:1 E4:1 C4:4', 34, 0, .45)
    fondo(s, giu - .2, fi + .4, ('D2', 'A2'), 36); s.beat(giu, .62, max(1, int((fi - giu) / (4 * .62))), .25, timp='x...............'); letto(s, A(1) - .3, Z(4) + .3, 'Dm:4 Bb:4 Gm:4 A7:4', 32, .5); canto(s, 'vc', A(2) - .2, .72, 'D3:2 F3:1 E3:2 D3:1 A2:4', 40, 0, .6)
    hold(s, ['choir'], fi + .6, 4.0, ['A4', 'E5'], 22, ((0, .02), (.6, .5), (1, .02))); s.note('cel', fi + 1.3, 1.6, 'A5', 36); s.note('glock', fi + 2.9, 1.8, 'E6', 24); hold(s, ['vln2', 'vla'], fi + 1.2, 3.2, ['E5', 'B4'], 28, ((0, .03), (.6, .55), (1, 0)))
def dormi(s, w, t0): # 404: a lullaby sung to a mountain; it breaks, something looks, and it starts again
    A, Z, m = AZ(w, 404); sp, oc, da, ca, te = [m(x) for x in 'spezza occhio davanti canta tetti'.split()]; NN = 'A4:2 C5:1 B4:1 A4:2 E4:2 F4:2 E4:1 D4:1 E4:4'
    canto(s, ['choirl'], .8, .575, NN, 40, 12, .7); letto(s, .4, sp - .05, 'Am:4 F:4 Am:4 Em:4', 26, .4, ('vla', 'vln2'), 'cb')
    colpo(s, sp + .1, 'Fm', 92, .5, 29, True); hold(s, ['trem', 'cb'], sp + .2, oc - sp + 1.4, ['B4', 'C5', 'E1'], 38, ((0, .4), (.7, .8), (1, .5))); salita(s, sp + .8, oc + 1.9, ('D5', 'Eb5', 'A5'), 56, 38)
    colpo(s, oc + 2.1, 'Ebm', 108, .8, 27, True, True); hold(s, ['hn', 'tb', 'tuba'], oc + 2.1, da - oc + .4, ['Eb3', 'Bb2', 'Eb2'], 62, ((0, 1), (.4, .7), (1, .1)))
    fondo(s, da - .2, ca + .3, ('Eb1', 'Bb1'), 32); hold(s, ['vln2'], A(1) - .2, Z(2) - A(1) + .4, ['Gb5'], 20, ((0, .05), (.5, .5), (1, .05)))
    canto(s, ['choirl'], ca + .3, .62, NN, 46, 12, .8); canto(s, 'fl', ca + .35, .62, NN, 32, 12, .5); letto(s, ca + .2, te + 3.6, 'Am:4 F:4 Dm:4 Am:4', 28, .45); s.note('cel', te + 1.5, 1.4, 'E6', 28); s.note('cel', te + 2.4, 1.6, 'A5', 24)
def posto(s, w, t0): # 501: the same tank, at table: the thread's tune, slow and low
    letto(s, .3, w.end - .4, 'Bm:4 G:4 D:4 A:4 Em7:4 Gmaj7:4 Bm:4', 28, .55, ('vla', 'vln2')); canto(s, 'cl', 1.4, .82, FILO, 34, -12, .55)
def undici(s, w, t0): # 502: nothing, then a held breath; the thread's tune when the white thread comes out of the wall
    m = w.m; fi = m('filo'); letto(s, 3.4, m('lab') - .3, 'Am:4 F:4 Dm:4 E7:4', 24, .45); letto(s, m('lab') + .4, fi - .3, 'Dm:4 Bb:4 Gm:4 A7:4', 26, .5, ('svla', 'vla'))
    canto(s, 'cl', fi + 1.2, .9, FILO, 34, -12, .55); letto(s, fi + .6, w.end - .5, 'Bm:4 G:4 Em7:4 Bm:4', 26, .45, ('vla', 'vln2'))
def finestra(s, w, t0): # 503: low strings under the god, a swell with the water, then one note
    m = w.m; a, g = m('acqua'), m('giu'); letto(s, .2, a, 'Dm:4 Bb:4 Gm:4', 30, .45); hold(s, ['trem', 'cb'], a, g - a + .8, ['E5', 'D2'], 38, ((0, .06), (.7, .8), (1, .1))); letto(s, g + 1.2, w.end - .4, 'Bm:4 G:4 D:4 A:4 Bm:4', 28, .55, ('vla', 'vln2'))
def festa(s, w, t0): # 602: a celesta for the boy who counts, strings when the sky goes, then a village band in three that plays a little wrong, and stops
    M = w.m; a, sp, b, ch, bi, fb, an, ri = (M(k) for k in ('terrazza', 'spegne', 'banda', 'china', 'bianche', 'fine_banda', 'anelli', 'ritorno'))
    s.line('cel', .8, .52, 'E5:1 G5:1 B5:2 A5:1 G5:1 E5:3 r:1 D5:1 E5:1 B4:3', 28); letto(s, 1.0, a - .2, 'Em:4 Cmaj7:4 Am:4 Em:4', 22, .4, ('vla',), 'vc')
    hold(s, ['trem', 'cb'], sp, b - sp - 1.6, ['B4', 'E2'], 34, ((0, .05), (.75, .7), (1, 0)))
    q = .36; n = max(2, int((fb - b - .3) / (3 * q))); mel = ['D5 F#5 A5', 'B5 A5 F#5', 'G5 E5 B4', 'C#5 E5 A5', 'F#5 A5 D6', 'B5 G5 D5', 'E5 G5 C#5', 'D5 F#5 D5']
    bas = ['D2', 'D2', 'E2', 'A2', 'D2', 'G2', 'A2', 'D2']; acc = [['A3', 'D4'], ['A3', 'F#4'], ['B3', 'E4'], ['G3', 'C#4'], ['A3', 'D4'], ['B3', 'D4'], ['G3', 'C#4'], ['A3', 'D4']]
    g = np.random.default_rng(5)
    for i in range(n):
        k = i % 8 if i < n - 1 else 7; t = b + .15 + i * 3 * q; fade = 1. - .45 * float(np.clip((t - bi) / max(.5, fb - bi), 0, 1))
        s.note('tuba', t, q * .9, pitch(bas[k]), 52 * fade); [s.note('pizz', t + q * j + g.uniform(0, .025), q * .55, pitch(p_), 36 * fade) for j in (1, 2) for p_ in acc[k]]; s.note('taiko', t, .2, 45, 26 * fade)
        for j, p_ in enumerate(mel[k].split()):
            sour = 1 if (i * 3 + j) % 11 == 7 else 0 # the cornet misses, always a little high
            s.note('tp', t + q * j + g.uniform(0, .03), q * (.92 if j < 2 else .8), pitch(p_) + sour - 12 * (i == n - 1 and j == 2), 42 * fade)
            if i % 4 > 1: s.note('cl', t + q * j + .045 + g.uniform(0, .03), q * .85, pitch(p_) - 12 + sour, 30 * fade)
    letto(s, an + 3.4, ri + 1.2, 'Am:4 Em:4', 16, .3, ('vla',), 'vc'); s.line('svc', ri + .6, .8, 'E3:2 G3:1 B3:2 A3:1 E3:4', 36); s.dyn('svc', (ri, .2), (ri + 2, .5), (w.end - .2, 0))
def voto(s, w, t0): # 701: low strings at the board, a clock that nobody winds; on the pier a horn, and the whole fleet under it
    M = w.m; vo, mo, pr = (M(k) for k in ('voce', 'molo', 'prua'))
    letto(s, .4, vo - .1, 'Em:4 C:4 Am:4 B:4', 24, .42, ('vla',), 'vc'); [s.note('pizz', t, .2, pitch('E3'), 26) for t in np.arange(vo, mo - .2, .5)]
    letto(s, mo, pr, 'G:4 Em:4 C:4 D:4', 24, .4, ('vla', 'vln2'), 'vc'); s.line('hn', mo + .6, .75, 'G3:2 B3:1 D4:3 C4:1 A3:4', 32)
    hold(s, ['trem', 'cb', 'vc'], pr, w.end - pr - .1, ['E2', 'B2', 'G4'], 44, ((0, .08), (.65, 1), (1, .05))); s.line('tb', pr + .5, .9, 'E3:2 G3:1 B3:2 A3:1 B3:3', 46)
def resta(s, w, t0): # 703: snow. A drone while one man takes and the other comes on; silence on the finger; the sky opens in the major; hats, and one face that does not laugh
    M = w.m; di, ci, via, fe = (M(k) for k in ('dito', 'cielo', 'via', 'festa')); g = M('graffio')
    hold(s, ['cb', 'vc'], .3, di - .4, ['D2', 'A2'], 34, ((0, .1), (.3, .8), (1, .6))); [s.note('taiko', t, .5, pitch('D2'), 30 + int(14 * min(1, t / di))) for t in np.arange(2.0, g, 1.3)]; s.line('vla', 3.0, .95, 'D4:4 Eb4:4 D4:4 C4:4 D4:6', 30)
    s.note('taiko', di, 2.5, pitch('D2'), 92); hold(s, ['vla'], di + 2.2, ci - di - 2.2, ['A3', 'D4'], 22, ((0, .1), (.5, .8), (1, .2)))
    letto(s, ci, via - .2, 'Bb:4 F:4 Gm:4 Eb:4', 20, .42, ('vla', 'vln2'), 'vc'); s.line('hn', ci + .8, .8, 'F3:2 Bb3:2 D4:4 C4:2 Bb3:4', 40)
    letto(s, fe, fe + 7.5, 'Bb:4 Eb:4 F:4 Bb:4', 104, .42, ('vla', 'vln2'), 'vc'); s.line('tp', fe + .4, .5, 'Bb4:1 D5:1 F5:2 D5:1 F5:3', 42)
    hold(s, ['vc', 'vla'], w.end - 6.2, 6.1, ['D3', 'F3', 'A3'], 30, ((0, .1), (.4, .9), (1, .1))); [s.note('cel', w.end - 4.6 + i * .9, 1.6, pitch(n), 30) for i, n in enumerate(('A5', 'F5', 'E5', 'D5'))]
def mezzogiorno(s, w, t0): # 702: three lighthouses at once. A drum that does not stop, brass on each side; the water, one held note and a horn; at the end three clicks and nothing
    M = w.m; te, ma1, do, po, ma2, su2, pa, sp = (M(k) for k in ('tetto', 'mare', 'dose', 'porte', 'mare2', 'su2', 'passa', 'spegne'))
    def batti(a, b, p=.46, v=50, n='D2'): [s.note('taiko', t, .4, pitch(n), v + (16 if i % 4 == 0 else 0)) for i, t in enumerate(np.arange(a, b - .1, p))]
    batti(.1, te, .42, 48); hold(s, ['cb', 'vc'], .1, te - .2, ['D2', 'A2'], 46, ((0, .3), (.5, .8), (1, .6))); s.line('tb', 1.0, .55, 'D3:2 F3:2 A3:3 G3:1 F3:2 G3:2 A3:4', 54); s.line('hn', M('su'), .7, 'D3:2 A3:2 D4:4 C4:2 D4:4', 52)
    batti(te, ma1, .5, 36, 'A1'); [s.note('pizz', t, .2, pitch('A2' if i % 4 < 2 else 'Bb2'), 46) for i, t in enumerate(np.arange(te, ma1 - .2, .25))]; s.line('cl', te + 1.0, .5, 'A4:2 Bb4:1 A4:3 G4:2 A4:4', 34)
    letto(s, ma1, do, 'Bb:4 F:4 Gm:4 A:4', 66, .5, ('vla', 'vln2'), 'vc'); s.line('hn', ma1 + .5, .8, 'Bb3:2 D4:2 F4:4 E4:4', 46); batti(ma1, do, .9, 34)
    batti(do, po, .40, 54); hold(s, ['trem', 'cb'], do, po - do - .1, ['E2', 'Bb2'], 48, ((0, .3), (.7, 1), (1, .2))); s.line('tb', M('uno') - .2, .4, 'D3:1 F3:1 A3:1 D4:3', 68); s.note('taiko', M('pugno'), 2.0, pitch('D2'), 108)
    letto(s, po + .2, M('specchio'), 'Dm:4 Bb:4 F:4 C:4 Gm:4 A:4', 54, .45, ('vla',), 'vc'); [s.note('cel', t, 1.0, pitch(n), 28) for t, n in zip(np.arange(po + 1.0, po + 7.0, .9), ('A5', 'A5', 'F5', 'F5', 'D5', 'D5', 'E5'))]
    batti(M('specchio'), ma2, .36, 46); hold(s, ['trem', 'vc'], M('specchio'), M('adesso') - M('specchio') + .2, ['A2', 'E3'], 40, ((0, .2), (1, 1))); s.note('taiko', M('adesso'), 1.5, pitch('A1'), 92)
    hold(s, ['vla', 'vln2'], ma2, M('cade_mare') - ma2, ['D4', 'A4'], 34, ((0, .2), (.8, .8), (1, 1))); s.line('vc', ma2 + .4, .9, 'D3:3 F3:1 A3:4 G3:2 F3:4', 44)
    letto(s, su2, pa, 'F:4 C:4 Dm:4 Bb:4', 52, .42, ('vla', 'vln2'), 'vc'); [s.note('cel', su2 + .4 + i * .8, 1.6, pitch(n), 30) for i, n in enumerate(('C5', 'F5', 'A5', 'G5', 'F5'))]
    letto(s, pa, M('crolla'), 'Bb:4 F:4 C:4 Dm:4', 46, .55, ('vla', 'vln2'), 'vc'); s.line('hn', pa + .5, .9, 'F3:2 Bb3:2 F4:4 D4:4 C4:6', 50); batti(pa, pa + 4.0, .8, 30)
    hold(s, ['cb', 'vc', 'vla'], M('crolla'), sp - M('crolla') - .1, ['D2', 'A2', 'F3'], 36, ((0, .3), (.6, .9), (1, .5))); s.line('tp', M('rientra') + .4, 1.0, 'D4:2 A4:4 G4:1 F4:1 D4:4', 30)
    [s.note('cel', sp + d, 2.4, pitch(n), 44) for d, n in ((.7, 'A5'), (1.9, 'F5'), (3.1, 'D5'))]
def notte_bianca(s, w, t0): # 801: a high thread of strings over the white; the drum when the arms go up; a cello for one name; after the fall only the low note, and a horn
    M = w.m; tg, sc_, fm, mu, do, ca, ri = (M(k) for k in ('taglio', 'scende', 'fermo', 'muta', 'donna', 'cade', 'riferma'))
    hold(s, ['trem', 'vln2'], tg, sc_ - tg + .5, ['E5', 'B5'], 30, ((0, .1), (.6, 1), (1, .8))); hold(s, ['cb'], tg, sc_ - tg, ['E2'], 44, ((0, .4), (1, 1)))
    [s.note('taiko', t, .4, pitch('E2'), 40 + i * 3) for i, t in enumerate(np.arange(M('corsa'), sc_ + 1.0, .46))]; s.note('taiko', sc_ + 2.3, 2.0, pitch('E2'), 100)
    letto(s, fm, mu, 'Em:4 C:4 G:4 D:4 Em:4 C:4', 50, .55, ('vla', 'vln2'), 'vc'); s.line('hn', fm + .4, .9, 'B3:3 E4:3 D4:2 G4:4 F#4:4', 50)
    hold(s, ['vc'], mu, do - mu, ['B2'], 40, ((0, .5), (1, 1))); [s.note('pizz', t, .2, pitch('B2'), 44) for t in np.arange(M('elmo'), do, .42)]
    s.line('vc', do + .2, 1.0, 'G4:2 F#4:1 E4:2 B3:3 D4:2 E4:4', 52); hold(s, ['vla'], do, ca - do, ['E4', 'G4'], 26, ((0, .3), (1, .7)))
    hold(s, ['trem', 'vln2', 'vla'], ca, 1.5, ['C5', 'B4', 'F5'], 46, ((0, .3), (1, 1))); s.note('taiko', ca + 1.45, 3.0, pitch('C2'), 112)
    hold(s, ['cb', 'vc'], ri, w.end - ri - .3, ['E2', 'B2'], 34, ((0, .3), (.7, .9), (1, .3))); s.line('hn', ri + 1.6, 1.2, 'E4:3 D4:2 B3:5', 36); [s.note('cel', ri + 3.0 + i * 1.4, 2.0, pitch(n), 24) for i, n in enumerate(('B5', 'G5', 'E5'))]
def lato_dispari(s, w, t0): # 802: a walking bass of plucked strings for the class; the horn and the held note in the courtyard; a music-box memory; low strings for the bridge and one cello as it goes down; a few bells on the other bank
    M = w.m; av, gu, pr, au, pi, sa, gi, ri = (M(k) for k in ('avalon', 'guanto', 'presa', 'aula', 'piove', 'salta', 'giu', 'riva'))
    [s.note('pizz', t, .3, pitch(('E3', 'B3', 'G3', 'B3')[i % 4]), 46) for i, t in enumerate(np.arange(.4, av - .6, .55))]; hold(s, ['cb'], 0, av, ['E2'], 30, ((0, .2), (1, 1)))
    hold(s, ['cb', 'vc'], av, gu - av, ['D2', 'A2'], 34, ((0, .4), (.6, 1), (1, .6))); s.line('hn', av + .8, 1.1, 'A3:3 D4:2 F4:3 E4:4', 40)
    letto(s, gu, au, 'Dm:4 Bb:4 F:4 C:4', 54, .5, ('vla',), 'vc')
    s.line('cel', au + .2, .62, 'A5:1 D6:1 F6:2 E6:1 D6:1 A5:2 Bb5:1 D6:1 G6:2 F6:4', 40); letto(s, au, pi, 'F:4 C:4 Dm:4 Bb:4', 56, .42, ('vln2', 'vla'), 'vc')
    hold(s, ['cb'], pi, sa - pi, ['D2'], 50, ((0, 1), (1, .6))); s.note('taiko', sa, 2.0, pitch('D2'), 108)
    hold(s, ['trem', 'vla'], sa, 6.0, ['D4', 'A4', 'Bb4'], 40, ((0, 1), (.5, .7), (1, .2))); [s.note('taiko', t, .4, pitch('D2'), 46) for t in np.arange(sa + 1.4, sa + 8.0, .82)]
    letto(s, sa + 6.0, gi, 'Dm:4 Bb:4 Gm:4 A:4 Dm:4 Bb:4 F:4 A:4', 52, .48, ('vla', 'vln2'), 'vc')
    s.line('vc', gi, 1.15, 'D4:2 E4:1 F4:3 E4:2 D4:2 C4:2 A3:4 Bb3:3 A3:5', 58); hold(s, ['cb'], gi, ri - gi, ['D2'], 34, ((0, 1), (1, .2)))
    hold(s, ['vla'], ri + 1.0, w.end - ri - 1.3, ['F3', 'A3'], 22, ((0, .2), (.5, 1), (1, .3))); [s.note('cel', ri + 1.5 + i * 2.6, 2.4, pitch(n), 22) for i, n in enumerate(('A5', 'F5', 'D5', 'E5', 'F5', 'A5', 'D6')) if ri + 1.5 + i * 2.6 < w.end - 2]
def senza_maniglia(s, w, t0): # 803: a grave chord under the confession; a clockwork of celesta and pizzicato for the voice that does sums; low brass for the man in the pressed suit; a bare cello for the leaving; a horn when the friend is at the gate
    M = w.m; vo, ge, mu, ap, via, po = (M(k) for k in ('voce', 'gesso', 'muro', 'apre', 'via', 'porta'))
    letto(s, .3, vo, 'Cm:4 Ab:4 Fm:4 G:4', 48, .42, ('vla',), 'vc'); [s.note('cel', t, 2.0, pitch(n), 22) for t, n in ((1.0, 'G5'), (3.6, 'Eb5'))]
    [s.note('pizz', t, .2, pitch(('C4', 'G4', 'Eb4', 'G4')[i % 4]), 40) for i, t in enumerate(np.arange(vo, mu - .2, .41))]; [s.note('cel', t, .5, pitch(('G5', 'C6', 'D6', 'Eb6')[i % 4]), 30) for i, t in enumerate(np.arange(ge, ge + 4.6, .205))]
    hold(s, ['cb', 'vc'], vo, mu - vo, ['C2', 'G2'], 34, ((0, .3), (.7, .8), (1, 1)))
    hold(s, ['tb', 'tuba'], mu, via - mu, ['C2', 'Db3'], 48, ((0, .3), (.5, .8), (1, 1))); hold(s, ['trem'], ap, via - ap, ['G4', 'Ab4'], 40, ((0, 1), (1, .7))); s.note('taiko', ap, 2.0, pitch('C2'), 100); s.note('taiko', via, 3.0, pitch('C2'), 108)
    hold(s, ['cb'], via + .4, 3.0, ['C2'], 30, ((0, 1), (1, .2)))
    s.line('vc', via + 2.6, 1.2, 'G3:3 Ab3:1 G3:2 Eb3:4 F3:2 D3:2 Eb3:4 C3:6', 52); letto(s, via + 2.6, po, 'Cm:4 Ab:4 Eb:4 Bb:4 Cm:4 Ab:4', 50, .34, ('vln2', 'vla'), 'cb')
    s.line('hn', po + .6, 1.1, 'C4:2 Eb4:2 G4:4 F4:2 Eb4:2 G4:3 C5:6', 46); letto(s, po, w.end - .3, 'C:4 F:4 Ab:4 C:4 F:4 C:4', 50, .45, ('vla', 'vln2'), 'vc')
def quiete9(s, w, t0): # 901-905: the rebellion gathers quietly: low strings in slow chords, a horn line, a few bells
    a, b = .4, w.end - .4; letto(s, a, b, 'Am:4 F:4 C:4 G:4 Am:4 F:4 Dm:4 E:4', 50, .40, ('vla',), 'vc'); hold(s, ['cb'], a, b - a, ['A1'], 24, ((0, .3), (.5, 1), (1, .3)))
    for i, t in enumerate(np.arange(4.0, b - 6, 13.0)): s.line('hn', t, 1.2, ('A3:3 C4:2 E4:4 D4:3', 'E4:3 G4:2 F4:4 E4:3', 'C4:3 E4:2 A4:4 G4:3')[i % 3], 38)
    [s.note('cel', t, 2.4, pitch(('E5', 'A5', 'C6', 'B5')[i % 4]), 20) for i, t in enumerate(np.arange(2.0, b - 2, 5.2))]
def due_mani(s, w, t0): # 902: a thin high line over the surgeon; a run of harp for the doors; in the street the song of six o'clock, until she switches it off
    M = w.m; tr, co, po, ch, vi, sp = (M(k) for k in ('trema', 'colpo', 'porte', 'chiude', 'via_', 'spenta'))
    letto(s, .3, tr, 'Dm:4 Bb:4 Gm:4 A:4', 48, .36, ('vla',), 'vc'); hold(s, ['trem'], tr, co - tr, ['A4', 'Bb4'], 30, ((0, .1), (1, 1))); [s.note('cb', t, .3, pitch('D2'), 46) for t in np.arange(tr, co, .42)]
    s.note('taiko', co, 2.0, pitch('D2'), 104); hold(s, ['tb', 'tuba'], co, po - co, ['D2', 'A2'], 46, ((0, 1), (1, .5)))
    [s.note('harp', po + .09 * i, 1.2, pitch(n), 46) for i, n in enumerate(('D4', 'F4', 'A4', 'C5', 'D5', 'F5', 'A5', 'C6', 'D6', 'F6'))]; letto(s, po, ch, 'Dm:2 Bb:2', 96, .5, ('vln2', 'vla'), 'vc'); [s.note('taiko', ch + .24 * k + .3, .5, pitch('D2'), 56 + 4 * k) for k in range(9)]
    hold(s, ['cel', 'vla'], ch + 2.6, vi - ch - 2.6, ['A5'], 30, ((0, 1), (1, .2)))
    canzone = [('E5', 1), ('G5', 1), ('C6', 2), ('B5', 1), ('A5', 1), ('G5', 2), ('F5', 1), ('A5', 1), ('D6', 2), ('C6', 1), ('B5', 1), ('C6', 2)]; t = vi + .3; i = 0
    while t < sp - .05: n, d = canzone[i % len(canzone)]; s.note('cel', t, min(d * .42, sp - t), pitch(n), 34); i % 2 == 0 and s.note('pizz', t, .2, pitch(('C3', 'G3', 'F3', 'G3')[(i // 4) % 4]), 30); t += d * .42; i += 1
    hold(s, ['cb', 'vc'], sp + 1.0, w.end - sp - 1.3, ['C2', 'G2'], 30, ((0, .3), (.7, 1), (1, .3))); s.line('hn', sp + 1.6, 1.2, 'G3:3 C4:3 E4:5', 36)
def le_sue_orme(s, w, t0): # 906: the doors; the family; everybody; the floor gone clear; in his footsteps; three questions; a lullaby; one man and a piece of chalk
    M = w.m; fa, ar, ve, orm, co, do, ma, la = (M(k) for k in ('famiglia', 'arrivi', 'vetro', 'orme', 'colpo', 'domande', 'mano', 'lavagna'))
    s.note('taiko', .6, 1.8, pitch('D2'), 108); [s.note('cb', t, .28, pitch(('D2', 'D2', 'F2', 'E2')[i % 4]), 52) for i, t in enumerate(np.arange(1.2, fa - .4, .34))]; letto(s, 1.2, fa - .3, 'Dm:2 Bb:2 Gm:2 A:2', 92, .42, ('vla',), 'vc'); [s.note('taiko', t, .5, pitch('D2'), 62) for t in np.arange(2.0, fa - 1.0, 1.36)]
    letto(s, fa, ar - .2, 'F:4 C:4 Bb:4 F:4', 66, .55, ('vln2', 'vla'), 'vc'); s.line('hn', fa + .3, .9, 'F4:2 A4:1 C5:3 Bb4:1 A4:2 F4:3', 42)
    s.line('tp', ar, .52, 'D4:1 A4:1 D5:2 C5:1 D5:1 F5:3 E5:1 D5:2 A4:2 D5:4', 62); s.line('hn', ar, .52, 'D3:2 A3:2 D4:4 F3:2 A3:2 D4:4 F4:4', 52); [s.note('taiko', t, .5, pitch('D2'), 74) for t in np.arange(ar, ve - .5, .52)]; letto(s, ar, ve - .1, 'Dm:2 F:2 C:2 Dm:2', 114, .6, ('vln2', 'vla'), 'vc')
    hold(s, ['cel', 'vln2'], ve + .5, orm - ve - .5, ['A5', 'E6'], 26, ((0, .2), (.5, 1), (1, .2))); hold(s, ['cb'], ve, orm - ve, ['A1'], 40, ((0, 1), (1, .5)))
    [s.note('cb', t, .26, pitch('D2'), 58) for t in np.arange(orm, co - .2, .45)]; [s.note('taiko', t, .5, pitch('D2'), 80) for t in np.arange(orm, co - .2, .9)]; letto(s, orm, co - .15, 'Dm:2 C:2 Bb:2 A:2', 132, .62, ('vln2', 'vla'), 'vc'); s.line('tb', orm + .2, .45, 'D3:2 D3:2 F3:4 E3:2 E3:2 G3:4 F3:2 A3:6', 54)
    s.note('taiko', co, 2.4, pitch('D2'), 118); hold(s, ['tb', 'tuba'], co, 1.8, ['D2', 'A2'], 58, ((0, 1), (1, .1)))
    hold(s, ['vc'], do, (ma - do) * .5, ['D3', 'F3'], 28, ((0, .4), (.6, 1), (1, .5))); hold(s, ['vc', 'vla'], do + (ma - do) * .5, (ma - do) * .5, ['Bb2', 'D4'], 30, ((0, .4), (.6, 1), (1, .5))); s.line('cl', do + 1.0, 2.2, 'A4:3 G4:2 F4:4 E4:3 D4:5', 30)
    t = ma + .5; i = 0; ninna = ['E5', 'C5', 'D5', 'B4', 'C5', 'A4', 'B4', 'G4', 'A4', 'E4']
    while t < la - .4: s.note('cel', t, .9, pitch(ninna[i % 10]), 38 - min(16, i)); i % 2 == 0 and s.note('harp', t, 1.4, pitch(('A2', 'F2', 'D2', 'E2')[(i // 2) % 4]), 30); t += .55 + .02 * i; i += 1
    hold(s, ['cb'], la, w.end - la - .5, ['D2'], 24, ((0, .2), (.5, 1), (1, .4))); s.line('vc', w.end - 8.0, 1.5, 'D3:3 A3:2 F3:3 D3:4', 34)
def undici_minuti(s, w, t0): # 1001: two men at a blackboard; the telephone call; the only fight; everything stops; a child who looked for somebody else
    M = w.m; te, du, fe, bi = (M(k) for k in ('telefono', 'duello', 'fermo', 'bimbo'))
    letto(s, 1.0, te - .3, 'Am:2 Dm:2 F:2 E:2', 60, .34, ('vla',), 'vc'); s.line('cl', 2.0, 1.8, 'A3:3 C4:1 B3:4 D4:3 C4:1 B3:4 A3:6', 28)
    [s.note('harp', t, 1.6, pitch('A2'), 30) for t in np.arange(te, du - .2, 1.0)]; hold(s, ['vc'], te, du - te, ['A2', 'E3'], 34, ((0, .3), (.7, 1), (1, .6)))
    [s.note('taiko', t, .5, pitch('D2'), 74) for t in np.arange(du, fe - .3, .62)]; [s.note('cb', t, .26, pitch(('D2', 'D2', 'F2', 'E2')[i % 4]), 56) for i, t in enumerate(np.arange(du, fe - .2, .31))]; letto(s, du, fe - .1, 'Dm:2 Bb:2 Gm:2 A:2', 128, .55, ('vln2', 'vla'), 'vc')
    hold(s, ['cel', 'vln2'], fe + .3, max(1.0, bi - fe - .6), ['E6'], 22, ((0, .2), (.5, 1), (1, .3))); [s.note('cel', t, .5, pitch('A5'), 26) for t in np.arange(fe + .8, bi - .5, 1.0)]
    t = bi + .4; i = 0; ninna = ['E5', 'C5', 'D5', 'B4', 'C5', 'A4', 'B4', 'G4']
    while t < w.end - 4.0: s.note('cel', t, 1.2, pitch(ninna[i % 8]), 30); i % 3 == 0 and s.note('harp', t, 1.8, pitch(('A2', 'F2', 'D2')[(i // 3) % 3]), 24); t += .9; i += 1
    hold(s, ['vc', 'cb'], w.end - 5.0, 4.5, ['A2'], 26, ((0, .2), (.5, 1), (1, .3)))
def otto_ore(s, w, t0): # 1003: running; the jar; a door that shuts only from this side; a hundred and one; and then nothing moves
    M = w.m; po, pr, fm, br = (M(k) for k in ('porta', 'prova', 'fermi', 'braccio'))
    [s.note('cb', t, .24, pitch(('A1', 'A1', 'C2', 'B1')[i % 4]), 54) for i, t in enumerate(np.arange(.3, po - .2, .28))]; [s.note('taiko', t, .4, pitch('D2'), 66) for t in np.arange(.3, po - .4, 1.12)]
    letto(s, po, pr - .2, 'F:3 C:3 Dm:3 Bb:3', 66, .42, ('vla',), 'vc'); s.line('hn', po + .4, 1.4, 'A3:3 C4:1 F4:4 E4:2 D4:2 C4:4 A3:6', 32)
    [s.note('taiko', t, .5, pitch('D2'), 70 + min(30, int((t - pr) * 2))) for t in np.arange(pr, fm - .2, .56)]; letto(s, pr, fm - .1, 'Dm:2 Bb:2 F:2 C:2 Dm:2', 108, .5, ('vln2', 'vla'), 'vc'); s.line('tp', pr + .3, .56, 'D4:3 D4:1 F4:4 E4:2 F4:2 A4:6', 50)
    hold(s, ['vc'], fm + 1.2, max(1.0, br - fm - 1.2), ['D3'], 24, ((0, .2), (.5, 1), (1, .2))); [s.note('harp', t, 2.0, pitch(('D3', 'A3', 'F3')[i % 3]), 30) for i, t in enumerate(np.arange(fm + 1.6, br - .4, 1.3))]
    hold(s, ['cb'], br, w.end - br - .3, ['C#2'], 30, ((0, .2), (.6, 1), (1, .2))); s.line('cl', br + .5, 1.0, 'C#3:2 D3:2 C#3:3', 30)
def li_ho_trovati(s, w, t0): # 1004: a board, candles; a house told in a few notes; a knock; the sky; and two men on the same side
    M = w.m; ca, po, ro, bu = (M(k) for k in ('casa', 'porta', 'rosso', 'insieme'))
    hold(s, ['vc'], .2, ca - .4, ['D2'], 22, ((0, .2), (.5, 1), (1, .2))); s.line('cl', 1.2, 1.3, 'A3:2 F3:1 G3:1 E3:3 D3:4', 26)
    letto(s, ca, po - .1, 'F:3 C:3 Bb:3 F:3', 66, .34, ('vla',), 'vc'); s.line('harp', ca + .2, .55, 'F4:2 A4:1 C5:2 A4:1 Bb4:2 G4:1 F4:3 A4:2 C5:1 D5:2 C5:1 A4:3', 34)
    hold(s, ['vln2'], po, ro - po - .2, ['E5'], 18, ((0, .2), (.7, 1), (1, .3)))
    [s.note('cb', t, 2.4, pitch(('D2', 'C#2', 'C2', 'B1')[i % 4]), 48) for i, t in enumerate(np.arange(ro, bu - 2.4, 2.3))]; hold(s, ['vla', 'vc'], ro, max(1.0, bu - ro - .4), ['D3'], 26, ((0, .3), (.4, 1), (1, .15)))
    letto(s, bu, w.end - .4, 'Dm:3 Bb:3 F:4', 60, .40, ('vla', 'vln2'), 'vc'); s.line('hn', bu + .5, 1.2, 'D3:2 F3:1 A3:4 G3:2 F3:4', 30)
def il_telaio(s, w, t0): # 1005: threads; a father behind a son; the lullaby; then the arm, the wall, two bare hands, and the thread still to be held
    M = w.m; ap, br, mu, fi = (M(k) for k in ('applauso', 'trafitto', 'muro', 'fine'))
    hold(s, ['vln2', 'vla'], .2, ap - .4, ['E5', 'B4'], 18, ((0, .1), (.2, 1), (.9, 1), (1, .2))); [s.note('harp', t, 1.8, pitch(('C5', 'A4', 'G4', 'E4')[i % 4]), 24) for i, t in enumerate(np.arange(1.4, ap - 2.0, 1.9))]
    [s.note('cb', t, 1.6, pitch(('D2', 'C#2')[i % 2]), 44) for i, t in enumerate(np.arange(ap, br - 1.0, 1.7))]; s.line('cl', ap + .4, .9, 'D3:2 C#3:1 D3:2 F3:1 E3:3', 28)
    hold(s, ['vc', 'cb'], br, max(1.0, mu - br - .3), ['C2'], 26, ((0, .5), (.3, 1), (1, .3))); s.line('vln2', br + .6, 1.3, 'G5:2 F5:1 E5:2 D5:2 C5:4', 22)
    [s.note('taiko', t, .5, pitch('D2'), 92) for t in (mu, mu + 1.5, mu + 2.1, mu + 2.7)]; hold(s, ['cb'], mu + .2, max(1.0, fi - mu - .4), ['D2'], 30, ((0, .6), (.3, .4), (1, .2)))
    hold(s, ['vla', 'vc'], fi, max(1.0, w.end - fi - .4), ['D3', 'A3'], 24, ((0, .1), (.4, 1), (1, .1))); s.line('fl', fi + .8, 1.1, 'C5:1.5 B4:.5 A4:1 G4:4', 30)
def al_buio(s, w, t0): # 1002: unsteady hands; a cry; a name; the lamp dies; one decides; and the light comes up
    M = w.m; na, sp, vo, al = (M(k) for k in ('nata', 'spegni', 'vola', 'alba'))
    hold(s, ['vc'], .2, na - .5, ['D2', 'A2'], 22, ((0, .2), (.6, 1), (1, .1)))
    s.line('harp', na + .9, .62, 'D5:1 F5:1 A5:2 G5:1 F5:1 E5:3', 30); letto(s, na + .9, sp - .2, 'F:3 C:3 Dm:3 Bb:3', 60, .34, ('vla',), 'vc')
    hold(s, ['cb'], sp, max(1.0, vo - sp - .2), ['C#2'], 26, ((0, .2), (.8, 1), (1, .5)))
    hold(s, ['trem'], vo, max(1.0, al - vo), ['D4', 'A4'], 34, ((0, .1), (1, 1))); letto(s, al, w.end - .3, 'D:3 G:3 D:4', 66, .60, ('vln2', 'vla'), 'vc'); s.line('hn', al + .3, 1.2, 'D3:2 F#3:2 A3:3 D4:6', 40)
def un_po_per_uno(s, w, t0): # 1101: everything comes off the ground; a hand held out and not taken; one word on a board; the Mouths; the names
    M = w.m; la, bo, li = (M(k) for k in ('lavagna', 'bocche', 'libro'))
    hold(s, ['cb', 'vc'], .2, la - .4, ['D2', 'A2'], 28, ((0, .2), (.6, 1), (1, .3))); s.line('hn', 1.6, 1.4, 'D3:3 A3:2 G3:1 F3:4', 26)
    letto(s, la, bo - .2, 'Bb:4 F:4 C:4 Dm:4', 54, .40, ('vla', 'vln2'), 'vc'); s.line('cl', la + .6, 1.0, 'F4:2 G4:1 A4:3 C5:2 A4:4', 30)
    letto(s, bo, li - .2, 'F:4 C:4 Dm:4 Bb:4 F:4', 60, .44, ('vla',), 'vc'); s.line('fl', bo + 1.0, 1.25, 'A4:2 C5:1 D5:3 C5:2 A4:1 G4:3 F4:6', 26)
    hold(s, ['vln2', 'vla', 'vc'], li, max(1.0, w.end - li - .3), ['F3', 'C4', 'A4'], 26, ((0, .1), (.5, 1), (1, .1))); [s.note('harp', t, 2.2, pitch(('F4', 'A4', 'C5', 'G4')[i % 4]), 26) for i, t in enumerate(np.arange(li + .5, w.end - 1.5, 1.6))]
def undici_ancora(s, w, t0): # 1102: a boy and a bucket; a button; a name; the sum; a laugh; and the mountain stands
    M = w.m; no, co, ri, mo = (M(k) for k in ('nome', 'conto', 'risata', 'monte'))
    letto(s, .3, no - .2, 'F:3 C:3 Dm:3 Bb:3', 62, .34, ('vla',), 'vc'); s.line('cl', 1.0, 1.1, 'A3:2 C4:1 F4:3 E4:2 C4:4', 28)
    hold(s, ['vln2', 'vla'], no, co - no - .2, ['A4', 'E5'], 20, ((0, .1), (.5, 1), (1, .4))); [s.note('harp', t, .9, pitch(('D5', 'E5')[i % 2]), 24) for i, t in enumerate(np.arange(co, ri - .3, .55))]
    letto(s, ri, mo - .2, 'D:3 A:3', 70, .42, ('vln2', 'vla'), 'vc'); s.line('fl', ri + .2, .6, 'F#5:1 A5:1 D6:3', 28)
    [s.note('taiko', t, .8, pitch('D2'), 90 + 8 * i) for i, t in enumerate((mo + .4, mo + 1.9, mo + 3.2))]; hold(s, ['cb', 'tb', 'tuba'], mo, max(1.0, w.end - mo - .3), ['D2', 'A2'], 46, ((0, .1), (.8, 1), (1, .6)))
def i_nomi(s, w, t0): # 1103: they come down with no faces; one name; then all of them
    M = w.m; r, c = (M(k) for k in ('ruta', 'chiamate'))
    hold(s, ['cb', 'vc'], .2, r - .2, ['C2', 'G2'], 40, ((0, .2), (.7, 1), (1, .4))); [s.note('taiko', t, .6, pitch('C2'), 78) for t in np.arange(.6, r - 1.0, 1.15)]; [s.note('vla', t, .2, pitch(('C4', 'Db4')[i % 2]), 34) for i, t in enumerate(np.arange(1.0, r - .6, .29))]
    hold(s, ['vln2', 'vla'], r, c - r - .2, ['F4', 'A4', 'C5'], 24, ((0, .05), (.6, 1), (1, .5))); [s.note('harp', r + .1 + .22 * i, 2., pitch(n_), 34) for i, n_ in enumerate(('F4', 'A4', 'C5', 'F5'))]
    letto(s, c, w.end - .3, 'F:4 C:4 Dm:4 Bb:4 F:4 C:4 Bb:4 F:4', 76, .48, ('vln2', 'vla'), 'vc'); s.line('hn', c + .2, .79, 'F3:2 A3:2 C4:4 D4:3 C4:1 A3:4', 34)
def le_mani(s, w, t0): # 1104: too much for one; the hammer; five rooms; hands; a lullaby that ends going up
    M = w.m; ma, ca, mn, so = (M(k) for k in ('martello', 'case', 'mani', 'sonno'))
    hold(s, ['cb', 'vc'], .2, ma - .2, ['A1', 'E2'], 34, ((0, .3), (.7, 1), (1, .6))); s.line('vla', 1.4, 1.5, 'A3:3 C4:2 B3:3 E4:4', 26)
    [s.note('taiko', t, .7, pitch('A1'), 70 + 7 * i) for i, t in enumerate(np.arange(ma, ma + 4.5, 1.1))]; hold(s, ['hn', 'tb', 'vc'], ma + 2.6, max(1.0, ca - ma - 3.), ['F3', 'A3', 'C4'], 50, ((0, .05), (.4, 1), (1, .3)))
    letto(s, ca, mn - .2, 'F:4 C:4 Dm:4 Bb:4 F:4 C:4 Dm:4 Bb:4', 56, .36, ('vla',), 'vc'); [s.note('harp', t, 1.8, pitch(('F4', 'C5', 'A4', 'G4')[i % 4]), 24) for i, t in enumerate(np.arange(ca + .6, mn - 1., 2.3))]
    letto(s, mn, so - .3, 'F:4 C:4 Dm:4 Bb:4 F:4', 76, .5, ('vln2', 'vla'), 'vc'); s.line('hn', mn + .2, .79, 'F3:2 A3:2 C4:4 D4:3 C4:1 F4:6', 38)
    hold(s, ['vln2', 'vla'], so, max(1.0, w.end - so - .3), ['F4', 'A4', 'C5'], 16, ((0, .05), (.5, 1), (1, .1)))
def ultima_storia(s, w, t0): # 1105: a chair; one voice, one instrument under it; the eleventh minute
    M = w.m; st, sb, vu = (M(k) for k in ('storia', 'sbaglio', 'vuoto'))
    hold(s, ['cb'], .2, st - .2, ['D2'], 28, ((0, .1), (.8, 1), (1, .5)))
    s.line('cl', st + .6, 1.05, 'D4:3 F4:1 E4:4 D4:2 C4:2 D4:6', 24); letto(s, st + 8, sb - .4, 'Dm:6 Bb:6 F:6 C:6', 52, .26, ('vla',), 'vc')
    hold(s, ['vln2', 'vla'], sb, max(1.0, vu - sb - .2), ['F4', 'A4', 'D5'], 16, ((0, .05), (.6, 1), (1, .3)))
    [s.note('harp', vu + .5 + .9 * i, 2.6, pitch(n_), 30) for i, n_ in enumerate(('D4', 'A4', 'F4', 'D5'))]; hold(s, ['vc', 'vla', 'vln2'], vu + .3, max(1.0, w.end - vu - .6), ['D3', 'F#4', 'A4'], 26, ((0, .1), (.5, 1), (1, .1)))
def il_mattino(s, w, t0): # 1106: the boy runs; the lights; everybody, one after another; and ash in the oven
    M = w.m; co, qu, mo, fo, ce = (M(k) for k in ('corre', 'quaranta', 'monta', 'forno', 'cenere'))
    hold(s, ['cb', 'vc'], .2, max(1.0, co - .2), ['D2', 'A2'], 30, ((0, .2), (.8, 1), (1, .5))); s.line('cl', 1.2, .9, 'D4:2 F4:1 A4:3 G4:2', 22)
    letto(s, co, qu - .1, 'D:4 A:4 Bm:4 G:4', 96, .5, ('vln2', 'vla'), 'vc'); hold(s, ['hn', 'vln2', 'vla'], qu, max(1.0, mo - qu - .2), ['D3', 'A3', 'F#4'], 46, ((0, .1), (.6, 1), (1, .4)))
    letto(s, mo, fo - .3, 'D:4 G:4 A:4 D:4 Bm:4 G:4 A:4 D:4', 84, .48, ('vln2', 'vla'), 'vc'); s.line('hn', mo + .3, .71, 'D4:2 F#4:2 A4:4 B4:3 A4:1 G4:2 F#4:2 E4:4 A4:2 D5:6', 40)
    [s.note('harp', t, 1.6, pitch(('D4', 'A4', 'F#4', 'B4')[i % 4]), 26) for i, t in enumerate(np.arange(mo + .5, fo - 1., 1.43))]
    hold(s, ['vc', 'vla'], fo, max(1.0, ce - fo - .1), ['D3', 'A3'], 22, ((0, .1), (.6, 1), (1, .5)))
    hold(s, ['vc', 'vla', 'vln2', 'hn'], ce + .2, max(1.0, w.end - ce - .5), ['D3', 'F#3', 'A4', 'D5'], 44, ((0, .05), (.4, 1), (1, .1))); [s.note('harp', ce + .2 + .35 * i, 3., pitch(n_), 34) for i, n_ in enumerate(('D4', 'F#4', 'A4', 'D5'))]
def e_poi(s, w, t0): # 1107: a diner at night; a question; a man with no shadow
    M = w.m; al, fu, ca = (M(k) for k in ('alza', 'fuori', 'caffe'))
    s.line('cl', 1.0, 1.1, 'A4:2 G4:1 E4:3 G4:2 F4:1 D4:5', 20); letto(s, al, fu - .2, 'Am:6 F:6 Am:6 E:6', 54, .28, ('vla',), 'vc')
    hold(s, ['cb', 'vc'], fu, max(1.0, ca - fu - .2), ['A1', 'E2'], 32, ((0, .1), (.6, 1), (1, .5))); [s.note('harp', ca + .4 + .55 * i, 3., pitch(n_), 28) for i, n_ in enumerate(('A4', 'C5', 'E5', 'B4'))]
    hold(s, ['vln2', 'vla'], ca + .2, max(1.0, w.end - ca - .4), ['A3', 'E4', 'B4'], 18, ((0, .05), (.6, 1), (1, .2)))
PIECES2 = dict(e_poi=e_poi, il_mattino=il_mattino, ultima_storia=ultima_storia, le_mani=le_mani, i_nomi=i_nomi, undici_ancora=undici_ancora, un_po_per_uno=un_po_per_uno, al_buio=al_buio, il_telaio=il_telaio, li_ho_trovati=li_ho_trovati, otto_ore=otto_ore, undici_minuti=undici_minuti, le_sue_orme=le_sue_orme, due_mani=due_mani, quiete9=quiete9, senza_maniglia=senza_maniglia, lato_dispari=lato_dispari, notte_bianca=notte_bianca, mezzogiorno=mezzogiorno, resta=resta, voto=voto, festa=festa, undici=undici, finestra=finestra, posto=posto, cambio=cambio, dormi=dormi, decima=decima, ragioni=ragioni, piudiuno=piudiuno, cornice=cornice, lato_pari=lato_pari, pane=pane, consiglio=consiglio, cura=cura, mano=mano, marcia=marcia, barattoli=barattoli, cortile=cortile, termine=termine, neve=neve, ali=ali, nomi=nomi, orario=orario, rogo=rogo, fattura=fattura, miele=miele, prezzo=prezzo, filo=filo, quattro=quattro, cervicale=cervicale, serratura=serratura, lezione=lezione, aritmetica=aritmetica)
FORTE = dict(e_poi=-28, il_mattino=-24, ultima_storia=-28, le_mani=-24, i_nomi=-23, undici_ancora=-25, un_po_per_uno=-26, al_buio=-26, il_telaio=-26, li_ho_trovati=-27, otto_ore=-26, undici_minuti=-27, le_sue_orme=-24, due_mani=-28, quiete9=-29, senza_maniglia=-28, lato_dispari=-28, notte_bianca=-27, mezzogiorno=-26, resta=-28, voto=-30, festa=-27, undici=-31, finestra=-29, posto=-31, cambio=-31, dormi=-25, decima=-31, ragioni=-25, piudiuno=-25, cornice=-32, lato_pari=-32, pane=-31, consiglio=-31, cura=-32, mano=-27, marcia=-30, barattoli=-32, cortile=-29, termine=-30, neve=-31, ali=-21, nomi=-26, orario=-27, rogo=-30, fattura=-30, miele=-30, prezzo=-29, filo=-23, quattro=-31, cervicale=-30, serratura=-32, lezione=-31, aritmetica=-31) # LUFS, before the words push it down
