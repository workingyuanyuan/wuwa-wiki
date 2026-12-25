"""Markdown for the pages that build_pages.py writes, and the inverse that lint_page.py uses.

The game's own text is shown as recorded. Markdown would read some of its characters as markup
(`*` in "22.50%*2", `~` in "1~2", a line that starts with "- " or "1. "), so `esc` puts a
backslash before them; `unesc` removes those backslashes again, and a check compares the result
with the record's lines. `~~B~~` is the one markup the records keep (gametext.py) and stays.
"""
import json
import re
import unicodedata

LANGS = ('en', 'zh-tw', 'zh-cn', 'ja', 'ko')
PRE = {'en': '', 'zh-tw': '/zh-tw', 'zh-cn': '/zh-cn', 'ja': '/ja', 'ko': '/ko'}
MAX_DESC = {'en': 110, 'zh-tw': 70, 'zh-cn': 70, 'ja': 70, 'ko': 90}

_STRIKE = re.compile(r'(~~[^~\n]+~~)')
_INLINE = re.compile(r'([\\`*_\[\]<>|~#])')
_ENTITY = re.compile(r'&(?=#?\w+;)')


def _esc_part(s):
    s = _INLINE.sub(r'\\\1', s)
    return _ENTITY.sub(r'\\&', s)


def esc(line, start=True):
    """One line of game text, with every character Markdown would read as markup escaped; with
    start, also what would open a list, a heading or a setext underline at the start of a line."""
    parts = _STRIKE.split(line)
    out = ''.join(p if k % 2 else _esc_part(p) for k, p in enumerate(parts))
    if not start:
        return out
    # A line that would start a list, a heading or a setext underline.
    out = re.sub(r'^([-+=])', r'\\\1', out)
    out = re.sub(r'^(\d+)([.)])', r'\1\\\2', out)
    return out


def unesc(line):
    """The inverse of esc, for a check: drop the hard-break backslash and the escapes."""
    if line.endswith('\\') and not line.endswith('\\\\'):
        line = line[:-1]
    return re.sub(r'\\([!-/:-@\[-`{-~])', r'\1', line)


def lines_of(text):
    """A game text's lines as a check compares them: ASCII spaces at either end removed, blank
    lines left out."""
    return [x for x in (y.strip(' \t') for y in text.split('\n')) if x]


def quoted(text):
    """Game text as a block quote: each line a `>` line, a line break kept with a trailing
    backslash, one or more blank lines as one bare `>` line."""
    lines = [ln.strip(' \t') for ln in text.strip('\n').split('\n')]
    out, prev_blank = [], False
    for k, ln in enumerate(lines):
        if not ln:
            if not prev_blank and out:
                out.append('>')
            prev_blank = True
            continue
        prev_blank = False
        nxt = next((x for x in lines[k + 1:k + 2]), '')
        out.append('> ' + esc(ln) + ('\\' if nxt else ''))
    while out and out[-1] == '>':
        out.pop()
    return '\n'.join(out)


def cell(s):
    """A value in a table cell or a heading: one line, `|` and inline markup escaped."""
    return ' '.join(esc(x.strip(' \t'), start=False) for x in s.split('\n') if x.strip())


def table(head, rows):
    for r in rows:
        assert len(r) == len(head), (head, r)
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + ' --- |' * len(head)] + ['| ' + ' | '.join(r) + ' |' for r in rows])


def slug(text):
    """The heading id github-slugger gives (the slugger of @astrojs/markdown-satteri): lower case,
    every character but letters, marks, numbers, connector punctuation, '-' and ' ' removed,
    spaces to '-'."""
    out = []
    for ch in text.lower():
        cat = unicodedata.category(ch)
        if ch in '- ' or cat[0] in 'LMN' or cat == 'Pc':
            out.append(ch)
    return ''.join(out).replace(' ', '-')


class Slugger:
    """Heading ids of one page, a repeated id numbered as github-slugger numbers it."""

    def __init__(self):
        self.seen = {}

    def __call__(self, heading_md):
        text = unesc_inline(heading_md)
        base = slug(text)
        result = base
        while result in self.seen:
            self.seen[base] += 1
            result = f'{base}-{self.seen[base]}'
        self.seen[result] = 0
        return result


def unesc_inline(s):
    """The text of a Markdown heading: links reduced to their text, escapes dropped."""
    s = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', s)
    return re.sub(r'\\([!-/:-@\[-`{-~])', r'\1', s)


def headings(body):
    """(level, text, id) for every ATX heading of a page body, ids as the build gives them."""
    sl, out, fence = Slugger(), [], False
    for line in body.split('\n'):
        if line.startswith('```'):
            fence = not fence
        if fence:
            continue
        m = re.match(r'(#{1,6}) (.*)$', line)
        if m:
            out.append((len(m.group(1)), m.group(2), sl(m.group(2))))
    return out


# Korean particles depend on whether the word before them ends in a final consonant.
_DIGIT_FINAL = {'0': True, '1': True, '2': False, '3': True, '4': False, '5': False, '6': True, '7': True, '8': True, '9': False}
TOPIC, SUBJ, OBJ, AND, TO = ('은', '는'), ('이', '가'), ('을', '를'), ('과', '와'), ('으로', '로')


def josa(word, pair):
    """word + the Korean particle of pair (with final consonant, without)."""
    with_final, without = pair
    last = word.rstrip(')）」』 ')[-1]
    code = ord(last) - 0xAC00
    if 0 <= code < 11172:
        final = code % 28
        if pair == TO and final == 8:
            return word + without
        return word + (with_final if final else without)
    if last in _DIGIT_FINAL:
        return word + (with_final if _DIGIT_FINAL[last] else without)
    return word + (with_final if last.lower() in 'lmn' else without)


def yaml_str(s):
    return json.dumps(s, ensure_ascii=False)


def frontmatter(fm):
    """The page's frontmatter in the order the site's pages use."""
    out = ['---']
    for key in ('title', 'description', 'appliesTo', 'caveat'):
        out.append(f'{key}: {yaml_str(fm[key])}')
    out.append(f"lastVerified: {fm['lastVerified']}")
    if fm.get('effectiveDate'):
        out.append(f"effectiveDate: {fm['effectiveDate']}")
    if fm.get('aliases'):
        out.append('aliases:')
        out += [f'  - {yaml_str(a)}' for a in fm['aliases']]
    if fm.get('art'):
        out.append('art:')
        for a in fm['art']:
            out += [f"  - title: {yaml_str(a['title'])}", f"    url: {a['url']}"]
    if fm.get('tableOfContents') is False:
        out.append('tableOfContents: false')
    out.append('sources:')
    for s in fm['sources']:
        out += [f"  - title: {yaml_str(s['title'])}", f"    url: {s['url']}"]
    out.append('---')
    return '\n'.join(out) + '\n'
