import type { CharacterDef } from './schema';

/** CHARACTER REGISTRY – the only door between content and engine. References are "id" or "id@costume". */
const defs = new Map<string, CharacterDef>(), cache = new Map<string, CharacterDef>(), listeners = new Set<() => void>();
let colors: Record<string, Record<string, string>> = {};
let onColors: ((c: typeof colors) => void) | null = null;

const changed = () => { cache.clear(); listeners.forEach(f => f()); };
export function registerCharacters(list: CharacterDef[], replace = false) {
  for (const d of list) { if (defs.has(d.id) && !replace) throw new Error(`Personaggio già registrato: ${d.id}`); defs.set(d.id, d); }
  changed();
}
export function removeCharacter(id: string) { defs.delete(id); changed(); }
export const hasChar = (ref: string) => defs.has(ref.split('@')[0]);
export const allCharacters = () => [...defs.values()];

export function getChar(ref: string): CharacterDef {
  const hit = cache.get(ref); if (hit) return hit;
  const [id, cos] = ref.split('@'), base = defs.get(id);
  if (!base) throw new Error(`Personaggio sconosciuto: ${id}`);
  let d = base; const o = colors[id];
  if (o) d = { ...d, colors: { ...d.colors, ...o } };
  if (cos) {
    const k = base.costumes?.find(c => c.id === cos); if (!k) throw new Error(`Costume sconosciuto: ${ref}`);
    d = { ...d, colors: { ...d.colors, ...k.colors }, look: d.look && { ...d.look, ...k.look }, toon: { ...d.toon, ...k.toon }, proportions: { ...d.proportions, ...k.proportions }, features: k.features ?? d.features, costume: k.costume ?? d.costume };
  }
  cache.set(ref, d); return d;
}
export const baseChar = (id: string) => defs.get(id)!;

// colour edits made by the person using the studio (persistence is the studio's job)
export function setColor(id: string, key: string, value: string) { colors = { ...colors, [id]: { ...colors[id], [key]: value } }; onColors?.(colors); changed(); }
export function resetColors(id?: string) { if (id) { const { [id]: _, ...rest } = colors; void _; colors = rest; } else colors = {}; onColors?.(colors); changed(); }
export function loadColors(c: typeof colors, save?: (c: typeof colors) => void) { colors = c; if (save) onColors = save; changed(); }
export const currentColors = () => colors;
/** colours read from a file: only known characters, known keys and real colours get in */
export function mergeColors(raw: unknown) { let n = 0; const next = { ...colors }; if (raw && typeof raw === 'object') for (const [id, set] of Object.entries(raw as Record<string, unknown>)) { const d = defs.get(id); if (!d || !set || typeof set !== 'object') continue; for (const [k, v] of Object.entries(set as Record<string, unknown>)) if (k in d.colors && typeof v === 'string' && /^#[0-9a-f]{6}$/i.test(v)) { next[id] = { ...next[id], [k]: v }; n++; } } if (n) { colors = next; onColors?.(colors); changed(); } return n; }
export const isModified = (id: string) => !!colors[id] && Object.keys(colors[id]).length > 0;
export function onCharactersChange(fn: () => void) { listeners.add(fn); return () => { listeners.delete(fn); }; }
