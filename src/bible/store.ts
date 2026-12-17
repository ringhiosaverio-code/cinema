import { DEFAULT_BIBLE } from './bible';
import type { CharacterBible, CharId } from './types';

const KEY = 'bw-character-bible-v1';
type Overrides = Record<string, Record<string, string>>;
const listeners = new Set<() => void>();

function load(): Overrides {
  try { return JSON.parse(localStorage.getItem(KEY) || '{}'); } catch { return {}; }
}
let overrides: Overrides = load();

/** Bible as seen by the rest of the app: defaults + user colour overrides. */
export function getBible(id: CharId | string): CharacterBible {
  const base = DEFAULT_BIBLE[id];
  const o = overrides[id];
  if (!o) return base;
  const colors = { ...base.colors, ...o };
  return { ...base, colors, eyes: o.__eyes ? { ...base.eyes, color: o.__eyes } : base.eyes };
}
export function setColor(id: string, key: string, value: string) {
  overrides[id] = { ...(overrides[id] || {}), [key]: value };
  persist();
}
export function resetCharacter(id: string) { delete overrides[id]; persist(); }
export function resetAll() { overrides = {}; persist(); }
export function exportBible(): string {
  const out: Record<string, CharacterBible> = {};
  for (const id of Object.keys(DEFAULT_BIBLE)) out[id] = getBible(id);
  return JSON.stringify(out, null, 2);
}
export function importOverrides(json: string): boolean {
  try {
    const data = JSON.parse(json) as Record<string, CharacterBible>;
    const next: Overrides = {};
    for (const id of Object.keys(DEFAULT_BIBLE)) {
      const d = data[id]; if (!d?.colors) continue;
      for (const [k, v] of Object.entries(d.colors)) {
        if (typeof v === 'string' && /^#[0-9a-f]{6}$/i.test(v) && DEFAULT_BIBLE[id].colors[k] !== v) (next[id] ||= {})[k] = v;
      }
    }
    overrides = next; persist(); return true;
  } catch { return false; }
}
export function isModified(id: string) { return !!overrides[id] && Object.keys(overrides[id]).length > 0; }
export function onBibleChange(fn: () => void) { listeners.add(fn); return () => listeners.delete(fn); }
function persist() {
  try { localStorage.setItem(KEY, JSON.stringify(overrides)); } catch { /* ignore */ }
  listeners.forEach(f => f());
}
