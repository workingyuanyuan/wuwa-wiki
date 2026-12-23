// Acceptance checks on the built site in dist/. Run with `pnpm check` after `pnpm build`.
// Fails (exit 1) when an agent would get a worse page than a human does.
//
//  1. Pairing: every HTML page has a Markdown twin, an alternate link, a visible
//     link to the twin, and entries in llms.txt and index.json.
//  2. Clean Markdown: no JSX, no MDX imports, no `:::` directives.
//  3. First 5,000 characters: the answer, scope and caveat appear within the first
//     5,000 characters of the Markdown twin and of the text extracted from the HTML.
//  4. Equivalence: headings and code blocks extracted from the HTML match the twin, and so do
//     the headings a readability-style extractor keeps.
//  5. No decoration leak: marks the skin draws with CSS must not appear in the
//     text extracted from the HTML.
//     Home page: it links every page, or an index page that links it.
//  6. Language parity: every language has the same pages, dates, sources, names, code
//     blocks and link targets. Japanese and Korean are partial: a page they lack must be
//     listed in records/pending.json, a listed page must not exist, links to listed pages
//     are absent from that language, and Starlight's English fallback at such an address
//     is noindex and listed nowhere.
//  7. Bundles: each language's llms-small.txt carries every page's answer and caveat, and
//     llms-full.txt those of every page but the story acts and profiles (inFullBundle); a hidden pointer to the Markdown twin survives extraction.
//  8. llms.txt: notes, bundles and other languages within the first 5,000 characters.
//  9. The 404 page links each language's home page and page list.
// 10. robots.txt names the sitemap and carries a Content-Signal line.
// 11. The header links the first page of each sidebar section (resonators, weapons, echoes,
//     versions, systems, community guides); the page notes link the Markdown twin, llms.txt and index.json; no text in <main>
//     is about the site or the page; the body does not open with a paragraph after the
//     answer line; every footnote links a listed source; under community/ every judgment names
//     its source (scripts/check-page-text.mjs).
// 12. Released only: resonator pages and records hold only ids of records/released.json, and no
//     output names an unreleased resonator, weapon or echo (when cache/candidates.json is present).
// 14. Prose ledger: every unit of the site's own prose has been read against
//     scripts/prose-rubric.md and is recorded in reviews/prose-ledger.json (scripts/prose-review.mjs).
// 15. Home counts: the counts in each language's home-page table match records/
//     (scripts/check-home-counts.mjs).
// Being found: title, description, canonical, hreflang and sitemap (scripts/check-found.mjs).
// Heading levels: h2, h3 and h4 get smaller in that order at every width (scripts/check-headings.mjs).
//
// Speed (scripts/check-pool.mjs): the checks that parse a page's HTML run in worker threads, and
// their result is kept under a hash of the page's files and these scripts, so an unchanged page
// is not parsed again. The checks that compare a page with the rest of the site (llms.txt,
// index.json, bundles, other languages, records) run on every page every time.

import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { SITE, LOCALES, LLMS_NOTES, localeOf, bareId, idInLocale, htmlPath, mdPath, llmsPath, withBase, inFullBundle } from '../src/lib/site.mjs';
import { bundlePath } from '../src/lib/llms.mjs';
import { readPages, readPending } from '../src/lib/content-index.mjs';
import { checkFound, headFacts } from './check-found.mjs';
import { checkHeadings } from './check-headings.mjs';
import { checkHeaderAndOutputs, checkSelfReference, checkOpening, checkFootnotes, checkCommunity } from './check-page-text.mjs';
import { checkProse } from './prose-review.mjs';
import { checkHomeCounts } from './check-home-counts.mjs';
import { runPool, servePool, poolTask, PageCache, hash, fileHash, codeHash } from './check-pool.mjs';

const ROOT = fileURLToPath(new URL('../', import.meta.url));
const DIST = fileURLToPath(new URL('../dist/', import.meta.url));
const LIMIT = 5000;
// The top-level sidebar groups, in order, by the id of their first page (astro.config.mjs).
const hasPage = (id) => ['.md', '/index.md'].some((ext) => existsSync(new URL(`../src/content/docs/${id}${ext}`, import.meta.url)));
const SECTIONS = ['resonators', 'weapons', 'echoes', 'enemies', 'materials', 'versions', 'story', 'systems/controls', 'community'].filter(hasPage);

const read = (path) => readFileSync(join(DIST, path), 'utf8');
const normalize = (text) => text.replace(/\s+/g, ' ').trim();
const fileOf = (id) => (htmlPath(id) + 'index.html').slice(1);
const isHome = (id) => id === 'index' || LOCALES.some((l) => l.dir === id);

