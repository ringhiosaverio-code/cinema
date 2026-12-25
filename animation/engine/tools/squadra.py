"""La squadra: più macchine che disegnano lo stesso film. Una coda, una versione del codice, un ramo di consegna per macchina.
  squadra.py lavora NOME [minuti]   su ogni macchina in più: esegue i lavori assegnati a NOME in episode_02/coda.json e li consegna, cifrati
  squadra.py ritira                 sulla macchina della regia: scarica, controlla, decifra e mette al loro posto le consegne nuove
  squadra.py assegna NOME ID "gira 12 --shots 0-5" …   aggiunge lavori alla coda (poi commit e push)
Whoever draws locks the films with the public key of this folder (squadra_ep02.pub.pem); only the desk of the director can open them. The program renews itself when the branch changes, and rests when there is nothing to do."""
import sys, os, io, re, base64, json, subprocess, time, hashlib, glob, shutil, tarfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.environ.get('SQUADRA_ROOT') or os.path.abspath(f'{HERE}/../../..'); DEV = 'claude/lucid-lovelace-c14qee'; OUT = 'claude/ep02-disegno-'; HOME = os.path.expanduser('~/squadra'); KEY = os.path.expanduser('~/.squadra_ep02.pem'); IO = 'animation/engine/tools/squadra.py'; PUB = 'animation/engine/tools/squadra_ep02.pub.pem'; PART = 90 * 1000 * 1000; CODA = 'animation/episode_02/coda.json'
def sh(*a, **k): return subprocess.run(a, capture_output=True, text=k.pop('text', True), **k)
def git(d, *a, **k): return sh('git', '-C', d, *a, **k)
def chiudi(B, pub):
    """a key made for this parcel alone, itself locked for the director"""
    k = os.urandom(32).hex(); open(f'{HOME}/pub.pem', 'w').write(pub); return subprocess.run(['openssl', 'enc', '-aes-256-cbc', '-pbkdf2', '-pass', 'env:SQK'], input=B, capture_output=True, check=True, env={**os.environ, 'SQK': k}).stdout, base64.b64encode(subprocess.run(['openssl', 'pkeyutl', '-encrypt', '-pubin', '-inkey', f'{HOME}/pub.pem', '-pkeyopt', 'rsa_padding_mode:oaep'], input=k.encode(), capture_output=True, check=True).stdout).decode()
def apri(B, k): return subprocess.run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-pass', 'env:SQK'], input=B, capture_output=True, check=True, env={**os.environ, 'SQK': subprocess.run(['openssl', 'pkeyutl', '-decrypt', '-inkey', KEY, '-pkeyopt', 'rsa_padding_mode:oaep'], input=base64.b64decode(k), capture_output=True, check=True).stdout.decode()}).stdout
def insist(f, n=5):
    for i in range(n):
        r = f()
        if r.returncode == 0: return r
        time.sleep(3 * 2 ** i)
    return r
