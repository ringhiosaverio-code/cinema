"""The script's 376 lines, untouched, with who says them, in what mood and through what.  -> episode_01/copione.json
Reads sceneggiature/secret-wars/ep01.md; nothing in there is ever changed."""
import json, os, re
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); MD = os.path.join(R, 'sceneggiature', 'secret-wars', 'ep01.md'); OUT = os.path.join(R, 'animation', 'episode_01', 'copione.json')
ROLE = {"REED, L'ARALDO": 'reed', 'REED': 'reed', 'JOHNNY, LA FIAMMA': 'johnny', 'JOHNNY': 'johnny', 'SUE, LA LAMA': 'sue', 'IL CANTASTORIE': 'cantastorie', 'IL BANDITORE': 'banditore', 'LA GUARDIA': 'guardia', 'LA DONNA DAI CAPELLI GRIGI': 'vera', 'LA RAGAZZA': 'rossa', 'IL VECCHIO': 'vecchio', "L'ALTRA": 'mirela2', 'UNA DONNA': 'donna', 'LA GUERCIA': 'guercia', "M'BAKU": 'mbaku', 'LA STRADA': 'coro:strada', 'LA FOLLA': 'coro:arena', 'LA PIAZZA': 'coro:piazza', 'IL MERCATO': 'coro:mercato', "L'ACCAMPAMENTO": 'coro:campo'}
# c calm, k cold, s sad, w warm, t tense, y wry, f fear, j joy, a angry; after the slash: how it sounds
MOODS = '''1.1 y 1.2 c/fuori 1.3 c/bocca 1.4 c 1.5 w 1.6 y 1.7 t 1.8 k 2.1 s/mente 3.1 j/arena 3.2 j 3.3 c 3.4 j 3.5 s 3.6 j/arena 3.7 j 3.8 j/arena 3.9 t 3.10 c 3.11 t 3.12 c 3.13 k 3.14 j/arena 3.15 s/piano 3.16 c 3.17 s 3.18 a 3.19 s/piano 3.20 j/arena 3.21 s/piano 3.22 y 3.23 y
4.1 j/disco 4.2 j/disco 4.3 w/piano 4.4 j/disco 4.5 y 4.6 t 4.7 f 4.8 f/piano 4.9 f 4.10 w/disco 4.11 w/piano 4.12 k/fiamma 4.13 y 4.14 y/fiamma 4.15 y 4.16 j/fiamma 4.17 t 4.18 k/fiamma 4.19 t/piano 4.20 y 4.21 k/fiamma 4.22 y 4.23 f 4.24 w 4.25 w 4.26 k/fiamma 5.1 f/piano
6.1 c 6.2 k 6.3 c 6.4 k 6.5 f 6.6 t 6.7 s 6.8 a 6.9 s 6.10 k 6.11 k 6.12 f 6.13 c 6.14 f/grido 6.15 k/piano 6.16 k 6.17 c 6.18 s 6.19 k 6.20 s 6.21 c 6.22 s 6.23 c 6.24 k 6.25 c 6.26 a 6.27 s 6.28 c 6.29 c 6.30 k 6.31 f 6.32 s 6.33 c 6.34 c/fiamma 6.35 k 6.36 s/fiamma 6.37 k 6.38 s/fiamma 6.39 k 6.40 k/fiamma 6.41 k 6.42 c 6.43 k
7.1 y 7.2 c 7.3 c 7.4 c 7.5 w 7.6 w 7.7 y 7.8 w 7.9 y 7.10 y 7.11 y 7.12 s/piano 7.13 t 7.14 w 7.15 t 7.16 s 7.17 t 7.18 s 7.19 k 7.20 s 7.21 t/piano 7.22 c 7.23 s 7.24 c 7.25 c 7.26 c 7.27 c 7.28 c 7.29 c 7.30 y 7.31 w 7.32 c 7.33 w
8.1 c 8.2 k 8.3 c 8.4 t 8.5 c 8.6 c 8.7 y 8.8 w 8.9 c 8.10 c 8.11 s 8.12 j 8.13 c 8.14 s 8.15 k 8.16 k 8.17 c 8.18 c 8.19 c 8.20 s/fuori 8.21 c/fuori
9.1 y 9.2 y 9.3 y 9.4 y 9.5 c 9.6 y 9.7 c 9.8 y 9.9 k/elmo 9.10 f 9.11 k/elmo 9.12 f 9.13 k/elmo 9.14 k 9.15 k/elmo 9.16 k/elmo 9.17 k 9.18 t/piano 9.19 c/piano 9.20 s/piano 9.21 s/piano 9.22 c/bocca 9.23 c 9.24 t 9.25 s 9.26 y 9.27 k 9.28 y
10.1 c 10.2 c 10.3 c 10.4 y 10.5 s 10.6 c 10.7 c 10.8 c 10.9 s 10.10 w 10.11 c 10.12 c 10.13 t 11.1 y 11.2 c 11.3 w 11.4 c 11.5 y 11.6 c 11.7 w 11.8 s 11.9 k/piano 11.10 s 11.11 t 11.12 s 11.13 c 11.14 w 11.15 s
12.1 c 12.2 k 12.3 c 12.4 y 12.5 c 12.6 c 12.7 c 12.8 c 12.9 k 12.10 k 12.11 c 12.12 k 13.1 c 13.2 y 13.3 c 13.4 y 13.5 c 13.6 y 13.7 c 13.8 s 13.9 c 13.10 y 13.11 k 13.12 s 13.13 k
14.1 k 14.2 c 14.3 c/arena 14.4 k 14.5 c 14.6 j/piano 14.7 f/piano 14.8 c 14.9 f/piano 14.10 s/lontano 14.11 s/lontano 14.12 k/piano 14.13 t 14.14 a 14.15 f 14.16 a/grido 14.17 a/grido 14.18 w/disco 14.19 w/disco 14.20 f/piano 14.21 s/piano 14.22 t 14.23 y/piano
15.1 c/bocca 15.2 c 15.3 w 15.4 c 15.5 k 15.6 s 15.7 k 15.8 w/piano 15.9 t 15.10 c 15.11 c 15.12 c 15.13 t 15.14 c 15.15 t 15.16 y 15.17 w/arena 15.18 k 15.19 c 15.20 y 15.21 t 15.22 s 15.23 c 15.24 y/fiamma 15.25 y 15.26 c 15.27 t 15.28 w 15.29 w 15.30 s 15.31 s 15.32 c 15.33 c 15.34 k 15.35 c 15.36 k
16.1 c 16.2 c 16.3 t 16.4 t 16.5 t 16.6 t 16.7 c 16.8 c 16.9 c 16.10 s 16.11 c 16.12 s 16.13 s 16.14 c/piano 16.15 s 16.16 y 16.17 j/galleria 16.18 j/galleria 16.19 y 16.20 s 16.21 s 16.22 j/scarica
17.1 w 17.2 y 17.3 w 17.4 y 17.5 y 17.6 k 17.7 c 17.8 c 17.9 k 17.10 c 17.11 c 17.12 c 17.13 c 17.14 t 17.15 k 17.16 t 17.17 k 17.18 f 17.19 c 17.20 k 17.21 s 17.22 j/grido 17.23 s 17.24 j
19.1 t 19.2 y 19.3 s 19.4 t 19.5 s 19.6 s 19.7 s 19.8 s 19.9 c 19.10 c 19.11 y 19.12 s 19.13 c 19.14 w 19.15 c 19.16 s 19.17 s 19.18 w 19.19 s 19.20 c 19.21 y 19.22 c 19.23 w 19.24 w 19.25 c 19.26 c 19.27 y 19.28 c 19.29 c 19.30 c 19.31 c 19.32 c 19.33 k 19.34 t/piano'''.split()
M = dict(zip(MOODS[::2], MOODS[1::2])); NAME = dict(c='calm', k='cold', s='sad', w='warm', t='tense', y='wry', f='fear', j='joy', a='angry')
PAUSE = {'pausa': .75, 'a lui, più piano': .6, 'gli altri sei se li tiene per sé': .9, 'tossisce': .7, 'a Irina': .8, 'si guarda le mani': .9, 'quasi ride': .45, 'manda giù': .6, 'qualche gradino': 1.1, 'un cucchiaio': .9, 'guarda la prima': .9, 'posa la palla di vetro, piano': 1., 'altre voci, più lontane': .9, 'la capsula': .12, 'si alza': .7, 'senza voltarsi': .8, 'li riapre': .5}
# how names are pronounced (only for the voices: the script's text stays as it is)
SAY = [('Grazie, tesoro.', 'Grazie tesoro!'), ('NO-MAD! NO-MAD! NO-MAD!', 'Nòmad! Nòmad! Nòmad!'), ('Steve', 'Stìv'), ('Johnny', 'Gionni'), ('DOOM', 'Dum'), ('Battleworld', 'Bàttol uòrld'), ('Iron Man', 'Àiron Men'), ('Rogers', 'Ròggers'), ('Okay', 'Ochèi'), ('okay', 'ochèi'), ("M'Baku", 'Embàku'), ('Sipho', 'Sifo'), ('Themba', 'Temba'), ('Saint-Amant', 'Sentamàn'), ('Heike', 'Àiche'), ('Sue', 'Siu'), ('Ben Grimm', 'Ben Grim'), ('mess—', 'mess'), ('Bravi… tut…', 'Bravi, tut'), ('equivo—', 'equivo'), ('…', '...'), ('—', '...'), ('“', ''), ('”', '')]
def main():
    L = open(MD, encoding='utf8').read().split('\n'); st = [i for i, x in enumerate(L) if re.match(r'^###? SCENA \d+', x)] + [next(i for i, x in enumerate(L) if i > 1900 and re.match(r'^#+ ', x) and 'SCENA' not in x)]; res = {}
    for s in range(19):
        k = 0; i = st[s]
        while i < st[s + 1]:
            m = re.match(r'^\*\*([^*]+)\*\*\s*(\*\(([^)]*)\)\*)?\s*:?\s*(.*)$', L[i].strip())
            if m and i + 1 < st[s + 1] and L[i + 1].strip().startswith('«'):
                j = i + 1; t = []
                while L[j].strip(): t.append(L[j].strip()); j += 1
                k += 1; raw = ' '.join(t); id_ = f'{s + 1}.{k}'; seg = re.split(r'»\s*\*\(([^)]*)\)\*\s*«?', raw.replace('*sua*', 'sua')); parts = []
                for a in range(0, len(seg), 2):
                    x = seg[a].strip('«» ')
                    if x:
                        for u, v in SAY: x = x.replace(u, v)
                        parts.append([x, 1, 0])
                    if a + 1 < len(seg) and parts: parts[-1][2] = PAUSE.get(seg[a + 1], .6)
                parts[-1][2] = 0; md = M[id_].split('/'); role = ROLE.get(m.group(1).strip().rstrip(':'), m.group(1).strip().rstrip(':').lower()); text = ' '.join(x.strip('«» ') for x in seg[::2]).strip()
                if id_ == '1.8': parts[0][2] = 1.5
                res[id_] = dict(role=role, line=i + 1, mode=(m.group(3) or ''), text=text, say=parts, mood=NAME[md[0]], fx=md[1] if len(md) > 1 else None); i = j
            else: i += 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(res, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, indent=0); print(len(res), 'battute ->', OUT, sorted({v['role'] for v in res.values()}))
if __name__ == '__main__': main()
