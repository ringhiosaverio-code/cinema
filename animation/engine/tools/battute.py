"""Every line of the script said once, in order, and every noise and music known: battute.py 101 102 ...  (no drawing, a few seconds)"""
import sys, os, json, re
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..'), os.path.join(H, '..', 'suono')]
import regia as R, rumori as RU, rumori_e2, musica as MU
C = json.load(open(os.path.join(H, '..', '..', 'episode_02', 'copione.json')))
for n in sys.argv[1:]:
    try: sc = R.load(n)
    except Exception as e:
        import traceback; tb = traceback.extract_tb(e.__traceback__)[-1]; me = [q for q in traceback.extract_tb(e.__traceback__) if f'{n}.py' in q.filename]; print(n, 'NON PARTE:', type(e).__name__, str(e)[:200], '| riga', me[-1].lineno if me else tb.lineno, '|', os.path.basename(tb.filename), tb.lineno); continue
    I = [l['id'] for l in sc.lines]; W = [k for k in C if k.startswith(n + '.')]; W.sort(key=lambda k: int(k.split('.')[1])); a = [k for k in W if k not in I]; d = sorted({k for k in I if I.count(k) > 1}); o = [k for k in I if k in W]; q = sorted({c[1] if isinstance(c, (tuple, list)) else c.get('name') for c in sc.cues} - set(RU.G) - {'passi', 'passi_sabbia', 'corsa_sabbia'}) if hasattr(sc, 'cues') else []; m = [x.get('name') if isinstance(x, dict) else x for x in getattr(sc, 'music', [])]
    ov = [f"{x['id']}/{y['id']}" for x, y in zip(sc.lines, sc.lines[1:]) if y['t0'] < x['t1'] - .02]
    print(f"{n}: {sc.t:.1f} s, {len(sc.shots)} inquadrature, {len(I)} battute", '| MANCANO ' + ' '.join(a) if a else '', '| DOPPIE ' + ' '.join(d) if d else '', '| FUORI ORDINE' if o != sorted(o, key=lambda k: int(k.split('.')[1])) else '', '| SI COPRONO ' + ' '.join(ov) if ov else '', '| SUONI IGNOTI ' + ' '.join(map(str, q)) if q else '')
