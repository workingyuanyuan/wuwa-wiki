# Following the sources of this site

The pages are written from the official notices of the global site (English, Traditional Chinese, Japanese and Korean editions) and of the mainland site, read as JSON from Kuro's CDN, and from the client data `Arikatsu/WutheringWaves_Data` at the commit in `records/pins.json`. `pnpm upstream` compares those sources with what the pages were written from.

```
pnpm upstream            # report. Exit 0: no difference. 1: differences. 2: the check could not be made
pnpm upstream --write    # also record the notices seen and the fingerprints of the watched cited notices in upstream/manifest.json
```

It changes no page. It reads the English pages only: every language lists the same sources, the notices of all five editions included. A `GITHUB_TOKEN` in the environment raises GitHub's rate limit for the client data check; it works without one (two API calls a run).

## What is watched, and where the record is

| Watched | Compared with | Kept in |
| --- | --- | --- |
| `ArticleMenu.json` of the English edition on the global CDN (`hw-media-cdn-mingchao.kurogame.com/…/G152/en/`): every notice of that edition in one file | The English notices the pages cite, those in `records/version-notices.json` and those read at the last `--write` | `manifest.json` (`notices`) |
| `article/<id>.json` of each watched cited notice, in the edition the page cites: `en`, `zh-tw`, `ja` (CDN folder `jp`), `ko` (`kr`) on the global CDN, `zh-cn` (`zh`) on the mainland CDN. Watched: a notice of the newest version in `records/version-notices.json`, a notice that file dates to no version (the PlayStation and Xbox FAQs), and the standing Convene Details notice of each edition | A SHA-256 of the notice's title, start and end time and content, from the last `--write` | `manifest.json` (`cited`, keyed `<language>/<id>`) |
| The head of the default branch of `Arikatsu/WutheringWaves_Data`, and of every branch named after a version later than the pinned `game_version` (the repository has one branch per version, the default being the newest) | `commit` in `records/pins.json` | `records/pins.json` |
| Dates in each page's `caveat` | `lastVerified` and the present (UTC+8; a date without a time counts from the end of the day) | The pages |

A line names a notice id, a commit or our pages, never a title: a title can name a resonator or weapon that is not released, and the report goes into a public issue (`AGENTS.md`).

The title patterns that sort new English notices were checked against the whole list on 2026-12-08: they match the patch notes and Convene notices of every version in `records/version-notices.json` and nothing else but the Convene Details notice and two anniversary Convene notices whose titles lack the brackets (2527, 2635).

| Kind | English title pattern | Examples |
| --- | --- | --- |
| Patch notes | contains `Patch Notes`, or `Version x.y … Content Overview` | "Patch Notes for Version 3.8: …", "Version 2.3: … Patch Notes", "Version 3.5 … Content Overview" |
| Convene | contains `Convene` | "[Version 3.8 Featured Resonator/Weapon Convene: Phase Ⅱ]", "[…] Featured Weapon Convene", "Convene Details" |

## The report

One line for each difference, then the held lines, then the notes, then a count. A line reads `kind: id: detail`.

| Line | Meaning | What to do |
| --- | --- | --- |
| `new version notice` | The patch notes of a version: the version is live | Follow "A new version" below |
| `community section may be old` | Comes with a new version notice when `records/community/sources.json` exists | The daily watch looks for guides of the new version (`../COMMUNITY.md`) |
| `new banner notice` | A Convene notice: a version's banners, or its second phase | Follow "New banners" below |
| `cited notice changed` | A watched cited notice differs from the last `--write` (a corrected time, an added item, an edited FAQ) | Read it in every edition the pages cite, update the records or the pages it names in every language |
| `cited notice gone` | The CDN answers 404 for a watched cited notice | Find where it went in that edition's `ArticleMenu.json` and replace the id in the record or page that cites it, in every language |
| `not in the manifest` | A watched cited notice has no fingerprint yet | Check that the pages it names agree with it, then `--write` |
| `new game data` | The client data has a commit after the pinned one; the id is the commit | Follow "New game data" below |
| `caveat date passed` | A date in a caveat was in the future when the page was verified and is past now | Update the caveat and the sentences that name it in every language |
| `note: new notice` | Any other new notice: the update maintenance notice, previews, events, reviews, wallpapers | Nothing is due; `--write` records it as known. The run for a version's patch notes looks up its maintenance notice itself |

