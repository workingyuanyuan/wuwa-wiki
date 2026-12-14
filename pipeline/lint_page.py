"""Check one page without a build.

Usage: python3 -I pipeline/lint_page.py <page.md> [...]
A page under a zh-tw/, zh-cn/, ja/ or ko/ folder is checked as that language, any other as
English. Exit code 1 when a page has an error. Checks:
- frontmatter: the required fields present and non-empty, plain text (no Markdown), the
  description within its length for the language, lastVerified a date not in the future, every source
  with a title and an absolute URL;
- body: no level-1 heading, no "$", no HTML tag, no directive; tables with as many cells in each
  row as in the header; the body opens with a heading, a table, an image, a list or a quote,
  never a paragraph;
- links: root-relative, ending with "/" (an anchor may follow), with the page's language prefix,
  to a page that exists in src/content/docs/ (or a home page, which is written by hand), and an
  anchor to a heading that the target page has;
- game text: every line of every block quote equals, once its escapes are removed, a line of a
  record's text in the page's language (records/); on a story page, after a list marker, an
  italic label and a speaker's name in bold (itself a record text line), as story_line() reads.
"""
import datetime
import glob
import json
import os
import pathlib
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
from pagetext import LANGS, MAX_DESC, headings, lines_of, unesc  # noqa: E402

REQUIRED = ['title', 'description', 'appliesTo', 'caveat', 'lastVerified', 'sources', 'aliases']
DOCS = pathlib.Path(ROOT, 'src', 'content', 'docs')
PREFIXES = ('zh-tw', 'zh-cn', 'ja', 'ko')


def verified_date(value):
    """lastVerified as a date: YYYY-MM-DD, a real day, not later than tomorrow (pages are dated in
    the site's time zone, which can be a day ahead of this machine's)."""
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d\d-\d\d', value):
        return False
    try:
        day = datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return day <= datetime.date.today() + datetime.timedelta(days=1)


def frontmatter(text):
    m = re.match(r'---\n(.*?)\n---\n', text, flags=re.S)
    if not m:
        return None, text
    data, key = {}, None
    for line in m.group(1).split('\n'):
        if re.match(r'^[A-Za-z]+:', line):
            key, _, value = line.partition(':')
            value = value.strip()
            data[key] = value if value else []
        elif line.startswith('  - ') and isinstance(data.get(key), list):
            item = line[4:]
            if re.match(r'(title|url): ', item):
                k, _, v = item.partition(': ')
                data[key].append({k: v})
            else:
                data[key].append(item)
        elif line.startswith('    ') and isinstance(data.get(key), list) and data[key] and isinstance(data[key][-1], dict):
            k, _, v = line.strip().partition(': ')
            data[key][-1][k] = v
        else:
            data.setdefault('_bad', []).append(line)
    return data, text[m.end():]


def scalar(value):
    """A frontmatter scalar as YAML reads it: a double-quoted value is a JSON string."""
    if isinstance(value, str) and value.startswith('"'):
        try:
            return json.loads(value)
        except ValueError:
            return None
    return value


_GAME_LINES = {}


def game_lines(lang):
    """Every line of every text value in records/, for one language."""
    if lang in _GAME_LINES:
        return _GAME_LINES[lang]
    out = set()

    def walk(o):
        if isinstance(o, dict):
            v = o.get(lang)
            if isinstance(v, str) and all(isinstance(o.get(k), (str, type(None))) for k in LANGS if k in o):
                out.update(lines_of(v))
            for x in o.values():
                if isinstance(x, (dict, list)):
                    walk(x)
        elif isinstance(o, list):
            for x in o:
                walk(x)

    for path in (glob.glob(os.path.join(ROOT, 'records', '*.json')) + glob.glob(os.path.join(ROOT, 'records', 'resonators', '*.json'))
                 + glob.glob(os.path.join(ROOT, 'records', 'story', '*.json'))):
        with open(path, encoding='utf8') as f:
            walk(json.load(f))
    _GAME_LINES[lang] = out
    return out


# A story page's quote line: a list marker, then an italic label of ours (a Rover gender, a choice,
# a cutscene), then a speaker's name in bold and a colon, then the line.
_ITEM = re.compile(r'^[ \t]*(?:- )?')  # not \s: a line of game text can open with U+3000
_LABEL = re.compile(r'^\*[^*]+\* ?')
_SPEAKER = re.compile(r'^\*\*(.+?)\*\*(?::|：) ?')


def story_line(raw, known):
    """The game text of a quote line, with what a story page puts before it removed; a speaker
    name must itself be a record text line."""
    s = _ITEM.sub('', raw.lstrip(' '), count=1)
    s = _LABEL.sub('', _LABEL.sub('', s, count=1), count=1)  # a choice's label, then a Rover gender's
    m = _SPEAKER.match(s)
    if m and unesc(m.group(1)).strip() in known:
        s = s[m.end():]
    return unesc(s).strip(' \t')


_IDS = {}


def heading_ids(page_file):
    if page_file not in _IDS:
        _, body = frontmatter(page_file.read_text(encoding='utf8'))
        _IDS[page_file] = {h[2] for h in headings(body)}
    return _IDS[page_file]


