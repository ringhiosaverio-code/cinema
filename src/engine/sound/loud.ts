/** LOUD – measures a recording: how loud it sounds (BS.1770), where the voice starts and ends, how the mouth moves. Plain arithmetic, works anywhere. */
export const db = (x: number) => Math.pow(10, x / 20);

function biquad(x: Float32Array | Float64Array, b0: number, b1: number, b2: number, a1: number, a2: number) { const y = new Float64Array(x.length); let p = 0, q = 0; for (let i = 0; i < x.length; i++) { const v = b0 * x[i] + p; p = b1 * x[i] - a1 * v + q; q = b2 * x[i] - a2 * v; y[i] = v; } return y; }
/** the ear hears highs better than lows */
function weigh(x: Float32Array, sr: number) {
  let K = Math.tan(Math.PI * 1681.974450955533 / sr), Q = 0.7071752369554196; const V = Math.pow(10, 3.999843853973347 / 20), W = Math.pow(V, 0.4996667741545416), a = 1 + K / Q + K * K;
  const y = biquad(x, (V + W * K / Q + K * K) / a, 2 * (K * K - V) / a, (V - W * K / Q + K * K) / a, 2 * (K * K - 1) / a, (1 - K / Q + K * K) / a); K = Math.tan(Math.PI * 38.13547087602444 / sr); Q = 0.5003270373238773; const c = 1 + K / Q + K * K; return biquad(y, 1, -2, 1, 2 * (K * K - 1) / c, (1 - K / Q + K * K) / c);
}
/** integrated loudness in LUFS, gated; a mono recording counts as the same sound on both sides */
export function loudness(ch: Float32Array[], sr: number): number {
  const w = Math.round(sr * 0.4), h = Math.round(sr * 0.1), C = ch.map(x => { const y = weigh(x, sr), s = new Float64Array(y.length + 1); for (let i = 0; i < y.length; i++) s[i + 1] = s[i] + y[i] * y[i]; return s; }), n = ch[0]?.length ?? 0, k = ch.length === 1 ? 2 : 1; if (!n) return -99;
  const P: number[] = []; for (let i = 0; i + Math.min(w, n) <= n; i += h) P.push(C.reduce((a, s) => a + (s[Math.min(n, i + w)] - s[i]) / Math.min(w, n), 0) * k); const L = (p: number) => -0.691 + 10 * Math.log10(p + 1e-12), mean = (q: number[]) => q.reduce((a, b) => a + b, 0) / q.length;
  const A = P.filter(p => L(p) > -70); if (!A.length) return -99; const g = L(mean(A)) - 10, B = A.filter(p => L(p) > g); return L(mean(B.length ? B : A));
}
/** first and last sample of the speech, with a breath of air around it */
export function speech(x: Float32Array, sr: number, floor = 0.012): [number, number] { let m = 0; for (const v of x) m = Math.max(m, Math.abs(v)); const f = Math.max(1e-4, Math.min(floor, m * 0.05)); let a = 0, b = x.length - 1; while (a < b && Math.abs(x[a]) < f) a++; while (b > a && Math.abs(x[b]) < f) b--; return [Math.max(0, a - Math.round(sr * 0.012)), Math.min(x.length, b + Math.round(sr * 0.05))]; }
/** real length and opening of the mouth: 24 values a second, one hexadecimal digit each */
export function mouth(x: Float32Array, sr: number): { dur: number; env: string } {
  const h = sr / 24, n = Math.ceil(x.length / h), e: number[] = []; for (let i = 0; i < n; i++) { let s = 0, k = 0; for (let j = Math.floor(i * h); j < Math.min(x.length, Math.floor((i + 1) * h)); j++) { s += x[j] * x[j]; k++; } e.push(Math.sqrt(s / Math.max(1, k))); }
  const top = Math.max(1e-4, [...e].sort((a, b) => a - b)[Math.floor(e.length * 0.92)] ?? 0); return { dur: Math.round(x.length / sr * 1000) / 1000, env: e.map(v => Math.round(Math.pow(Math.min(1, v / top), 0.8) * 15).toString(16)).join('') };
}
