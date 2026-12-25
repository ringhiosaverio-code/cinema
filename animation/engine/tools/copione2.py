"""Episode 2: one text, written once. episode_02/copione/S*.txt -> copione.json (what the engine, the voices and the subtitles read).
  python copione2.py            check and compile          python copione2.py --leggi 104   a scene, as it is written
# 104 | Title | PLACE — TIME      ~ what happens (for who reads)      who>to:mood/sound words, with [.5] for a silence
moods: c calm, k cold, s sad, w warm, t tense, y wry, f fear, j joy, a angry"""
import glob, hashlib, json, os, re, sys
AN = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); E2 = os.path.join(AN, 'episode_02')
NAME = dict(c='calm', k='cold', s='sad', w='warm', t='tense', y='wry', f='fear', j='joy', a='angry'); LINE = re.compile(r'^([a-z0-9_:]+?)(?:>([a-z0-9_]+))?:([ckswtyfja])(?:/([a-z]+))? (.+)$')
# only for the voices: the text stays as it is
SAY = [(r'\bAvengers\b', 'Avèngers'), (r'\bBarnes\b', 'Barns'), (r'\bBuchanan\b', 'Biucànan'), (r'\bBuck\b', 'Bac'), (r'\bJohn\b', 'Gion'), (r'\bLang\b', 'Leng'), (r'\bRichards\b', 'Rìciards'), (r"\bT'Challa\b", 'Ticiàlla'), (r'\bWalker\b', 'Uòlker'), (r'\bIne[sz]\b', 'Ìnes'), (r'\bReece\b', 'Riis'), (r'\bSteve\b', 'Stìv'), (r'\bJohnny\b', 'Gionni'), (r'\bRogers\b', 'Ròggers'), (r'\bBattleworld\b', 'Bàttol uòrld'), (r'\bSam\b', 'Sem'), (r'\bJoaquin\b', 'Uachìn'), (r"\bM'Baku\b", 'Embàku'), (r'\bNomad\b', 'Nòmad'), (r'\bOkay\b', 'Ochèi'), (r'\bokay\b', 'ochèi'), (r'\bSue\b', 'Siu'), (r'\bFranklin\b', 'Frènclin'), (r'\bReed\b', 'Rid'), (r'\bTony\b', 'Toni'), (r'\bPeter\b', 'Pìter'), (r'\bMay\b', 'Mei'), (r'\bMJ\b', 'Emgèi'), (r'\bWade\b', 'Uèid'), (r'\bWong\b', 'Uong'), (r'\bBucky\b', 'Bachi'), (r'\bJames\b', 'Geims'), (r'\bGwen\b', 'Guen'), (r'\bOwen\b', 'Ouen'), (r'\bPeggy\b', 'Peghi'), (r'\bCarol\b', 'Chèrol'), (r'\bCassie\b', 'Chèssi'), (r'\bKate\b', 'Cheit'), (r'\bHope\b', 'Houp'), (r'\bHank\b', 'Enc'), (r'\bScott\b', 'Scot'), (r'\bJean\b', 'Gin'), (r'\bKurt\b', 'Curt'), (r'\bKitty\b', 'Chitti'), (r'\bBobby\b', 'Bobbi'), (r'\bCharles\b', 'Ciàrls'), (r'\bMarie\b', 'Marì'), (r'\bDoom\b', 'Dum'), (r'\bIron Man\b', 'Àiron Men'), (r'\bOsborn\b', 'Òsborn'), (r'\bLogan\b', 'Lògan'), (r'\bThor\b', 'Tor'), (r'\bShuri\b', 'Sciùri'), (r'\bJarvis\b', 'Giàrvis'), (r'\bWanda\b', 'Uonda'), (r'\bBrooklyn\b', 'Bruclin'), (r'\bQueens\b', 'Cuìns'), (r'\bIngram Street\b', 'Ìngram Strìt'), (r'\bWatson\b', 'Uòtson'), (r'\bNat\b', 'Nat'), (r'\bDanvers\b', 'Dènvers'), (r'\bStark\b', 'Stàrc'), (r'\bNorman\b', 'Nòrman'), (r'\bx\b', 'ics'), ('…', '...'), ('—', '...'), ('[“”«»]', '')]
def leggi():
    R = {}; S = []; bad = []
    for f in sorted(glob.glob(f'{E2}/copione/S*.txt')):
        n = None
        for i, l in enumerate(open(f, encoding='utf8').read().split('\n')):
            if not l.strip() or l[0] in '@~': continue
            if l[0] == '#': n, tit, luo = [x.strip() for x in l[1:].split('|')]; k = 0; S.append(dict(n=int(n), titolo=tit, luogo=luo, file=os.path.basename(f))); continue
            m = LINE.match(l)
            if not m: bad.append(f'{os.path.basename(f)}:{i + 1}: {l[:70]}'); continue
            k += 1; w, to, mo, fx, t = m.groups(); q = re.split(r'\s*\[([\d.]+)\]\s*', t); say = []
            for a in range(0, len(q), 2):
                x = q[a].strip()
                for u, v in SAY: x = re.sub(u, v, x)
                say.append([x, 1, float(q[a + 1]) if a + 1 < len(q) else 0])
            d = dict(role=w, to=to, text=re.sub(r'\s*\[[\d.]+\]', '', t), say=say, mood=NAME[mo], fx=fx); d['key'] = hashlib.md5(json.dumps([w, say, mo, fx], ensure_ascii=False).encode()).hexdigest()[:10]; R[f'{n}.{k}'] = d
    return R, S, bad
if __name__ == '__main__':
    if '--leggi' in sys.argv:
        n = sys.argv[-1]
        for f in glob.glob(f'{E2}/copione/S*.txt'):
            t = open(f, encoding='utf8').read(); i = t.find(f'# {n} |')
            if i < 0: continue
            j = t.find('\n# ', i + 3); k = 0
            for l in t[i:j if j > 0 else None].split('\n'): m = LINE.match(l); k += bool(m); print((f'{k}. ' if m else '') + l)
        sys.exit()
    R, S, bad = leggi(); json.dump(R, open(f'{E2}/copione.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0); json.dump(S, open(f'{E2}/scene.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0); c = sum(len(d['text']) for d in R.values())
    print(f'{len(S)} scene, {len(R)} battute, {c} caratteri, circa {c / 507:.0f} minuti al passo dell\'episodio 1; ruoli:', *sorted({d['role'] for d in R.values()})); [print('  NON CAPITA', b) for b in bad]
