// Site settings for scripts/prose-review.mjs (the prose ledger).
//
// - derived: locales a script writes from another. None here: each language's pages are written
//   from that language's own game text and templates, Simplified Chinese included.
// - skip(path, lang): text a page shows as its source gives it. This site shows the game client's
//   own text (names, skill, chain, weapon, Echo and Sonata texts, archives, stories, voice lines),
//   which is the records' text in that language; a page's own sentences around it are read.

import { readFileSync, readdirSync } from 'node:fs';

const records = new URL('../records/', import.meta.url);
const read = (file) => JSON.parse(readFileSync(new URL(file, records), 'utf8'));
const byLang = new Map();

/** Every string of the records in one language, line by line. */
function gameText(lang) {
	const key = lang.toLowerCase();
	if (byLang.has(key)) return byLang.get(key);
	const out = new Set();
	const walk = (o) => {
		if (Array.isArray(o)) return o.forEach(walk);
		if (!o || typeof o !== 'object') return;
		for (const [k, v] of Object.entries(o)) {
			if (k === key && typeof v === 'string') for (const line of v.split('\n')) out.add(line.replace(/<[^>]+>/g, '').trim());
			else walk(v);
		}
	};
	const dir = new URL('resonators/', records);
	for (const f of readdirSync(dir)) if (f.endsWith('.json')) walk(JSON.parse(readFileSync(new URL(f, dir), 'utf8')));
	for (const f of ['weapons.json', 'echoes.json', 'sonatas.json', 'terms.json']) walk(read(f));
	// The ledger removes each string wherever it occurs, inside words too ("Echo" in "Echoes"), so
	// only strings long enough not to occur inside the site's own wording are skipped; short game
	// names are read with the sentence around them.
	const cjk = /[぀-ヿ㐀-鿿가-힯]/;
	const list = [...out].filter((s) => s.length >= (cjk.test(s) ? 5 : 15));
	byLang.set(key, list);
	return list;
}

export default {
	derived: [],
	skip(path, lang) {
		return gameText(lang);
	},
};
