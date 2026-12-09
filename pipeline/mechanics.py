#!/usr/bin/env python3
"""Write the mechanics that players found or explained in guide videos onto the Resonator pages.

  python3 -I pipeline/mechanics.py write       every page named in records/mechanics.json, in every language
  python3 -I pipeline/mechanics.py check [F]   validate records/mechanics.json (or file F), write nothing

A mechanic a guide states or its creator found by testing (what pauses the challenge timer, how a
stack counts, which hits a bonus reaches) is a game fact that the game's own text seldom gives
(../COMMUNITY.md). Each one rests on that video alone, so it is stated plainly with a numbered
footnote that links the video (../AGENTS.md, Visible page): one note per video, which every fact
from it cites. A fact the client's text already states is not recorded: the page quotes that text.
The section comes last, after the sections from the game's text that it qualifies; the video joins
the page's `sources`.

records/mechanics.json: `facts`, each with `page` (`resonators/<slug>`), `source` (a record of
records/community/sources.json), `at` (the second of the video) or `reply` (the rpid of the
creator's comment), and `text` in en, zh-tw, zh-cn, ja and ko with the placeholders of
build_community.py ({res:X}, {weapon:X}, {sonata:X}, {echo:X}, {chain:n}). Each text names the game
version of its video, and a video recorded on the creator test server (server `cn_creator`) names
that server too, since a later build can change the mechanic. Run it after build_pages.py, which
rewrites the Resonator pages whole.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_community as bc  # noqa: E402
import check_prose as cp  # noqa: E402

ROOT = bc.ROOT
DOCS = bc.DOCS
LANGS = bc.LANGS
REC = os.path.join(ROOT, 'records', 'mechanics.json')
KINDS = ('resonators',)
HEAD = {'en': 'Mechanics in detail', 'zh-tw': '機制細節', 'zh-cn': '机制细节', 'ja': '仕様の詳細', 'ko': '세부 메커니즘'}
# How each language names the creator test server inside a fact's text.
TEST_SERVER = {'en': 'creator test server', 'zh-tw': '創作體驗服', 'zh-cn': '创作体验服', 'ja': 'クリエイター体験サーバー', 'ko': '크리에이터 체험 서버'}
COMMENT = {
    'en': "{creator}'s comment under {title} ({platform}, {date})",
    'zh-tw': '{creator}在〈{title}〉下的留言（{platform}，{date}）',
    'zh-cn': '{creator}在〈{title}〉下的留言（{platform}，{date}）',
    'ja': '{creator}による「{title}」へのコメント（{platform}、{date}）',
    'ko': '{creator}가 「{title}」에 남긴 댓글({platform}, {date})',
}
SOURCES = {s['id']: s for s in json.load(open(os.path.join(ROOT, 'records', 'community', 'sources.json'), encoding='utf-8'))['sources']}


def die(msg):
    raise SystemExit(f'records/mechanics.json: {msg}')


def page_path(lang, page):
    return os.path.join(DOCS, bc.PREFIX[lang] + page + '.md')


def doc(f):
    """The document a fact cites: the video, or the creator's comment under it."""
    s = SOURCES[f['source']]
    if 'reply' in f:
        return {'url': f"{s['url']}#reply{f['reply']}", 'video': s, 'comment': True}
    return {'url': s['url'], 'video': s, 'comment': False}


def note(d, lang):
    """The footnote's text and the `sources` title of a document."""
    s, t = d['video'], bc.T[lang]
    who = bc.creator(s['creator'], lang)
    if d['comment']:
        return COMMENT[lang].format(creator=who, title=s['title'], platform=s['platform'], date=s['published'])
    return t['src_title'].format(title=s['title'], platform=s['platform'], creator=who, date=s['published'])


