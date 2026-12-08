# Pipeline

Scripts that read the sources into `cache/` (not committed), write the records in `records/`, and write the pages from the records. `SOURCES.md` says what each source allows; `upstream/README.md` when to run what.

| Order | Command | Writes |
| --- | --- | --- |
| 1 | `python3 -I pipeline/fetch.py enka` | `cache/enka/<commit>/`: Enka store files at the commit in `records/pins.json` |
| 1 | `python3 -I pipeline/fetch.py official` | `cache/official/`: characters, factions and announcement lists in four editions |
| 1 | `python3 -I pipeline/fetch.py notices` | `cache/notices/`: full text of every notice in `records/notices.json` (run after step 2 when it adds one) |
| 1 | `python3 -I pipeline/fetch.py gacha` | `cache/gacha/<day>/`: the Signal Search channels open that day, four editions, and the Bangboo channel (5001) also in `zh-cn` (`fetch.py gacha 5001 --edition=zh-cn` fetches that one file) |
| 2 | `python3 -I pipeline/list_notices.py` | `records/notices.json`: version and banner notices |
| 3 | `python3 -I pipeline/build_records.py --today="YYYY-MM-DD HH:MM:SS"` | `records/released.json`, `versions.json`, `banners.json`: what is released by that UTC+8 time, and nothing else |
| 4 | `python3 -I pipeline/fetch_art.py` | `public/art/`: agent art and the key visual (needs `magick`) |
| 5 | `uv run -q --with opencc-python-reimplemented python3 -I pipeline/build_entities.py` | `records/agents.json`, `w-engines.json`, `drive-discs.json` |
| 5b | `uv run -q --with opencc-python-reimplemented python3 -I pipeline/build_version_content.py` | `records/version-content.json` (per version: Bangboo, main story chapters, agent stories, outfits, Drive Disc sets and where they drop, permanent modes, stable channel additions) and `records/bangboo.json` (every Bangboo, five languages); `--check` exits 1 when a record would change, `--show 1.1 2.0` prints what was read, side by side |
| 6 | `uv run -q --with opencc-python-reimplemented python3 -I pipeline/build_pages.py` | the generated pages in four languages, `src/agent-order.json` |
| 6b | `python3 -I pipeline/build_community.py` | `community/` in four languages from `records/community/`, `src/community-guides.json` (`--check <claims.json>` validates claims, writes nothing) |
| 7 | `uv run -q --with opencc-python-reimplemented scripts/to-zh-cn.py` | every `zh-cn` page |

Then `pnpm verify`. `build_records.py --check` and `list_notices.py --check` exit 1 when a record would change.

`build_version_content.py` aligns the four editions of each version notice's "[New Content]" part by section and item and stops when a count differs; a requirement that names a story piece or stage no notice from 1.1 on adds needs an entry in its `PREREQ` table (names read from the four editions of the notice given there). It keeps nothing of an agent or W-Engine that `records/released.json` lacks.

Helpers: `notice_text.py` reads notices (update times, banner channels and their names in each edition, spelling fixes); `lint_page.py` checks one page without a build; `check_prose.py` flags citation phrases, hedges, timed content and sentences about the site. `records/terms.json` holds the game's terms (specialties, attributes and their special forms) in each language.
