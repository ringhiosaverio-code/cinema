/** STORE – everything the person makes or imports stays on this device (IndexedDB). Nothing is ever sent anywhere. */
export interface Row { id: string; created: number }
export type Table = 'videos' | 'projects' | 'characters' | 'files' | 'takes';
const NAME = 'mosaica-studio', TABLES: Table[] = ['videos', 'projects', 'characters', 'files', 'takes'];
let db: Promise<IDBDatabase> | undefined;
const open = () => db ??= new Promise<IDBDatabase>((ok, no) => {
  if (!('indexedDB' in globalThis)) { no(new Error('Questo browser non permette di salvare sul dispositivo.')); return; }
  const r = indexedDB.open(NAME, 1); r.onupgradeneeded = () => { for (const t of TABLES) if (!r.result.objectStoreNames.contains(t)) r.result.createObjectStore(t, { keyPath: 'id' }); };
  r.onsuccess = () => ok(r.result); r.onerror = () => { db = undefined; no(r.error); };
});
const run = async <T,>(t: Table, mode: IDBTransactionMode, f: (s: IDBObjectStore) => IDBRequest<T>): Promise<T> => {
  const d = await open(); return new Promise<T>((ok, no) => { const x = d.transaction(t, mode), q = f(x.objectStore(t)); let v: T; q.onsuccess = () => { v = q.result; }; x.oncomplete = () => ok(v); x.onabort = x.onerror = () => no(x.error ?? q.error); });
};
export const store = {
  put: <T extends Row>(t: Table, row: T) => run(t, 'readwrite', s => s.put(row)).then(() => row),
  get: <T extends Row>(t: Table, id: string) => run(t, 'readonly', s => s.get(id) as IDBRequest<T | undefined>),
  del: (t: Table, id: string) => run(t, 'readwrite', s => s.delete(id)).then(() => undefined),
  all: async <T extends Row>(t: Table) => (await run(t, 'readonly', s => s.getAll() as IDBRequest<T[]>)).sort((a, b) => b.created - a.created),
};
export const uid = (p = 'x') => `${p}-${Date.now().toString(36)}${Math.random().toString(36).slice(2, 7)}`;
/** asks the browser not to throw the archive away when the disk is full; the answer is up to the browser */
export const keepSafe = async () => { try { return (await navigator.storage?.persisted?.()) || (await navigator.storage?.persist?.()) || false; } catch { return false; } };
export const usage = async () => { try { const e = await navigator.storage?.estimate?.(); return e?.usage ? { used: e.usage, free: (e.quota ?? 0) - e.usage } : null; } catch { return null; } };
export const mb = (n: number) => n > 1e9 ? (n / 1e9).toFixed(1).replace('.', ',') + ' GB' : Math.max(0.1, n / 1e6).toFixed(n > 2e7 ? 0 : 1).replace('.', ',') + ' MB';
export function save(b: Blob, name: string) { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 20000); }
