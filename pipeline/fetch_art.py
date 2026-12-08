"""Download the resonator art listed in records/art.json and write public/art/resonators/<file>.webp.

Usage: python3 -I pipeline/fetch_art.py [slug ...]
Each image is the official site's file, resized to 640 px wide and kept whole, its transparent
ground included; nothing else is changed. Needs ImageMagick (`magick`). Downloads go to
cache/art/; a file already there is not fetched again.
"""
import json
import pathlib
import subprocess
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / 'cache' / 'art'
OUT = ROOT / 'public' / 'art' / 'resonators'
UA = {'User-Agent': 'Mozilla/5.0 (compatible; docs-site-art)'}


def main():
    art = json.loads((ROOT / 'records' / 'art.json').read_text(encoding='utf-8'))['resonators']
    want = set(sys.argv[1:]) or set(art)
    CACHE.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    done = set()
    for slug in sorted(want):
        for e in art[slug]:
            if e['file'] in done:
                continue
            done.add(e['file'])
            src = CACHE / e['url'].rsplit('/', 1)[1]
            if not src.exists():
                with urllib.request.urlopen(urllib.request.Request(e['url'], headers=UA), timeout=60) as r:
                    src.write_bytes(r.read())
                time.sleep(1)
            subprocess.run(['magick', str(src), '-resize', '640x', '-quality', '86', str(OUT / f"{e['file']}.webp")], check=True)
    print(f'{len(done)} images in {OUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
