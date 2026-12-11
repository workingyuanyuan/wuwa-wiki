// The counts in the home pages' table "Resonators, gear, versions and systems", compared with records/.
// The home pages are written by hand, so a count stays behind when a record set grows; this check
// fails with the page, the row and the number the records give. check-dist.mjs calls it; it also
// runs alone, without a build: `node scripts/check-home-counts.mjs`.
//
// Each row is found by the page it links (resonators, weapons, ...) and its second cell must match
// the form below for its language. A row reworded on purpose: change its form here in the same commit.

import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { LOCALES } from '../src/lib/site.mjs';

const ROOT = fileURLToPath(new URL('../', import.meta.url));
const json = (rel) => JSON.parse(readFileSync(ROOT + rel, 'utf8'));

// Placeholders: {name} one number (1.0 is one number), {name*} a list of numbers, {s} an optional plural "s".
const FORMS = {
	resonators: {
		en: '{total} resonators ({five} five-star, {four} four-star)',
		'zh-tw': '{total} 名共鳴者（五星 {five}、四星 {four}）',
		'zh-cn': '{total} 名共鸣者（五星 {five}、四星 {four}）',
		ja: '共鳴者 {total} 人（★5 が {five}、★4 が {four}）',
		ko: '공명자 {total}명(5성 {five}, 4성 {four})',
	},
	weapons: {
		en: '{weapons} weapons of {types} types',
		'zh-tw': '{types} 種武器共 {weapons} 把',
		'zh-cn': '{types} 种武器共 {weapons} 把',
		ja: '{types} 種類の武器 {weapons} 本',
		ko: '{types}종 무기 {weapons}개',
	},
	echoes: {
		en: '{echoes} echoes (COST {costs*})',
		'zh-tw': '{echoes} 個聲骸（COST {costs*}）',
		'zh-cn': '{echoes} 个声骸（COST {costs*}）',
		ja: '音骸 {echoes} 体（COST {costs*}）',
		ko: '에코 {echoes}개(COST {costs*})',
	},
	sonatas: {
		en: '{sonatas} Sonata sets',
		'zh-tw': '{sonatas} 組合鳴',
		'zh-cn': '{sonatas} 组合鸣',
		ja: 'ハーモニー {sonatas} 種',
		ko: '화음 {sonatas}종',
	},
	enemies: {
		en: '{enemies} enemies in {classes} classes',
		'zh-tw': '{enemies} 種敵人，分 {classes} 級',
		'zh-cn': '{enemies} 种敌人，分 {classes} 级',
		ja: '敵 {enemies} 種（{classes} 級）',
		ko: '적 {enemies}종({classes}등급)',
	},
	materials: {
		en: '{materials} materials in {groups} groups',
		'zh-tw': '{materials} 種材料，分 {groups} 類',
		'zh-cn': '{materials} 种材料，分 {groups} 类',
		ja: '素材 {materials} 種（{groups} 分類）',
		ko: '재료 {materials}종({groups}분류)',
	},
	versions: {
		en: '{versions} versions, {first} to {last}',
		'zh-tw': '{versions} 個版本，{first} 至 {last}',
		'zh-cn': '{versions} 个版本，{first} 至 {last}',
		ja: '{versions} バージョン、{first} から {last}',
		ko: '{versions}개 버전, {first}~{last}',
	},
	'systems/combat': {
		en: '{statuses} Negative Statuses; Tune Break; Unison',
		'zh-tw': '{statuses} 種異常效應；諧度破壞；同奏',
		'zh-cn': '{statuses} 种异常效应；谐度破坏；同奏',
		ja: '異常効果 {statuses} 種、協和破壊、同奏',
		ko: '이상 효과 {statuses}종, 조화도 파괴, 합일',
	},
	'story/companion-stories': {
		en: '{companion} Companion Stories, Versions {cfirst} to {clast}',
		'zh-tw': '{companion} 個伴星任務，{cfirst} 至 {clast} 版',
		'zh-cn': '{companion} 个伴星任务，{cfirst} 至 {clast} 版本',
		ja: '連星任務 {companion} 件、バージョン{cfirst}から{clast}',
		ko: '얽힌 별 임무 {companion}개, {cfirst}~{clast} 버전',
	},
	community: {
		en: '{tierLists} tier list{s}; guides to {guided} resonators from {videos} videos',
		'zh-tw': '{tierLists} 份強度榜；{videos} 部影片對 {guided} 名共鳴者的攻略',
		'zh-cn': '{tierLists} 份强度榜；{videos} 部视频对 {guided} 名共鸣者的攻略',
		ja: 'ティア表{tierLists}件、動画{videos}本による共鳴者{guided}人の攻略',
		ko: '티어표 {tierLists}건, 영상 {videos}편의 공명자 {guided}명 공략',
	},
};

