#!/usr/bin/env python3
"""Check records/versions.json, records/banners.json and records/version-notices.json.

No network: notice ids are resolved against the cached ArticleMenu.json of each edition, and the
editions' own notice texts are read from cache/official/. Run with `python3 -I pipeline/check_versions.py`.
Exit 0 when every check passes, 1 otherwise; each failure is printed on its own line.
"""
import json
import os
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REC = os.path.join(ROOT, "records")
CACHE = os.path.join(ROOT, "cache", "official")
LANGS = {"en": "en", "zh-tw": "zh-tw", "ja": "jp", "ko": "kr", "zh-cn": "zh"}
# The versions out when the site was written; a version that lands later follows the last one listed as
# its next minor version (3.8 -> 3.9) or the next major's first (3.8 -> 4.0) (upstream/README.md, "A new version").
KNOWN = ["1.0", "1.1", "1.2", "1.3", "1.4"] + [f"2.{n}" for n in range(9)] + [f"3.{n}" for n in range(9)]
REQUIRED = ("en", "zh-tw")
CATS = ("resonators", "weapons", "echoes", "sonatas", "stories", "areas")

sys.path.insert(0, HERE)
import notice_text  # noqa: E402  (reads cached notices only)

FAIL = []


def fail(msg):
    FAIL.append(msg)


def load(name):
    with open(os.path.join(REC, name), encoding="utf-8") as f:
        return json.load(f)


def vkey(v):
    a, b = v.split(".")
    return int(a), int(b)


def sequence_fault(got):
    """None when got is KNOWN followed by versions that each come right after the one before."""
    if got[:len(KNOWN)] != KNOWN:
        return f"does not begin with {KNOWN}"
    for prev, v in zip(got[len(KNOWN) - 1:], got[len(KNOWN):]):
        a, b = vkey(prev)
        if v not in (f"{a}.{b + 1}", f"{a + 1}.0"):
            return f"has {v} after {prev}; the next is {a}.{b + 1} or {a + 1}.0"
    return None


def menu_ids(ed):
    ids = set()

    def walk(x):
        if isinstance(x, dict):
            if "articleId" in x:
                ids.add(int(x["articleId"]))
            for y in x.values():
                walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
    with open(os.path.join(CACHE, ed, "ArticleMenu.json"), encoding="utf-8") as f:
        walk(json.load(f))
    return ids