def lavora(nome, minuti=112):
    t0 = time.time(); py = sys.executable; W, C, K, D = (f'{HOME}/{q}' for q in ('film', 'cache', 'codice', 'consegne')); [os.makedirs(q, exist_ok=True) for q in (W, C)]; env = {**os.environ, 'INK_WORK': W, 'INK_CACHE': C, 'PATH': f'{HOME}/bin:' + os.environ['PATH'], 'OPENBLAS_NUM_THREADS': '1', 'OBJC_DISABLE_INITIALIZE_FORK_SAFETY': 'YES'}; who = git(ROOT, 'log', '-1', '--format=%an%n%ae').stdout.split('\n'); core = None; ramo = OUT + nome; say = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)
    if not os.path.exists(D): # the branch of the deliveries: an empty root, nothing of the project in it
        r = git(ROOT, 'fetch', '-q', 'origin', ramo); git(ROOT, 'worktree', 'add', '-f', '--detach', D, 'FETCH_HEAD' if r.returncode == 0 else 'HEAD')
        if r.returncode: git(D, 'checkout', '-q', '--orphan', ramo); git(D, 'rm', '-rfq', '.')
        else: git(D, 'checkout', '-q', '-B', ramo)
    ozio = time.time()
    while time.time() - t0 < minuti * 60:
        r = git(ROOT, 'fetch', '-q', 'origin', DEV); v = git(ROOT, 'rev-parse', 'FETCH_HEAD').stdout.strip(); q = git(ROOT, 'show', f'{v}:{CODA}')
        try: q = json.loads(q.stdout)
        except ValueError: q = {}
        if q.get('fine'): say('FINE'); return
        nuovo = git(ROOT, 'show', f'{v}:{IO}').stdout
        if nuovo and nuovo != open(os.path.abspath(__file__), encoding='utf8').read():
            p = f'{HOME}/squadra_nuova.py'; open(p, 'w', encoding='utf8').write(nuovo); say('programma rinnovato', v[:7]); os.execve(py, [py, p, 'lavora', nome, str(max(5, round(minuti - (time.time() - t0) / 60)))], {**os.environ, 'SQUADRA_ROOT': ROOT})
        todo = [l for l in q.get('lavori', []) if l['chi'] == nome and not os.path.exists(f'{D}/{l["id"]}.json')]
        if not todo:
            if time.time() - ozio > 1500: say('RIPOSO'); return
            time.sleep(30); continue
        l = todo[0]; v = l.get('v') or v; say('lavoro', l['id'], l['fa'], v[:7]); t = time.time()
        if not os.path.exists(K): git(ROOT, 'worktree', 'add', '-f', '--detach', K, v)
        git(K, 'checkout', '-q', '--detach', '-f', v); cc = f'{K}/animation/engine/core'; h = hashlib.md5(b''.join(open(f'{cc}/{f}', 'rb').read() for f in ('ink.cpp', 'cloth.cpp', 'simd.h', 'simd8.h') if os.path.exists(f'{cc}/{f}'))).hexdigest()
        if h != core or not os.path.exists(f'{cc}/ink.so'): b = subprocess.run('g++ -O3 -march=native -ffast-math -fno-finite-math-only -fPIC -shared -std=c++17 -w ink.cpp cloth.cpp -o ink.so', shell=True, cwd=cc, capture_output=True, text=True); core = h; b.returncode and say(b.stderr[-900:])
        a = l['fa'].split(); tool = 'fisica.py' if a[0] == 'fisica' else 'regia.py'; a = a[1:] if tool == 'fisica.py' else a; m0 = time.time() - 1; p = subprocess.run([py, f'{K}/animation/engine/tools/{tool}', *a], env=env, capture_output=True, text=True); log = '\n'.join(x for x in (p.stdout + '\n' + p.stderr).splitlines() if 'Warning' not in x and 'os.fork' not in x); F = []
        for f in sorted(glob.glob(f'{W}/**/*', recursive=True)):
            if os.path.isfile(f) and os.path.getmtime(f) > m0 and not f.endswith(('.tmp.mp4', 'lista.txt')) and not (os.path.basename(f)[:6] == 'scena_') and not ('--hevc' in l['fa'] and re.search(r'/\d{3}_\d\d\.mp4$', f)) and not (os.path.basename(os.path.dirname(f))[:3] == 'tav'):
                if f.endswith('.png'): from PIL import Image; g = f[:-4] + '.jpg'; Image.open(f).convert('RGB').save(g, quality=88); f = g
                F.append(os.path.relpath(f, W))
        open(f'{W}/log_{l["id"]}.txt', 'w').write(log[-60000:]); F = sorted(set(F + [f'log_{l["id"]}.txt'])); buf = io.BytesIO(); T = tarfile.open(fileobj=buf, mode='w'); [T.add(f'{W}/{f}', f) for f in F]; T.close(); B, chiave = chiudi(buf.getvalue(), git(ROOT, 'show', f'{v}:{PUB}').stdout); N = []
        for i in range(0, max(1, len(B)), PART): n = f'{l["id"]}.{i // PART:02d}'; open(f'{D}/{n}', 'wb').write(B[i:i + PART]); N.append(n)
        json.dump(dict(id=l['id'], fa=l['fa'], versione=v, minuti=round((time.time() - t) / 60, 1), esito=p.returncode, file=len(F), parti=N, chiave=chiave, sha=hashlib.sha256(B).hexdigest(), macchina=nome), open(f'{D}/{l["id"]}.json', 'w')); git(D, 'add', '-A'); c = git(D, '-c', f'user.name={who[0]}', '-c', f'user.email={who[1]}', 'commit', '-q', '-m', f'consegna {l["id"]}'); r = insist(lambda: git(D, 'push', '-q', 'origin', f'HEAD:refs/heads/{ramo}'))
        say('consegnato' if r.returncode == 0 else 'NON consegnato: ' + r.stderr[-300:], l['id'], f'{len(B) / 1e6:.0f} MB, esito {p.returncode}, {(time.time() - t) / 60:.1f} min', ' | '.join(log.strip().splitlines()[-1:])[:200]); ozio = time.time()
        if r.returncode == 0 and '--hevc' in l['fa']: [os.remove(f) for f in glob.glob(f'{W}/s*/*.mp4')] # delivered: the disk is small
    say('TEMPO SCADUTO: rilanciare')
