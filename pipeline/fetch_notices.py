"""Official notices of the global and mainland sites, into cache/official/ (not committed).

The official sites load their notices as JSON from Kuro's CDN, one folder per edition:
  global:   https://hw-media-cdn-mingchao.kurogame.com/akiwebsite/website2.0/json/G152/<lang>/
  mainland: https://media-cdn-mingchao.kurogame.com/akiwebsite/website2.0/json/G152/zh/
`ArticleMenu.json` lists every notice (id, title, type, start time); `article/<id>.json` holds one.
The page a reader opens is https://wutheringwaves.kurogames.com/<site lang>/main/news/detail/<id>
(mainland: https://mc.kurogames.com/main/news/detail/<id>).

Usage:
  python3 -I pipeline/fetch_notices.py recorded         # missing articles for all of version-notices.json
  python3 -I pipeline/fetch_notices.py menus            # every edition's ArticleMenu.json
  python3 -I pipeline/fetch_notices.py article <lang> <id> [...]   # notices, skipped when cached
"""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache", "official")
GLOBAL = "https://hw-media-cdn-mingchao.kurogame.com/akiwebsite/website2.0/json/G152/"
MAINLAND = "https://media-cdn-mingchao.kurogame.com/akiwebsite/website2.0/json/G152/"
# edition code on the CDN -> (base, our language)
EDITIONS = {"en": (GLOBAL, "en"), "zh-tw": (GLOBAL, "zh-tw"), "jp": (GLOBAL, "ja"), "kr": (GLOBAL, "ko"), "zh": (MAINLAND, "zh-cn")}
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for delay in (5, 15, None):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
            json.loads(data)
            return data
        except (OSError, ValueError) as error:
            if delay is None or getattr(error, "code", None) == 404:
                raise
            time.sleep(delay)


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def menus():
    for ed, (base, _) in EDITIONS.items():
        data = get(f"{base}{ed}/ArticleMenu.json")
        save(os.path.join(CACHE, ed, "ArticleMenu.json"), data)
        print(ed, len(json.loads(data)), "notices")


def articles(ed, ids):
    base = EDITIONS[ed][0]
    for i in ids:
        path = os.path.join(CACHE, ed, "article", f"{i}.json")
        if os.path.exists(path):
            continue
        data = get(f"{base}{ed}/article/{i}.json")
        save(path, data)
        time.sleep(0.5)
    print(ed, len(ids), "articles")


def recorded_ids(versions, lang):
    ids = set()
    for entry in versions:
        for field in ("launch", "standard", "maint", "notes"):
            i = entry.get(field, {}).get(lang)
            if i is not None:
                ids.add(i)
        ids.update(entry["banners"].get(lang, []))
    return sorted(ids)


def recorded():
    # versions.py reconstructs even the launch banners from later notices.
    with open(os.path.join(ROOT, "records", "version-notices.json"), encoding="utf-8") as f:
        versions = json.load(f)["versions"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(articles, ed, recorded_ids(versions, lang)) for ed, (_, lang) in EDITIONS.items()]
        for job in jobs:
            job.result()


if __name__ == "__main__":
    if sys.argv[1:2] == ["menus"]:
        menus()
    elif sys.argv[1:] == ["recorded"]:
        recorded()
    elif sys.argv[1:2] == ["article"] and len(sys.argv) > 3:
        articles(sys.argv[2], sys.argv[3:])
    else:
        sys.exit(__doc__)
