import { BUILDS, CharacterDef, CostumeDef, FEM, KID, MotionStyle, PersonLook, Personality, Power, Proportions, ToonSpec } from '../../../engine/character/schema';
import { mix, shade } from '../../../engine/core/math';

/** compact model sheet of a Mosaica character, expanded into the engine's plain data */
export interface Sheet {
  id: string; name: string; alias: string; title: string; role: string; group: string; story: string; tagline?: string; minor?: boolean;
  skin: string; hair: string; outfit: string; dark?: string; trim: string; accent: string; boot?: string; eyes: string;
  look: Partial<PersonLook> & Pick<PersonLook, 'hair' | 'outfit'>; toon?: Partial<ToonSpec>; build: keyof typeof BUILDS; height: number; fem?: boolean; kid?: boolean;
  style?: MotionStyle; motion?: string; body?: Partial<Proportions>; features: string[]; costume?: string[]; powers?: Power[]; soul?: Personality; costumes?: CostumeDef[]; episodes: number[]; extra?: Record<string, string>; blink?: number;
}
export const sheet = (s: Sheet): CharacterDef => ({
  id: s.id, name: s.name, alias: s.alias, title: s.title, role: s.role, group: s.group, story: s.story, tagline: s.tagline ?? '', minor: s.minor, episodes: s.episodes,
  colors: { skin: s.skin, hair: s.hair, outfit: s.outfit, outfitDark: s.dark ?? mix(shade(s.outfit, -0.5), '#1c1830', 0.35), trim: s.trim, accent: s.accent, boot: s.boot ?? shade(s.outfit, -0.6), ...s.extra },
  swatches: [{ key: 'skin', label: 'Pelle' }, { key: 'hair', label: 'Capelli' }, { key: 'outfit', label: 'Abito' }, { key: 'outfitDark', label: 'Sotto' }, { key: 'trim', label: 'Rifiniture' }, { key: 'accent', label: 'Accento' }, { key: 'boot', label: 'Stivali' }],
  eyes: { color: s.eyes, note: 'Occhi ' + s.eyes }, proportions: { heightCm: s.height, heads: s.kid ? 5.2 : 6.6, ...BUILDS[s.build], ...s.body },
  physical: [`Altezza ${s.height} cm`, s.kid ? 'Bambino' : s.build === 'big' ? 'Corporatura massiccia' : s.build === 'slim' ? 'Corporatura snella' : 'Corporatura media'],
  features: s.features, accessories: [], costume: s.costume ?? [], costumes: s.costumes, powers: s.powers, personality: s.soul,
  motion: { style: s.style ?? 'fluid', summary: s.motion ?? '', breathRate: 0.28, breathAmp: 1, blinkEvery: s.blink ?? 4.2, tempo: 1 },
  voice: { pitch: 1, rate: 1, note: '' }, look: { mark: 'none', ...s.look }, toon: { ...(s.fem ? FEM : {}), ...(s.kid ? KID : {}), ...s.toon },
});
