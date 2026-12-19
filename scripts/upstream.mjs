// Compares the sources of this site with what its pages were written from.
// upstream/README.md says what is watched, what each line of the report means and how to
// update the pages.
//
//   pnpm upstream            report. Exit 0: no difference. 1: differences. 2: the check could not be made
//   pnpm upstream --write    also record the notices seen and the fingerprints of the watched cited
//                            notices in upstream/manifest.json (exit 0 whatever it reports)
//
// A line whose `kind: id` is a key of upstream/held.json is printed as `held: <line> — <reason>`,
// does not count as a difference, and --write does not record its notice (upstream/README.md).
//
// A line names only a notice id, a commit or one of our pages: never a title, which can name an
// entry that is not released (AGENTS.md, Decisions).
//
// Four things are watched:
//
//   1. The notice list of the global site, English edition (ArticleMenu.json on Kuro's CDN, the
//      whole list in one file): a notice id that is not known. A version's patch notes or a Convene
//      notice is a difference, any other new notice a note.
//   2. The text of the official notices the pages cite that belong to the newest version in
//      records/version-notices.json, or to no version there, or that are a standing Convene
//      Details notice: a SHA-256 of each notice's JSON, in the edition the page cites (en, zh-tw,
//      ja, ko on the global CDN, zh-cn on the mainland CDN).
//   3. The client data Arikatsu/WutheringWaves_Data (GitHub API): heads of the pinned and later versions,
//      plus the default branch unless it is an older version, when the head is
//      not the commit in records/pins.json.
//   4. Dates in each page's caveat that were in the future when the page was verified and are
//      past now. This needs no network.

