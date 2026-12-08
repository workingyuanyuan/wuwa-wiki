# Rules for agents maintaining this site

An unofficial wiki for the game Wuthering Waves (鳴潮 / 鸣潮 / 명조; developer and publisher Kuro Games), at `https://yuanaruru.com/wuwa-wiki/` from the public repository `workingyuanyuan/wuwa-wiki`; the deploy workflow runs `pnpm verify`. The rules in `../AGENTS.md` apply; this file holds what is specific to this site.

Read before the work: `SOURCES.md` before fetching a source or writing from one (what each allows, how to read it, what was checked); `pipeline/README.md` before running a pipeline script or changing a record; `upstream/README.md` when `pnpm upstream` reports a difference or a version lands; `../COMMUNITY.md` before working on `community/`.

## Decisions

By the owner (2026-12-08) unless marked `agent`; the owner may change an agent's default.

- Languages: English at the root, Traditional Chinese (`/zh-tw/`), Simplified Chinese (`/zh-cn/`), Japanese (`/ja/`) and Korean (`/ko/`). Pages written from records take each language's names and game text from the client's text in that language (`zh-Hans` for `zh-cn`), never by conversion from another language (agent). Hand-written pages are written in each language.
- Sources: the official notices of the global service in four editions and of the mainland service (dates, versions, banners), and the client data `Arikatsu/WutheringWaves_Data` at a Release commit (`records/pins.json`): files cited at that commit, no copy committed, removed when Kuro Games asks. A dated fact (release, banner, maintenance) comes from a notice, never from the client data.
- The game's own text is shown as the client gives it in each language: skill, Resonance Chain, weapon, echo and Sonata texts, resonator profiles, stories, cherished items and voice lines. Story text is added after the core pages are live. Removed when Kuro Games asks. It is never rewritten in our words; our words are labels, answer lines and tables.
- Unreleased content stays out. `records/released.json` holds every released id with its version, date and the notice sentence that dates it (or the launch client for 1.0); the pipeline writes nothing for an id that is not there (fail closed). The release client holds later items, so being in the client is not release.
- Art: each resonator's full-figure art from the official site's roster, whole and unaltered, and the home page key visual from the official site (a view of Jinzhou), only resized; credited in `art`. Removed when Kuro Games asks.
- Scope (agent): one page and one profile page per resonator; weapons by type, echoes by cost, Sonata sets, and versions with their banners, written from records; the home page and `systems/` by hand.
- Service (agent): the global service; names in English, Traditional Chinese, Japanese and Korean from the client text of that language, which matches the global editions of the notices; Simplified names from the client's `zh-Hans` text.
- Clock (agent): a time keeps the kind its notice gives. Version maintenance is one interval for every server, in UTC+8; "server time" in a notice is each server's own clock, whose offset no notice gives. Pages give dates and never a state.
- Echo skill levels (agent): the client gives skill values for levels 1 to 5 without saying which echo quality reaches which level; pages show levels 1 and 5 under the label skill level, with no quality.
- Look (agent, awaiting the owner's approval): taken from the game's menus in play (versions 2.x to 3.8: Terminal, Data Bank, Material Collection, Activity, Team, Echo, the resonator Overview), not from its website: a misty steel-blue ground with a starry sky (dark) or the pale mist of the Team screen (light); steel-grey translucent bars with label and value (tables); the selected item as a pale card with a gold glow line beside it (the sidebar, the hovered table row); pale cards with a dot cluster (page notes); pill tabs whose pressed one is white (header sections, theme buttons); large Bodoni numerals before section headings, as the Team screen numbers teams; hairlines ending in small rings and long-rayed sparkles (title rule, third-level headings). Nunito Sans and Bodoni Moda (SIL OFL 1.1). Continuous motion: stars drift slowly up and shimmer behind the sidebar and the table of contents.
- The owner confirms every change before it goes live, except what `../AGENTS.md` (Publish) lets the daily watch merge.

## Commands

```
pnpm verify      # prose check, build, acceptance checks. Run it before you call a change done.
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
- Written by script (`pipeline/build_pages.py`), never by hand: resonator and profile pages, `resonators/index`, `weapons/`, `echoes/`, `sonatas`, `versions/`. Hand-written: the home pages and `systems/`.
- Every page has `aliases`; title and aliases are the same set in every language.
- Links and images are root-relative without the site's sub-path: `/resonators/jinhsi/`, `/art/resonators/jinhsi.webp`. Links in other languages start with `/zh-tw/`, `/zh-cn/`, `/ja/`, `/ko/`; image paths do not.
- Description limits: English 110, Chinese 70, Japanese 70, Korean 90 characters.
- Game terms in each language come from `records/terms.json` or the records (共鳴者, 聲骸, 合鳴 and their equivalents), never from our translation.
- No tier lists, team builds or damage rankings on fact pages; players' ratings belong to the community section (`../COMMUNITY.md`).
- Run `check_prose.py` and `lint_page.py` on every hand-written page. Screenshots go in `../preview/wuwa-wiki/`.

## Skin rules

- The skin is `src/styles/wuwa.css`; its header and site name are in `src/components/SiteTitle.astro`. Text drawn with CSS `content` (the footnote brackets and back-link glyph) needs a pattern in the decoration check of `scripts/check-dist.mjs`; the marks (sparkles, diamonds, arrows) are shapes with empty `content`.
- The Frame block in `wuwa.css` is shared with every site (`../STACK.md`); change it there first.
