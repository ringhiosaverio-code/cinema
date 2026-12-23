/** SOUND LIBRARY – noises, airs and music that come with the studio. Loaded once, only when something needs them. */
export interface Piece { name: string; file: string; /** seconds of a bar */ bar: number; bars: number; /** start of the circle in the file, its length */ at: number; len: number; /** bars where the music may enter */ sections: number[]; /** the ending */ end: number; endLen: number }
interface Index { sfx: Record<string, [number, number][]>; air: Record<string, [number, number]> }
export interface Clip { buffer: AudioBuffer; at: number; len: number }
export const RATE = 48000;
/** decodes without asking for a click first */
export const decode = (b: ArrayBuffer, rate = RATE) => new OfflineAudioContext(2, 1, rate).decodeAudioData(b);
/** decoders add a little silence in front of an mp3: the click at 0.05 s says how much */
function late(b: AudioBuffer) { const x = b.getChannelData(0), n = Math.min(x.length, Math.round(b.sampleRate * 0.15)); let m = 0, k = 0; for (let i = 0; i < n; i++) if (Math.abs(x[i]) > m) { m = Math.abs(x[i]); k = i; } return m > 0.05 ? k / b.sampleRate - 0.05 : 0; }

export class Sounds {
  private index?: Promise<Index>; private list?: Promise<Record<string, Piece>>; private noises?: Promise<[AudioBuffer, number]>; private airs?: Promise<[AudioBuffer, number]>; private tunes = new Map<string, Promise<[AudioBuffer, number]>>(); private I?: Index; private L?: Record<string, Piece>; private N?: [AudioBuffer, number]; private A?: [AudioBuffer, number]; private T = new Map<string, [AudioBuffer, number]>();
  constructor(private base: string) {}
  private async file(f: string): Promise<[AudioBuffer, number]> { const r = await fetch(this.base + f); if (!r.ok) throw new Error(`suono non trovato: ${f} (${r.status})`); const b = await decode(await r.arrayBuffer()); return [b, late(b)]; }
  private json<T>(f: string): Promise<T> { return fetch(this.base + f).then(r => { if (!r.ok) throw new Error(`elenco non trovato: ${f} (${r.status})`); return r.json() as Promise<T>; }); }
  /** what music there is, without loading it */
  async music(): Promise<Record<string, Piece>> { this.list ??= this.json<Record<string, Piece>>('musica/musica.json'); this.list.catch(() => { this.list = undefined; }); return this.L = await this.list; }
  /** gets ready everything a film needs. Few pieces of music stay in memory: they are large */
  async load(tunes: string[], keep = 4) {
    this.index ??= this.json<Index>('suoni.json'); this.noises ??= this.file('suoni.mp3'); this.airs ??= this.file('aria.mp3'); const L = await this.music(); const want = [...new Set(tunes)].filter(t => L[t]);
    for (const t of want) { const p = this.tunes.get(t) ?? this.file('musica/' + L[t].file); this.tunes.delete(t); this.tunes.set(t, p); }
    try { [this.I, this.N, this.A] = await Promise.all([this.index, this.noises, this.airs]); for (const t of want) this.T.set(t, await this.tunes.get(t)!); } catch (e) { this.index = this.noises = this.airs = undefined; this.tunes.clear(); throw e; }
    for (const t of [...this.tunes.keys()]) { if (this.tunes.size <= Math.max(keep, want.length)) break; if (!want.includes(t)) { this.tunes.delete(t); this.T.delete(t); } }
  }
  get ready() { return !!this.N && !!this.I; }
  /** one of the takes of a noise */
  sfx(id: string, take: number): Clip | undefined { const v = this.I?.sfx[id]; if (!v || !this.N) return undefined; const [at, len] = v[take % v.length]; return { buffer: this.N[0], at: at + this.N[1], len }; }
  air(id: string): Clip | undefined { const v = this.I?.air[id]; return v && this.A ? { buffer: this.A[0], at: v[0] + this.A[1], len: v[1] } : undefined; }
  tune(id: string): (Piece & { buffer: AudioBuffer; late: number }) | undefined { const p = this.L?.[id], b = this.T.get(id); return p && b ? { ...p, buffer: b[0], late: b[1] } : undefined; }
}
