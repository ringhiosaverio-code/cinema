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
PIECES2 = dict(pane=pane, consiglio=consiglio, cura=cura, mano=mano, marcia=marcia, barattoli=barattoli, cortile=cortile, termine=termine, neve=neve, ali=ali, nomi=nomi)
FORTE = dict(pane=-31, consiglio=-31, cura=-32, mano=-27, marcia=-30, barattoli=-32, cortile=-29, termine=-30, neve=-31, ali=-21, nomi=-26) # LUFS, before the words push it down
