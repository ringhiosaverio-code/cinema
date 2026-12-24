"""One face for each of them. Every line: name | shape of the bones | eyebrows, how thick | the expression it falls back to, how much.
The traits come from the way the comics draw the character (jaw, nose, eyes, forehead), never from the portrait of a real person"""
import numpy as np
BROWS = dict(dritte=[(9.5, 47.5), (15.5, 49), (23, 50.2), (31, 51), (39, 50.8), (46, 48.8), (51.5, 46)], arco=[(10.5, 45), (15, 48.4), (21.5, 52.6), (29, 56), (37, 56.2), (44.5, 52), (50.5, 45.4)], cupe=[(8, 43), (14, 45.6), (21, 47.8), (29, 49.6), (37.5, 50), (45, 47.6), (51.5, 43)],
             tese=[(8, 41.5), (14.5, 45.2), (22, 49.6), (31, 54), (39.5, 56), (46.5, 53.5), (52.5, 48.5)], tristi=[(10.5, 52.5), (16, 53), (23, 52.6), (31, 51), (39, 48), (46, 44.4), (51, 40.4)], tonde=[(12, 47), (17, 50), (23.5, 52.6), (30.5, 53.6), (37.5, 52.4), (43.5, 49), (48, 44.6)])
TABLE = """
steve | head-square .85 chin-width .6 chin-cleft .8 chin-prominent .4 nose-greek .7 eyebrows-trans-down .35 mouth-scale-horiz .3 cheek-bones .3 forehead-scale-vert -.25 | cupe 1.35 | serio .3
tony | head-invertedtriangular .55 nose-hump .7 nose-scale-horiz -.2 nose-scale-vert .15 eye-bag .55 eye-scale .4 mouth-scale-horiz .15 cheek-inner -.25 forehead-scale-vert .2 chin-prominent .2 | arco 1.3 | mezzo .35
stark | head-invertedtriangular .55 nose-hump .7 nose-scale-horiz -.2 nose-scale-vert .15 eye-bag .55 eye-scale .4 mouth-scale-horiz .15 cheek-inner -.25 forehead-scale-vert .2 chin-prominent .2 | arco 1.3 | mezzo .2
reed | head-rectangular .8 head-scale-vert .25 forehead-scale-vert .4 nose-scale-vert .6 nose-scale-horiz -.15 chin-height .6 cheek-volume -.4 chin-width .25 eye-scale .05 | dritte 1.0 | dubbio .25
johnny | head-invertedtriangular .4 nose-point-up .7 nose-curve-concave .6 nose-scale-vert -.3 mouth-scale-horiz .5 mouth-dimples-in .9 chin-cleft .5 eye-scale .4 cheek-bones .5 | arco .95 | sorriso .3
zemo | head-scale-horiz -.5 head-diamond .4 nose-curve-convex .9 nose-hump .6 nose-point-down .7 nose-scale-vert .5 mouth-upperlip-volume -.7 mouth-lowerlip-volume -.6 cheek-bones .8 cheek-volume -.5 forehead-scale-vert .3 eye-scale .1 | tese .8 | dubbio .3
owen | head-oval .6 chin-prominent -.8 chin-prognathism -.4 eye-corner2-down .9 nose-volume .6 nose-point-width .5 ear-scale .5 ear-wing .8 mouth-angles-down .4 eyebrows-trans-up .4 | tristi .85 | paura .25
kristoff | eye-scale .5 ear-wing .8 nose-point-up .4 head-triangular .3 cheek-volume -.2 | dritte 1.1 | serio .25
carl | head-round .9 cheek-volume .7 nose-point-up .6 mouth-scale-horiz -.2 eye-scale .3 | tonde .8 | dolce .2
luka | head-oval .6 eye-scale .4 nose-scale-vert .2 eye-corner2-down .4 ear-scale .3 | tristi 1.0 | triste .2
cantastorie | head-scale-horiz -.45 head-oval 1. eye-scale .35 eye-trans-out .5 nose-scale-vert .4 nose-scale-horiz -.5 mouth-scale-horiz -.35 cheek-bones .5 forehead-scale-vert .5 | arco .6 | vuoto .2
danil | head-rectangular .4 nose-volume .7 nose-scale-horiz .4 mouth-scale-horiz .4 mouth-lowerlip-volume .4 ear-wing .6 chin-width .2 eye-scale .15 | cupe 1.4 | stanco .2
dragan | head-square .9 head-fat .3 chin-width .8 nose-scale-horiz .7 nose-width2 .5 eyebrows-trans-down .6 forehead-scale-vert -.4 mouth-upperlip-volume -.4 | cupe 1.8 | duro .3
walt | head-rectangular .6 nose-scale-vert .7 nose-volume .6 ear-scale .8 ear-lobe .6 mouth-scale-horiz .3 eye-scale -.1 cheek-volume -.4 | tonde 1.5 | dolce .25
banditore | head-triangular .9 cheek-volume .7 neck-double .5 mouth-scale-horiz .7 nose-point-width .7 nose-point-up .3 eye-scale -.1 | arco 1.2 | sorriso .3
osk | head-scale-vert .5 head-scale-horiz -.3 nose-scale-vert .8 nose-point-down .5 chin-height .4 cheek-volume -.6 ear-scale .4 | tristi 1.2 | dubbio .3
mbaku | head-round .4 chin-width .7 nose-scale-horiz .7 nose-width2 .4 mouth-lowerlip-volume .7 mouth-scale-horiz .4 cheek-bones .6 eyebrows-trans-down .3 | cupe 1.4 | duro .25
sue | head-oval .8 cheek-bones .6 nose-scale-horiz -.4 nose-point-up .25 mouth-lowerlip-volume .5 mouth-cupidsbow .6 chin-triangle .15 eye-scale .35 | arco .7 | calmo .2
emerald | head-invertedtriangular 1. chin-triangle .7 chin-prominent .4 cheek-bones 1. cheek-volume -.5 nose-scale-vert .5 nose-curve-convex .5 nose-point-down .35 eye-corner2-up 1. mouth-scale-horiz .35 | tese .8 | mezzo .3
heike | head-round .7 cheek-volume .6 nose-point-up .5 nose-scale-vert -.3 mouth-scale-horiz -.15 mouth-cupidsbow .6 eye-scale .25 chin-height -.3 | tonde .8 | dolce .25
zora | head-round .9 cheek-volume .7 nose-volume .8 nose-point-width .7 chin-prominent .5 mouth-scale-horiz .2 eye-scale -.1 | tonde .9 | dolce .25
irina | head-rectangular .6 eye-bag .7 nose-scale-vert .5 nose-hump .4 cheek-volume -.5 eye-corner2-down .6 mouth-scale-horiz -.15 | tristi .9 | triste .3
vera | head-oval .6 nose-hump .7 nose-scale-vert .3 cheek-bones .8 mouth-upperlip-volume -.5 chin-prominent .3 eye-scale .1 | dritte .9 | serio .2
mirela | head-diamond .8 nose-scale-horiz .3 nose-point-width .4 mouth-scale-horiz .4 mouth-lowerlip-volume .5 eye-scale .4 eye-trans-out .3 cheek-bones .4 | cupe 1.1 | paura .15
guercia | head-square .8 chin-width .5 nose-hump .8 nose-curve-convex .4 cheek-bones .5 mouth-scale-horiz .3 chin-prominent .3 | cupe 1.25 | duro .25
ruta | head-rectangular .3 nose-scale-horiz .5 nose-volume .5 mouth-scale-horiz .5 chin-width .4 eye-scale .05 cheek-volume .3 | dritte 1.2 | mezzo .3
jean | head-oval .5 eye-scale .5 cheek-bones .6 nose-point-up .45 nose-scale-horiz -.25 mouth-lowerlip-volume .4 mouth-cupidsbow .4 chin-triangle .2 | arco .75 | dolce .15
parker | head-round .5 nose-scale-vert -.25 nose-point-width .5 nose-volume .3 mouth-scale-horiz -.25 mouth-lowerlip-volume .5 chin-width .3 eye-scale .45 ear-wing .6 cheek-inner .4 | dritte 1.15 | dubbio .15
maestro | head-round .7 eye-scale .55 eye-trans-out .5 nose-scale-horiz .3 nose-hump .2 mouth-scale-horiz -.1 chin-height -.3 chin-cleft .5 cheek-volume .5 forehead-scale-vert .2 | tristi 1.0 | dolce .3
filo | head-rectangular .45 head-scale-vert .25 chin-height .05 nose-scale-vert .5 nose-hump .4 nose-scale-horiz -.3 mouth-scale-horiz .4 eye-scale .15 cheek-bones .5 cheek-inner .3 | cupe 1.55 | mezzo .25
miles | head-oval .6 mouth-lowerlip-volume .6 nose-scale-horiz .3 eye-scale .45 cheek-bones .3 | dritte 1.2 | calmo .1
ned | head-round 1. cheek-volume .9 nose-point-width .5 mouth-scale-horiz .3 mouth-angles-up .5 eye-scale .05 | tonde 1.0 | sorriso .3
sam | head-oval .7 chin-prominent .5 nose-scale-horiz .35 mouth-dimples-in .7 mouth-scale-horiz .3 cheek-bones .3 | dritte 1.1 | calmo .15
torres | head-diamond .5 nose-hump .5 eye-scale .35 chin-width .4 mouth-lowerlip-volume .5 ear-wing .3 | cupe 1.4 | sorriso .25
bucky | head-square .6 chin-cleft 1. chin-width .5 eye-bag .5 mouth-lowerlip-volume .6 cheek-inner -.35 nose-greek .3 eye-trans-out .2 | cupe 1.3 | stanco .2
banner | head-round .5 eye-bag .7 nose-volume .8 nose-scale-horiz .4 nose-point-width .4 eyebrows-trans-down .3 mouth-lowerlip-volume .3 cheek-volume .3 | tristi 1.45 | stanco .25
strange | head-diamond 1. cheek-bones 1. cheek-volume -.6 head-scale-vert .4 nose-scale-vert .5 nose-scale-horiz -.3 eye-corner2-up .5 forehead-scale-vert .25 mouth-upperlip-volume -.4 | tese 1.0 | dubbio .2
wong | head-round .9 head-fat .5 nose-scale-horiz .5 mouth-scale-horiz .15 mouth-angles-down .4 eyebrows-trans-down .2 ear-lobe .5 | dritte .95 | serio .3
namor | head-invertedtriangular .9 cheek-bones .9 eye-corner2-up 1. nose-curve-convex .5 chin-triangle .5 forehead-scale-vert .3 ear-shape-pointed 1. | tese 1.25 | duro .2
shangchi | head-square .6 chin-width .5 cheek-bones .6 mouth-lowerlip-volume .4 nose-scale-vert .1 ear-wing .2 | dritte 1.35 | calmo .2
logan | head-square .8 head-scale-horiz .4 nose-hump .7 nose-scale-horiz .3 eyebrows-trans-down .9 forehead-scale-vert -.6 chin-width .7 mouth-angles-down .4 eye-scale -.1 | cupe 1.8 | ira .22
thor | head-rectangular .6 chin-prominent .6 chin-width .4 nose-greek 1. cheek-bones .6 eyebrows-trans-down .5 mouth-scale-horiz .2 | dritte 1.4 | serio .2
loki | head-invertedtriangular .6 head-scale-horiz -.3 forehead-scale-vert .45 cheek-bones .9 nose-scale-horiz -.4 nose-scale-vert .4 mouth-upperlip-volume -.5 mouth-scale-horiz .2 eye-corner2-up .4 chin-triangle .2 | tese .7 | mezzo .4
scott | head-oval .5 mouth-dimples-in 1. mouth-angles-up .5 nose-scale-horiz .2 eye-corner2-down .4 chin-cleft .5 cheek-volume .2 ear-wing .3 | tonde 1.1 | sorriso .3
james | chin-cleft .4 head-square .4 eye-scale .4 nose-greek .4 cheek-volume .3 | dritte 1.1 | serio .2
franklin | head-oval .7 eye-scale .6 forehead-scale-vert .5 nose-point-up .4 ear-scale .2 | arco .8 | dolce .2
billy | head-round .5 eye-scale .5 cheek-volume .4 nose-scale-horiz .2 | tristi 1.0 | dolce .2
tommy | head-triangular .5 nose-point-up .6 ear-wing .7 mouth-scale-horiz .4 eye-scale .3 | tese .9 | mezzo .4
magneto | head-rectangular .6 cheek-bones .8 nose-curve-convex .7 nose-scale-vert .5 chin-prominent .4 forehead-scale-vert .4 eyebrows-trans-down .5 mouth-upperlip-volume -.6 cheek-volume -.4 | tese 1.6 | duro .25
gambit | head-diamond .7 chin-cleft .7 nose-hump .3 mouth-scale-horiz .35 cheek-bones .6 eye-corner2-down .3 | tese 1.25 | mezzo .4
xavier | head-oval 1. forehead-scale-vert .6 nose-scale-vert .4 nose-hump .3 cheek-bones .7 ear-scale .4 eye-scale .1 mouth-upperlip-volume -.3 | tese 1.1 | calmo .2
ciclope | head-rectangular .9 chin-width .5 chin-prominent .5 nose-greek .5 mouth-scale-horiz -.2 mouth-lowerlip-volume -.2 | dritte 1.1 | serio .3
ross | head-square .5 head-rectangular .5 nose-volume .6 nose-scale-vert .4 chin-prominent .6 eyebrows-trans-down .7 mouth-angles-down .6 | cupe 1.6 | ira .25
fisk | head-round .7 head-fat .7 neck-double .7 chin-width .6 nose-scale-horiz .4 nose-volume .3 eyebrows-trans-down .5 mouth-scale-horiz -.15 ear-scale -.3 eye-scale -.2 | cupe .8 | serio .3
osborn | head-diamond .6 cheek-bones 1. cheek-volume -.6 chin-prominent .6 chin-triangle .3 mouth-scale-horiz .8 mouth-angles-up .4 nose-hump .5 nose-point-down .3 eye-scale .2 | tese 1.2 | mezzo .4
galactus | head-rectangular .7 chin-width .5 chin-prominent .5 cheek-bones .8 nose-greek .9 nose-scale-vert .3 eyebrows-trans-down .5 | tese 1.4 | vuoto .3
walker | head-square 1. chin-width .9 chin-cleft .6 nose-scale-horiz .4 nose-point-width .3 mouth-upperlip-volume -.6 forehead-scale-vert -.3 eye-scale -.1 | cupe .9 | serio .35
alexei | head-round .8 cheek-volume .7 nose-volume 1. nose-scale-horiz .5 eyebrows-trans-down .4 mouth-scale-horiz .3 | tonde 1.8 | sorriso .2
starlord | head-round .5 chin-cleft .8 nose-point-width .4 nose-point-up .4 cheek-volume .4 mouth-scale-horiz .25 eye-scale .15 | dritte 1.05 | mezzo .35
talokanil | nose-curve-convex 1. nose-hump .8 nose-scale-vert .3 cheek-bones 1. mouth-lowerlip-volume .6 eye-corner2-up .5 head-diamond .4 forehead-trans-backward .5 | dritte 1.0 | duro .2
cavaliere | head-rectangular .7 nose-hump 1. nose-scale-vert .5 chin-prominent .6 cheek-volume -.5 eyebrows-trans-down .4 | cupe 1.3 | stanco .25
corretto | head-oval .9 nose-greek .6 mouth-angles-up .6 cheek-bones .3 eye-scale .2 | arco .8 | sorriso .4
vigilante | chin-width .9 head-square .7 chin-prominent .5 nose-scale-horiz .4 mouth-angles-down .5 mouth-upperlip-volume -.4 | cupe 1 | duro .3
may | head-oval .5 nose-scale-vert .35 nose-hump .35 mouth-scale-horiz .5 mouth-angles-up .4 cheek-bones .7 chin-prominent .3 eye-scale .3 | arco .8 | sorriso .25
mj | head-oval .7 cheek-bones .8 mouth-lowerlip-volume .8 mouth-upperlip-volume .4 nose-scale-horiz .3 eye-scale .2 eyebrows-trans-down .2 | dritte 1.3 | dubbio .3
carol | head-square .6 chin-width .4 chin-prominent .3 nose-scale-vert .15 nose-greek .4 mouth-scale-horiz .35 cheek-bones .4 eye-scale .1 | dritte .95 | mezzo .3
shuri | head-diamond .8 cheek-bones .9 eye-scale .4 nose-scale-horiz .3 chin-triangle .3 mouth-lowerlip-volume .5 forehead-scale-vert .3 | arco .9 | serio .15
ramonda | head-oval .7 cheek-bones .8 nose-flaring .5 mouth-lowerlip-volume .6 nose-scale-vert .2 eye-corner2-up .3 | arco .7 | serio .2
cassie | head-round .6 nose-point-up .7 nose-scale-vert -.35 eye-scale .55 mouth-scale-horiz -.1 cheek-volume .4 mouth-dimples-in .5 | tonde .9 | dolce .25
kamala | head-oval .6 nose-hump .55 nose-scale-horiz .2 nose-scale-vert .15 eye-scale .55 mouth-lowerlip-volume .5 mouth-scale-horiz .2 | cupe 1.35 | sorriso .25
kate | head-square .5 nose-scale-horiz .3 nose-point-width .3 mouth-lowerlip-volume .7 cheek-bones .3 eye-scale .25 eyebrows-trans-down .3 chin-width .2 | dritte 1.4 | mezzo .35
hope | head-diamond .8 cheek-bones 1. eye-corner2-up .7 nose-scale-vert .25 nose-scale-horiz -.35 mouth-scale-horiz .2 cheek-volume -.3 | tese .9 | serio .2
yelena | head-round .8 nose-volume .6 nose-point-width .5 nose-point-up .3 mouth-scale-horiz -.15 mouth-lowerlip-volume .5 cheek-volume .6 eye-scale .15 | dritte .9 | mezzo .35
natasha | head-invertedtriangular .4 mouth-lowerlip-volume 1. mouth-upperlip-volume .8 nose-point-up .3 nose-scale-horiz -.2 eye-corner2-up .6 cheek-volume .2 eye-scale .2 | arco .9 | calmo .2
wanda | head-round .4 cheek-bones .7 eye-scale .45 eye-trans-out .4 nose-point-up .2 nose-scale-horiz .15 mouth-cupidsbow .6 chin-triangle .2 | arco .85 | triste .25
peggy | head-square .5 chin-width .4 chin-cleft .4 nose-scale-horiz .15 mouth-cupidsbow 1. mouth-lowerlip-volume .5 eye-scale .25 cheek-volume .3 | arco .75 | serio .15
storm | head-diamond .7 cheek-bones 1. forehead-scale-vert .5 eye-corner2-up .7 nose-scale-horiz .3 mouth-lowerlip-volume .7 mouth-upperlip-volume .4 | tese .8 | serio .2
rogue | head-invertedtriangular .7 cheek-bones .5 nose-point-up .5 mouth-scale-horiz .4 mouth-upperlip-volume .6 eye-scale .45 nose-curve-concave .4 | dritte 1.05 | triste .2
mystica | head-diamond .9 cheek-bones .9 eye-corner2-up .8 chin-triangle .4 nose-scale-horiz -.2 mouth-lowerlip-volume .5 | tese .7 | mezzo .25
shalla | head-oval 1. cheek-bones 1. forehead-scale-vert .5 nose-greek .7 nose-scale-horiz -.3 eye-corner2-up .4 | arco .6 | vuoto .2
ava | head-diamond .5 eyebrows-trans-down .5 nose-hump .4 eye-scale .2 mouth-scale-horiz -.15 mouth-lowerlip-volume .3 cheek-inner -.2 | cupe 1.25 | dolore .2
alabianca | head-square .4 nose-scale-vert .2 nose-point-up .3 cheek-bones .5 mouth-scale-horiz .2 chin-width .3 | dritte 1.0 | serio .2
dora | head-oval .8 cheek-bones 1. nose-scale-horiz .3 mouth-lowerlip-volume .7 mouth-upperlip-volume .3 eye-corner2-up .4 forehead-scale-vert .4 | arco .8 | serio .25
"""
PAINT = """
sue .5 .10 #b5776c 1.15 | emerald 1.1 .02 #5e2433 1.6 | heike .25 .40 #b8655c 1.05 | zora .1 .55 #a5605a .9 | irina .15 .05 #a87368 .95 | vera .1 .08 #a06a60 .9 | mirela .3 .15 #a85a50 1.1 | guercia .1 .10 #8a5146 1. | ruta .15 .25 #9a5a4c 1.
jean .5 .22 #bd6a5c 1.2 | may .5 .18 #a8564c 1.15 | mj .55 .06 #94564c 1.45 | carol .45 .12 #bb7468 1.05 | shuri .5 .04 #7a4440 1.2 | ramonda .8 .04 #7c3440 1.35 | cassie .4 .38 #c0736a 1.15 | kamala .55 .16 #a05a50 1.3 | kate .75 .10 #b0625c 1.35 | hope .95 .06 #b3685c 1.3
yelena .35 .30 #bf7a6c 1. | natasha 1.0 .10 #ad3f3c 1.45 | wanda .8 .20 #a8504a 1.4 | peggy .9 .28 #b4262a 1.5 | storm .8 .02 #7d3a3c 1.4 | rogue .9 .12 #8f3f42 1.45 | mystica .9 0 - 1.4 | shalla .6 0 - 1.1 | ava .5 .05 #9a5c50 1.3 | alabianca .3 .14 #a8635a 1. | dora .7 .02 #703a3a 1.3
"""
PAINT = {q.split()[0]: q.split()[1:] for l in PAINT.strip().split('\n') for q in l.split('|')}
CHILD = 'kristoff carl luka billy tommy james franklin'.split(); FACES = {}
def load(mf):
    """the traits are pushed as a cartoonist pushes them: 1.65 times what the bones would say, a little less for children"""
    top = lambda q: .95 if 'eye-scale' in q else 1.15 if 'mouth-scale' in q or 'hump' in q else 1.5
    for l in TABLE.strip().split('\n'):
        n, m, b, r = (q.strip() for q in l.split('|')); b, w = b.split(); r, k = r.split(); K = 1.25 if n in CHILD else 1.65; FACES[n] = dict(morphs={q: float(np.clip(v * K, -top(q), top(q))) for q, v in mf(m).items()}, browp=BROWS[b], brow=float(w), rest=(r, float(k)))
        if n in PAINT: g, bl, lp, lw = PAINT[n]; FACES[n]['paint'] = dict(wing=float(g), blush=float(bl), lips=None if lp == '-' else lp, lidw=float(lw))
