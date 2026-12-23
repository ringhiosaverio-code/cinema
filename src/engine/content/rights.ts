/**
 * RIGHTS – a label that travels with every piece of content. It is information, not a lock: drawing, animating, importing and
 * exporting never depend on it. The studio only uses it to say where something comes from and to keep private things private:
 * what is not the person's own is never offered for publication, and nobody is ever told that a licence exists when it does not.
 */
export type Origin = 'original' | 'public-domain' | 'open' | 'third-party' | 'unknown';
export interface Rights { origin: Origin; /** who made it or holds it, if known */ holder?: string; note?: string; /** a permission somebody states to have: always shown as stated, never as verified */ claim?: string }
export const ORIGIN: Record<Origin, { label: string; text: string }> = {
  original: { label: 'Originale', text: 'Creato per questo progetto.' },
  'public-domain': { label: 'Pubblico dominio', text: 'Opera antica: chiunque può raccontarla di nuovo.' },
  open: { label: 'Licenza libera', text: 'Materiale di terzi riutilizzabile alle condizioni indicate.' },
  'third-party': { label: 'Di altri', text: 'Appartiene ad altri. Resta su questo dispositivo, per uso privato.' },
  unknown: { label: 'Provenienza non indicata', text: 'Nessuno ha detto da dove viene. Resta su questo dispositivo, per uso privato.' },
};
export const OWN: Rights = { origin: 'original' };
/** may the studio suggest a public page for it? (private use is never questioned) */
export const publishable = (...r: (Rights | undefined)[]) => r.every(x => x && (x.origin === 'original' || x.origin === 'public-domain' || x.origin === 'open'));
/** one plain sentence for the person */
export function describe(r: Rights | undefined): string {
  const o = ORIGIN[r?.origin ?? 'unknown'], who = r?.holder ? ` Autore o titolare indicato: ${r.holder}.` : '';
  return `${o.text}${who}${r?.claim ? ` Autorizzazione dichiarata da chi lo ha importato, non verificata: «${r.claim}».` : ''}${r?.note ? ' ' + r.note : ''}`;
}