`check not made` with exit 2 is not a report: fix the cause it names and run again. A source that cannot be reached (the mainland CDN timed out at times on 2026-12-08, 2026-12-11 and 2026-12-13; GitHub's rate limit) makes the whole check exit 2. The script tries the mainland CDN five times, 15 s to 2 min apart, and every other address twice.

## A new version

A version's patch notes come out on the day its update maintenance ends; its update maintenance notice comes out some days before and its first Convene notice the day before. An entry is released only on a notice (`records/released.json`, fail closed); being in the client data is not release.

1. If the client data of the version is not pinned yet (a `new game data` line, or `game_version` in `records/pins.json` is older than the version), follow "New game data" first.
2. `python3 -I pipeline/fetch_notices.py menus`. In each edition's `cache/official/<edition>/ArticleMenu.json`, find the version's patch notes, update maintenance notice and Convene notices, and add the version to `records/version-notices.json` (`null` or `[]` where an edition has none; the file's `about` says what each field holds).
3. `python3 -I pipeline/fetch_notices.py article <edition> <id> ...` for those notices in each edition (CDN folders `en`, `zh-tw`, `jp`, `kr`, `zh`).
4. `python3 -I pipeline/versions.py --report`, then `python3 -I pipeline/check_versions.py`.
5. `python3 -I pipeline/released.py --report`, `build_records.py`, `check_records.py` (`pipeline/README.md`). For a new resonator, its art in `records/art.json` and `python3 -I pipeline/fetch_art.py <slug>`. Then `build_pages.py`.
6. The systems pages and the home page whose facts the notice changes: `python3 -I pipeline/write_systems.py .` for `systems/`, the home pages by hand in every language.

## New banners

A Convene notice of a version that `records/version-notices.json` already has: add its ids in each edition, fetch them, and run the steps of "A new version" from step 4. A Convene notice of a version whose patch notes are not listed yet names entries that are not released: hold the line (`upstream/held.json`, "waits on the version's patch notes") and add it with the version.

## New game data

Follow "Updating to a new pinned commit" in `pipeline/README.md` (`records/pins.json`, `fetch_data.py`, `build_records.py`, `check_records.py`), then `build_pages.py`. A commit of the same game version can change text and numbers of released entries; a commit of a new game version also holds entries of that version, which stay out until its patch notes. `pnpm verify` checks that no page names an entry that `records/released.json` lacks.

## After updating

1. Set `lastVerified` of each page that was read again.
2. `pnpm upstream --write`, then `pnpm upstream` until no line is left, then `pnpm verify`.
3. What goes live by itself is named in `../WATCH.md`: a diff that touches only `upstream/manifest.json`, or that only replaces a cited notice URL answering 404 with one on the same host. The official sites answer 200 for any notice address, so a `cited notice gone` fix here never passes that test and waits for the owner's Merge like everything else.

`--write` records every notice read as known and every watched cited notice as it is now: run it after the pages agree with them. It cannot hide a passed caveat date or new game data: those are read from the pages and the pin.

## Held lines

`upstream/held.json`, where it exists, maps the first two fields of a line (`"<kind>: <id>"`) to what the line waits on. A held line prints as `held: <line> — <reason>`, does not count as a difference, and `--write` records neither its notice nor its fingerprint. An entry whose line is no longer reported prints as `note: held, not reported: <key>`; remove it then.

## Unattended runs and schedule

`../site-watch.sh` runs this command every day for a site that has `upstream/unattended.json` and, when it reports a line, has an agent follow this file on a pull request (`../WATCH.md`). `.github/workflows/upstream.yml` also runs it every day and by hand (`gh workflow run upstream.yml`): a difference on the default branch opens one issue labelled `upstream`, later runs update it and close it when no difference is left. GitHub stops scheduled workflows in a public repository after 60 days without activity; `gh workflow enable upstream.yml` starts them again.