def main():
    vn = load("version-notices.json")
    versions = load("versions.json")
    banners = load("banners.json")
    menus = {lang: menu_ids(ed) for lang, ed in LANGS.items()}
    checked_ids = 0

    def resolve(lang, i, where):
        nonlocal checked_ids
        if i is None:
            return
        checked_ids += 1
        if int(i) not in menus[lang]:
            fail(f"notice {lang} {i} ({where}) is not in that edition's ArticleMenu.json")

    # 1. every version from 1.0 present, once, in order, with no gap, the same in both version files
    got = [v["version"] for v in versions]
    fault = sequence_fault(got)
    if fault:
        fail(f"versions.json versions {fault}")
    got_vn = [v["version"] for v in vn["versions"]]
    if got_vn != got:
        fail(f"version-notices.json versions {got_vn} != versions.json versions {got}")

    if FAIL:
        for message in FAIL:
            print("FAIL", message)
        return 1

    # 2. starts strictly increasing (ISO 8601 with offset)
    prev = None
    starts = {}
    for v in versions:
        try:
            t = datetime.fromisoformat(v["start"])
        except (KeyError, TypeError, ValueError):
            fail(f"{v['version']}: start {v.get('start')!r} is not ISO 8601")
            continue
        if t.utcoffset() is None:
            fail(f"{v['version']}: start {v['start']} has no UTC offset")
            continue
        if prev and not t > prev[1]:
            fail(f"{v['version']}: start {v['start']} is not after {prev[0]}")
        prev = (v["version"], t)
        starts[v["version"]] = t

    # 3. every notice id resolves
    for v in vn["versions"]:
        for part in ("notes", "maint", "launch", "standard"):
            for lang, i in (v.get(part) or {}).items():
                resolve(lang, i, f"version-notices {v['version']} {part}")
        for lang, ids in (v.get("banners") or {}).items():
            for i in ids:
                resolve(lang, i, f"version-notices {v['version']} banners")
    for v in versions:
        for part in ("notes", "start_notice"):
            for lang, i in (v.get(part) or {}).items():
                resolve(lang, i, f"versions {v['version']} {part}")
    for b in banners["featured"] + banners["standard"]:
        for lang, ids in b["notices"].items():
            for i in ids:
                resolve(lang, i, f"banners {b.get('version', 'standard')} {b['name']}")

    # 4. titles: none empty, except 1.0, which no notice gives a version name
    for v in versions:
        t = v.get("title") or {}
        if v["version"] == "1.0":
            if t:
                fail("1.0 has a title; no notice gives one, so none is expected")
            continue
        for lang in REQUIRED:
            if not (t.get(lang) or "").strip():
                fail(f"{v['version']}: empty {lang} title")
        for lang, x in t.items():
            if not (x or "").strip():
                fail(f"{v['version']}: empty {lang} title")

    # 5. every new item has en and zh-tw names
    intro = {}  # (lang, name) -> version in which the item is new
    n_items = 0
    for v in versions:
        for cat in CATS:
            for it in v["new"][cat]:
                n_items += 1
                for lang in REQUIRED:
                    if not (it["names"].get(lang) or "").strip():
                        fail(f"{v['version']} {cat}: item {it['names']} has no {lang} name")
                if cat in ("resonators", "weapons"):
                    for lang, x in it["names"].items():
                        intro.setdefault((lang, x), v["version"])

    # 6. banners: en and zh-tw names, or a checked absence of that edition's notice
    vn_by = {v["version"]: v for v in vn["versions"]}
    by_en = {}
    for v in versions:
        for cat in ("resonators", "weapons"):
            for it in v["new"][cat]:
                for lang, x in it["names"].items():
                    by_en[(lang, x)] = it["names"]
    text_cache = {}
    uncached = {}  # CDN edition -> notice ids this check reads that are not in cache/official/

    def text(lang, i):
        if (lang, i) not in text_cache:
            try:
                text_cache[(lang, i)] = notice_text.text(LANGS[lang], i)[1]
            except FileNotFoundError:
                uncached.setdefault(LANGS[lang], set()).add(int(i))
                text_cache[(lang, i)] = None
        return text_cache[(lang, i)]

    absent = 0
    for b in banners["featured"]:
        tag = f"banner {b['version']} phase {b['phase']} {b['kind']} {b['name']}"
        if b["version"] not in vn_by:
            fail(f"{tag}: version missing from version-notices.json")
            continue
        for lang in REQUIRED:
            if lang not in b.get("no_notice", []):
                if not (b["name"].get(lang) or "").strip():
                    fail(f"{tag}: no {lang} name and no recorded absence of its {lang} notice")
                elif not all((x.get(lang) or "").strip() for x in b["five_star"]):
                    fail(f"{tag}: a five-star item has no {lang} name")
                continue
            # the absence is real: no notice of that edition for the version names the featured item (the
            # banner's own name can still come from that edition's patch notes, versions.py name_from_notes)
            for x in b["five_star"]:
                names = None
                for ln, y in x.items():
                    names = by_en.get((ln, y)) or names
                want = (names or {}).get(lang)
                if not want:
                    fail(f"{tag}: cannot name {x} in {lang} to confirm the {lang} notice is absent")
                    continue
                ids = vn_by[b["version"]]["banners"].get(lang, [])
                texts = {i: text(lang, i) for i in ids}
                if None in texts.values():
                    continue  # reported below as not cached
                hit = [i for i, t in texts.items() if want in t]
                if hit:
                    fail(f"{tag}: recorded as having no {lang} notice, but {lang} {hit} names {want}")
                else:
                    absent += 1

    # 7. featured items appear as new in that version or earlier; items never listed as new are the
    #    launch roster (1.0 has no item list), and are counted below
    launch = set()
    for b in banners["featured"]:
        for x in b["five_star"] + b["four_star"]:
            lang, name = next(((ln, x[ln]) for ln in ("en", "zh-tw", "ja", "ko", "zh-cn") if ln in x), (None, None))
            if not name:
                fail(f"banner {b['version']} {b['name']}: featured item with no name")
                continue
            iv = intro.get((lang, name))
            if iv is None:
                launch.add(name)
            elif vkey(iv) > vkey(b["version"]):
                fail(f"banner {b['version']} {b['name']}: features {name}, new only in {iv}")

    # 8. a banner with a fixed start begins inside its version (server time is read as UTC+8 for this
    #    bound only; the records keep the clock the notice gives)
    for b in banners["featured"]:
        if b["version"] not in starts:
            continue
        s = b.get("start") or {}
        if "at" in s:
            t = datetime.fromisoformat(s["at"].replace(" ", "T") + "+08:00")
            nxt = got[got.index(b["version"]) + 1] if b["version"] != got[-1] else None
            if t < starts[b["version"]] or (nxt in starts and t >= starts[nxt]):
                fail(f"banner {b['version']} {b['name']}: start {s['at']} outside its version")
        elif "after_update" in s and s["after_update"] != b["version"]:
            fail(f"banner {b['version']} {b['name']}: starts after the {s['after_update']} update")

    for ed, ids in sorted(uncached.items()):
        fail(f"notices not cached, so the recorded absences that need them are not confirmed: "
             f"python3 -I pipeline/fetch_notices.py article {ed} {' '.join(map(str, sorted(ids)))}")

    # standard banners: en and zh-tw names
    for sb in banners["standard"]:
        for lang in REQUIRED:
            if not sb["name"].get(lang):
                fail(f"standard banner {sb['name']}: no {lang} name")

    for m in FAIL:
        print("FAIL", m)
    print(f"{len(versions)} versions, {n_items} new items, {len(banners['featured'])} featured and "
          f"{len(banners['standard'])} standard banners, {checked_ids} notice ids resolved, "
          f"{absent} recorded notice absences confirmed, {len(launch)} featured items not new in any version "
          f"(launch roster): {', '.join(sorted(launch))}")
    print("OK" if not FAIL else f"{len(FAIL)} failure(s)")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
