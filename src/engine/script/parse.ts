/**
 * SCRIPT – reads a screenplay written in plain Italian and turns it into beats that can be staged.
 *
 *   # Titolo                              ## Arena, notte
 *   ALDRIC (deciso) -> TOBIAS: Resta giù!        (Aldric attacca la belva)        *esplosione*        > Un anno dopo
 *
 * Longer prose works too: every sentence is searched for people and verbs. Nothing here knows which story it is reading:
 * names and places come from outside.
 */
import { lineId, linesOf } from './lines';
import { MUSIC, musicId } from './music';

export type Mood = 'neutral' | 'ask' | 'angry' | 'shout' | 'sad' | 'cry' | 'tender' | 'whisper' | 'fear' | 'shock' | 'cold' | 'irony' | 'joy' | 'stern' | 'doubt' | 'strain' | 'awe' | 'plead';
export type Act = 'enter' | 'exit' | 'approach' | 'walk' | 'run' | 'jump' | 'fly' | 'land' | 'attack' | 'fight' | 'block' | 'dodge' | 'power' | 'fall' | 'rise' | 'kneel' | 'hug' | 'give' | 'take' | 'show' | 'point' | 'look' | 'turn' | 'cry' | 'laugh' | 'smile' | 'angry' | 'scared' | 'shock' | 'cheer' | 'think' | 'nod' | 'no' | 'vanish' | 'appear' | 'raise' | 'sing' | 'caress' | 'sit' | 'break';
export type SetFx = 'boom' | 'quake' | 'bolt' | 'light' | 'dark' | 'crack' | 'cheer' | 'glass' | 'silence' | 'wind' | 'fire' | 'bell' | 'magic';
export interface Say { k: 'say'; /** stable name of the line, given at the end of the reading */ id?: string; who: string; to?: string; mood: Mood; how: string; text: string; off?: boolean; line: number }
export interface Do { k: 'do'; who: string[]; act: Act; to?: string; text: string; line: number; how?: 'fast' | 'slow' }
export interface Fx { k: 'fx'; fx: SetFx; text: string; line: number }
export interface Caption { k: 'caption'; text: string; line: number }
export type Beat = Say | Do | Fx | Caption;
export interface SceneDoc { title: string; place: string; night: boolean; memory: boolean; beats: Beat[]; cast: string[]; music?: string; line: number }
export interface Problem { line: number; text: string; fix?: string }
export interface Script { title: string; sub: string; scenes: SceneDoc[]; problems: Problem[] }
export interface Lexicon { people: { ref: string; names: string[]; /** good only as the label of a line: "UOMO:" */ labels?: string[] }[]; places: { id: string; name: string; words: string[] }[]; /** where to go when a place is not known */ inside: string; outside: string; /** names of the person's own pieces of music */ tunes?: string[] }

