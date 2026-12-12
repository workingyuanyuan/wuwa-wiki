"""Acceptance check of the committed records; reads only records/, no network.

  python3 -I pipeline/check_records.py

Fails (exit 1) when
- a record lacks one of the five names (en, zh-tw, zh-cn, ja, ko), or any text value
  (a dict with an "en" key) lacks a language;
- any string holds an unfilled placeholder or the game's markup ({0}, {PlayerName},
  <color=...>, <te href=...>, <size=...>, <SapTag=...>, ...); ~~text~~ is allowed;
- a resonator lacks a skill of the six core types (Normal Attack, Resonance Skill,
  Resonance Liberation, Intro Skill, Forte Circuit, Outro Skill), the six Resonance
  Chain nodes, or its stats at levels 1 and 90;
- an id in a record (resonator ids, weapon, echo and Sonata ids, the Sonata sets an echo
  names) is not in records/released.json, or a record exists while released.json lists
  nothing;
- two records of one kind share a slug;
- records/echo-stats.json is missing while echoes are recorded, or covers other COSTs than the
  echoes, or a COST and quality lacks its main stat list or its fixed stat.
Prints the counts.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gametext import LANGS, LEFT, strings  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RECORDS = ROOT / 'records'
CORE_SKILL_TYPES = {1: 'Normal Attack', 2: 'Resonance Skill', 3: 'Resonance Liberation', 5: 'Intro Skill', 6: 'Forte Circuit', 11: 'Outro Skill'}
STRIKE_OK = '~~'

errors = []


def fail(msg):
	errors.append(msg)


def walk_texts(value, where):
	"""Every dict with an "en" key is a text value and needs all five languages."""
	if isinstance(value, dict):
		if 'en' in value and not isinstance(value['en'], (dict, list)):
			missing = [lang for lang in LANGS if not isinstance(value.get(lang), str) or not value.get(lang).strip()]
			extra = [k for k in value if k not in LANGS]
			if missing or extra:
				fail(f'{where}: text lacks {missing} / has {extra}: {str(value)[:120]}')
		for k, v in value.items():
			walk_texts(v, f'{where}.{k}')
	elif isinstance(value, list):
		for i, v in enumerate(value):
			walk_texts(v, f'{where}[{i}]')


def check_markup(value, where):
	for s in strings(value):
		m = LEFT.search(s)
		if m:
			fail(f'{where}: markup or placeholder left: {m.group(0)!r} in {s[:100]!r}')


def check_names(rec, where):
	names = rec.get('names')
	if not isinstance(names, dict) or any(not isinstance(names.get(lang), str) or not names[lang].strip() for lang in LANGS):
		fail(f'{where}: names incomplete: {names}')


def load(path):
	return json.loads(path.read_text(encoding='utf8'))


def main():
	released_path = RECORDS / 'released.json'
	released = load(released_path) if released_path.exists() and released_path.read_text(encoding='utf8').strip() else {}
	rel = {k: {str(i) for i in (released.get(k) or {})} for k in ('resonators', 'weapons', 'echoes', 'sonatas')}
	rel_story = set((released.get('story') or {}).keys())
	resonators = [(p, load(p)) for p in sorted((RECORDS / 'resonators').glob('*.json'))]
	lists = {k: (load(RECORDS / f'{k}.json') if (RECORDS / f'{k}.json').exists() else []) for k in ('weapons', 'echoes', 'sonatas')}

	slugs = {}
	for p, r in resonators:
		where = f'resonators/{p.name}'
		check_names(r, where)
		walk_texts(r, where)
		check_markup(r, where)
		if p.stem != r.get('slug'):
			fail(f'{where}: file name is not the slug {r.get("slug")}')
		slugs.setdefault('resonators', []).append(r.get('slug'))
		for i in r.get('ids', []):
			if str(i) not in rel['resonators']:
				fail(f'{where}: id {i} not in released.json')
		types = {s['type'] for s in r.get('skills', [])}
		missing = [n for t, n in CORE_SKILL_TYPES.items() if t not in types]
		if missing:
			fail(f'{where}: no skill of type {missing}')
		for s in r.get('skills', []):
			if s.get('text') is None:
				fail(f'{where}: skill {s.get("id")} has no description')
		idx = [c['index'] for c in r.get('chain', [])]
		if idx != [1, 2, 3, 4, 5, 6]:
			fail(f'{where}: Resonance Chain nodes {idx}')
		levels = {(lv['level'], lv['rank']) for lv in r.get('stats', {}).get('levels', [])}
		if (1, 0) not in levels or (90, 6) not in levels:
			fail(f'{where}: stats lack level 1 or 90')
		if not r.get('archives'):
			fail(f'{where}: no archive')

	for kind, recs in lists.items():
		for rec in recs:
			where = f'{kind}.json {rec.get("id")} {rec.get("slug")}'
			check_names(rec, where)
			walk_texts(rec, where)
			check_markup(rec, where)
			slugs.setdefault(kind, []).append(rec.get('slug'))
			if str(rec.get('id')) not in rel[kind]:
				fail(f'{where}: id not in released.json')
			if kind == 'echoes':
				for s in rec.get('sonatas', []):
					if str(s['id']) not in rel['sonatas']:
						fail(f'{where}: Sonata set {s["id"]} not in released.json')
			if kind == 'weapons' and not rec.get('passive', {}).get('ranks'):
				fail(f'{where}: no passive text')
			if kind == 'sonatas' and not rec.get('effects'):
				fail(f'{where}: no effect')

	for kind, ss in slugs.items():
		dup = sorted({s for s in ss if ss.count(s) > 1})
		if dup:
			fail(f'{kind}: slugs not unique: {dup}')

	terms_path = RECORDS / 'terms.json'
	if terms_path.exists():
		terms = load(terms_path)
		walk_texts(terms, 'terms.json')
		check_markup({k: v for k, v in terms.items() if k != '_about'}, 'terms.json')

	stats_path = RECORDS / 'echo-stats.json'
	if stats_path.exists():
		st = load(stats_path)
		walk_texts(st, 'echo-stats.json')
		check_markup({k: v for k, v in st.items() if k != '_about'}, 'echo-stats.json')
		costs = {e.get('cost') for e in lists['echoes']}
		if {c.get('cost') for c in st.get('costs', [])} != costs:
			fail(f'echo-stats.json: COSTs {sorted(c.get("cost") for c in st.get("costs", []))} differ from the echoes\' {sorted(costs)}')
		for c in st.get('costs', []):
			for q in c.get('qualities', []):
				if not q.get('main') or not q.get('fixed'):
					fail(f'echo-stats.json: COST {c.get("cost")} quality {q.get("quality")} lacks its main or fixed stat')
	elif lists['echoes']:
		fail('echo-stats.json missing while echoes.json lists echoes')

	glossary_path = RECORDS / 'glossary.json'
	glossary = load(glossary_path) if glossary_path.exists() else []
	keys = {'resonators': {rec['slug'] for _, rec in resonators}, **{k: {x['id'] for x in v} for k, v in lists.items()}}
	for t in glossary:
		where = f'glossary.json term {t.get("id")}'
		check_names(t, where)
		walk_texts(t.get('text'), where + ' text')
		check_markup([t.get('names'), t.get('text')], where)
		if not t.get('usedBy'):
			fail(f'{where}: no record links it')
		for kind, ids in (t.get('usedBy') or {}).items():
			unknown = [i for i in ids if i not in keys.get(kind, ())]
			if unknown:
				fail(f'{where}: usedBy {kind} {unknown} not in records')
	story = [(p, load(p)) for p in sorted((RECORDS / 'story').glob('*.json'))]
	for path, rec in story:
		where = f'story/{path.name}'
		walk_texts(rec, where)
		check_markup(rec, where)
		if str(rec.get('id')) not in rel_story:
			fail(f'{where}: act not in released.json story')
		if not rec.get('quests') or not all(q.get('steps') for q in rec['quests']):
			fail(f'{where}: an act without quests, or a quest without steps')
	held = {t.get('id') for t in glossary}
	for path, rec in resonators:
		for field in ('terms', 'profileTerms'):
			missing = [i for i in rec.get(field, []) if i not in held]
			if missing:
				fail(f'{path.name}: {field} {missing} not in glossary.json')

	counts = {'resonators': len(resonators), **{k: len(v) for k, v in lists.items()}, 'glossary': len(glossary), 'story acts': len(story),
		'released ids': {k: len(v) for k, v in rel.items()}}
	print('records:', json.dumps(counts))
	for e in errors[:200]:
		print('FAIL', e)
	if len(errors) > 200:
		print(f'... and {len(errors) - 200} more')
	print('check_records:', 'FAILED' if errors else 'passed', f'({len(errors)} problems)')
	return 1 if errors else 0


if __name__ == '__main__':
	sys.exit(main())
