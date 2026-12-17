/** Speech synthesis (browser built-in, free). Used for the spoken line when an Italian voice exists. */
export class Tts {
  private voice: SpeechSynthesisVoice | null = null; private female: SpeechSynthesisVoice | null = null;
  constructor() {
    if (!this.available) return;
    const pick = () => {
      const vs = speechSynthesis.getVoices().filter(v => v.lang.toLowerCase().startsWith('it'));
      this.voice = vs.find(v => /luca|cosimo|diego|male|uomo/i.test(v.name)) ?? vs[0] ?? null;
      this.female = vs.find(v => /elsa|alice|federica|paola|isabella|female|donna|fiona/i.test(v.name)) ?? null;
    };
    pick(); speechSynthesis.addEventListener?.('voiceschanged', pick);
  }
  get available() { return typeof speechSynthesis !== 'undefined' && typeof SpeechSynthesisUtterance !== 'undefined'; }
  get hasItalian() { return !!this.voice; }
  get voiceName() { return this.voice?.name ?? ''; }
  speak(text: string, o: { rate: number; pitch: number; volume: number; kind?: 'm' | 'f'; onBoundary?: (i: number) => void; onEnd?: () => void }) {
    if (!this.available) return;
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = 'it-IT'; const v = o.kind === 'f' ? (this.female ?? this.voice) : this.voice; if (v) u.voice = v;
    u.rate = o.rate; u.pitch = o.pitch; u.volume = o.volume;
    u.onboundary = e => { if (e.name === 'word' || e.name === undefined) o.onBoundary?.(e.charIndex); };
    u.onend = () => o.onEnd?.();
    speechSynthesis.speak(u);
  }
  pause() { if (this.available) speechSynthesis.pause(); }
  resume() { if (this.available) speechSynthesis.resume(); }
  cancel() { if (this.available) speechSynthesis.cancel(); }
}