export const NARRATOR = 'narratore', EVERYONE = 'tutti';
export const plain = (s: string) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[’`´]/g, "'").replace(/[«»"“”*_.,;:!?()[\]–—…]/g, ' ').replace(/\s+/g, ' ').trim();
const ARTICLES = /^(?:(?:il|lo|la|i|gli|le|un|una|uno|della|del|dello|dei|degli|delle|al|alla|allo|ai|agli|alle)\s+|(?:l|un|dell|all)'\s*)/;

// ------------------------------------------------------------------ names
const TITLES = new Set(['generale', 'maestro', 'madre', 'sorella', 'padre', 'fratello', 'signor', 'signora', 'dottor', 'dottoressa', 'capitano', 'principe', 'principessa', 'conte', 'zio', 'zia', 'nonno', 'nonna']);
const SMALL = new Set(['di', 'del', 'della', 'dei', 'delle', 'degli', 'dello', 'da', 'e', 'a', 'che', 'non', 'con', 'in', 'su', 'il', 'lo', 'la', 'i', 'gli', 'le', 'un', 'una', 'uno', 'per', 'al', 'alla', 'quello', 'quella']);
/** too common to mean one person inside a sentence: good only in front of a line */
const KIN = /^(figli[oa]|padre|madre|fratello|sorella|marito|moglie|uomo|donna|bambin[oa]|ragazz[oa]|vecchi[oa])$/;
/** every way a writer may call somebody: full name, first name, surname, nickname. The first one to claim a name keeps it, full names first. */
export function namesOf(list: { ref: string; name: string; alias?: string; also?: string[]; labels?: string[] }[]): Lexicon['people'] {
  const taken = new Map<string, string>(), claim = (n: string, ref: string) => { if (n[0] === '=') { taken.set(plain(n.slice(1)), ref); return; } const k = plain(n).replace(ARTICLES, ''); if (k.length > 1 && !SMALL.has(k) && !TITLES.has(k) && !KIN.test(k) && !taken.has(k)) taken.set(k, ref); };
  for (const c of list) { claim(c.name, c.ref); c.also?.forEach(a => claim(a, c.ref)); } for (const c of list) if (c.alias) claim(c.alias, c.ref);
  for (const c of list) { const full = plain(c.name).replace(ARTICLES, '').split(' '), w = full.filter(x => !SMALL.has(x)); if (TITLES.has(w[0])) claim(w.slice(1).join(' '), c.ref); if (w.length > 1 && w.length < 4 && w.length === full.length && !ARTICLES.test(plain(c.name) + ' ') && !/^(uomo|donna|bambin[oa]|vecchi[oa]|re|regina|figli[oa])$/.test(w[0])) w.forEach(x => claim(x, c.ref)); }
  const m = new Map<string, string[]>(); taken.forEach((ref, n) => m.set(ref, [...(m.get(ref) ?? []), n])); return list.map(c => ({ ref: c.ref, names: m.get(c.ref) ?? [], labels: [...(c.labels ?? []), c.name].map(n => plain(n).replace(ARTICLES, '')) }));
}
interface Found { ref: string; at: number; end: number }
/** names that are also everyday words: in a sentence they count only with a capital letter */
const WORDS = new Set('prima seconda terza nera nero lume pia sole luna stella rosa viola bianca chiara serena vera angelo fiore ombra aurora alba gloria vittoria grazia speranza pace leone falco corazza spina marina bruno franco costanza felice donato santo ricostruzione pilota'.split(' '));
class Names {
  private all: { n: string; ref: string; re: RegExp }[]; private labels = new Map<string, string>();
  constructor(people: Lexicon['people']) { this.all = people.flatMap(p => p.names.map(n => ({ n, ref: p.ref, re: new RegExp(`(^|[ '])${n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?=$|[ '])`, 'g') }))).sort((a, b) => b.n.length - a.n.length); people.forEach(p => p.labels?.forEach(l => { if (!this.labels.has(l)) this.labels.set(l, p.ref); })); }
  exact(s: string) { const k = plain(s).replace(ARTICLES, ''); return this.labels.get(k) ?? this.all.find(a => a.n === k)?.ref; }
  /** people named in a sentence, in order of appearance, longest names first */
  find(s: string): Found[] { const t = plain(s), used: Found[] = [], cap = (n: string) => new RegExp(`(^|[^A-Za-zÀ-ÿ])${n[0].toUpperCase()}(${n.slice(1)}|${n.slice(1).toUpperCase()})(?![A-Za-zÀ-ÿ])`).test(s); for (const a of this.all) { if (WORDS.has(a.n) && !cap(a.n)) continue; a.re.lastIndex = 0; for (let m = a.re.exec(t); m; m = a.re.exec(t)) { const at = m.index + m[1].length, end = at + a.n.length; if (!used.some(u => at < u.end && end > u.at)) used.push({ ref: a.ref, at, end }); } } return used.sort((x, y) => x.at - y.at); }
  /** the closest known name, for the suggestions */
  near(s: string) { const k = plain(s).replace(ARTICLES, ''); let best = '', d = Math.max(2, Math.floor(k.length * 0.4)) + 1; for (const a of this.all) { const e = edits(k, a.n); if (e < d) { d = e; best = a.n; } } return best; }
}
function edits(a: string, b: string) { const p = Array.from({ length: b.length + 1 }, (_, i) => i); for (let i = 1; i <= a.length; i++) { let q = p[0]; p[0] = i; for (let j = 1; j <= b.length; j++) { const t = p[j]; p[j] = Math.min(p[j] + 1, p[j - 1] + 1, q + (a[i - 1] === b[j - 1] ? 0 : 1)); q = t; } } return p[b.length]; }

// ------------------------------------------------------------------ how a line is said
const HOW: [Mood, RegExp][] = [
  ['whisper', /sussurr|sottovoce|bassa voce|voce bass|pianissimo|\bpiano\b|bisbigli|filo di voce|all'orecchio|al suo orecchio|senza voce/], ['cry', /piang|lacrim|singhiozz|occhi bagnati|voce rotta|voce spezzata|si incrina|in pianto/],
  ['shout', /urla|grida|gridando|voce spiegata|a gran voce|strill|tuon(a|ando)|ruggi/], ['angry', /arrabbiat|furios|furent|rabbia|irat|ringhi|denti stretti|ostile|feroce|minacc/],
  ['fear', /spavent|paura|terror|tremando|tremant|panico|atterrit/], ['shock', /sorpres|stupit|incredul|sbalord|scioccat|di colpo/], ['irony', /ironi|sarcas|beffard|divertit|furb|malizios|sogghign|ammicc|smorfia/],
  ['tender', /tener|dolc|affett|amorev|commoss|gentil|una mano sul cuore/], ['joy', /felic|gioi|ridendo|ride|allegr|entusiast|esult|sorrid|sorriso|euforic/], ['cold', /fredd|gelid|glacial|impassibil|distaccat|meccanic|atono|spent/],
  ['sad', /trist|malinconi|amar[oa]|affrant|stanc|rassegnat|lungo silenzio/], ['strain', /a fatica|difficolta|ansim|affann|ferit|trattenendo|sforz|roca|dolorant/], ['doubt', /esit|dubbi|incert|confus|perpless|pensier/], ['plead', /supplic|implor|pregando|prega\b/],
  ['awe', /meravigli|incantat|estasiat|ammirat/], ['stern', /seri[oa]|decis|ferm[oa]|solenn|dur[oa]|determinat|autoritari|risolut|calm|imperios|profonda/], ['stern', /alzando la|alta voce|voce alta/],
];
const howMood = (h: string): Mood | undefined => { const t = plain(h); if (!t) return undefined; let best: Mood | undefined, at = 1e9; for (const [m, re] of HOW) { const i = t.search(re); if (i >= 0 && i < at) { at = i; best = m; } } return best; };
const NEG = /\b(basta|mai|maledett|tradit|vattene|bugiard|smettila|vergogna|assassin|codard|odio|pagher|taci|zitt[oi]|colpa|vigliacc)/, WARM = /\b(ti amo|amore|tesoro|ti voglio bene|figlio mio|figlia mia|piccol[oa] mi[oa]|mi sei mancat|sono qui con te|andra tutto bene|grazie)\b/, FEAR = /\b(aiuto|scappa|scappate|attent[oi]|ho paura|via di qui|dietro di te|salvat)/, SAD = /\b(mort[oaie]|pers[oaie]|perdut|mi manc|non torner|addio|dimenticat|era mio|per sempre|mi dispiace|non ricordo)\b/, GLAD = /\b(evviva|ce l'abbiamo fatta|abbiamo vinto|bravissim|fantastic|finalmente|urra|vittoria|che bello)\b/;
/** the mood of a line that carries no direction */
export function guessMood(text: string): Mood {
  const t = plain(text), w = t.split(' ').length, ex = text.includes('!'), q = text.trim().endsWith('?');
  if (FEAR.test(t) && ex) return 'fear'; if (NEG.test(t) && ex) return 'angry'; if (GLAD.test(t)) return 'joy'; if (WARM.test(t)) return 'tender'; if (ex && w <= 4) return 'shout'; if (q && ex) return 'shock'; if (ex) return 'stern'; if (SAD.test(t)) return 'sad'; if (q) return 'ask'; if (/…|\.\.\./.test(text)) return 'doubt'; return 'neutral';
}

// ------------------------------------------------------------------ what people do
const VERBS: [Act, RegExp][] = [
  ['break', /\b(spezza|spezzano|rompe|rompono|frantuma|distrugge|distruggono|infrange|strappa)\b/], ['hug', /\b(abbraccia|abbracciano|abbracciandol[oa]|stringe a se|si stringono)\b/], ['fight', /\b(combatte|combattono|duella|duellano|lotta|lottano|si scontra|si scontrano|si affrontano|affronta)\b/],
  ['attack', /\b(attacca|attaccano|colpisce|colpiscono|sferra|picchia|picchiano|assale|assalgono|aggredisce|si lancia (su|contro|verso)|si avventa|si scaglia|tira un pugno|un pugno|un calcio|un fendente|trafigge|abbatte|abbattono|atterra (due|un|una|tre|il|la|lo|i|gli)|va alla carica|carica (il|la|lo|i|gli|le) (nemic|mut|belv|guardi)\w*)\b/], ['block', /\b(para|parano|blocca il|blocca la|respinge|respingono|si difende|si difendono|si protegge|protegge|alza lo scudo|si ripara|si pone tra|fa scudo)\b/], ['dodge', /\b(schiva|schivano|evita|si scansa|si abbassa|rotola)\b/],
  ['power', /\b(usa il (suo )?potere|usano il potere|scatena|scatenano|evoca|sprigiona|lancia un[ao']?|scaglia un[ao']?|si illumina|si illuminano|brilla|brillano|sfolgora|irradia|apre un varco|solleva una mano|alza una mano|alza le mani|alza le braccia|solleva le braccia|suona|suonano|risveglia)\b/], ['fly', /\b(vola|volano|spicca il volo|si alza in volo|plana|decolla|sorvola|ali spiegate)\b/], ['land', /\b((cade|cadono|precipita|precipitano|piove|piomba) (giu )?dal (cielo|alto|soffitto|tetto)|atterra|atterrano|scende dal cielo|scendono dal cielo|scende dall'alto|piomba|piombano)\b/], ['jump', /\b(salta|saltano|balza|un balzo|un salto)\b/],
  ['exit', /\b(esce|escono|se ne va|se ne vanno|si allontana|si allontanano|scappa|scappano|fugge|fuggono|si ritira|si ritirano|corre via|va via)\b/], ['vanish', /\b(scompare|scompaiono|sparisce|spariscono|svanisce|svaniscono|si dissolve|si dissolvono)\b/], ['enter', /\b(entra|entrano|arriva|arrivano|irrompe|irrompono|si presenta|scende|scendono)\b/], ['appear', /\b(appare|appaiono|compare|compaiono|riappare|si materializza|spunta)\b/],
  ['rise', /\b(si alza|si alzano|si rialza|si rialzano|si solleva|si rimette in piedi)\b/], ['kneel', /\b(si inginocchia|si inginocchiano|in ginocchio|si china|si prostra|si inchina|si inchinano)\b/], ['fall', /\b(cade|cadono|crolla|crollano|sviene|precipita|barcolla|vacilla|si accascia|stramazza|muore|(e|giace|finisce|resta|sbatte|steso|stesa) a terra)\b/],
  ['caress', /\b(accarezza|accarezzano|le sfiora|gli sfiora|le tocca|gli tocca|(posa|poggia|mette) una mano)\b/], ['give', /\b(da a|consegna|porge|offre|restituisce|dona|gli da|le da|tende)\b/], ['take', /\b(prende|prendono|afferra|afferrano|raccoglie|impugna|impugnano|estrae|tira fuori|sfila)\b/], ['raise', /\b((alza|leva|solleva) (la|lo|il) (spada|lama|lancia|bastone|arma|pugno|braccio)|alzano le (armi|spade))\b/], ['show', /\b(mostra|mostrano|espone|(solleva|alza) (lo|la|il)(?! (viso|testa|sguardo|voce|capo|volto|mento)))\b/],
  ['cheer', /\b(esulta|esultano|festeggia|festeggiano|applaude|applaudono|gioisce|acclama|acclamano)\b/], ['cry', /\b(piange|piangono|piangendo|scoppia in lacrime|singhiozza|una lacrima)\b/], ['laugh', /\b(ride|ridono|ridendo|scoppia a ridere)\b/], ['smile', /\b(sorride|sorridono|sorridendo|un sorriso)\b/], ['angry', /\b(si arrabbia|stringe i (denti|pugni)|si infuria|ringhia)\b/], ['scared', /\b(ha paura|trema|tremano|si spaventa|indietreggia|indietreggiano|arretra|arretrano|si ritrae|terrorizzat[oa])\b/], ['shock', /\b(sussulta|si blocca|si ferma di colpo|resta di sasso|resta immobile|restano immobili|sgrana|si riscuote|si riscuotono)\b/],
  ['think', /\b(pensa|riflette|si porta la mano|si tocca la (fronte|testa|tempia)|esita|medita)\b/], ['nod', /\b(annuisce|annuiscono|fa cenno di si|fa un cenno)\b/], ['no', /\b(scuote la testa|nega)\b/], ['point', /\b(indica|indicano|punta il dito|addita|ordina)\b/], ['sing', /\b(canta|cantano|canticchia)\b/], ['sit', /\b(si siede|si siedono|e sedut[oaie]|seduti)\b/],
  ['approach', /\b(si avvicina|si avvicinano|raggiunge|raggiungono|va verso|va da|va incontro|avanza verso|corre verso|corre da|si unisce|si uniscono)\b/], ['run', /\b(corre|corrono|correndo|scatta|insegue|inseguono|sfreccia|sfrecciano)\b/], ['walk', /\b(cammina|camminano|passeggia|passeggiano|avanza|avanzano|attraversa|attraversano|percorre|percorrono|vanno|si muove)\b/], ['turn', /\b(si volta|si voltano|si gira|si girano)\b/], ['look', /\b(guarda|guardano|guardando|osserva|osservano|fissa|fissano|cerca con lo sguardo|si accorge|vede|vedono|scruta|ascolta|ascoltano)\b/],
];
const SETFX: [SetFx, RegExp][] = [
  ['boom', /\b(esplo|deflagra|scoppio|boato|bomba|cannon)\w*/], ['quake', /\b(la terra trema|tutto trema|terremoto|scossa|il pavimento trema|trema|crolla tutto|crollo|frana)\b/], ['bolt', /\b(fulmin|tuono|lampo|saetta|tempesta)\w*/], ['crack', /\b(crepa|si apre il cielo|il cielo si apre|voragine|si spacca|dissonanza|giuntura|si increspa)\w*/], ['glass', /\b(vetr[oi] (si )?(rompe|frantuma|infrange|in pezzi)|in frantumi|schegge)\w*/],
  ['dark', /\b(buio|si spegn|oscurita|tutto nero|le luci calano)\w*/], ['light', /\b(luce accecante|un bagliore|bagliore|lampo bianco|la luce si accende|luce bianca|un raggio)\b/], ['cheer', /\b(la folla|il pubblico|applausi|ovazione|boati di gioia)\b/], ['silence', /\b(silenzio|pausa|un lungo istante|nessuno parla)\b/], ['wind', /\b(vento|raffica|bufera)\b/], ['fire', /\b(fuoco|fiamme|incendio|brucia)\b/], ['bell', /\b(campan|rintocc)\w*/], ['magic', /\b(magia|incantesim|una nota|scintill|polvere di luce)\w*/],
];
const first = <T,>(L: [T, RegExp][], t: string) => { let r: { v: T; at: number; end: number } | undefined; for (const [v, re] of L) { const m = re.exec(t); if (m && (!r || m.index < r.at)) r = { v, at: m.index, end: m.index + m[0].length }; } return r; };
const FAST = /\b(di corsa|corre|corrono|in fretta|irrompe|veloce|di scatto|fugge|scappa)\b/, SLOW = /\b(lentamente|piano|con calma|a fatica|esitante)\b/, TOPRON = /\b(lo|la|li|gli|le|l')\s*(?=[a-z])/;

/** a sentence is cut where a new action begins: "Aldric e la belva combattono" is one, "Aldric cade e la belva scappa" are two */
function clauses(s: string): string[] {
  const bits = s.split(/(,\s+(?:(?:e|poi|ma|mentre|quindi)\s+)?|\s+(?:e poi|poi|mentre|quindi)\s+|\s+ed?\s+)/), acts = (t: string) => first(VERBS, plain(t)), out: string[] = []; let cur = bits[0];
  for (let i = 1; i < bits.length; i += 2) { const next = bits[i + 1], v = acts(next), lead = plain(next).match(/^(?:(?:lo|la|li|gli|le|ci|ne|non) |l')?/)![0].length, and = /^\s+ed?\s+$/.test(bits[i]), whole = !acts(cur) && !first(SETFX, plain(cur)); if (whole || (and && !(v && (v.at <= lead || acts(cur))))) cur += bits[i] + next; else { out.push(cur); cur = next; } }
  out.push(cur); return out;
}

/** one sentence of prose -> what happens in it */
function actions(text: string, line: number, N: Names, ctx: { subject?: string; object?: string }): Beat[] {
  const out: Beat[] = [];
  if (/«[^»]{2,}»/.test(text)) {
    const bits = text.split(/«([^»]*)»/); let before = ''; bits.forEach((b, i) => {
      if (i % 2 === 0) { before = b; if (b.trim()) out.push(...actions(b, line, N, ctx)); return; }
      const lab = before.match(/([A-ZÀ-Ý][A-ZÀ-Ý' ]+):\s*$/), P = N.find(before.split(/(?<=[.!?])\s/).pop() ?? ''), who = (lab && N.exact(lab[1])) ?? P[0]?.ref ?? ctx.subject; if (!who || !/[a-zà-ÿ]/i.test(b)) return; const to = P.find(p => p.ref !== who)?.ref; out.push({ k: 'say', who, to, mood: howMood(before) ?? guessMood(b), how: '', text: b.trim(), line }); ctx.subject = who;
    }); return out;
  }
  for (const sent of text.split(/(?<=[.!?;:])\s+/)) for (const part of clauses(sent)) {
    const t = plain(part); if (!t) continue; const who = N.find(part), v = first(VERBS, t), x = first(SETFX, t);
    if (x && (!v || !who.length && (!ctx.subject || x.at < v.at)) && !(v && who.length)) { out.push({ k: 'fx', fx: x.v, text: part.trim(), line }); continue; }
    if (!v) { if (who.length) ctx.subject = who[0].ref; continue; }
    const before = who.filter(w => w.at < v.at), after = who.filter(w => w.at >= v.at); let subj = [...new Set(before.map(w => w.ref))], obj = after.find(w => !subj.includes(w.ref))?.ref; if (/^(tutti|tutte|gli altri|le altre)\b/.test(t)) subj = [EVERYONE];
    if (!subj.length && (/(^|\s)(il|lo|la|i|gli|le|un|una|uno|l'|un'|due|tre|quattro|molti|tutti i|qualcuno|nessuno)\s?(?!si\b|e\b|ha\b)[a-z]{3,}\s/.test(' ' + t.slice(0, v.at)) || /\b(gli|le) arriva/.test(t))) { ctx.subject = undefined; continue; }
    if (!subj.length) { if (after.length && !ctx.subject) { subj = [after[0].ref]; obj = after[1]?.ref; } else if (ctx.subject) subj = [ctx.subject]; } if (!subj.length) continue;
    // "Sira e Dorian si abbracciano": two people doing it to each other; "lo abbraccia": the one spoken of just before
    if (!obj && subj.length === 2 && /^(hug|fight|look|caress|approach)$/.test(v.v)) obj = subj.pop(); if (!obj && TOPRON.test(t) && ctx.object && !subj.includes(ctx.object)) obj = ctx.object;
    out.push({ k: 'do', who: subj, act: v.v, to: obj, text: part.trim(), line, how: FAST.test(t) ? 'fast' : SLOW.test(t) ? 'slow' : undefined }); if (ctx.subject !== subj[0]) { ctx.object = ctx.subject; ctx.subject = subj[0]; } if (obj) ctx.object = obj;
  }
  return out;
}

const NIGHT = /\b(notte|sera|buio|mezzanotte|tramonto|crepuscolo)\b/, CAPS = /^([A-ZÀ-Ý][A-ZÀ-Ý0-9' .’-]{1,38}|[A-ZÀ-Ý][\wÀ-ÿ’' .-]{1,38}?)\s*(\[[^\]]+\])?\s*(\([^)]*\))?\s*(?:(?:->|→|>)\s*([^:(]+?)\s*(\([^)]*\))?)?\s*:\s*(.+)$/;
export function parseScript(src: string, lex: Lexicon): Script {
  const N = new Names(lex.people), out: Script = { title: '', sub: '', scenes: [], problems: [] }, warn = (line: number, text: string, fix?: string) => { if (!out.problems.some(p => p.text === text)) out.problems.push({ line, text, fix }); }; let sc: SceneDoc | undefined, last: string | undefined; const ctx: { subject?: string; object?: string } = {};
  const placeOf = (h: string) => { const t = ' ' + plain(h).replace(/\b(esterno|interno|est|int)\b/g, ' ').replace(/\s+/g, ' ').trim() + ' '; let best: { id: string; n: number; at: number } | undefined; for (const p of lex.places) for (const w of [p.name, ...p.words]) { const k = plain(w), i = t.indexOf(' ' + k + ' '); if (i >= 0 && (!best || k.length > best.n || (k.length === best.n && i < best.at))) best = { id: p.id, n: k.length, at: i }; } return best?.id; };
  const open = (title: string, head: string, line: number, quiet = false): SceneDoc => { const id = placeOf(head), t = plain(head); if (!id && !quiet) warn(line, `Non ho il luogo «${head.replace(/[*#]/g, '').trim().slice(0, 60)}».`, `Uso ${lex.places.find(p => p.id === (/\b(esterno|est\.?)\b/.test(t) ? lex.outside : lex.inside))?.name ?? 'un altro luogo'}. Per cambiarlo scrivi nel titolo della scena uno di questi: ${lex.places.map(p => p.name).join(', ')}.`); const s: SceneDoc = { title: title.trim(), place: id ?? (/\besterno\b/.test(t) ? lex.outside : quiet && out.scenes.length ? out.scenes[out.scenes.length - 1].place : lex.inside), night: NIGHT.test(t), memory: /\b(ricordo|flashback|memoria)\b/.test(t), beats: [], cast: [], line }; out.scenes.push(s); ctx.subject = ctx.object = undefined; last = undefined; return s; };
  const here = (line: number) => sc ??= open('Scena 1', lex.places[0]?.name ?? '', line), join = (r?: string) => { if (r && r !== NARRATOR && r !== EVERYONE && sc && !sc.cast.includes(r)) sc.cast.push(r); };
  src.replace(/\r/g, '').split('\n').forEach((raw, i) => {
    const line = i + 1; let l = raw.trim(); if (!l || l.startsWith('//') || /^[-=_*]{3,}$/.test(l)) return; if (/^(cast|personaggi)\s*:/i.test(l)) return;
    const mus = l.match(/^musica\s*:\s*(.+)$/i); if (mus) { const s = here(line), id = musicId(mus[1], lex.tunes, plain); if (id) s.music = id; else warn(line, `Non ho la musica «${mus[1].slice(0, 40)}».`, `Scegli tra: ${MUSIC.map(m => m.id).join(', ')}, nessuna${lex.tunes?.length ? ', ' + lex.tunes.join(', ') : ''}. Altrimenti la scelgo io dall’umore della scena.`); return; }
    if (/^#\s/.test(l)) { out.title ||= l.replace(/^#\s*/, '').replace(/^episodio\s+\d+\s*[—–-]\s*/i, ''); return; }
    if (/^#{2,}\s/.test(l)) { const h = l.replace(/^#+\s*/, '').replace(/\s*\([\d:]+\s*[–-]\s*[\d:]+\)\s*$/, ''), t = h.replace(/^scena\s*\d*\s*[—–:-]*\s*/i, ''); if (/^(cast|note|musica|produzione)/i.test(t)) { sc = undefined; return; } sc = open(t || h, t || h, line, t !== h); return; }
    const slug = l.match(/^(?:\*\*)?((?:ESTERNO|INTERNO|EST\.|INT\.|RICORDO|FLASHBACK|LUOGO|SCENA)\b[^*]*?)(?:\*\*)?\s*$/) ?? l.match(/^\*\*((?:ESTERNO|INTERNO|RICORDO|FLASHBACK)\b[^*]*)\*\*\s*(.*)$/); if (slug) {
      const h = slug[1].replace(/^(LUOGO|SCENA)\s*:\s*/, ''), id = placeOf(h); if (sc && !sc.beats.length) { if (id) { sc.place = id; out.problems = out.problems.filter(p => p.line !== sc!.line); } sc.night ||= NIGHT.test(plain(h)); sc.memory ||= /RICORDO|FLASHBACK/.test(h); } else sc = open(/^(RICORDO|FLASHBACK)/.test(h) ? 'Ricordo' : sc?.title ?? h, h, line, /^(RICORDO|FLASHBACK)/.test(h)); if (slug[2]) l = slug[2]; else return; }
    if (/^\*\*[^*]+\*\*$/.test(l)) { const c = l.replace(/\*\*/g, ''); if (/^(titoli|nero|fine|taglio|atto)\b/i.test(c) || !sc) { if (!sc && !out.sub) out.sub = c.split('·')[0].trim(); return; } }
    if (/^>\s/.test(l)) { here(line).beats.push({ k: 'caption', text: l.slice(1).trim(), line }); return; }
    const cont = l.match(/^\(([^)]*)\)\s+([A-ZÀ-Ý«"].*)$/); if (cont && last && sc && !first(VERBS, plain(cont[1]))) { const text = cont[2].replace(/[*«»"]/g, '').trim(); sc.beats.push({ k: 'say', who: last, mood: howMood(cont[1]) ?? guessMood(text), how: cont[1], text, line }); return; }
    // ---- a line of dialogue
    const m = l.replace(/\*\*/g, '').match(CAPS); if (m) {
      const name = m[1].trim(), caps = name === name.toUpperCase(), ref = N.exact(name) ?? (caps ? N.find(name)[0]?.ref : undefined), voice = /^(narratore|narratrice|voce|voce fuori campo|voce narrante)$/.test(plain(name)), all = /^(tutti|coro|folla|insieme)$/.test(plain(name));
      if (ref || voice || all || caps) {
        here(line); if (!ref && !voice && !all) { const near = N.near(name); warn(line, `Non conosco «${name}».`, near ? `Forse intendevi «${near}»? Altrimenti crea il personaggio nella Raccolta.` : 'Crea il personaggio nella Raccolta, oppure usa un nome dell’elenco.'); }
        const how = [m[3], m[5]].filter(Boolean).join(' ').replace(/[()]/g, ''), cos = m[2]?.replace(/[[\]]/g, '').trim(), who = voice ? NARRATOR : all ? EVERYONE : ref ? (cos ? `${ref.split('@')[0]}@${plain(cos).replace(/ /g, '-')}` : ref) : NARRATOR, toTxt = m[4] ?? how.match(/(?:^|[ ,])(?:a|ad|verso|con)\s+(.+)$/)?.[1], to = toTxt ? N.find(toTxt).find(f => f.ref !== who)?.ref : undefined, off = /fuori campo|v\.?o\.?\b|off\b/i.test(how); join(who); join(to);
        // directions inside the line cut it in two
        let mood = howMood(how); const bits = m[6].split(/\(([^)]*)\)/); bits.forEach((b, k) => { if (k % 2) { const A = actions(`${name} ${b}`, line, N, ctx); mood = howMood(b) ?? mood; if (ref) A.forEach(a => { if (a.k === 'do') { a.who = [who]; sc!.beats.push(a); } }); return; } const text = b.replace(/\*/g, '').replace(/\s+/g, ' ').trim(); if (!/[a-zà-ÿ0-9]/i.test(text)) return; sc!.beats.push({ k: 'say', who, to, mood: mood ?? guessMood(text), how, text: text[0].toUpperCase() + text.slice(1), off: off || voice || undefined, line }); });
        if (who !== NARRATOR) { ctx.object = last && last !== who ? last : ctx.object; ctx.subject = who; last = who; } return;
      }
    }
    // ---- effects and prose
    const star = l.match(/^\*([^*]+)\*$/); l = (star ? star[1] : l).replace(/^[([]|[)\]]$/g, ''); here(line); const A = actions(l, line, N, ctx); sc!.beats.push(...A); A.forEach(a => { if (a.k === 'say') { join(a.who); join(a.to); } if (a.k === 'do') { a.who.forEach(join); join(a.to); } }); l.split(/(?<=[.!?])\s+/).forEach(q => { const f = N.find(q)[0]; if (f && f.at < 4) join(f.ref); });
    if (!A.length && (star || /^[([]/.test(raw.trim()))) warn(line, `Non ho capito l’azione «${l.slice(0, 60)}».`, 'Prova con un nome e un verbo semplice, per esempio: (Aldric attacca la belva), (Sira abbraccia Dorian), *esplosione*.');
  });
  out.scenes = out.scenes.filter(s => s.beats.length); if (!out.scenes.length) out.problems.push({ line: 1, text: 'Il copione è vuoto.', fix: 'Scrivi almeno un luogo e una battuta, per esempio: «## Arena» e sotto «ALDRIC: Chi sei?».' }); out.title ||= 'Senza titolo'; const used = new Map<string, number>(); for (const b of linesOf(out)) { const k = lineId(b.who, b.text), n = (used.get(k) ?? 0) + 1; used.set(k, n); b.id = n > 1 ? `${k}-${n}` : k; } return out;
}
