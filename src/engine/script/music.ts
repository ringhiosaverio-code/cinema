/** what a writer may ask for after "musica:". The first word is the name of the mood, the rest are other ways to say it. */
export const MUSIC: { id: string; label: string; words: RegExp }[] = [
  { id: 'battaglia', label: 'Battaglia', words: /battagli|combatt|scontro|duello|guerra|azione|insegui/ }, { id: 'epico', label: 'Epico', words: /epic|eroic|trionf|grandios|vittori|solenn/ },
  { id: 'tensione', label: 'Tensione', words: /tension|suspense|ansi|pericol|minacc/ }, { id: 'oscuro', label: 'Oscuro', words: /oscur|cup[oa]|tenebr|male\b|cattiv|paur|terror/ },
  { id: 'triste', label: 'Triste', words: /trist|malincon|addio|lutto|dolor|nostalg/ }, { id: 'tenero', label: 'Tenero', words: /tener|amor|dolc|famigli|affett|romantic/ },
  { id: 'meraviglia', label: 'Meraviglia', words: /meravigl|magi|incant|sogn|stupor/ }, { id: 'allegro', label: 'Allegro', words: /allegr|comic|buff|divert|gioi|fest|scherz/ },
  { id: 'mistero', label: 'Mistero', words: /mister|enigm|segret|indagin/ }, { id: 'calmo', label: 'Calmo', words: /calm|quiet|seren|pace|tranquill|leggier/ },
];
export const NO_MUSIC = 'nessuna';
/** the piece somebody means; the person's own pieces come first, by name */
export function musicId(text: string, own: string[] = [], plain: (s: string) => string): string | undefined {
  const t = plain(text); return own.find(n => plain(n) === t) ?? (/^(nessun\w*|niente|no|senza|silenzio|spenta|stop)\b/.test(t) ? NO_MUSIC : MUSIC.find(m => m.id === t)?.id ?? MUSIC.find(m => m.words.test(t))?.id);
}
