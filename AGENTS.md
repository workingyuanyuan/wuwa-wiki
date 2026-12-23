# Rules for agents maintaining this site

An unofficial wiki for the game Wuthering Waves (鳴潮 / 鸣潮 / 명조; developer and publisher Kuro Games), at `https://yuanaruru.com/wuwa-wiki/` from the public repository `workingyuanyuan/wuwa-wiki`; the deploy workflow runs `pnpm verify`. The rules in `../AGENTS.md` apply; this file holds what is specific to this site.

Read before the work: `SOURCES.md` before fetching a source or writing from one (what each allows, how to read it, what was checked); `pipeline/README.md` before running a pipeline script or changing a record; `upstream/README.md` when `pnpm upstream` reports a difference or a version lands; `../COMMUNITY.md` before working on `community/`.

## Decisions

By the owner (2026-12-08) unless marked `agent`; the owner may change an agent's default.

- Languages: English at the root, Traditional Chinese (`/zh-tw/`), Simplified Chinese (`/zh-cn/`), Japanese (`/ja/`) and Korean (`/ko/`). Pages written from records take each language's names and game text from the client's text in that language (`zh-Hans` for `zh-cn`), never by conversion from another language (agent). Hand-written pages are written in each language.
- Sources: the official notices of the global service in four editions and of the mainland service (dates, versions, banners), and the client data `Arikatsu/WutheringWaves_Data` at a Release commit (`records/pins.json`): files cited at that commit, no copy committed, removed when Kuro Games asks. A dated fact (release, banner, maintenance) comes from a notice, never from the client data.
- The game's own text is shown as the client gives it in each language: skill, Resonance Chain, weapon, echo and Sonata texts, resonator profiles, stories, cherished items and voice lines. Story text may be written before the core pages are live and goes live only after them (owner, 2026-12-09); the main story first, one page per act, with no summary in our words (agent). Removed when Kuro Games asks. It is never rewritten in our words; our words are labels, answer lines and tables. The labels of the ways to obtain a material are shown as the client gives them; the Data Bank's enemy descriptions are not shown (agent, 2026-12-11).
- Unreleased content stays out. `records/released.json` holds every released id with its version, date and the notice sentence that dates it (or the launch client for 1.0); the pipeline writes nothing for an id that is not there (fail closed). The release client holds later items, so being in the client is not release.
- Art: each resonator's full-figure art from the official site's roster, whole and unaltered, and the home page key visual from the official site (a view of Jinzhou), only resized; credited in `art`. Removed when Kuro Games asks.
- Scope (agent): one page and one profile page per resonator; weapons by type, echoes by cost, `echoes/main-stats` (a 5-Star Echo's main stats by COST at levels 0 and 25, and each quality's level cap and substat slots, from `records/echo-stats.json`; 2026-12-12), Sonata sets, versions with their banners, and `systems/combat` (the client's explanations of the system terms that skill texts link, as the client gives them, with the Resonators of each combat role; a Resonator page and its profile page each explain the other terms their texts link in a section 注釋; 2026-12-09), written from records, lookups of enemies and materials (next item), and `story/` (one page per act of the main story and one per companion story under `story/companion-stories/`, from `records/story/`; exploration and tales quests are dated in `released.json` but not written, since the client gives no line order for them, 2026-12-11); the home page and the other `systems/` pages by hand.
- Lookups (agent, 2026-12-11): `enemies/`, the Data Bank's enemies by class (attribute, the echo each drops, boss-challenge materials), and `materials/`, by inventory group (the materials released Resonators and weapons use, who uses each, the ways to obtain it known to be open), from `records/enemies.json` and `records/materials.json` (`pipeline/build_lookup.py`). An enemy is released no later than the released echo it drops, or at launch; pages give its attribute, and a raised resistance only where an official enemy notice states it (`records/enemy-notices.json`).
- Service (agent): the global service; names in English, Traditional Chinese, Japanese and Korean from the client text of that language, which matches the global editions of the notices; Simplified names from the client's `zh-Hans` text.
- Clock (agent): a time keeps the kind its notice gives. Version maintenance is one interval for every server, in UTC+8; "server time" in a notice is each server's own clock, whose offset no notice gives. Pages give dates and never a state.
- Echo skill levels (agent): the client gives skill values for levels 1 to 5 without saying which echo quality reaches which level; pages show levels 1 and 5 under the label skill level, with no quality.
- Look (owner, 2026-12-08): taken from the game's menus in play (versions 2.x to 3.8), not from its website: a misty steel-blue ground with a starry sky (dark) or the pale mist of the Team screen (light); steel-grey bars for table rows; the selected item as a pale card with a gold glow line; pale cards for the page notes; white pill tabs; Bodoni numerals before section headings, as the Team screen numbers teams; hairlines ending in small rings. Nunito Sans and Bodoni Moda (SIL OFL 1.1). Continuous motion: stars drift up and shimmer behind both sidebars. Details in `src/styles/wuwa.css`.
- Community section 社群攻略 (agent, 2026-12-08): `pipeline/build_community.py` writes `community/` (index, `tier-list`, one guide page per Resonator) from `records/community/`; first sources are the Resonator guides of 叫我棉被 (Bilibili mid 6014992) and 梦轩dada (27500557) and the version tier list of 绝不是dd (27934260), all on the mainland server; `pnpm scout` watches the creators and Bilibili keywords (`records/community/watch.json`). No guide on an unreleased Resonator; a guide recorded on the creator test server (创作体验服) before its version's launch is taken with server `cn_creator`, as the page shows. `checkCommunity` fails a judgment without its source link; fact pages never link the section.
- What goes live without the owner's confirmation: `../AGENTS.md` (Publish).

## Commands

```
pnpm verify      # prose check, build, acceptance checks. Run it before you call a change done.
pnpm scout watch # new guides for the community section (../COMMUNITY.md, Unattended runs)
pnpm upstream    # compare the sources with what the pages were written from (upstream/README.md)
pnpm build; pnpm check     # build; acceptance checks on an existing dist/
pnpm preview     # serve dist/ at http://127.0.0.1:4402/wuwa-wiki/ with GitHub Pages style headers
node scripts/prose-review.mjs run      # after a build: read the prose not yet read
python3 -I pipeline/lint_page.py <page.md> [...]     # check one page without a build
python3 -I pipeline/check_prose.py [page.md ...]     # citation phrases, disclaimers, time-limited content, sentences about the site
```

After a change to a record or a new pin, run the scripts in the order `pipeline/README.md` gives, then `pnpm verify`.

## Content rules

- Pages live in `src/content/docs/` and its language folders. Addresses use the English name in lower case with hyphens: `resonators/jinhsi`, `versions/3-8`. A section's index page is `<section>/index.md`.
- Written by script, never by hand: resonator and profile pages, `resonators/index`, `weapons/`, `echoes/`, `sonatas`, `enemies/`, `materials/`, `versions/`, `story/` (`pipeline/build_pages.py`) and `community/` (`pipeline/build_community.py`); the section 機制細節 of a Resonator page, mechanics from guide videos with a footnote each, by `pipeline/mechanics.py` from `records/mechanics.json` (agent, 2026-12-09); `systems/combat` (`build_pages.py`, from `records/glossary.json`; its damage formula from `pipeline/damage.py`, `damage_text.py` and `records/damage.json`, agent, 2026-12-23); `systems/controls` (`pipeline/controls.py`, keys from `records/controls.json`, text in `controls_text.py`; every guide page opens with the same keys; agent, 2026-12-23). Hand-written: the home pages, `systems/convene` and `systems/servers-and-time` (`pipeline/write_systems.py`).
- The counts in the home pages' table come from `records/`: when a record set grows or a version lands, change them in all five languages; `scripts/check-home-counts.mjs` (in `pnpm check`, or alone without a build) fails for a count the records do not give, and a reworded row needs its form changed there (agent, 2026-12-09).
- Every page has `aliases`; title and aliases are the same set in every language.
- Links and images are root-relative without the site's sub-path: `/resonators/jinhsi/`, `/art/resonators/jinhsi.webp`. Links in other languages start with `/zh-tw/`, `/zh-cn/`, `/ja/`, `/ko/`; image paths do not.
- Description limits: English 110, Chinese 70, Japanese 70, Korean 90 characters.
- Game terms in each language come from `records/terms.json` or the records (共鳴者, 聲骸, 合鳴 and their equivalents), never from our translation.
- No tier lists, team builds or damage rankings on fact pages; players' ratings belong to the community section (`../COMMUNITY.md`).
- Run `check_prose.py` and `lint_page.py` on every hand-written page. Screenshots go in `../preview/wuwa-wiki/`.

## Skin rules

- The skin is `src/styles/wuwa.css`; its header and site name are in `src/components/SiteTitle.astro`. Text drawn with CSS `content` (the footnote brackets and back-link glyph) needs a pattern in the decoration check of `scripts/check-dist.mjs`; the marks (sparkles, diamonds, arrows) are shapes with empty `content`.
- The Frame block in `wuwa.css` is shared with every site (`../STACK.md`); change it there first.