# ---- the build: how the body is carved. Lean and cut for those who fight, plain for those who bake bread
_A = 'torso-vshape {v} torso-muscle-dorsi {d} torso-muscle-pectoral {c} upperarm-shoulder-muscle {s} upperarm-muscle {b} lowerarm-muscle {f} upperleg-muscle {q} lowerleg-muscle {g} stomach-tone 1. measure-waist-circ -{w} upperarm-fat -.5 upperleg-fat -.4'
_b = lambda mu, we, sc, ideal=1., **q: (dict(muscle=mu, weight=we, ideal=ideal, sculpt=sc), _A.format(**{**dict(v=0, d=0, c=0, s=0, b=0, f=0, q=0, g=0, w=0), **q}))
BUILD = dict(
    agile=_b(.96, .20, 1.15, v=.60, d=.50, c=.35, s=.45, b=.30, f=.35, q=.20, g=.35, w=.40),   # an acrobat: all cord, narrow waist
    eroe=_b(1., .36, 1.15, v=.80, d=.75, c=.65, s=.70, b=.55, f=.45, q=.35, g=.40, w=.35),     # the soldier of the covers
    colosso=_b(1., .56, 1.1, v=.70, d=.90, c=.80, s=.90, b=.80, f=.55, q=.45, g=.45, w=.15),
    asciutto=_b(.74, .24, .75, v=.35, d=.25, c=.15, s=.25, b=.15, f=.20, q=.10, g=.20, w=.25), # swordsmen and sorcerers
    ragazzo=_b(.70, .20, .70, v=.30, d=.20, c=.10, s=.20, b=.12, f=.15, q=.10, g=.20, w=.20),
    atleta=_b(.74, .26, .70, v=.12, d=.15, c=0, s=.25, b=.12, f=.12, q=.20, g=.25, w=.25),     # women who fight
    forte=_b(.90, .34, .85, v=.25, d=.30, c=0, s=.45, b=.35, f=.25, q=.35, g=.35, w=.20))
WHO = dict(agile='parker maestro filo shangchi gambit nightcrawler starlord', eroe='steve sam bucky torres walker johnny ciclope namor logan talokanil vigilante', colosso='mbaku thor ross galactus legionario', asciutto='zemo strange loki magneto scott osborn', ragazzo='miles tommy', atleta='sue natasha yelena kate hope jean rogue wanda mystica ava alabianca shuri kamala shalla', forte='carol storm dora guercia')
WHO = {n: k for k, v in WHO.items() for n in v.split()}
