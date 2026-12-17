import type { AmbDef, Sfx } from '../audio/ambience';
import { FIGHT_HITS } from './stage3d';
import type { SceneDef } from './pilot';

const every = (a: number, b: number, step: number, kind: Sfx, v = 1) => { const o: AmbDef['sfx'] = []; for (let t = a; t < b; t += step) o.push({ t, kind, v }); return o; };

/** Sound design per scene: ambience beds by location and one-shot effects (no recorded assets needed). */
export function soundPlan(def: SceneDef): AmbDef {
  const d = def.duration; const bed = (kind: AmbDef['beds'][0]['kind'], t0 = 0, t1 = d) => ({ t0, t1, kind });
  switch (def.id) {
    case 'ep01-panoramica': return { duration: d, beds: [bed('orbit', 0, 17.5), bed('market', 15.5, d)], sfx: [{ t: 16.2, kind: 'bell' }] };
    case 'ep01-vetrata': return { duration: d, beds: [bed('market')], sfx: [{ t: 12.8, kind: 'swish', v: 0.6 }, { t: 2, kind: 'bell', v: 0.5 }] };
    case 'ep01-parata': return { duration: d, beds: [bed('parade'), bed('market', 22, d)], sfx: [...every(2, 24, 1.25, 'drum', 0.8), ...every(2.62, 24, 1.25, 'step', 0.35)] };
    case 'ep01-casa': return { duration: d, beds: [bed('lab')], sfx: [...[8.2, 9, 9.8, 10.6, 34.8, 35.7, 36.6, 41.6, 42.4].map(t => ({ t, kind: 'step' as Sfx, v: 0.5 })), { t: 39.1, kind: 'note' }] };
    case 'ep01-arena': return { duration: d, beds: [bed('arena')], sfx: [...FIGHT_HITS.flatMap(h => [{ t: h - 0.1, kind: 'swish' as Sfx }, { t: h, kind: 'shatter' as Sfx }, { t: h + 0.1, kind: 'thud' as Sfx, v: 0.7 }, { t: h + 0.5, kind: 'cheer' as Sfx }]), ...every(1, 22, 0.9, 'drum', 0.35), { t: 53.6, kind: 'bell', v: 0.5 }] };
    case 'ep01-cambiati': return { duration: d, beds: [bed('confine')], sfx: [{ t: 22.5, kind: 'cheer' }, { t: 24.5, kind: 'cheer', v: 0.6 }] };
    case 'ep01-dispersi': return { duration: d, beds: [bed('forest', 0, 10.5), bed('desert', 9.5, 30.5), bed('camp', 29.5, d)], sfx: [{ t: 30.4, kind: 'paper' }, { t: 36.2, kind: 'paper', v: 0.4 }] };
    case 'ep01-consiglio': return { duration: d, beds: [bed('council')], sfx: [{ t: 1, kind: 'bell', v: 0.4 }] };
    case 'ep01-stanza': return { duration: d, beds: [bed('council')], sfx: [] };
    default: return { duration: d, beds: [], sfx: [] };   // the pilot keeps its own orchestral score
  }
}