def ritira():
    W = os.environ['INK_WORK']; S = f'{W}/consegne.json'; done = json.load(open(S)) if os.path.exists(S) else []; q = json.load(open(f'{ROOT}/{CODA}')); st = f'{W}/arrivi'
    for w in sorted({l['chi'] for l in q['lavori']}):
        if insist(lambda: git(ROOT, 'fetch', '-q', 'origin', f'+refs/heads/{OUT}{w}:refs/squadra/{w}'), 1).returncode: continue
        for n in git(ROOT, 'ls-tree', '--name-only', f'refs/squadra/{w}').stdout.split():
            if not n.endswith('.json') or n[:-5] in done: continue
            j = json.loads(git(ROOT, 'show', f'refs/squadra/{w}:{n}').stdout); B = b''.join(git(ROOT, 'show', f'refs/squadra/{w}:{p}', text=False).stdout for p in j['parti'])
            if hashlib.sha256(B).hexdigest() != j['sha']: print(j['id'], 'ROVINATO'); continue
            shutil.rmtree(st, ignore_errors=True); os.makedirs(st); tarfile.open(fileobj=io.BytesIO(apri(B, j['chiave']))).extractall(st, filter='data'); F = [os.path.relpath(f, st) for f in glob.glob(f'{st}/**/*', recursive=True) if os.path.isfile(f)]
            if j['fa'].startswith('gira'): # the pieces of a shot are replaced all together
                for d, s in {(os.path.dirname(f), os.path.basename(f)[:3]) for f in F if f.endswith('.mp4')}: [os.remove(o) for o in glob.glob(f'{W}/{d}/{s}_*.mp4')]
            for f in F: os.makedirs(os.path.dirname(f'{W}/{f}') or W, exist_ok=True); shutil.move(f'{st}/{f}', f'{W}/{f}')
            done.append(j['id']); json.dump(done, open(S, 'w')); print(j['id'], j['fa'], f'da {w}: {len(B) / 1e6:.0f} MB, {j["file"]} file, {j["minuti"]} min, esito {j["esito"]}', '|', open(f'{W}/log_{j["id"]}.txt').read().strip().splitlines()[-1][:160])
    miss = [f'{l["id"]}({l["chi"]})' for l in q['lavori'] if l['id'] not in done]; print('in attesa:', ' '.join(miss) or 'nessuno')
def assegna(*a):
    p = f'{ROOT}/{CODA}'; q = json.load(open(p)) if os.path.exists(p) else dict(fine=False, lavori=[])
    for chi, i, fa in zip(a[::3], a[1::3], a[2::3]): assert all(l['id'] != i for l in q['lavori']), i; q['lavori'].append(dict(id=i, chi=chi, fa=fa))
    open(p, 'w').write('{"fine": %s, "lavori": [\n%s\n]}\n' % (json.dumps(q['fine']), ',\n'.join(json.dumps(l, ensure_ascii=False) for l in q['lavori'])))
if __name__ == '__main__': dict(lavora=lambda n, m=112: lavora(n, float(m)), ritira=ritira, assegna=assegna)[sys.argv[1]](*sys.argv[2:])