def target_file(lang, path):
    """The page file a root-relative link points to, or None."""
    rel = path.strip('/')
    if lang != 'en':
        rel = rel[len(lang):].strip('/')
    base = DOCS / lang if lang != 'en' else DOCS
    for cand in ((base / rel).with_suffix('.md') if rel else None, base / rel / 'index.md'):
        if cand is not None and cand.exists():
            return cand
    return None


def lint(path):
    errors = []
    text = open(path, encoding='utf8').read()
    norm = os.path.abspath(path).replace(os.sep, '/')
    m = re.search(r'src/content/docs/(zh-tw|zh-cn|ja|ko)/', norm)
    lang = m.group(1) if m else 'en'
    fm, body = frontmatter(text)
    if fm is None:
        return ['no frontmatter']
    for key in REQUIRED:
        if not fm.get(key):
            errors.append(f'frontmatter: {key} is missing or empty')
    for line in fm.get('_bad', []):
        errors.append(f'frontmatter: cannot read line: {line}')
    for key in ('title', 'description', 'appliesTo', 'caveat'):
        raw = fm.get(key) or ''
        if not isinstance(raw, str):
            continue
        value = scalar(raw)
        if value is None:
            errors.append(f'frontmatter: {key} is not a valid quoted string')
            continue
        if ': ' in value and not raw.startswith('"'):
            errors.append(f'frontmatter: {key} contains ": " and must be in double quotes')
        if re.search(r'[*`\[\]]', value):
            errors.append(f'frontmatter: {key} contains Markdown')
    desc = scalar(fm.get('description') or '') if isinstance(fm.get('description'), str) else ''
    if desc and len(desc) > MAX_DESC[lang]:
        errors.append(f'description is {len(desc)} characters, limit {MAX_DESC[lang]}')
    if not verified_date(fm.get('lastVerified')):
        errors.append(f'lastVerified is not a date in YYYY-MM-DD up to today: {fm.get("lastVerified")}')
    for a in fm.get('aliases') or []:
        if not isinstance(a, str) or not scalar(a):
            errors.append(f'aliases: empty or unreadable entry: {a}')
    title = scalar(fm.get('title') or '')
    if title and title in [scalar(a) for a in fm.get('aliases') or [] if isinstance(a, str)]:
        errors.append('aliases: the title is among its own aliases')
    for s in fm.get('sources') or []:
        if not isinstance(s, dict) or not s.get('title') or not s.get('url'):
            errors.append(f'sources: each entry needs title and url: {s}')
        elif not re.match(r'https?://', s['url']):
            errors.append(f'sources: URL is not absolute: {s["url"]}')

    if re.search(r'^#\s', body, flags=re.M):
        errors.append('body has a level-1 heading; the title comes from the frontmatter')
    if '$' in body:
        errors.append('body contains "$"')
    if ':::' in body or re.search(r'(?<!\\)<[A-Za-z/][^>]*>', body):
        errors.append('body contains a directive or HTML; pages are plain Markdown')
    header = None
    for line in body.split('\n'):
        if line.startswith('|'):
            cells = len(re.findall(r'(?<!\\)\|', line)) - 1
            if header is None:
                header = cells
            elif cells != header:
                errors.append(f'table row has {cells} cells, header has {header}: {line[:60]}')
        else:
            header = None
    first = body.lstrip().split('\n', 1)[0]
    if not re.match(r'(#{2,6} |\||!\[|- |> )', first):
        errors.append('the body opens with a paragraph; the answer line is the only opening')

    for target in re.findall(r'\]\(([^)\s]*)\)', body):
        if re.match(r'https?://', target):
            continue
        if not target.startswith('/'):
            errors.append(f'link is neither root-relative nor absolute: {target}')
            continue
        if target.startswith('/art/'):
            continue
        page, _, anchor = target.partition('#')
        if not page.endswith('/'):
            errors.append(f'link must end with a slash: {target}')
        if lang != 'en' and not page.startswith(f'/{lang}/'):
            errors.append(f'link in a {lang} page must start with /{lang}/: {target}')
        if lang == 'en' and re.match(r'/(zh-tw|zh-cn|ja|ko)/', page):
            errors.append(f'link in an English page must not carry a language prefix: {target}')
        if page.strip('/') in ('', lang):
            continue  # a home page, written by hand
        f = target_file(lang, page)
        if f is None:
            errors.append(f'link to a page that does not exist: {target}')
        elif anchor and anchor not in heading_ids(f):
            errors.append(f'link to an anchor the page lacks: {target}')

    known = game_lines(lang)
    for k, line in enumerate(body.split('\n'), 1):
        if not line.startswith('>'):
            continue
        content = story_line(line[1:], known)
        if content and content not in known:
            errors.append(f'line {k}: block quote line is not a record text line: {content[:60]}')
    return errors


if __name__ == '__main__':
    bad = False
    paths = sys.argv[1:]
    for path in paths:
        errors = lint(path)
        for e in errors:
            print(f'ERROR {path}: {e}')
        if not errors and len(paths) <= 20:
            print(f'ok    {path}')
        bad = bad or bool(errors)
    if len(paths) > 20:
        print(f'{len(paths)} pages checked, {"errors above" if bad else "no errors"}')
    sys.exit(1 if bad else 0)