def validate(facts, fill):
    for i, f in enumerate(facts):
        where = f'fact {i} ({f.get("page")}, {f.get("source")} {f.get("at", f.get("reply"))})'
        kind, _, slug = f.get('page', '').partition('/')
        if kind not in KINDS or not os.path.exists(page_path('en', f['page'])):
            die(f'{where}: no page {f.get("page")!r}')
        s = SOURCES.get(f.get('source'))
        if not s:
            die(f'{where}: unknown source {f.get("source")!r}')
        if ('at' in f) == ('reply' in f):
            die(f'{where}: give `at` or `reply`, not both or neither')
        if 'at' in f and not (isinstance(f['at'], int) and 0 <= f['at'] <= s['seconds']):
            die(f'{where}: `at` is a whole second within the video (0 to {s["seconds"]})')
        if set(f.get('text', {})) != set(LANGS):
            die(f'{where}: text needs exactly {list(LANGS)}')
        for lang, x in f['text'].items():
            fill(x, lang)  # stops on a name the records lack
            if s['version'] not in x:
                die(f'{where}: the {lang} text does not name version {s["version"]}: {x}')
            if s['server'] == 'cn_creator' and TEST_SERVER[lang] not in x:
                die(f'{where}: the {lang} text does not name the creator test server ({TEST_SERVER[lang]}): {x}')
            for k, pats in cp.PATTERNS.items():
                for pat in pats + (cp.PATTERNS_JAKO[k] if lang in ('ja', 'ko') else []):
                    m = re.search(pat, x, flags=re.I)
                    if m:
                        die(f'{where}: {k} wording "{m.group(0)}" in the {lang} text (pipeline/check_prose.py): {x}')


def order_key(f):
    s = SOURCES[f['source']]
    return (tuple(int(p) for p in s['version'].split('.')), s['published'], f['source'], f.get('at', 0))


def rewrite(path, page, lang, facts, fill, urls):
    text = open(path, encoding='utf-8').read()
    head, sep, body = text.partition('\n---\n')
    # Drop what an earlier run wrote: the section, and the videos in `sources`.
    body = re.sub(rf'\n## {re.escape(HEAD[lang])}\n.*?(?=\n## |\Z)', '', body, flags=re.S)
    head = re.sub(r'  - title: .*\n    url: (\S+)(?:\n|$)', lambda m: '' if m.group(1).split('#')[0] in urls else m.group(0), head + '\n').rstrip('\n')
    mine = sorted((f for f in facts if f['page'] == page), key=order_key)
    if mine:
        order, lines = [], []
        for f in mine:
            d = doc(f)
            if d['url'] not in [x['url'] for x in order]:
                order.append(d)
            n = [x['url'] for x in order].index(d['url']) + 1
            lines.append(f"- {fill(f['text'][lang], lang)}[^{n}]")
        section = f'\n## {HEAD[lang]}\n\n' + '\n'.join(lines) + '\n\n'
        section += '\n'.join(f"[^{i}]: [{note(d, lang)}]({d['url']})" for i, d in enumerate(order, 1)) + '\n'
        body = body.rstrip('\n') + '\n' + section
        srcs = ''.join(f'\n  - title: {bc.yaml_str(note(d, lang))}\n    url: {d["url"]}' for d in order)
        head = re.sub(r'(\nsources:(?:\n  .*)+)', lambda m: m.group(1) + srcs, head, count=1)
    out = head + sep + body
    if not out.endswith('\n'):
        out += '\n'
    if out != text:
        open(path, 'w', encoding='utf-8').write(out)
        return True
    return False


def main(argv):
    if not (argv == ['write'] or (argv[:1] == ['check'] and len(argv) <= 2)):
        print(__doc__)
        return 2
    rec = argv[1] if argv[1:] else REC
    facts = json.load(open(rec, encoding='utf-8'))['facts'] if os.path.exists(rec) else []
    fill = bc.fill_names(bc.Names())
    validate(facts, fill)
    if argv[0] == 'check':
        print(f'facts valid: {len(facts)}')
        return 0
    urls = set()
    for s in SOURCES.values():
        urls.add(s['url'])
    n = 0
    for kind in KINDS:
        for name in sorted(os.listdir(os.path.join(DOCS, kind))):
            if not name.endswith('.md') or name == 'index.md':
                continue
            page = f'{kind}/{name[:-3]}'
            for lang in LANGS:
                p = page_path(lang, page)
                if os.path.exists(p):
                    n += rewrite(p, page, lang, facts, fill, urls)
    print(f'{len(facts)} facts; {n} page(s) changed')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
