"""Lines taken out at the cutting table: whole shots go, everything else moves up; nothing is drawn or encoded again.
  python taglia.py 301 302 …     reads episode_02/tagli.json {"301": {"via": [8, 9], "anche": [20]}}: lines to drop, further shots to drop with them
WORK/sN/scena.json becomes the short version (the whole one stays as scena_intera.json); then suono.py N and segmento.py as always."""
import sys, os, json
AN = os.path.abspath(f'{os.path.dirname(os.path.abspath(__file__))}/../..'); WORK = os.environ['INK_WORK']; FPS = 24; T = json.load(open(f'{AN}/episode_02/tagli.json'))
def taglia(n):
    p, q = f'{WORK}/s{n}/scena.json', f'{WORK}/s{n}/scena_intera.json'; d = json.load(open(p))
    if 'tagliata' in d: d = json.load(open(q))
    else: json.dump(d, open(q, 'w'))
    c = T[str(n)]; via = {f'{n}.{k}' for k in c['via']}; L = [l for l in d['lines'] if l['id'] in via]; assert len(L) == len(via), (n, via - {l['id'] for l in L})
    giu = {s[0] for s in d['shots'] for l in L if s[1] / FPS < l['t1'] - .02 and s[2] / FPS > l['t0'] + .02} | set(c.get('anche', [])); tiene = set(c.get('tiene', []))
    giu -= tiene
    for l in d['lines']: # a line that stays must keep all its pictures
        if l['id'] in via: continue
        r = [s[0] for s in d['shots'] if s[0] in giu and s[1] / FPS < l['t1'] - .02 and s[2] / FPS > l['t0'] + .02]; assert not r, (n, l['id'], 'perderebbe le inquadrature', r)
    I = [(s[1], s[2]) for s in d['shots'] if s[0] in giu]
    f = lambda k: k - sum(min(k, b) - a for a, b in I if k > a); t = lambda x: None if x is None else f(x * FPS) / FPS; dentro = lambda x: any(a <= x * FPS < b for a, b in I)
    o = dict(d); o['shots'] = [[s[0], f(s[1]), f(s[2]), *s[3:]] for s in d['shots'] if s[0] not in giu]; o['dur'] = t(d['dur']); o['tagliata'] = sorted(giu)
    o['lines'] = [dict(l, t0=t(l['t0']), t1=t(l['t0']) + l['t1'] - l['t0']) if l['id'] not in via else dict(l, t0=t(l['t0']), t1=t(l['t0']), mute=True, text='') for l in d['lines']]
    o['cues'] = [dict(x, t=t(x['t']), **(dict(gain=0) if dentro(x['t']) else {})) for x in d['cues']]
    o['beds'] = [dict(b, a=t(b['a']), b=t(b['b']), **(dict(gain=[[t(u), g] for u, g in b['gain']]) if isinstance(b.get('gain'), list) else {})) for b in d['beds']]
    o['music'] = [dict(m, t=t(m['t']), marks={k: t(v) if isinstance(v, (int, float)) else v for k, v in (m.get('marks') or {}).items()}) for m in d.get('music') or []]; o['marks'] = {k: t(v) if isinstance(v, (int, float)) else v for k, v in (d.get('marks') or {}).items()}
    o['rooms'] = [[t(r[0]), *r[1:]] for r in d['rooms']]; o['steps'] = [dict(x, t=t(x['t'])) for x in d['steps'] if not dentro(x['t'])]; o['cloth'] = [dict(x, t=t(x['t'])) for x in d['cloth'] if not dentro(x['t']) and not dentro(x['t'] + x['dt'] * len(x['v']))]
    if d.get('cheers'): o['cheers'] = [v for i, v in enumerate(d['cheers']) if not dentro(i * .1)]
    o['volti'] = [[v[0], f(v[1]), f(v[2]), *v[3:]] for v in d['volti'] if f(v[2]) > f(v[1])]; assert o['shots'][0][1] == 0 and all(a[2] == b[1] for a, b in zip(o['shots'], o['shots'][1:]))
    json.dump(o, open(p, 'w')); print(f"{n}: {d['dur']:.1f} -> {o['dur']:.1f} s, via {len(giu)} inquadrature su {len(d['shots'])}: {sorted(giu)}")
for n in sys.argv[1:]: taglia(int(n))
