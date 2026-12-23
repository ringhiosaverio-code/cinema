import type { CharacterDef } from '../../engine/character/schema';
import { getChar } from '../../engine/character/registry';
import { mix, rgba } from '../../engine/core/math';
import { UNIVERSES } from '../../universes/index';
import type { Universe } from '../../universes/index';
import { $$, Cleanup, esc, whenSeen } from '../dom';
import { CROP, drawn, Shown } from '../portrait';

/** the attitude in which each character is recognised at a glance: written in the character, or guessed from the way it moves */
export const stance = (c: CharacterDef): Shown => {
  const own = c.poses?.find(p => p.id === 'signature'); if (own) return { pose: own.pose, yaw: 22 }; const s = c.motion.style;
  return { pose: s === 'agile' ? 'hip1' : s === 'powerful' ? 'proud' : s === 'mechanical' ? 'behind' : s === 'solemn' ? 'clasp' : 'stand', yaw: 22 };
};
export const backdrop = (c: CharacterDef) => { const o = c.colors.outfit ?? '#5a6aa0', a = c.colors.accent ?? '#ffd479'; return `radial-gradient(circle at 50% 34%, ${mix(a, '#fff4dc', 0.35)} 0 18%, ${rgba(mix(o, a, 0.35), 1)} 46%, ${mix(o, '#17122e', 0.62)} 100%)`; };
export const epList = (e?: number[]) => { if (!e?.length) return ''; if (e.length === 12) return 'In tutti gli episodi'; const out: string[] = []; for (let i = 0; i < e.length;) { let j = i; while (e[j + 1] === e[j] + 1) j++; out.push(j > i + 1 ? `${e[i]}–${e[j]}` : e.slice(i, j + 1).join(', ')); i = j + 1; } return `${e.length > 1 ? 'Episodi' : 'Episodio'} ${out.join(', ')}`; };

/** WHO IS WHO – everybody, nobody left out: portrait, name, who they are, what they can do, where they appear */
export function castPage(root: HTMLElement): Cleanup {
  const off: Cleanup[] = [], card = (c: CharacterDef) => `<a class="who${c.minor ? ' minor' : ''}" href="#/personaggio/${encodeURIComponent(c.id)}" data-g="${esc(c.group ?? '')}"><div class="pic" data-pic="${esc(c.id)}" style="background:${backdrop(c)}"></div><div class="txt"><h3>${esc(c.name)}</h3><p class="ti">${esc(c.title ?? c.role)}</p><p>${esc(c.story ?? c.alias)}</p>${c.powers?.length ? `<p class="pw"><b>${esc(c.powers[0].name)}.</b> ${esc(c.powers[0].text)}</p>` : ''}<p class="eps">${epList(c.episodes)}</p></div></a>`;
  const block = (u: Universe) => { const g = [...u.groups, ...new Set(u.characters.map(c => c.group ?? '').filter(x => x && !u.groups.includes(x)))]; return `<h1>${esc(u.name)}: chi è chi</h1><p class="note">${u.characters.length} personaggi. Tocca un ritratto per vederlo da ogni lato, con espressioni, pose, poteri e colori.</p>` + g.map(n => { const L = u.characters.filter(c => (c.group ?? '') === n); return L.length ? `<h2 class="sec">${esc(n)}</h2><div class="whos">${L.map(card).join('')}</div>` : ''; }).join(''); };
  root.innerHTML = UNIVERSES.map(block).join('');
  off.push(whenSeen($$(root, '[data-pic]'), el => { const c = getChar(el.dataset.pic!), s = stance(c); el.append(drawn(c, { ...s, crop: c.toon?.kid ? [70, 40, 260, 290] : CROP.bust, face: c.toon?.head ? undefined : c.motion.style === 'solemn' ? 'neutral' : 'smile' }).svg); }));
  return () => off.forEach(f => f());
}