const byVersion = (a, b) => {
	const [x, y] = [a, b].map((v) => v.split('.').map(Number));
	for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] ?? 0) !== (y[i] ?? 0)) return (x[i] ?? 0) - (y[i] ?? 0);
	return 0;
};

/** What each placeholder should hold, with the record it comes from. */
function expected() {
	const resonators = readdirSync(ROOT + 'records/resonators').filter((f) => f.endsWith('.json')).map((f) => json(`records/resonators/${f}`));
	const weapons = json('records/weapons.json');
	const echoes = json('records/echoes.json');
	const versions = json('records/versions.json').map((v) => v.version).sort(byVersion);

	// Negative Statuses: the role tags in the first section of systems/combat, which build_pages.py
	// writes from the Resonators' tags (records/resonators/*.json), one table row per tag.
	const combat = readFileSync(ROOT + 'src/content/docs/systems/combat.md', 'utf8');
	const firstSection = (combat.split(/^## /m)[1] || '').split(/^### /m)[0];
	const statusRows = Math.max(0, firstSection.split('\n').filter((l) => l.startsWith('|')).length - 2);

	// Community: as build_community.py selects them — sources that carry a claim, on a released
	// Resonator or the tier list, and of each subject only those at its newest version.
	const sources = json('records/community/sources.json').sources;
	const claimed = new Set(json('records/community/claims.json').claims.map((c) => c.source));
	const slugs = new Set(resonators.map((r) => r.slug));
	const bySubject = new Map();
	for (const s of sources) {
		if (!claimed.has(s.id) || !(s.subject === 'tier-list' || slugs.has(s.subject))) continue;
		bySubject.set(s.subject, [...(bySubject.get(s.subject) || []), s]);
	}
	const shown = [...bySubject.values()].flatMap((list) => {
		const top = list.map((s) => s.version).sort(byVersion).at(-1);
		return list.filter((s) => s.version === top);
	});

	const enemies = json('records/enemies.json');
	// Materials without the currency (Shell Credit), which the materials index shows apart; groups by
	// name, as build_pages.py joins two client groups named alike.
	const materials = json('records/materials.json').filter((m) => m.group.id !== 2);

	// Companion stories: the story records of quest tree type 2 (build_story.py).
	const companion = readdirSync(ROOT + 'records/story').filter((f) => f.endsWith('.json'))
		.map((f) => json(`records/story/${f}`)).filter((r) => r.type?.tree === 2);
	const cversions = companion.map((r) => r.release.version).sort(byVersion);

	const rec = (value, from) => ({ value, from });
	return {
		total: rec(resonators.length, 'records/resonators/*.json'),
		five: rec(resonators.filter((r) => r.rarity === 5).length, 'records/resonators/*.json with rarity 5'),
		four: rec(resonators.filter((r) => r.rarity === 4).length, 'records/resonators/*.json with rarity 4'),
		weapons: rec(weapons.length, 'records/weapons.json'),
		types: rec(new Set(weapons.map((w) => w.type.id)).size, 'records/weapons.json (weapon types)'),
		echoes: rec(echoes.length, 'records/echoes.json'),
		costs: rec([...new Set(echoes.map((e) => e.cost))].sort((a, b) => b - a), 'records/echoes.json (costs)'),
		sonatas: rec(json('records/sonatas.json').length, 'records/sonatas.json'),
		enemies: rec(enemies.length, 'records/enemies.json'),
		companion: rec(companion.length, 'records/story/*.json of quest tree type 2'),
		cfirst: rec(cversions[0], 'records/story/*.json of type 2 (first version)'),
		clast: rec(cversions.at(-1), 'records/story/*.json of type 2 (last version)'),
		classes: rec(new Set(enemies.map((e) => e.class.id)).size, 'records/enemies.json (classes)'),
		materials: rec(materials.length, 'records/materials.json without the currency'),
		groups: rec(new Set(materials.map((m) => m.group.names.en)).size, 'records/materials.json (groups by name, without the currency)'),
		versions: rec(versions.length, 'records/versions.json'),
		first: rec(versions[0], 'records/versions.json (first version)'),
		last: rec(versions.at(-1), 'records/versions.json (last version)'),
		statuses: rec(statusRows, 'systems/combat.md (Negative Status rows, from the tags in records/resonators/*.json)'),
		tierLists: rec(shown.filter((s) => s.subject === 'tier-list').length, 'records/community/sources.json (tier lists shown)'),
		guided: rec(new Set(shown.filter((s) => s.subject !== 'tier-list').map((s) => s.subject)).size, 'records/community/sources.json (Resonators with a guide)'),
		videos: rec(new Set(shown.map((s) => s.url)).size, 'records/community/sources.json (videos shown: one per URL; a video on two Resonators has two records)'),
	};
}

const escape = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
function formRegex(form) {
	const names = [];
	const source = form.split(/(\{[a-zA-Z]+\*?\})/).map((part) => {
		const m = part.match(/^\{([a-zA-Z]+)(\*?)\}$/);
		if (!m) return escape(part);
		if (m[1] === 's') return 's?';
		names.push({ name: m[1], list: Boolean(m[2]) });
		return m[2] ? '(.+?)' : '(\\d+(?:\\.\\d+)?)';
	}).join('');
	return { re: new RegExp(`^${source}$`), names };
}

const show = (v) => (Array.isArray(v) ? v.join(', ') : String(v));

/** Compare each language's home-page counts with records/; report through fail(page, message). */
export function checkHomeCounts(fail) {
	const want = expected();
	for (const { dir } of LOCALES) {
		const lang = dir || 'en';
		const page = dir ? `${dir}/index` : 'index';
		const prefix = dir ? `/${dir}/` : '/';
		const text = readFileSync(ROOT + `src/content/docs/${dir ? dir + '/' : ''}index.md`, 'utf8');
		for (const [target, forms] of Object.entries(FORMS)) {
			const link = `](${prefix}${target}/)`;
			const row = text.split('\n').find((l) => l.startsWith('| [') && l.split('|')[1].includes(link));
			if (!row) {
				fail(page, `home counts: no table row starts with a link to ${prefix}${target}/`);
				continue;
			}
			const cell = row.split('|')[2].trim();
			const { re, names } = formRegex(forms[lang]);
			const m = cell.match(re);
			if (!m) {
				fail(page, `home counts: the ${target} row reads "${cell}", not the form "${forms[lang]}" that scripts/check-home-counts.mjs reads; reword the cell or change its form there`);
				continue;
			}
			names.forEach(({ name, list }, i) => {
				const got = list ? (m[i + 1].match(/\d+/g) || []).map(Number) : m[i + 1];
				const { value, from } = want[name];
				if (show(got) !== show(value)) fail(page, `home counts: the ${target} row says ${show(got)} for {${name}}; ${from} gives ${show(value)}`);
			});
		}
	}
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
	const failures = [];
	checkHomeCounts((page, message) => failures.push(`${page}: ${message}`));
	if (failures.length) {
		console.error(`FAIL: ${failures.length} home-page count(s) differ from records/\n` + failures.map((f) => '- ' + f).join('\n'));
		process.exit(1);
	}
	console.log("PASS: the home pages' counts match records/ in every language.");
}
