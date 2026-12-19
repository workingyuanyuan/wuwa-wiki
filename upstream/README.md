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
| Heads of the pinned and later version branches of `Arikatsu/WutheringWaves_Data`, plus the default branch unless it names an older version | `commit` in `records/pins.json` | `records/pins.json` |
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
| `new version notice` | New patch notes, including those of a later version already seen in a menu | Follow "A new version" below |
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

Wait for both the official patch notes and a matching **Release** client. An “Update Content” picture preview, maintenance notice, advance Convene or new branch alone cannot date new items. If only one side arrives, hold its report lines together in `upstream/held.json` with the missing prerequisite. The other side triggers a new run. Revisit those holds when either side arrives, including advance banners. Remove the keys resolved in that run before `--write`. Do not advance the pin or version records separately.

1. Check the commit message for `GameVer`, `ResVer` and `Release` and record the full commit, versions and date in `records/pins.json`. A branch name alone is insufficient.
2. Run `python3 -I pipeline/fetch_notices.py menus`. In the five `cache/official/<edition>/ArticleMenu.json` lists identify the patch notes, maintenance and dated Convene notices. Add the version to `records/version-notices.json` using the file's edition keys, with `null` or `[]` for an absent edition. Compare English and Traditional Chinese for the start time and new items. A notice can precede the end of maintenance. Record the scheduled end time and the separate dates of later banner phases, without claiming an item is already available.
3. Rebuild the notice records as below. The watch uses a fresh clone. The generator reads every version including launch, so fetching only the new articles fails. `recorded` fetches the missing articles for the ids in that file, per edition. For a changed notice in a reused cache, refresh that article first.

```
python3 -I pipeline/fetch_notices.py recorded
python3 -I pipeline/versions.py --report
python3 -I pipeline/check_versions.py
```

4. Compare the parsed names and counts of new Resonators and weapons with both editions. Where the editions order their lists differently, resolve the pairing against the client before proceeding. Check the banner schedules and each warning about unmatched names, missing editions or a changed format. Then follow “Rebuilding from the client”.

## New banners

For a version already in the records, refresh menus, add the ids in each edition and repeat steps 3 and 4. For an advance notice, hold the line until the patch notes arrive. At that point read the actual banner schedules. An image overview such as English 5878 is a lead to the dated notices. Feeding a summary without rates or dates into the banner parser can create an empty banner.

## New game data

For a new game version follow “A new version”, including its check for held notices. For a resource update of the same version check and update the Release pin as in step 1, then rebuild from the client. Leave the existing notice records in place unless a notice changed.

## Rebuilding from the client

Follow `pipeline/README.md` “Commands, in order”, including `build_records.py --candidates-only` before `released.py --report`, then `build_records.py` for the dated ids, lookups, stories and `check_records.py`. Read the list of unmatched notice items and held stories. Compare new entries to release evidence, including their banner dates, and investigate any lost ids. Run `python3 -I pipeline/audit_side_stories.py` on a new pin. A match calls for checking the order before adding story pages.

Add each new Resonator's official art to `records/art.json` and run `python3 -I pipeline/fetch_art.py <slug>`. After checking the sources for the generated pages run the following commands.

```
python3 -I pipeline/build_pages.py
python3 -I pipeline/mechanics.py write
```

Use `build_pages.py --verified-on YYYY-MM-DD` only for a full recheck. Include the generated `records/sidebar.json` and `records/resonator-order.json` when changed. The mechanics step restores the sections overwritten by the page generator. Guide pages and `src/community-guides.json` belong to the separate community stage.

Update the five hand-written home pages for the version, client source, story and counts and then run `node scripts/check-home-counts.mjs`. Recheck affected hand-written system pages in all languages. `write_systems.py` contains the original 3.8 examples and dates, so running it does not update them for a new release.

## After updating

1. Set `lastVerified` of each page that was read again.
2. Run `pnpm upstream --write`, then `pnpm upstream` until no open line remains. Run `pnpm build`, `node scripts/prose-review.mjs run` and `pnpm verify` with the matching candidates cache for the unreleased-name check.
3. What goes live by itself is named in `../WATCH.md`: a diff that touches only `upstream/manifest.json`, or that only replaces a cited notice URL answering 404 with one on the same host. The official sites answer 200 for any notice address, so a `cited notice gone` fix here never passes that test and waits for the owner's Merge when it accompanies a version change. See `../WATCH.md` for the review of other pending changes.

`--write` skips held notices and patch notes for a version newer than the notice records. It records other notices as known and updates the watched fingerprints, so run it after the pages agree with them. It cannot hide a passed caveat date or new game data: those are read from the pages and the pin.

## Held lines

`upstream/held.json`, where it exists, maps the first two fields of a line (`"<kind>: <id>"`) to what the line waits on. A held line prints as `held: <line> — <reason>`, does not count as a difference, and `--write` records neither its notice nor its fingerprint. An entry whose line is no longer reported prints as `note: held, not reported: <key>`; remove it then.

## Unattended runs and schedule

`../site-watch.sh` runs this command every day for a site that has `upstream/unattended.json` and, when it reports a line, has an agent follow this file on a pull request (`../WATCH.md`). `.github/workflows/upstream.yml` also runs it every day and by hand (`gh workflow run upstream.yml`): a difference on the default branch opens one issue labelled `upstream`, later runs update it and close it when no difference is left. GitHub stops scheduled workflows in a public repository after 60 days without activity; `gh workflow enable upstream.yml` starts them again.