/** Fenced code blocks of a Markdown string, as trimmed strings. */
function codeBlocks(markdown) {
	return [...markdown.matchAll(/^```[^\n]*\n([\s\S]*?)^```/gm)].map((m) => m[1].trim());
}
/** ATX headings of a Markdown string outside code blocks, as `level text`. */
function headings(markdown) {
	const withoutCode = markdown.replace(/^```[^\n]*\n[\s\S]*?^```/gm, '');
	return [...withoutCode.matchAll(/^(#{1,6}) (.+)$/gm)].map((m) => `${m[1].length} ${m[2].trim()}`);
}

// jsdom, Readability and Turndown load only where a page is parsed: a run whose pages are all
// cached does without them.
const require = createRequire(import.meta.url);
let parser;
const loadParser = () => {
	if (!parser) {
		const TurndownService = require('turndown');
		parser = {
			JSDOM: require('jsdom').JSDOM,
			Readability: require('@mozilla/readability').Readability,
			turndown: new TurndownService({ headingStyle: 'atx', codeBlockStyle: 'fenced' }),
		};
	}
	return parser;
};
// A JSDOM window holds its whole document until it is closed and the event loop has turned;
// with long pages (story text) the checks run out of memory unless each page's windows are
// closed and the loop yields before the next page (scripts/check-pool.mjs yields).
const openWindows = [];
const jsdom = (html, options) => {
	const dom = new (loadParser().JSDOM)(html, options);
	openWindows.push(dom.window);
	return dom;
};
const closeWindows = () => {
	while (openWindows.length) openWindows.pop().close();
};

/**
 * The checks of one page that parse its HTML. They read the page's HTML and Markdown twin, its
 * frontmatter, the sidebar sections and, on a home page, the pages of its language that it
 * links: the cache key covers exactly these. Returns the problems and the <head> facts for
 * check-found.
 */
function checkPageHtml({ id, data, mine }) {
	const out = [];
	const fail = (page, message) => out.push(`${page}: ${message}`);
	const { Readability, turndown } = loadParser();
	const md = read(mdPath(id).slice(1));
	const html = read(fileOf(id));
	const dom = jsdom(html, { url: SITE + htmlPath(id) });
	const doc = dom.window.document;
	const head = headFacts(doc.head);

	// 1. Pairing
	const alternate = doc.querySelector('link[rel="alternate"][type="text/markdown"]');
	if (alternate?.getAttribute('href') !== SITE + mdPath(id)) fail(id, 'missing or wrong <link rel="alternate" type="text/markdown">');
	if (!doc.querySelector(`main a[href="${withBase(mdPath(id))}"]`)) fail(id, 'no visible link to the Markdown twin inside <main>');
	if (!doc.querySelector('script[type="application/ld+json"]')) fail(id, 'missing JSON-LD');

	// 7. The pointer for agents
	const note = doc.querySelector('main .agent-note');
	if (!note?.textContent.includes(SITE + mdPath(id)) || !note.textContent.includes(SITE + llmsPath(localeOf(id)))) fail(id, 'missing hidden pointer to the Markdown twin and the page list');
	if (note && (note.hasAttribute('hidden') || note.getAttribute('aria-hidden') === 'true' || note.getAttribute('style'))) {
		fail(id, 'the pointer for agents must be hidden by CSS class only, or extractors drop it');
	}

	// 3. First 5,000 characters of the HTML.
	const required = [
		['answer', data.description],
		['scope', data.appliesTo],
		['caveat', data.caveat],
	];
	// Readability changes the document it reads: it reads a copy made before anything is removed.
	const pristine = doc.cloneNode(true);
	// Worst case for HTML: a fetch tool that keeps the whole body, navigation included.
	for (const el of doc.querySelectorAll('script, style, template, svg')) el.remove();
	const bodyHead = normalize(doc.body.textContent).slice(0, LIMIT);
	for (const [name, text] of required) {
		if (!bodyHead.includes(normalize(String(text)))) fail(id, `${name} not within the first ${LIMIT} characters of the full HTML text`);
	}

	// 4. Equivalence, on the article that a readability-style extractor keeps.
	const article = new Readability(pristine).parse();
	const mainEl = doc.querySelector('main');
	const extracted = turndown.turndown(mainEl.innerHTML);
	const mdBody = md.slice(md.indexOf('\n---\n') + 5);
	// The twin may escape Markdown punctuation in a heading (`\#2`); the page shows it unescaped.
	const wantHeadings = headings(mdBody).map((h) => normalize(h.replace(/\\([!-/:-@[-`{-~])/g, '$1').replace(/\\/g, '').replace(/`/g, '')));
	const gotHeadings = headings(extracted)
		.filter((h) => !h.startsWith('1 '))
		.map((h) => normalize(h.replace(/\\/g, '').replace(/`/g, '')));
	if (JSON.stringify(wantHeadings) !== JSON.stringify(gotHeadings)) {
		fail(id, `headings differ between HTML and Markdown twin\n    md:   ${wantHeadings.join(' | ')}\n    html: ${gotHeadings.join(' | ')}`);
	}
	// The same headings on the article a readability-style extractor keeps: a heading it
	// drops leaves the rows below it under the previous heading (Starlight's anchor label as
	// link text did this to short headings; src/lib/anchor-label.mjs moves it to aria-label).
	const keptHeadings = article ? headings(turndown.turndown(article.content))
		.filter((h) => !h.startsWith('1 '))
		.map((h) => normalize(h.replace(/\\/g, '').replace(/`/g, ''))) : [];
	if (JSON.stringify(wantHeadings) !== JSON.stringify(keptHeadings)) {
		fail(id, `a readability-style extractor drops headings\n    md:   ${wantHeadings.join(' | ')}\n    kept: ${keptHeadings.join(' | ')}`);
	}
	const wantCode = codeBlocks(mdBody).map(normalize);
	const gotCode = [...mainEl.querySelectorAll('pre')].map((pre) => {
		const lines = [...pre.querySelectorAll('.ec-line')];
		const text = lines.length ? lines.map((l) => l.textContent).join('\n') : pre.textContent;
		return normalize(text);
	});
	if (JSON.stringify(wantCode) !== JSON.stringify(gotCode)) {
		fail(id, `code blocks differ between HTML (${gotCode.length}) and Markdown twin (${wantCode.length})`);
		for (let i = 0; i < Math.max(wantCode.length, gotCode.length); i++) {
			if (wantCode[i] !== gotCode[i]) {
				out.push(`    block ${i + 1}\n      md:   ${wantCode[i]}\n      html: ${gotCode[i]}`);
				break;
			}
		}
	}
	if (!article || !normalize(article.textContent).includes(normalize(String(data.description)))) {
		fail(id, 'a readability-style extractor does not keep the answer');
	}
	if (article && !article.textContent.includes(SITE + mdPath(id))) {
		fail(id, 'a readability-style extractor does not keep the pointer to the Markdown twin');
	}

	// The home page reaches every page of its language in at most two steps: it links the
	// page itself, or an index page that links it, each within the first 5,000 characters
	// an extractor returns. A page that neither lists is one an agent cannot find.
	if (isHome(id)) {
		// A game wiki's home page shows an official key visual of the game (root AGENTS.md, Visible page).
		if (!/<img[^>]+src="[^"]*\/art\/key-visual\.webp"/.test(html)) fail(id, 'the home page shows no key visual (/art/key-visual.webp)');
		// A game wiki's home page says in its answer line what the game is: its name and when it came out,
		// not a list of what the site holds (root AGENTS.md, Content contract).
		{
			const game = String(data.title).replace(/\s*(wiki|위키)$/i, '');
			if (!String(data.description).includes(game) || !/\d{4}-\d{2}-\d{2}/.test(String(data.description)))
				fail(id, `the home page's description does not say what ${game} is (its name and its release date)`);
		}
		const head = turndown.turndown(article?.content ?? '').slice(0, LIMIT);
		const direct = mine.filter((other) => head.includes(`(${withBase(htmlPath(other))})`) || head.includes(`(${SITE}${htmlPath(other)})`));
		const indexHeads = direct.map((other) => {
			const parsed = new Readability(jsdom(read(fileOf(other)), { url: SITE + htmlPath(other) }).window.document).parse();
			return turndown.turndown(parsed?.content ?? '').slice(0, LIMIT);
		});
		for (const other of mine) {
			if (direct.includes(other)) continue;
			const link = [`(${withBase(htmlPath(other))})`, `(${SITE}${htmlPath(other)})`];
			if (!indexHeads.some((h) => link.some((l) => h.includes(l)))) {
				fail(id, `${htmlPath(other)} is linked neither from the home page nor from an index page it links, within the first ${LIMIT} extracted characters`);
			}
		}
	}

	// Header, page notes and page text (scripts/check-page-text.mjs): the header links the
	// sections in the sidebar's order, the page notes link the twin, llms.txt and index.json,
	// and no text in <main> is about the site or the page.
	checkHeaderAndOutputs(doc, id, fail, {
		sections: SECTIONS.map((s) => withBase(htmlPath(idInLocale(s, localeOf(id))))),
		outputs: [withBase(mdPath(id)), withBase(llmsPath(localeOf(id))), withBase('/index.json')],
	});
	checkSelfReference(doc, id, fail);
	checkOpening(doc, id, fail);
	checkFootnotes(doc, id, fail, (data.sources || []).map((s) => s.url.replace(/\/$/, '')));
	// The community section (../COMMUNITY.md): every judgment links its source or names one its h2 section linked.
	if (/^community(\/|$)/.test(bareId(id))) checkCommunity(doc, id, fail, (data.sources || []).map((s) => s.url.replace(/\/$/, '')));

	// 5. No decoration leak into extracted text.
	const visible = normalize(doc.body.textContent);
	for (const [name, pattern] of [
		// Add a pattern here for every piece of text the skin draws with CSS `content`; its other
		// marks (sparkles, diamonds, arrows) are shapes with empty content.
		['footnote back-link glyph', /↩/],
	]) {
		if (pattern.test(visible)) fail(id, `decoration leaked into page text: ${name}`);
	}
	// The skin numbers section headings with a CSS counter (01, 02, …); a number written into a heading's text would show twice.
	for (const h of doc.querySelectorAll('.sl-markdown-content h2')) {
		if (/^\s*0\d\b/.test(h.textContent)) fail(id, `decoration leaked into page text: section number in "${h.textContent.trim()}"`);
	}

	closeWindows();
	return { failures: out, head };
}

// A Starlight English fallback at the address of a pending page is not a page of its language:
// noindex, no hreflang, no JSON-LD, not searched.
function checkFallback({ file }) {
	const out = [];
	const head = jsdom(read(file)).window.document;
	if (head.querySelector('meta[name="robots"]')?.getAttribute('content') !== 'noindex') out.push(`${file}: fallback page without <meta name="robots" content="noindex">`);
	if (head.querySelector('link[hreflang]')) out.push(`${file}: fallback page with hreflang links`);
	if (head.querySelector('script[type="application/ld+json"]')) out.push(`${file}: fallback page with JSON-LD`);
	if (head.querySelector('[data-pagefind-body]')) out.push(`${file}: fallback page in the site search`);
	closeWindows();
	return { failures: out };
}

// 9. A wrong URL is not a dead end: the 404 page links each language's home and page list.
function checkNotFound() {
	const out = [];
	const notFound = jsdom(read('404.html')).window.document;
	for (const locale of LOCALES) {
		for (const href of [locale.dir ? `/${locale.dir}/` : '/', llmsPath(locale)].map(withBase)) {
			if (!notFound.querySelector(`main a[href="${href}"]`)) out.push(`404.html: no link to ${href}`);
		}
	}
	closeWindows();
	return { failures: out };
}

const TASKS = { page: checkPageHtml, fallback: checkFallback, notFound: checkNotFound };

if (poolTask('check-dist')) {
	await servePool((item) => TASKS[item.task](item));
} else {
	await main();
}

async function main() {
	const failures = [];
	const fail = (page, message) => failures.push(`${page}: ${message}`);

	if (!existsSync(DIST)) {
		console.error('dist/ not found. Run `pnpm build` first.');
		process.exit(1);
	}

	const cache = new PageCache(ROOT, 'check-dist');
	const code = codeHash(ROOT);
	const pages = readPages({ cache, key: (text) => hash(code, text) });
	const byId = new Map(pages.map((p) => [p.id, p]));
	const ids = new Set(byId.keys());
	const english = pages.filter((p) => localeOf(p.id) === LOCALES[0]);

	// The prose ledger reads every page in threads of its own; it runs alongside the checks below.
	const prose = [];
	const proseDone = checkProse((page, message) => prose.push(`${page}: ${message}`), DIST).catch((error) => error);

	// Partial languages. records/pending.json lists, per content folder, the English pages that
	// language does not have yet. Every other English page must exist in every language.
	const pendingRaw = readPending();
	/** Locale -> set of bare page ids that language lacks. */
	const pending = new Map(LOCALES.map((l) => [l, new Set()]));
	for (const [dir, list] of Object.entries(pendingRaw)) {
		const locale = LOCALES.find((l) => l.dir && l.dir === dir);
		if (!locale) {
			fail('records/pending.json', `"${dir}" is not a language folder of the site`);
			continue;
		}
		for (const bare of list) {
			if (!ids.has(bare)) fail('records/pending.json', `${dir}: ${bare} is not an English page`);
			if (ids.has(idInLocale(bare, locale))) fail('records/pending.json', `${dir}: ${bare} is listed as pending, but ${idInLocale(bare, locale)} exists`);
			pending.get(locale).add(bare);
		}
	}
	const isPending = (bare, locale) => pending.get(locale).has(bare);
	for (const { id } of english) {
		for (const locale of LOCALES.slice(1)) {
			const otherId = idInLocale(id, locale);
			if (!ids.has(otherId) && !isPending(id, locale)) fail(otherId, `missing: no ${locale.label} version of ${id}, and records/pending.json does not list it`);
		}
	}
	for (const { id } of pages) {
		if (!ids.has(bareId(id))) fail(id, `no English page ${bareId(id)}`);
	}

	/** Prose of a Markdown body: code blocks removed. */
	const prose_ = (body) => body.replace(/^```[^\n]*\n[\s\S]*?^```/gm, '');
	/** Whether an internal link names a file (an image) rather than a page. */
	const isFile = (path) => /\.[a-z0-9]+$/i.test(path);
	/** Page id named by an internal link path: `/ja/operators/` -> `ja/operators`, `/` -> `index`. */
	function idFromLink(path) {
		const trimmed = path.replace(/^\/+|\/+$/g, '');
		return trimmed === '' ? 'index' : trimmed;
	}
	/** Internal link paths of a body outside code, in order. */
	const internalLinks = (body) => [...prose_(body).matchAll(/\]\((\/[^)\s#]*)/g)].map((m) => m[1]);
	/** Link targets of a body: pages without their language prefix, files as written. */
	const linkTargets = (body) => new Set(internalLinks(body).map((path) => (isFile(path) ? path : bareId(idFromLink(path)))));

	/** Each language's llms.txt, by locale. */
	const llmsTxt = new Map(LOCALES.map((l) => [l, read(llmsPath(l).slice(1))]));
	const indexJson = JSON.parse(read('index.json'));
	const listedTwins = new Set(indexJson.pages.map((p) => p.markdown));
	/**
	 * Whether a bundle, whitespace collapsed, holds a text (whitespace collapsed). The bundle is read
	 * once. A text found in the bundle as written is found in it collapsed too, since the text has
	 * no runs of whitespace and neither starts nor ends with any; the bundle is collapsed only for a
	 * text it does not hold as written. Each search starts where the last one matched, as the
	 * bundle lists the pages in about the order they are checked; then it searches from the start.
	 */
	const bundles = new Map();
	const inBundle = (locale, set, text) => {
		const path = bundlePath(locale, set);
		if (!bundles.has(path)) bundles.set(path, { raw: read(path.slice(1)), collapsed: null, at: 0 });
		const b = bundles.get(path);
		let i = b.raw.indexOf(text, b.at);
		if (i < 0) i = b.raw.indexOf(text);
		if (i >= 0) {
			b.at = i;
			return true;
		}
		b.collapsed ??= normalize(b.raw);
		return b.collapsed.includes(text);
	};
	/** Markdown twins, each read once. */
	const twins = new Map();
	const readTwin = (id) => {
		if (!twins.has(id)) twins.set(id, read(mdPath(id).slice(1)));
		return twins.get(id);
	};

	// Every HTML file in dist must belong to a known page (or be the 404 page).
	function htmlFiles(dir) {
		return readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
			e.isDirectory()
				? e.name.startsWith('_') || e.name === 'pagefind'
					? []
					: htmlFiles(join(dir, e.name))
				: e.name.endsWith('.html')
					? [relative(DIST, join(dir, e.name)).replace(/\\/g, '/')]
					: []
		);
	}
	const expectedHtml = new Set(pages.map((p) => fileOf(p.id)));
	/** Starlight's English fallbacks at the addresses of pending pages: file -> locale page id. */
	const fallbackHtml = new Map(
		[...pending].flatMap(([locale, set]) => [...set].map((bare) => [fileOf(idInLocale(bare, locale)), idInLocale(bare, locale)]))
	);
	/** Work for the threads: each item with the key of its cached result. */
	const work = [];
	for (const file of htmlFiles(DIST)) {
		if (file === '404.html' || expectedHtml.has(file)) continue;
		if (!fallbackHtml.has(file)) {
			fail(file, 'HTML page without a content entry');
			continue;
		}
		work.push({ item: { task: 'fallback', file }, key: hash(code, 'fallback', file, readFileSync(join(DIST, file))) });
	}
	// No output for agents names a fallback address or a twin of one.
	const fallbackUrls = [...fallbackHtml.values()].flatMap((id) => [SITE + htmlPath(id), SITE + mdPath(id)]);
	const outputs = [
		['index.json', read('index.json')],
		...LOCALES.flatMap((l) => [llmsPath(l), bundlePath(l, 'full'), bundlePath(l, 'small')].map((path) => [path, read(path.slice(1))])),
	];
	for (const [name, text] of outputs) {
		for (const url of fallbackUrls) if (text.includes(url + ')') || text.includes(url + '>') || text.includes(url + '"') || text.includes(url + '\n')) fail(name, `names ${url}, a page its language does not have`);
	}
	for (const id of fallbackHtml.values()) {
		if (existsSync(join(DIST, mdPath(id).slice(1)))) fail(mdPath(id), 'Markdown twin of a page its language does not have');
	}

	// Per page: the checks against the rest of the site here, every time; the checks that parse
	// the page's HTML in the threads, unless the cache holds their result.
	/** Page id -> problems found here, in page order; the threads' problems follow each page's. */
	const own = new Map();
	const htmlHash = new Map();
	const present = pages.filter(({ id }) => {
		if (!existsSync(join(DIST, fileOf(id)))) {
			fail(id, `missing HTML page ${fileOf(id)}`);
			return false;
		}
		if (!existsSync(join(DIST, mdPath(id).slice(1)))) {
			fail(id, `missing Markdown twin ${mdPath(id).slice(1)}`);
			return false;
		}
		htmlHash.set(id, fileHash(join(DIST, fileOf(id))));
		return true;
	});
	for (const { id, data, body } of present) {
		const out = [];
		own.set(id, out);
		const failHere = (page, message) => out.push(`${page}: ${message}`);
		const md = readTwin(id);

		// 1. Pairing, 7. Bundles
		if (!llmsTxt.get(localeOf(id)).includes(SITE + mdPath(id))) failHere(id, `Markdown twin not listed in ${llmsPath(localeOf(id))}`);
		if (!listedTwins.has(SITE + mdPath(id))) failHere(id, 'page not listed in index.json');
		for (const set of inFullBundle(id) ? ['full', 'small'] : ['small']) {
			for (const t of [data.description, data.caveat]) {
				if (!inBundle(localeOf(id), set, normalize(String(t)))) failHere(id, `answer or caveat missing from ${bundlePath(localeOf(id), set)}`);
			}
		}

		// 2. Clean Markdown
		const mdProse = md.replace(/^```[^\n]*\n[\s\S]*?^```/gm, '').replace(/`[^`\n]*`/g, '');
		// An escaped \< is text (game text such as \<MARTHE 월간지\>), not a tag.
		if (/(?<!\\)<[A-Z][A-Za-z]*[\s/>]/.test(mdProse)) failHere(id, 'JSX component tag in Markdown twin');
		if (/^import\s.+from\s/m.test(mdProse)) failHere(id, 'MDX import in Markdown twin');
		if (/^:::/m.test(mdProse)) failHere(id, '`:::` directive in Markdown twin');

		// The answer under the title is one short sentence: LOCALES gives each language's limit
		// (English 110, Chinese 70, Japanese 70, Korean 90 characters).
		const maxAnswer = localeOf(id).maxDescription;
		// On a page about one thing (a character, a chapter), the answer line does not repeat the game's
		// name: the reader is on that game's wiki (root AGENTS.md, Content contract).
		{
			const loc = localeOf(id);
			const bare = loc.dir && id.startsWith(loc.dir + '/') ? id.slice(loc.dir.length + 1) : id;
			const home = byId.get(loc.dir || 'index')?.data;
			// An attribute's list of resonators is an index page and keeps the name.
			if (home && /^(resonators|weapons|echoes|versions)\/./.test(bare) && !/^resonators\/(glacio|fusion|electro|aero|spectro|havoc)$/.test(bare)) {
				const names = [home.title, ...(home.aliases ?? [])].map((n) => String(n).replace(/\s*(wiki|위키)$/i, '')).filter((n) => n.length >= 3);
				const hit = names.find((n) => String(data.description).includes(n));
				if (hit) failHere(id, `the answer line repeats the game's name (${hit}); the page is about one thing of the game`);
			}
		}
		if (String(data.description).length > maxAnswer) failHere(id, `description is ${String(data.description).length} characters; the limit is ${maxAnswer}`);

		// 3. First 5,000 characters of the Markdown twin.
		const mdHead = normalize(md.slice(0, LIMIT));
		for (const [name, text] of [
			['answer', data.description],
			['scope', data.appliesTo],
			['caveat', data.caveat],
		]) {
			if (!mdHead.includes(normalize(String(text)))) failHere(id, `${name} not within the first ${LIMIT} characters of the Markdown twin`);
		}

		// 6. Language parity
		const mine = localeOf(id);
		// Links stay inside the page's language and never lead to a page that language lacks.
		for (const path of internalLinks(body).filter((path) => !isFile(path))) {
			if (localeOf(idFromLink(path)) !== mine) failHere(id, `link ${path} leaves the page's language`);
			else if (isPending(bareId(idFromLink(path)), mine)) failHere(id, `link ${path} leads to a page ${mine.label} does not have yet (records/pending.json)`);
			else if (!ids.has(idFromLink(path))) failHere(id, `link ${path} leads to no page`);
		}
		for (const other of LOCALES) {
			if (other === mine) continue;
			const otherId = idInLocale(id, other);
			if (!ids.has(otherId)) {
				// Reported once, above, for each English page a language lacks.
				continue;
			}
			const twin = byId.get(otherId).data;
			const same = (a, b) => JSON.stringify(a ?? null) === JSON.stringify(b ?? null);
			if (!same(data.lastVerified, twin.lastVerified)) failHere(id, `lastVerified differs from ${otherId}`);
			if (!same(data.effectiveDate, twin.effectiveDate)) failHere(id, `effectiveDate differs from ${otherId}`);
			// The page title in one language is an alias in the other, so compare the whole set of names.
			const names = (d) => (d.aliases ? [d.title, ...d.aliases].map(String).sort() : null);
			if (Boolean(data.aliases) !== Boolean(twin.aliases)) failHere(id, `aliases present in only one of ${id} and ${otherId}`);
			else if (data.aliases && !same(names(data), names(twin))) failHere(id, `title and aliases do not name the same set as ${otherId}`);
			if (!same(data.sources?.map((s) => s.url), twin.sources?.map((s) => s.url))) failHere(id, `source URLs differ from ${otherId}`);
			const otherMd = readTwin(otherId);
			if (!same(codeBlocks(md), codeBlocks(otherMd))) failHere(id, `code blocks differ from ${otherId}`);
			if (headings(md).length !== headings(otherMd).length) failHere(id, `number of headings differs from ${otherId}`);
			// The same link targets, except links to pages that either language lacks.
			const lacking = (bare) => isPending(bare, mine) || isPending(bare, other);
			const targets = (pageId) => [...linkTargets(byId.get(pageId).body)].filter((t) => !lacking(t)).sort();
			const a = targets(id);
			const b = targets(otherId);
			if (!same(a, b)) {
				failHere(id, `link targets differ from ${otherId}: only here ${a.filter((t) => !b.includes(t)).join(' ') || '-'}; only there ${b.filter((t) => !a.includes(t)).join(' ') || '-'}`);
			}
		}

		// A home page's check reads the pages of its language that it links.
		const mineIds = isHome(id) ? pages.filter((p) => p.id !== id && localeOf(p.id) === mine).map((p) => p.id) : [];
		work.push({
			item: { task: 'page', id, data, mine: mineIds },
			key: hash(code, 'page', id, data, htmlHash.get(id), md, SECTIONS, mineIds.map((other) => [other, htmlHash.get(other)])),
		});
	}
	work.push({ item: { task: 'notFound' }, key: hash(code, 'notFound', readFileSync(join(DIST, '404.html'))) });

	const todo = work.filter((w) => !cache.has(w.key));
	const results = await runPool(new URL(import.meta.url), 'check-dist', todo.map((w) => w.item));
	todo.forEach((w, n) => cache.set(w.key, results[n]));
	const fresh = new Map(todo.map((w, n) => [w, results[n]]));
	const resultOf = (w) => (fresh.has(w) ? fresh.get(w) : cache.get(w.key));
	const heads = new Map();
	for (const w of work) {
		const result = resultOf(w);
		if (w.item.task === 'page') {
			failures.push(...own.get(w.item.id), ...result.failures);
			heads.set(w.item.id, result.head);
		} else failures.push(...result.failures);
	}

	// 8. llms.txt: what an agent must know before it answers, the bundles and the other
	// languages all come within the first 5,000 characters, ahead of the page list.
	for (const locale of LOCALES) {
		const name = llmsPath(locale);
		const head = llmsTxt.get(locale).slice(0, LIMIT);
		for (const note of LLMS_NOTES[locale.lang].notes) {
			if (!head.includes(note)) fail(name, `a note is not within the first ${LIMIT} characters`);
		}
		const links = [
			...['full', 'small'].map((set) => bundlePath(locale, set)),
			'/index.json',
			...LOCALES.filter((other) => other !== locale).map(llmsPath),
		];
		for (const link of links) {
			if (!head.includes(`${SITE}${link}`)) fail(name, `link to ${link} is not within the first ${LIMIT} characters`);
		}
		const listed = pages.filter((p) => localeOf(p.id) === locale);
		const beyond = listed.filter((p) => !head.includes(SITE + mdPath(p.id))).length;
		if (beyond) console.warn(`note: ${name} lists ${beyond} of ${listed.length} pages beyond its first ${LIMIT} characters`);
	}

	// 10. robots.txt names the sitemap and states how the content may be used.
	const robots = existsSync(join(DIST, 'robots.txt')) ? read('robots.txt') : '';
	if (!robots.includes(`Sitemap: ${SITE}/sitemap-index.xml`)) fail('robots.txt', 'missing or without the sitemap');
	if (!/^Content-Signal: /m.test(robots)) fail('robots.txt', 'no Content-Signal line');

	// 12. Released only (fail closed): every resonator, weapon, echo and Sonata record is an id of
	//     records/released.json, and every resonator page has a record. When cache/candidates.json is
	//     present (a local run; the deploy has no cache), no output names a resonator, weapon or echo
	//     of the client that released.json lacks.
	{
		const rec = (f) => JSON.parse(readFileSync(new URL(`../records/${f}`, import.meta.url), 'utf8'));
		const released = rec('released.json');
		const has = (kind, id) => Object.hasOwn(released[kind], String(id));
		const resDir = new URL('../records/resonators/', import.meta.url);
		const resonators = readdirSync(resDir).filter((f) => f.endsWith('.json')).map((f) => JSON.parse(readFileSync(new URL(f, resDir), 'utf8')));
		for (const r of resonators) for (const i of r.ids) if (!has('resonators', i)) fail(`records/resonators/${r.slug}.json`, `id ${i} is not released`);
		for (const [kind, file] of [['weapons', 'weapons.json'], ['echoes', 'echoes.json'], ['sonatas', 'sonatas.json']]) {
			for (const x of rec(file)) if (!has(kind, x.id)) fail(`records/${file}`, `id ${x.id} is not released`);
		}
		const slugs = new Set(resonators.map((r) => r.slug));
		// An attribute's index page (resonators/havoc) is named by the attribute, not a record.
		const attrs = new Set(resonators.map((r) => r.attribute.names.en.toLowerCase()));
		for (const { id } of pages) {
			const m = /^resonators\/([a-z0-9-]+)(\/profile)?$/.exec(bareId(id));
			if (m && m[1] !== 'index' && !(attrs.has(m[1]) && !m[2]) && !slugs.has(m[1])) fail(id, 'resonator page without a released record');
		}
		// A clean watch checkout has no candidates cache. Check the committed release and navigation
		// records in both directions so a missed regeneration cannot silently drop new items.
		const pin = rec('pins.json').arikatsu;
		const versions = rec('versions.json').map((v) => v.version);
		if (pin.game_version.split('.').slice(0, 2).join('.') !== versions.at(-1)) fail('records/pins.json', 'client and latest version differ');
		if (JSON.stringify(versions) !== JSON.stringify(rec('version-notices.json').versions.map((v) => v.version))) fail('records/versions.json', 'version list differs from the notices');
		const versionSlugs = versions.map((v) => v.replace('.', '-')).reverse();
		if (JSON.stringify(rec('sidebar.json').versions) !== JSON.stringify(versionSlugs)) fail('records/sidebar.json', 'regenerate the versions list');
		for (const v of versionSlugs) if (!hasPage(`versions/${v}`)) fail('versions', `missing version page ${v}`);
		const order = rec('resonator-order.json');
		if (order.length !== slugs.size || new Set(order).size !== slugs.size || order.some((s) => !slugs.has(s))) fail('records/resonator-order.json', 'list differs from released Resonators');
		for (const slug of slugs) {
			if (!hasPage(`resonators/${slug}`) || !hasPage(`resonators/${slug}/profile`)) fail('resonators', `missing page or profile for ${slug}`);
		}
		const weapons = rec('weapons.json');
		for (const [kind, ids] of [['resonators', resonators.flatMap((r) => r.ids)], ['weapons', weapons.map((w) => w.id)]]) {
			const built = new Set(ids.map(String));
			for (const id of Object.keys(released[kind])) if (!built.has(id)) fail('records/released.json', `released ${kind} id ${id} has no record`);
		}
		// Weapon pages group many records. An existing page can still be missing a new weapon.
		const types = [...new Set(weapons.map((w) => w.type.id))].sort((a, b) => a - b);
		const weaponPages = rec('sidebar.json').weaponTypes;
		if (types.length !== weaponPages.length) fail('records/sidebar.json', 'weapon type count differs from records');
		for (const [i, slug] of weaponPages.entries()) {
			const group = weapons.filter((w) => w.type.id === types[i]);
			for (const locale of LOCALES) {
				const id = idInLocale(`weapons/${slug}`, locale);
				if (!ids.has(id)) {
					fail(id, 'missing weapon type page');
					continue;
				}
				const names = group.map((w) => w.names[locale.dir || 'en']).sort();
				const shown = headings(readTwin(id)).filter((h) => h.startsWith('3 ')).map((h) => h.slice(2).replace(/\\(.)/g, '$1')).sort();
				if (JSON.stringify(names) !== JSON.stringify(shown)) fail(id, 'weapon headings differ from records/weapons.json');
			}
		}
		const candidates = new URL('../cache/candidates.json', import.meta.url);
		if (existsSync(candidates)) {
			const cand = JSON.parse(readFileSync(candidates, 'utf8'));
			if (cand.pin?.commit !== pin.commit) fail('cache/candidates.json', 'stale client data, run build_records.py --candidates-only');
			const names = (kind, keep) => cand[kind].filter(keep).flatMap((x) => Object.values(x.names ?? {})).filter((n) => n && n.length >= 2);
			const releasedNames = new Set(['resonators', 'weapons', 'echoes'].flatMap((k) => names(k, (x) => has(k, x.id))));
			const unreleased = [...new Set(['resonators', 'weapons', 'echoes'].flatMap((k) => names(k, (x) => !has(k, x.id))))].filter((n) => !releasedNames.has(n));
			// A name that the game text of a released entry itself uses (a summon named in a skill, an NPC
			// form of a resonator in a story title, a speaker in a released act) is released text, not a leak.
			const storyDir = new URL('../records/story/', import.meta.url);
			const story = existsSync(storyDir) ? readdirSync(storyDir).filter((f) => f.endsWith('.json')).map((f) => readFileSync(new URL(f, storyDir), 'utf8')) : [];
			const releasedText = [JSON.stringify(resonators), ...['weapons.json', 'echoes.json', 'sonatas.json'].map((f) => JSON.stringify(rec(f))), ...story].join('\n');
			const outs = [...llmsTxt.values(), JSON.stringify(indexJson)];
			for (const { id } of pages) outs.push(readTwin(id));
			// Every name is looked for in every text: kept in the cache under a hash of all of them.
			const key = hash(code, 'unreleased', unreleased, releasedText, outs);
			let found = cache.has(key) ? cache.get(key) : null;
			if (!found) {
				for (let i = unreleased.length - 1; i >= 0; i--) if (releasedText.includes(unreleased[i])) unreleased.splice(i, 1);
				const hits = new Set();
				for (const text of outs) for (const n of unreleased) if (text.includes(n)) hits.add(n);
				found = [...hits];
				cache.set(key, found);
			}
			for (const n of found) fail('dist', `names an entry that is not released: ${n}`);
		} else {
			console.log('note: cache/candidates.json is absent; the unreleased-name check did not run');
		}
	}

	// 15. Home counts: the hand-written home pages give the numbers the records give.
	checkHomeCounts(fail);

	// 14. Prose ledger: text the site writes itself, read once by a reader.
	const proseError = await proseDone;
	if (proseError) throw proseError;
	failures.push(...prose);

	checkFound(DIST, pages, fail, { heads });
	checkHeadings(fail);
	cache.save();
	console.log(`note: ${work.length - todo.length} of ${work.length} page checks came from the cache (node_modules/.cache/check-dist/; CHECK_CACHE=0 runs them all)`);

	if (failures.length) {
		console.error(`FAIL: ${failures.filter((f) => !f.startsWith('    ')).length} problem(s) in ${pages.length} pages\n`);
		for (const f of failures) console.error('- ' + f);
		process.exit(1);
	}
	console.log(`PASS: ${pages.length} pages, each with a Markdown twin; all checks passed.`);
}