import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync, readdirSync, existsSync, mkdirSync } from 'node:fs';
import { dirname, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const DOCS = join(ROOT, 'src/content/docs');
const MANIFEST = join(ROOT, 'upstream/manifest.json');
const HELD = join(ROOT, 'upstream/held.json');
const write = process.argv.includes('--write');

// The notice JSON behind the official sites (pipeline/fetch_notices.py): one folder per edition.
const GLOBAL = 'https://hw-media-cdn-mingchao.kurogame.com/akiwebsite/website2.0/json/G152/';
const MAINLAND = 'https://media-cdn-mingchao.kurogame.com/akiwebsite/website2.0/json/G152/';
// Our language -> the edition's folder on the CDN and the address of the page a reader opens.
const EDITIONS = {
	en: { json: `${GLOBAL}en/`, page: 'https://wutheringwaves.kurogames.com/en/main/news/detail/' },
	'zh-tw': { json: `${GLOBAL}zh-tw/`, page: 'https://wutheringwaves.kurogames.com/zh-tw/main/news/detail/' },
	ja: { json: `${GLOBAL}jp/`, page: 'https://wutheringwaves.kurogames.com/jp/main/news/detail/' },
	ko: { json: `${GLOBAL}kr/`, page: 'https://wutheringwaves.kurogames.com/kr/main/news/detail/' },
	'zh-cn': { json: `${MAINLAND}zh/`, page: 'https://mc.kurogames.com/main/news/detail/' },
};
const NOTICE_URL = /^https:\/\/(?:wutheringwaves\.kurogames\.com\/(en|zh-tw|jp|kr)|mc\.kurogames\.com)\/main\/news\/detail\/(\d+)$/;
const URL_LANG = { en: 'en', 'zh-tw': 'zh-tw', jp: 'ja', kr: 'ko' };
// English titles of the notice list, checked against every notice records/version-notices.json
// names (upstream/README.md). Patch notes: "Patch Notes for Version 3.8: …", "Version 2.3: … Patch
// Notes", "Version 3.5 … Content Overview". Convene: "[Version 3.8 Featured Resonator/Weapon
// Convene: Phase Ⅱ]", "[…] Featured Weapon Convene", "Convene Details". The update maintenance
// notice ("Wuthering Waves Version 3.8 Update Maintenance Notice") is a note: nothing on the pages
// can change before the patch notes, and the run for them records it.
const PATCH_TITLE = /Patch Notes|^Version \d+\.\d+\b.*Content Overview$/i;
const BANNER_TITLE = /Convene/i;
const DATA_REPO = 'Arikatsu/WutheringWaves_Data';
const LANGUAGE_DIRS = new Set(['zh-tw', 'zh-cn', 'ja', 'ko']);
// A plain client name, without personal details (see the root AGENTS.md).
const HEADERS = { 'user-agent': 'Mozilla/5.0 (compatible; docs-site-upstream-check)' };

/** A note flush cannot acknowledge a newer version before its patch notes have been processed.
 * An "Update Content" preview is a separate, image-only article, even when it names the version. */
export function pendingPatch(title, newest) {
	const v = title.match(/\bVersion (\d+\.\d+)\b/i);
	return PATCH_TITLE.test(title) && !!v && later(versionOf(v[1]), versionOf(newest));
}

/** The default branch can lag a major release. Keep checking the pinned branch for hotfixes. */
export function dataBranches(branches, defaultBranch, gameVersion) {
	const pinned = versionOf(gameVersion.split('.').slice(0, 2).join('.'));
	if (!pinned) throw new Error('invalid pinned game version');
	if (!branches.some((b) => b.name === defaultBranch)) throw new Error(`${DATA_REPO}: default branch ${defaultBranch} not in the branch list`);
	const watch = branches.filter(({ name }) => {
		const v = versionOf(name);
		return v ? !later(pinned, v) : name === defaultBranch;
	});
	if (!watch.length) throw new Error(`${DATA_REPO}: no branch for ${gameVersion} or later`);
	return watch;
}

/** The key a line is held by: its kind and id, the first two fields. */
const keyOf = (line) => line.split(': ').slice(0, 2).join(': ');
const day = (value) => (value instanceof Date ? value.toISOString().slice(0, 10) : String(value ?? ''));
const noticeUrl = (lang, id) => `${EDITIONS[lang].page}${id}`;
/** "3.10" -> [3, 10], or null for a name that is not a version. */
const versionOf = (name) => (/^\d+\.\d+$/.test(name) ? name.split('.').map(Number) : null);
const later = (a, b) => a[0] > b[0] || (a[0] === b[0] && a[1] > b[1]);

// The mainland CDN often does not answer the runners of GitHub Actions at the first tries (connect
// timeouts on 2026-12-11 and 2026-12-13, an answer on 2026-12-12): it gets more tries, further apart.
const triesFor = (url) => (url.startsWith(MAINLAND) ? 5 : 2);
const waitBefore = (url, left) => (url.startsWith(MAINLAND) ? 15_000 * 2 ** (triesFor(url) - left) : 5_000);

/** Fetches a URL as text. Returns null for a 404, throws for any other failure; tries again after a network error or a 5xx. */
async function request(url, headers = HEADERS, tries = triesFor(url)) {
	let res;
	let body;
	try {
		res = await fetch(url, { headers, signal: AbortSignal.timeout(30_000) });
		if (res.ok) body = await res.text();
	} catch (error) {
		if (tries > 1) return retry(url, headers, tries);
		throw new Error(`${url}: ${error.cause?.code ?? error.cause?.message ?? error.name}`);
	}
	if (res.status === 404) return null;
	if (res.status >= 500 && tries > 1) return retry(url, headers, tries);
	if (!res.ok) throw new Error(`${url}: HTTP ${res.status}`);
	return body ?? '';
}
async function retry(url, headers, tries) {
	await new Promise((resolve) => setTimeout(resolve, waitBefore(url, tries)));
	return request(url, headers, tries - 1);
}

/** A GitHub API answer as JSON; a rate limit or any other error throws ("check not made"). */
async function github(path) {
	const headers = { ...HEADERS, accept: 'application/vnd.github+json' };
	if (process.env.GITHUB_TOKEN) headers.authorization = `Bearer ${process.env.GITHUB_TOKEN}`;
	const text = await request(`https://api.github.com/${path}`, headers);
	if (text === null) throw new Error(`GitHub API ${path}: 404`);
	return JSON.parse(text);
}

/** The fingerprint of one notice: a SHA-256 of its title, times and content as the CDN gives them. */
function fingerprint(article) {
	const text = JSON.stringify([article.articleTitle, article.startTime, article.endTime, article.articleContent]);
	return { sha256: createHash('sha256').update(text).digest('hex'), characters: String(article.articleContent ?? '').length };
}

/** The English pages: id (`resonators/jinhsi`) and frontmatter. They cite the notices of every edition. */
function englishPages(YAML) {
	const pages = [];
	const walk = (dir) => {
		for (const entry of readdirSync(dir, { withFileTypes: true })) {
			const path = join(dir, entry.name);
			if (entry.isDirectory()) {
				if (dir !== DOCS || !LANGUAGE_DIRS.has(entry.name)) walk(path);
			} else if (entry.name.endsWith('.md')) {
				const text = readFileSync(path, 'utf8');
				const match = text.match(/^---\n([\s\S]*?)\n---/);
				if (!match) throw new Error(`${relative(ROOT, path)}: no frontmatter`);
				pages.push({ id: relative(DOCS, path).replace(/\.md$/, ''), data: YAML.parse(match[1]) });
			}
		}
	};
	walk(DOCS);
	return pages.sort((a, b) => a.id.localeCompare(b.id));
}

/** Dates in a caveat with their time, as a moment in UTC+8. A date without a time counts from the end of that day. */
function caveatMoments(caveat) {
	return [...String(caveat ?? '').matchAll(/(\d{4}-\d{2}-\d{2})(?: (?:at )?(\d{2}:\d{2}))?/g)].map(([text, date, time]) => ({
		text,
		date,
		at: Date.parse(`${date}T${time ?? '23:59'}:00+08:00`),
	}));
}

const readJson = (rel) => JSON.parse(readFileSync(join(ROOT, rel), 'utf8'));

/** Runs fn over items, at most n at a time. */
async function each(items, n, fn) {
	const queue = [...items];
	await Promise.all(Array.from({ length: Math.min(n, queue.length) }, async () => {
		while (queue.length) await fn(queue.shift());
	}));
}

async function main() {
	// Imported here, so that a failure to load it is "check not made" (exit 2), not exit 1.
	const YAML = (await import('yaml')).default;
	if (!write && !existsSync(MANIFEST)) throw new Error('upstream/manifest.json is missing; run --write once the pages agree with the sources');
	const old = existsSync(MANIFEST) ? JSON.parse(readFileSync(MANIFEST, 'utf8')) : {};
	const oldNotices = old.notices ?? [];
	const oldCited = old.cited ?? {};
	const held = existsSync(HELD) ? JSON.parse(readFileSync(HELD, 'utf8')) : {};
	// The ids of held lines: --write leaves their notices and fingerprints as they were.
	const heldIds = new Set(Object.keys(held).map((key) => key.split(': ')[1]));

	const pages = englishPages(YAML);
	const differences = [];
	const notes = [];
	const failures = [];

	// 4. Caveat dates. First, because it needs no network.
	// UPSTREAM_NOW (an ISO date and time) stands in for the present, to test this check.
	const now = process.env.UPSTREAM_NOW ? Date.parse(process.env.UPSTREAM_NOW) : Date.now();
	if (Number.isNaN(now)) throw new Error('UPSTREAM_NOW is not a date');
	for (const { id, data } of pages) {
		const verified = day(data.lastVerified);
		for (const moment of caveatMoments(data.caveat)) {
			if (moment.date > verified && moment.at < now) differences.push(`caveat date passed: ${id}: ${moment.text}`);
		}
	}

	// What the pages cite: `<lang>/<id>` -> pages.
	const citedBy = new Map();
	for (const { id, data } of pages) {
		for (const { url } of data.sources ?? []) {
			const m = String(url).match(NOTICE_URL);
			if (!m) continue;
			const key = `${m[1] ? URL_LANG[m[1]] : 'zh-cn'}/${m[2]}`;
			citedBy.set(key, [...new Set([...(citedBy.get(key) ?? []), id])]);
		}
	}
	// What records/version-notices.json says of each notice: `<lang>/<id>` -> { version, kind }.
	const versionNotices = readJson('records/version-notices.json').versions;
	const recorded = new Map();
	for (const entry of versionNotices) {
		for (const [kind, byLang] of Object.entries(entry)) {
			if (kind === 'version' || !byLang || typeof byLang !== 'object') continue;
			for (const [lang, ids] of Object.entries(byLang)) {
				for (const id of [ids].flat()) if (id != null) recorded.set(`${lang}/${id}`, { version: entry.version, kind });
			}
		}
	}
	const newest = versionNotices.map((e) => e.version).reduce((a, b) => (later(versionOf(b), versionOf(a)) ? b : a));

	// 1. The English notice list: every notice in one file, so any id not known is new.
	const known = new Set([...oldNotices.map((n) => String(n.id)), ...[...citedBy.keys(), ...recorded.keys()].filter((k) => k.startsWith('en/')).map((k) => k.slice(3))]);
	let menu = [];
	const seen = [];
	try {
		const text = await request(`${EDITIONS.en.json}ArticleMenu.json`);
		if (text === null) throw new Error('en/ArticleMenu.json: 404');
		menu = JSON.parse(text).map((x) => ({ id: String(x.articleId), start: String(x.startTime), title: String(x.articleTitle ?? '').trim() }));
		if (menu.length === 0) throw new Error('en/ArticleMenu.json: no notices found');
		seen.push(...menu.filter((item) => !known.has(item.id) || pendingPatch(item.title, newest)).sort((a, b) => b.start.localeCompare(a.start) || b.id.localeCompare(a.id)));
		const community = existsSync(join(ROOT, 'records/community/sources.json'));
		for (const item of seen) {
			const line = `${item.id}: start ${item.start} (as the list gives it), ${noticeUrl('en', item.id)}`;
			if (PATCH_TITLE.test(item.title)) {
				differences.push(`new version notice: ${line}`);
				if (community) {
					// The community section holds the newest version's guides (../COMMUNITY.md): look for new ones.
					const vs = [...new Set(readJson('records/community/sources.json').sources.map((s) => s.version))].sort();
					differences.push(`community section may be old: ${item.id}: its guides are for ${vs.join(', ')}; look for guides of the new version (community/)`);
				}
			} else if (BANNER_TITLE.test(item.title)) differences.push(`new banner notice: ${line}`);
			else notes.push(`note: new notice: ${line}`);
		}
	} catch (error) {
		failures.push(error.message);
	}

	// 2. The watched cited notices: of the newest version, of no version, or the standing Convene Details.
	const watched = [...citedBy.keys()].filter((key) => {
		const r = recorded.get(key);
		return !r || r.version === newest || r.kind === 'standard';
	});
	const cited = {};
	await each(watched, 4, async (key) => {
		const [lang, id] = key.split('/');
		const by = `cited by ${citedBy.get(key).join(', ')}`;
		try {
			const text = await request(`${EDITIONS[lang].json}article/${id}.json`);
			const article = text === null ? null : JSON.parse(text);
			if (!article || !article.articleContent) {
				differences.push(`cited notice gone: ${key}: ${noticeUrl(lang, id)}, ${by}`);
				return;
			}
			cited[key] = fingerprint(article);
			if (!oldCited[key]) differences.push(`not in the manifest: ${key}: ${noticeUrl(lang, id)}, ${by}`);
			else if (oldCited[key].sha256 !== cited[key].sha256) differences.push(`cited notice changed: ${key}: ${noticeUrl(lang, id)}, ${by}`);
		} catch (error) {
			failures.push(error.message);
		}
	});

	// 3. The client data, including a new version before the default branch changes.
	const pin = readJson('records/pins.json').arikatsu;
	let branches = [];
	try {
		const repo = await github(`repos/${DATA_REPO}`);
		for (let page = 1; ; page++) {
			const list = await github(`repos/${DATA_REPO}/branches?per_page=100&page=${page}`);
			branches.push(...list);
			if (list.length < 100) break;
		}
		const watch = dataBranches(branches, repo.default_branch, pin.game_version);
		const reported = new Set();
		for (const b of watch) {
			const sha = b.commit?.sha;
			if (!sha) throw new Error(`${DATA_REPO}: branch ${b.name} has no commit`);
			if (sha === pin.commit || reported.has(sha)) continue;
			reported.add(sha);
			const which = b.name === repo.default_branch ? `head of the default branch ${b.name}` : `head of branch ${b.name}`;
			differences.push(`new game data: ${sha.slice(0, 12)}: ${which} of ${DATA_REPO}; the pages use ${pin.commit.slice(0, 12)} (game version ${pin.game_version})`);
		}
	} catch (error) {
		failures.push(error.message);
	}

	differences.sort((a, b) => a.localeCompare(b));
	const holding = differences.filter((line) => Object.hasOwn(held, keyOf(line)));
	const open = differences.filter((line) => !Object.hasOwn(held, keyOf(line)));
	for (const key of Object.keys(held)) if (!differences.some((line) => keyOf(line) === key)) notes.push(`note: held, not reported: ${key}`);
	for (const line of open) console.log(line);
	for (const line of holding) console.log(`held: ${line} — ${held[keyOf(line)]}`);
	for (const line of notes) console.log(line);
	console.log(`${seen.length} new notices of ${menu.length} listed, ${Object.keys(cited).length} of ${watched.length} watched cited notices read (newest version ${newest}), ${branches.length} data branches, ${pages.length} pages; ${open.length} differences, ${notes.length} notes, ${holding.length} held.`);
	if (failures.length) throw new Error(failures.join('; '));

	if (write) {
		const knownIds = new Set(oldNotices.map((n) => String(n.id)));
		const byId = new Map(oldNotices.map((n) => [String(n.id), { id: String(n.id), start: n.start }]));
		for (const { id, start, title } of menu) {
			if (pendingPatch(title, newest)) continue;
			if (knownIds.has(id) || !heldIds.has(id)) byId.set(id, { id, start });
		}
		for (const key of Object.keys(cited)) {
			if (!heldIds.has(key)) continue;
			if (oldCited[key]) cited[key] = oldCited[key];
			else delete cited[key];
		}
		const notices = [...byId.values()].sort((a, b) => b.start.localeCompare(a.start) || Number(b.id) - Number(a.id));
		const sortedCited = Object.fromEntries(Object.entries(cited).sort(([a], [b]) => a.localeCompare(b)));
		const manifest = { read: new Date().toISOString().slice(0, 10), notices, cited: sortedCited };
		mkdirSync(dirname(MANIFEST), { recursive: true });
		writeFileSync(MANIFEST, JSON.stringify(manifest, null, '\t') + '\n');
		console.log('manifest updated.');
		return 0;
	}
	return open.length ? 1 : 0;
}

if (import.meta.main) {
	try {
		process.exitCode = await main();
	} catch (error) {
		console.error(`check not made: ${error.message}`);
		process.exitCode = 2;
	}
}
