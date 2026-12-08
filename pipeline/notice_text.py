"""Print a cached official notice as plain text: python3 -I pipeline/notice_text.py <ed> <id>"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def text(ed, i):
    with open(os.path.join(ROOT, "cache", "official", ed, "article", f"{i}.json"), encoding="utf-8") as f:
        d = json.load(f)
    body = re.sub(r"<(br|/p|/div|/li|/h\d)[^>]*>", "\n", d["articleContent"])
    body = html.unescape(re.sub(r"<[^>]+>", "", body))
    lines = [ln.strip() for ln in body.splitlines()]
    return d, "\n".join(ln for ln in lines if ln)


if __name__ == "__main__":
    d, t = text(sys.argv[1], sys.argv[2])
    print(d["articleTitle"], "|", d["startTime"])
    print(t)
