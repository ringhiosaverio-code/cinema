"""The voices of episode 2. A line is spoken once and kept under the fingerprint of its words: change the words and only that line is spoken again.
  python -I voci2.py DIR [--part i/n]    speaks what is missing (DIR/k/<fingerprint>.wav)       python -I voci2.py DIR --tempi    links DIR/<id>.wav and writes audio/tempi2.json"""
import json, os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import doppiaggio as D
from doppiaggio import F1, F2, F3, F4, F5, M1, M2, M3, M4, M5
AN = D.AN; MOD = os.environ.get('INK_VOCI', '/tmp/claude-0/s/723419453696/scratchpad/models'); LOW = 'equalizer=f=110:t=q:w=1:g=4'
D.V.update({
  'voce': ({M4: .6, M3: .4}, -.6, 0, .92, ''), 'vigilante': ({M1: .5, M2: .5}, -.4, 0, 1.06, ''), 'bimba': ({F4: .6, F2: .4}, 4.0, 1, 1.0, ''),
  'capraio': ({M5: .6, M3: .4}, -1.2, 1, .95, ''),
  'magneto': ({M5: .7, M4: .3}, -1.5, 1, .88, ''), 'ross': ({M2: .8, M1: .2}, -2.1, 1, 1.03, LOW), 'fisk': ({M2: .5, M5: .5}, -3.3, 1, .92, LOW), 'shuri': ({F3: .5, F1: .5}, .6, 0, 1.05, ''), 'namor': ({M3: .6, M5: .4}, -1.6, 1, .93, ''), 'strange': ({M4: .7, M1: .3}, -1.3, 0, 1.0, ''), 'franklin': ({F2: .7, F4: .3}, 3.6, 1, .97, ''),
  'sam': ({M1: .5, M2: .5}, -.7, 1, 1.0, ''), 'torres': ({M1: .8, M3: .2}, 1.2, 0, 1.07, ''), 'bimbo': ({F4: .4, F1: .6}, 4.4, 1, 1.02, ''), 'rogue': ({F5: .5, F1: .5}, -1.0, 0, .95, ''), 'logan': ({M2: .6, M3: .4}, -3.3, 1, .92, LOW), 'wade': ({M1: .7, M4: .3}, .5, 0, 1.11, ''), 'wong': ({M5: .5, M2: .5}, -1.9, 0, .94, ''),
  'parker': ({M1: .6, M4: .4}, 1.9, 0, 1.12, ''), 'filo': ({M4: .5, M1: .5}, 1., 0, 1.1, ''), 'maestro': ({M3: .5, M4: .5}, .2, 0, .91, ''), 'may': ({F3: .6, F4: .4}, -.2, 0, 1., ''), 'mj': ({F1: .7, F5: .3}, -.3, 0, .98, ''), 'ned': ({M1: .6, M2: .4}, .8, 1, 1.05, ''), 'osborn': ({M4: .8, M5: .2}, -1.8, 0, .97, ''), 'bucky': ({M3: .6, M1: .4}, -1.7, 0, .93, ''),
  'gambit': ({M1: .4, M3: .6}, -.3, 0, 1., ''), 'shangchi': ({M3: .7, M4: .3}, .3, 0, .96, ''), 'storm': ({F5: .6, F3: .4}, -1.5, 1, .92, ''), 'jean': ({F3: .7, F2: .3}, .1, 0, .96, ''), 'ciclope': ({M1: .5, M5: .5}, -.8, 0, 1., ''), 'nightcrawler': ({M4: .5, M3: .5}, .8, 0, .98, ''), 'yelena': ({F1: .5, F5: .5}, -.6, 0, 1.07, ''), 'natasha': ({F5: .7, F1: .3}, -.9, 0, .98, ''),
  'cassie': ({F2: .5, F1: .5}, 1., 0, 1.07, ''), 'kamala': ({F2: .6, F4: .4}, 1.4, 0, 1.1, ''), 'kate': ({F1: .6, F3: .4}, .5, 0, 1.08, ''), 'hope': ({F3: .5, F5: .5}, -.2, 0, 1.02, ''), 'james': ({F2: .6, F4: .4}, 3.9, 1, .92, ''), 'peggy': ({F5: .5, F3: .5}, -.5, 0, .99, ''), 'carol': ({F5: .7, F1: .3}, -1.2, 0, .96, ''), 'thor': ({M2: .7, M5: .3}, -2.4, 1, .92, LOW), 'wanda': ({F3: .4, F5: .6}, -.3, 0, .92, ''),
  'banner': ({M3: .4, M4: .6}, -.5, 0, .94, ''), 'hulk': ({M2: 1}, -5.2, 1, .86, LOW), 'alexei': ({M2: 1}, -2.6, 1, 1., LOW), 'walker': ({M1: .7, M2: .3}, -.8, 0, 1.03, ''), 'ava': ({F1: .5, F3: .5}, .2, 0, .94, ''), 'mystica': ({F5: .6, F1: .4}, -1.1, 0, .93, ''), 'shalla': ({F3: .6, F1: .4}, .3, 0, .87, ''), 'ramonda': ({F4: .6, F5: .4}, -1.3, 1, .94, ''), 'scott': ({M4: .5, M1: .5}, .1, 0, 1.06, '')})
D.V['vecchio2'] = D.V['vecchio'] # the same man, twice
D.V.update({'ines': ({F1: .6, F4: .4}, 1.8, 0, 1., ''), 'galactus': ({M2: .7, M5: .3}, -6.5, 1, .74, LOW), 'corretto': ({M1: .6, M3: .4}, .6, 0, 1.08, ''), 'cameriera': ({F3: .5, F4: .5}, .1, 0, 1.02, ''), 'uomo': ({M3: .7, M1: .3}, -.6, 0, .92, ''), 'valeria': ({F5: .4, F2: .6}, -.1, 0, .92, '')})
D.V['maker'] = D.V['voce'] # one voice: the ear may know before the eye
if __name__ == '__main__':
    a = sys.argv[1:]; out = a[0]; K = os.path.join(out, 'k'); os.makedirs(K, exist_ok=True); C = json.load(open(f'{AN}/episode_02/copione.json', encoding='utf8')); opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    if '--tempi' in a:
        for i, d in C.items():
            s, l = f'{K}/{d["key"]}.wav', f'{out}/{i}.wav'; os.path.lexists(l) and os.remove(l); os.path.exists(s) and os.symlink(s, l)
        import shutil; D.COP = C; T1 = f'{AN}/audio/tempi.json'; keep = open(T1).read(); D.tempi(out); shutil.move(T1, f'{AN}/audio/tempi2.json'); open(T1, 'w').write(keep); no = [i for i in C if not os.path.exists(f'{out}/{i}.wav')]; print('mancano', len(no), *no[:12]); sys.exit()
    no = sorted({d['role'] for d in C.values()} - set(D.V)); no = [x for x in no if not x.startswith('coro:')]
    if no: print('SENZA VOCE:', *no)
    D.COP = {d['key']: d for d in C.values() if d['role'] not in no and not os.path.exists(f'{K}/{d["key"]}.wav')}; g = lambda x: os.path.join(MOD, x, os.listdir(os.path.join(MOD, x))[0]); D.main(g('supertonic'), g('whisper'), K, [int(x) for x in opt('--part', '0/1').split('/')], None)
