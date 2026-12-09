# Sources

Read this before fetching a source or writing from one. The decision on sources is in `AGENTS.md`; this file says what each source allows, how it is read, and what was checked.

## What each source allows

| Source | Fetching | Reuse | Read for |
| --- | --- | --- | --- |
| Official site `wutheringwaves.kurogames.com` (editions `en`, `zh-tw`, `jp`, `kr`) and the mainland site `mc.kurogames.com` (checked 2026-12-08) | `robots.txt` on the global site is `User-agent: *` with no rule; the mainland site's disallows only `/mc/map`; no `Content-Signal`. The Terms of Use (HK KURO GAMES LIMITED, effective 2025-09-29, `sdk-global.kurogames.com/pro/agreement/common/language_en/terms_of_service`), section 3(4): KURO GAMES Content "may not be downloaded, copied, reproduced, distributed, transferred, broadcast, displayed … without our … prior written consent"; 3(2) points to a fan works guideline | Facts in our tables; the game's own text, resonator art and the key visual are shown by the owner's decision, removed when Kuro Games asks | Notices (version, Convene, event), the resonator roster's art, the key visual |
| The notice JSON behind both sites: `hw-media-cdn-mingchao.kurogame.com/akiwebsite/website2.0/json/G152/<edition>/` (global) and `media-cdn-mingchao.kurogame.com/…/G152/zh/` (mainland) (checked 2026-12-08) | `robots.txt` answers 404 (object storage, no file), so nothing is disallowed; the same terms as the site | As the row above | `ArticleMenu.json` lists every notice; `article/<id>.json` holds one; `pipeline/fetch_notices.py` |
| Client data `github.com/Arikatsu/WutheringWaves_Data` at the Release commit in `records/pins.json` (checked 2026-12-08) | GitHub raw files, a bounded list of named files (`pipeline/fetch_data.py`). The repository has no licence. A search of `github/dmca` for Kuro Games, kurogame, kurogames, 鸣潮, WutheringWaves and "Wuthering Waves" found no notice (code search is not exhaustive) | Facts and the game's text as given in each language, by the owner's decision; no copy committed (`cache/` is ignored); cited by file at the commit; removed when Kuro Games asks | Ids, names, rarity, attribute, weapon type, stats, skills, chains, materials, weapons, echoes, Sonata effects, profiles, voice lines |
| Bilibili `www.bilibili.com` (checked 2026-12-08) | `robots.txt` disallows no video page for any crawler (only `/medialist/detail/`, `/index.html` and language folders) and has no `Content-Signal`; no licence. Videos fetched with yt-dlp `-g` and the account cookies, then `curl` with a browser user agent and the Bilibili referer (a plain download answers HTTP 403); `pnpm scout read` reads the description, tags, pinned comment with its pictures and the creator's replies | Guides of named players for the community section only: claims in our own sentences, no transcript, frame or chart kept | `records/community/sources.json` lists each guide read |
| 库街区 wiki `wiki.kurobbs.com` (checked 2026-12-08) | `robots.txt` answers 404 (object storage); its terms are not read | Nothing is copied. A second witness only, after its terms are read and recorded here | See below |

Not read, and why:

- 库街区 wiki API: on 2026-12-08, before its terms were read, a worker read the mainland text of 337 skill, chain and weapon entries through it to compare with the client text (305 agreed; the rest differ in line breaks and in editor rewording). Nothing from those calls is kept or used. It is not read again until its terms are read.
- Data sites built from the same client data (encore.moe and the like): not independent of the client data, so not a second witness.

## How each source is read

- `pipeline/fetch_notices.py` writes the notice JSON to `cache/official/<edition>/` (not committed); `pipeline/notice_text.py <edition> <id>` prints one as text. A notice has one id per edition; the `zh-tw`, `jp` and `kr` ids differ from the `en` id, so `records/version-notices.json` maps them.
- Notice times are written with their zone in the notice: version maintenance "(UTC+8)" in every edition; the Japanese pre-download notice gives the launch as 11:00 (Japan time) where the others give 10:00 (UTC+8). Event times marked "(server time)" are each server's own clock. No notice gives the servers' UTC offsets.
- `pipeline/fetch_data.py` reads `BinData/` tables and `Textmaps/<lang>/multi_text/MultiText.json` for `en`, `zh-Hant`, `zh-Hans`, `ja`, `ko` at the pinned commit. Text keeps the client's own markup until `pipeline/gametext.py` turns it into plain text; `{PlayerName}` is written as the language's name for Rover.
- The release client can hold items of later versions; `records/released.json` (written by `pipeline/released.py`) lists only ids a notice or the launch client dates.
- The official site's resonator art is listed in its script (`static4.0/assets/index-*.js`, `role/lihui/<pinyin>.png|webp`); the key visual is `static4.0/assets/main-bg-7d3fbb99.jpg` (1920×1080, a view of Jinzhou), resized only.
