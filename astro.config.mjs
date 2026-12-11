// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import sitemap from '@astrojs/sitemap';
import starlightLinksValidator from 'starlight-links-validator';
import { sitemapOptions } from './src/lib/sitemap.mjs';
import { ORIGIN, BASE, TITLE, DESCRIPTION } from './src/lib/site.mjs';
import { satteri } from '@astrojs/markdown-satteri';
import { hastBase, hastFootnotes } from './src/lib/hast-base.mjs';
import { existsSync, readFileSync } from 'node:fs';
import { anchorLabel } from './src/lib/anchor-label.mjs';

const has = (slug) =>
	[`${slug}.md`, `${slug}/index.md`].some((f) => existsSync(new URL(`./src/content/docs/${f}`, import.meta.url)));
const json = (file, fallback) => {
	const url = new URL(file, import.meta.url);
	return existsSync(url) ? JSON.parse(readFileSync(url, 'utf-8')) : fallback;
};
// Written by pipeline/build_pages.py: resonator slugs in release order, and the version,
// weapon-type and echo pages the sidebar lists (versions newest first).
const resonatorSlugs = json('./src/resonator-order.json', []);
const lists = json('./src/sidebar.json', { versions: [], weaponTypes: [], echoPages: [] });
// The guide pages of the community section (pipeline/build_community.py writes it).
const guideSlugs = json('./src/community-guides.json', []);
/** Sidebar items for the slugs whose page exists; a group without pages is left out. */
const items = (slugs) => slugs.filter(has).map((slug) => ({ slug }));
const group = (label, translations, slugs, collapsed = false) => {
	const list = items(slugs);
	return list.length ? [{ label, translations, collapsed, items: list }] : [];
};

export default defineConfig({
	site: ORIGIN,
	base: BASE || undefined,
	trailingSlash: 'always',
	// Content links are written without the sub-path; this adds it in the HTML.
	// No smart quotes: story pages show the game's text with its own quote marks.
	markdown: { smartypants: false, processor: satteri({ hastPlugins: [hastBase, hastFootnotes] }) },
	integrations: [
		// Added here so that it takes options; Starlight then leaves its own copy out.
		sitemap(sitemapOptions()),
		starlight({
			// Profile pages have a heading per voice line; a TOC of every one pushes the article past the
			// first 5,000 characters of the whole page text.
			tableOfContents: { minHeadingLevel: 2, maxHeadingLevel: 2 },
			title: TITLE,
			description: DESCRIPTION,
			defaultLocale: 'root',
			locales: {
				root: { label: 'English', lang: 'en' },
				'zh-tw': { label: '繁體中文', lang: 'zh-TW' },
				'zh-cn': { label: '简体中文', lang: 'zh-CN' },
				ja: { label: '日本語', lang: 'ja' },
				ko: { label: '한국어', lang: 'ko' },
			},
			sidebar: [
				...group(
					'Resonators',
					{ 'zh-TW': '共鳴者', 'zh-CN': '共鸣者', ja: '共鳴者', ko: '공명자' },
					['resonators', ...['glacio', 'fusion', 'electro', 'aero', 'spectro', 'havoc'].map((a) => `resonators/${a}`), ...resonatorSlugs.map((s) => `resonators/${s}`)],
					true,
				),
				...group(
					'Weapons',
					{ 'zh-TW': '武器', 'zh-CN': '武器', ja: '武器', ko: '무기' },
					['weapons', ...lists.weaponTypes.map((s) => `weapons/${s}`)],
				),
				...group(
					'Echoes',
					{ 'zh-TW': '聲骸', 'zh-CN': '声骸', ja: '音骸', ko: '에코' },
					['echoes', ...lists.echoPages.map((s) => `echoes/${s}`), 'sonatas'],
				),
				...group(
					'Enemies',
					{ 'zh-TW': '敵人', 'zh-CN': '敌人', ja: '敵', ko: '적' },
					['enemies', ...(lists.enemyPages || []).map((s) => `enemies/${s}`)],
				),
				...group(
					'Materials',
					{ 'zh-TW': '材料', 'zh-CN': '材料', ja: '素材', ko: '재료' },
					['materials', ...(lists.materialPages || []).map((s) => `materials/${s}`)],
				),
				...group(
					'Versions',
					{ 'zh-TW': '版本', 'zh-CN': '版本', ja: 'バージョン', ko: '버전' },
					['versions', ...lists.versions.map((s) => `versions/${s}`)],
					true,
				),
				...group(
					'Main Quests',
					{ 'zh-TW': '潮汐任務', 'zh-CN': '潮汐任务', ja: '潮汐任務', ko: '조수 임무' },
					['story', ...(lists.story || [])],
					true,
				),
				...group(
					'Systems',
					{ 'zh-TW': '系統', 'zh-CN': '系统', ja: 'システム', ko: '시스템' },
					['systems/convene', 'systems/servers-and-time', 'systems/combat'],
				),
				...group(
					'Community guides',
					{ 'zh-TW': '社群攻略', 'zh-CN': '社群攻略', ja: 'コミュニティ攻略', ko: '커뮤니티 공략' },
					['community', ...guideSlugs.map((s) => `community/${s}`)],
				),
			],
			customCss: ['@fontsource-variable/nunito-sans/index.css', '@fontsource-variable/bodoni-moda/index.css', './src/styles/wuwa.css'],
			components: {
				// Three overrides: the site name with its links, the answer above the body with the page notes after it, and the theme buttons.
				SiteTitle: './src/components/SiteTitle.astro',
				MarkdownContent: './src/components/MarkdownContent.astro',
				ThemeSelect: './src/components/ThemeSelect.astro',
			},
			routeMiddleware: './src/routeData.ts',
			credits: false,
			pagination: false,
			expressiveCode: {
				themes: ['night-owl', 'github-light'],
				// `patch` gets diff colours but keeps the literal +/- in the page text.
				// The `diff` language is not used: Expressive Code draws its +/- with CSS,
				// so an agent reading the HTML would not see which lines were added or removed.
				shiki: { langAlias: { patch: 'diff' } },
				styleOverrides: { borderRadius: '0', borderWidth: '1px', frames: { shadowColor: 'transparent' } },
			},
			plugins: [
				starlightLinksValidator({
					exclude: ['/**/*.md', '/*.md', '/llms.txt', '/**/llms.txt', '/index.json', '/**/index.json', '/**/art/**'],
				}),
			],
		}),
		// After Starlight: moves the heading anchor's hidden label to aria-label.
		anchorLabel(),
	],
});
