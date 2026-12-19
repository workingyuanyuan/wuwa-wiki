"""Records of resonators, weapons, echoes and Sonata sets from the pinned client data.

  python3 -I pipeline/build_records.py
  python3 -I pipeline/build_records.py --candidates-only  # refresh cache before released.py, no records

Reads cache/arikatsu/<commit>/ (fetch_data.py; commit in records/pins.json) and
records/released.json. Writes, for released ids only (fail closed: a missing or empty
released.json writes no entity record and removes the ones there):
  records/resonators/<slug>.json, records/weapons.json, records/echoes.json,
  records/sonatas.json, records/glossary.json, records/echo-stats.json
and always records/terms.json (the game's labels) and cache/candidates.json (every
entry the client holds, playable or not, for whoever fills released.json).

Facts come from the tables in BinData/; every text from the text maps through
gametext.py, which fills the placeholders and removes the markup. README.md gives the
layout of each record and how a playable entry is told from a trial or test copy.
Exit 0 on success, 1 when a text or table could not be read as expected.
"""
import json
import re
import sys
import unicodedata
from collections import defaultdict
from fractions import Fraction
from math import floor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_data  # noqa: E402
from gametext import GameText, TextError  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RECORDS = ROOT / 'records'
RELEASED = RECORDS / 'released.json'
KINDS = ('resonators', 'weapons', 'echoes', 'sonatas')

SHELL_CREDIT = 2
# Resonator stats shown on the attribute panel; HP, ATK and DEF grow with level.
ROLE_STATS = [('LifeMax', 2), ('Atk', 7), ('Def', 10), ('Crit', 8), ('CritDamage', 9), ('EnergyEfficiency', 11)]
GROWING = {'LifeMax': 'LifeMaxRatio', 'Atk': 'AtkRatio', 'Def': 'DefRatio'}
# Weapon type n is named by text key Mapping_<9+n>_Comment (Broadblade ... Rectifier).
WEAPON_TYPE_KEY = 'Mapping_{}_Comment'
WEAPON_TYPE_OFFSET = 9
# Labels the pages need, as (term id, text key). Checked to exist in every language.
UI_TERMS = {
	'resonator': 'PrefabTextItem_3686672942_Text', 'weapon': 'Text_Weapon_Text', 'echo': 'PrefabTextItem_3481366710_Text',
	'attribute': 'PrefabTextItem_1636358759_Text', 'level': 'PropertyIndex_1_Name', 'ascension': 'PrefabTextItem_3338808768_Text',
	'skillUpgrade': 'PrefabTextItem_2512930088_Text', 'forte': 'UiDynamicTab_2_TabName',
	'resonanceChain': 'PrefabTextItem_278672591_Text', 'syntonize': 'Text_WeaponResonanceText_Text',
	'baseAtk': 'PropertyIndex_7_AnotherName', 'sonata': 'Text_Fetter_Text', 'sonataEffect': 'Text_FetterEffectDescription_Text',
	'echoSkill': 'PrefabTextItem_2941793600_Text', 'cost': 'PrefabTextItem_PhantomCost_Text', 'rarity': 'PrefabTextItem_HuluRarity_Text',
	'waveband': 'Text_RoleFragment_Text', 'shellCredit': 'ItemInfo_2_Name',
	'archives': 'Text_FavorRoleInfo_Text', 'profile': 'PrefabTextItem_1463500458_Text', 'basicInformation': 'Text_FavorBaseInfo_Text',
	'birthday': 'PrefabTextItem_1101596955_Text', 'gender': 'PrefabTextItem_3159729083_Text', 'birthplace': 'PrefabTextItem_3969856612_Text',
	'affiliation': 'PrefabTextItem_152395022_Text', 'voiceActor': 'PrefabTextItem_1608637659_Text',
	'resonanceAbility': 'PrefabTextItem_2123493677_Text', 'resonanceEvaluationReport': 'PrefabTextItem_816523563_Text',
	'overclockDiagnosticReport': 'PrefabTextItem_3851430801_Text', 'characterStories': 'Text_FavorRoleStory_Text',
	'cherishedItems': 'Text_FavorPreciousItem_Text', 'personalVoicelines': 'Text_FavorNatureVoice_Text',
	'battleVoicelines': 'Text_FavorFightVoice_Text', 'rover': 'OccupationConfig_漂泊者_Name',
}
# Labels of the echo main stats page, kept in records/echo-stats.json rather than terms.json: the prose
# ledger (scripts/prose-site.mjs) removes every terms.json string from the site's prose, and these
# would be cut out of longer words in the community guides (メインステ in メインステータス).
ECHO_STAT_LABELS = {'mainStats': 'PrefabTextItem_2653003238_Text', 'substat': 'PrefabTextItem_PhantomSubAttribute_Text'}
VOICE_TYPES = {1: 'personal', 2: 'battle'}
# The archive's profile fields in the order the profile page shows them.
PROFILE_ORDER = ('Birthday', 'Sex', 'Country', 'Influence', 'TalentName', 'Info', 'TalentDoc', 'TalentCertification')
CV_FIELDS = [('zh', 'CVNameCn'), ('ja', 'CVNameJp'), ('ko', 'CVNameKo'), ('en', 'CVNameEn')]


def table(name):
	return json.loads(fetch_data.path_of(f'BinData/{name}.json').read_text(encoding='utf8'))


def slugify(name):
	s = unicodedata.normalize('NFKD', name)
	s = ''.join(c for c in s if not unicodedata.combining(c)).lower()
	s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
	assert s, name
	return s


def num(x):
	"""A Fraction as an int when whole, else a float rounded to 4 places."""
	return int(x) if x.denominator == 1 else round(float(x), 4)


def frac(v):
	"""A table number as a Fraction; float32 ratios (0.08100000023841858) read to 6 places."""
	return Fraction(v) if isinstance(v, int) else Fraction(str(round(v, 6)))


def shown_flat(x):
	return str(floor(x))


def shown_percent(x):
	return f'{Fraction(floor(x * 10), 10):.1f}%'


class Builder:
	def __init__(self):
		self.gt = GameText()
		self.items = {i['Id']: i for i in table('item/iteminfo')}
		self.props = {p['Id']: p for p in table('property/propertyindex')}
		self.errors = []

	# ---- shared pieces ----
	def name(self, key, where):
		return self.gt.text(key, None, where)

	def item(self, item_id, where):
		row = self.items.get(item_id)
		key = row['Name'] if row else f'ItemInfo_{item_id}_Name'
		return {'id': item_id, 'names': self.name(key, f'{where} item {item_id}')}

	def materials(self, pairs, where, gold=0):
		out = [dict(self.item(p['Key'], where), count=p['Value']) for p in pairs]
		if gold:
			out.append(dict(self.item(SHELL_CREDIT, where), count=gold))
		return out

	def prop(self, pid, where):
		row = self.props[pid]
		return {'id': pid, 'key': row['Key'], 'names': self.name(row['Name'], f'{where} property {pid}')}

	def terms(self, tag_ids=()):
		"""Labels; role tags only those a released resonator carries (a tag can name a mechanic of an unreleased one)."""
		out = {'_about': 'The game\'s own terms in five languages, each with the text key it is read from (records/pins.json gives the client version).'}

		def put(group, tid, key):
			out.setdefault(group, {})[str(tid)] = {'key': key, 'names': self.name(key, f'term {group} {tid}')}
		for tid, key in UI_TERMS.items():
			put('ui', tid, key)
		for e in table('element_info/elementinfo'):
			put('attributes', e['Id'], e['Name'])
		for n in range(1, 6):
			put('weaponTypes', n, WEAPON_TYPE_KEY.format(WEAPON_TYPE_OFFSET + n))
		for s in table('skill/skilltype'):
			put('skillTypes', s['Id'], s['TypeName'])
		for r in table('phantom/phantomrarity'):
			put('echoClasses', r['Rare'], r['Desc'])
		for pid in [2, 7, 10, 8, 9, 11, 35] + list(range(21, 28)) + [10002, 10007, 10010]:
			row = self.props[pid]
			put('stats', pid, row['Name'])
		for t in table('role/roletag'):
			if t['Id'] in tag_ids:
				put('roleTags', t['Id'], t['TagName'])
		for q in (1, 2, 3, 4, 5):
			put('rarity', q, f'QualityInfo_{q}_Name')
		return out

	# ---- resonators ----
	def resonator_groups(self):
		"""Playable resonators: RoleType 1 and not IsTrial. Forms that share a skill set
		(the Rover's male and female form of one attribute) make one record."""
		groups = defaultdict(list)
		for r in table('role/roleinfo'):
			if r['RoleType'] == 1 and not r['IsTrial']:
				groups[(r['SkillId'], r['ResonantChainGroupId'], r['ElementId'])].append(r)
		return [sorted(g, key=lambda r: r['Id']) for g in groups.values()]

	def stats_table(self, base, growth_rows, rank_levels):
		labels = {}
		for key, pid in ROLE_STATS:
			p = self.prop(pid, 'stats')
			labels[key] = {'propertyId': pid, 'kind': 'percent' if self.props[pid]['IsPercent'] else 'flat', 'names': p['names']}
		keep = [g for g in growth_rows if g['Level'] in rank_levels or g['Level'] in (1, 90)]
		levels = []
		for g in sorted(keep, key=lambda g: (g['Level'], g['BreachLevel'])):
			vals = {}
			for key, _ in ROLE_STATS:
				b = Fraction(base[key])
				if key in GROWING:
					v = b * g[GROWING[key]] / 10000
					vals[key] = {'value': num(v), 'shown': shown_flat(v)}
				else:
					vals[key] = {'value': num(b / 100)}  # stored in hundredths of a percent
			levels.append({'level': g['Level'], 'rank': g['BreachLevel'], 'values': vals})
		return {'labels': labels, 'levels': levels}

	def skill_levels(self, group_id, max_level, where):
		rows = [d for d in self.skilldesc[group_id]]
		out = []
		for d in sorted(rows, key=lambda d: (d['Order'], d['Id'])):
			(arr,) = d['SkillDetailNum']
			vals = arr['ArrayString'][:max_level]
			if len(vals) < max_level:
				self.errors.append(f'{where}: {d["Id"]} has {len(vals)} values for {max_level} levels')
			row = {'label': self.name(d['AttributeName'], f'{where} {d["Id"]}')}
			if d['Description']:
				row['values'] = [self.gt.text(d['Description'], [v], f'{where} {d["Id"]} format') for v in vals]
			else:
				row['values'] = vals
			out.append(row)
		return out

	def skill(self, s, tree_group, where):
		w = f'{where} skill {s["Id"]}'
		name = self.gt.text(s['SkillName'], None, w, required=False)
		if name is None:
			self.errors.append(f'{w}: no name in every language; skill left out')
			return None
		rec = {'id': s['Id'], 'type': s['SkillType'], 'typeNames': self.name(self.skilltype[s['SkillType']], w),
			'name': name, 'maxLevel': s['MaxSkillLevel']}
		rec['text'] = self.gt.text(s['SkillDescribe'], s['SkillDetailNum'], w + ' text', required=False)
		if rec['text'] is None:
			self.errors.append(f'{w}: no description in every language; skill left out')
			return None
		summary = self.gt.text(s['SkillResume'], s['SkillResumeNum'], w + ' summary', required=False)
		if summary and summary != rec['text']:
			rec['summary'] = summary
		if s['MultiSkillDescribe'] and s['MultiSkillDescribe'] != s['SkillDescribe']:
			coop = self.gt.text(s['MultiSkillDescribe'], s['MultiSkillDetailNum'], w + ' coop', required=False)
			if coop and coop != rec['text']:
				rec['coopText'] = coop
		node = self.tree_by_skill.get((tree_group, s['Id']))
		if node:
			rec['treeNode'] = {'index': node['NodeIndex'], 'nodeType': node['NodeType']}
		if self.skilldesc.get(s['SkillLevelGroupId']):
			rec['levels'] = self.skill_levels(s['SkillLevelGroupId'], s['MaxSkillLevel'], w)
		costs = []
		for lv in sorted(self.skilllevel.get(s['SkillLevelGroupId'], []), key=lambda r: r['SkillId']):
			if lv['Consume']:
				costs.append({'level': lv['SkillId'], 'materials': self.materials(lv['Consume'], w)})
		if costs:
			rec['upgrade'] = costs  # level 1 of a skill with one level: the cost to unlock it
		return rec

	def stat_nodes(self, group, where):
		out = []
		for n in sorted(self.tree_by_group.get(group, []), key=lambda n: n['NodeIndex']):
			if n['NodeType'] != 4:
				continue
			w = f'{where} node {n["Id"]}'
			prop = n['Property'][0] if n['Property'] else None
			out.append({'index': n['NodeIndex'], 'name': self.name(n['PropertyNodeTitle'], w),
				'text': self.gt.text(n['PropertyNodeDescribe'], n['PropertyNodeParam'], w),
				'property': dict(self.prop(prop['Id'], w), value=prop['Value'], isRatio=prop['IsRatio']) if prop else None,
				'parents': n['ParentNodes'], 'materials': self.materials(n['Consume'], w)})
		return out

	def archive(self, role_id, where):
		f = self.favor_info.get(role_id)
		if not f:
			return None
		w = f'{where} archive {role_id}'
		profile = {}
		for field, key in [('birthday', 'Birthday'), ('gender', 'Sex'), ('birthplace', 'Country'), ('affiliation', 'Influence'),
				('introduction', 'Info'), ('resonanceAbility', 'TalentName'), ('resonanceEvaluationReport', 'TalentDoc'),
				('overclockDiagnosticReport', 'TalentCertification')]:
			t = self.gt.text(f[key], None, f'{w} {key}', required=False)
			if t:
				profile[field] = t
		cv = {}
		for lang, key in CV_FIELDS:
			t = self.gt.text(f[key], None, f'{w} {key}', required=False)
			if t:
				cv[lang] = t
		if cv:
			profile['voiceActors'] = cv

		def entries(rows, kind):
			out = []
			for r in sorted(rows, key=lambda r: (r['Sort'], r['Id'])):
				title = self.gt.text(r['Title'], None, f'{w} {kind} {r["Id"]}', required=False)
				text = self.gt.text(r['Content'], None, f'{w} {kind} {r["Id"]}', required=False)
				if title is None and text is None:
					continue
				e = {'id': r['Id'], 'title': title, 'text': text}
				if kind == 'voice':
					e['type'] = VOICE_TYPES.get(r['Type'], r['Type'])
				out.append(e)
			return out
		return {'roleId': role_id, 'profile': profile,
			'stories': entries(self.favor_story.get(role_id, []), 'story'),
			'cherishedItems': entries(self.favor_goods.get(role_id, []), 'goods'),
			'voiceLines': entries(self.favor_word.get(role_id, []), 'voice')}

	def load_resonator_tables(self):
		self.skilltype = {s['Id']: s['TypeName'] for s in table('skill/skilltype')}
		self.skills_by_group = defaultdict(list)
		for s in table('skill/skill'):
			self.skills_by_group[s['SkillGroupId']].append(s)
		self.skilldesc = defaultdict(list)
		for d in table('skill/skilldescription'):
			self.skilldesc[d['SkillLevelGroupId']].append(d)
		self.skilllevel = defaultdict(list)
		for lv in table('skill/skilllevel'):
			self.skilllevel[lv['SkillLevelGroupId']].append(lv)
		self.tree_by_group = defaultdict(list)
		self.tree_by_skill = {}
		for n in table('skillTree/skilltree'):
			self.tree_by_group[n['NodeGroup']].append(n)
			if n['SkillId']:
				self.tree_by_skill[(n['NodeGroup'], n['SkillId'])] = n
		self.chain = defaultdict(list)
		for c in table('resonate_chain/resonantchain'):
			self.chain[c['GroupId']].append(c)
		self.breach = defaultdict(list)
		for b in table('role_level/rolebreach'):
			self.breach[b['BreachGroupId']].append(b)
		self.growth = table('property/rolepropertygrowth')
		self.base = {b['Id']: b for b in table('property/baseproperty')}
		self.tags = {t['Id']: t for t in table('role/roletag')}
		self.elements = {e['Id']: e for e in table('element_info/elementinfo')}
		self.favor_info = {f['RoleId']: f for f in table('favor/favorroleinfo')}
		self.favor_story, self.favor_goods, self.favor_word = defaultdict(list), defaultdict(list), defaultdict(list)
		for name, target in (('favorstory', self.favor_story), ('favorgoods', self.favor_goods), ('favorword', self.favor_word)):
			for r in table('favor/' + name):
				target[r['RoleId']].append(r)

	def resonator(self, forms):
		r = forms[0]
		where = f'resonator {r["Id"]}'
		names = self.name(r['Name'], where)
		rec = {'ids': [f['Id'] for f in forms], 'slug': slugify(names['en']), 'names': names, 'rarity': r['QualityId']}
		if len(forms) > 1:
			# The forms' own names: the client does not always give every form the same one.
			rec['forms'] = [{'id': f['Id'], 'body': f['RoleBody'], 'names': self.name(f['Name'], where)} for f in forms]
			for f in rec['forms']:
				if f['names'] != names:
					self.errors.append(f'{where}: form {f["id"]} has other names than form {r["Id"]}: {f["names"]}')
		rec['attribute'] = {'id': r['ElementId'], 'names': self.name(self.elements[r['ElementId']]['Name'], where)}
		rec['weaponType'] = {'id': r['WeaponType'], 'names': self.name(WEAPON_TYPE_KEY.format(WEAPON_TYPE_OFFSET + r['WeaponType']), where)}
		rec['tags'] = [{'id': t, 'names': self.name(self.tags[t]['TagName'], where),
			'descriptions': self.gt.text(self.tags[t]['TagDesc'], None, where, required=False)} for t in r['Tag']]
		# stats and ascension: the same for every form (checked)
		bases = [self.base[f['PropertyId']] for f in forms]
		for b in bases[1:]:
			assert all(b[k] == bases[0][k] for k, _ in ROLE_STATS), where
		breach = sorted(self.breach[r['BreachId']], key=lambda b: b['BreachLevel'])
		for f in forms[1:]:
			other = sorted(self.breach[f['BreachId']], key=lambda b: b['BreachLevel'])
			assert [(b['BreachLevel'], b['BreachConsume']) for b in other] == [(b['BreachLevel'], b['BreachConsume']) for b in breach], where
		rank_levels = {b['MaxLevel'] for b in breach}
		rec['stats'] = self.stats_table(bases[0], self.growth, rank_levels)
		max_of = {b['BreachLevel']: b['MaxLevel'] for b in breach}
		rec['ascension'] = [{'rank': b['BreachLevel'], 'atLevel': max_of[b['BreachLevel'] - 1], 'maxLevel': b['MaxLevel'],
			'materials': self.materials(b['BreachConsume'], where)} for b in breach if b['BreachConsume']]
		skills = [self.skill(s, r['SkillTreeGroupId'], where) for s in sorted(self.skills_by_group[r['SkillId']], key=lambda s: s['Id'])]
		rec['skills'] = [s for s in skills if s]
		rec['statNodes'] = self.stat_nodes(r['SkillTreeGroupId'], where)
		chain = sorted(self.chain[r['ResonantChainGroupId']], key=lambda c: c['GroupIndex'])
		rec['chain'] = [{'index': c['GroupIndex'], 'name': self.name(c['NodeName'], where),
			'text': self.gt.text(c['AttributesDescription'], c['AttributesDescriptionParams'], f'{where} chain {c["Id"]}'),
			'materials': self.materials(c['ActivateConsume'], where)} for c in chain]
		rec['archives'] = [a for a in (self.archive(f['Id'], where) for f in forms) if a]
		# The terms that the texts a Resonator page shows link: skill text and its co-op version,
		# Forte nodes, Resonance Chain; in the order the page shows them. Pruned in main() to the
		# terms the glossary holds.
		rec['terms'] = []
		for w, ids in self.gt.links.items():
			words = w.split(' ')
			if words[:2] == where.split(' ') and (words[-1] in ('text', 'coop') or words[2:3] in (['chain'], ['node'])):
				rec['terms'] += [i for i in ids if i not in rec['terms']]
		# The terms that the archive texts link, in the order the profile page shows them: the
		# first form's profile fields and stories, then each form's voice lines (personal, battle).
		rec['profileTerms'] = []
		def add(w):
			rec['profileTerms'] += [i for i in self.gt.links.get(w, []) if i not in rec['profileTerms']]
		for k, a in enumerate(rec['archives']):
			w = f'{where} archive {a["roleId"]}'
			if k == 0:
				for key in PROFILE_ORDER:
					add(f'{w} {key}')
				for kind, items in (('story', a['stories']), ('goods', a['cherishedItems'])):
					for e in items:
						add(f'{w} {kind} {e["id"]}')
		for a in rec['archives']:
			w = f'{where} archive {a["roleId"]}'
			for kind in ('personal', 'battle'):
				for e in a['voiceLines']:
					if e['type'] == kind:
						add(f'{w} voice {e["id"]}')
		return rec

	# ---- weapons ----
	def weapons(self, released):
		curves = defaultdict(list)
		for c in table('property/weaponpropertygrowth'):
			curves[c['CurveId']].append(c)
		breach = defaultdict(list)
		for b in table('weapon/weaponbreach'):
			breach[b['BreachId']].append(b)
		reson = defaultdict(list)
		for r in table('weapon/weaponreson'):
			reson[r['ResonId']].append(r)
		out = []
		for w in sorted(table('weapon/weaponconf'), key=lambda w: w['ItemId']):
			if str(w['ItemId']) not in released:
				continue
			where = f'weapon {w["ItemId"]}'
			names = self.name(w['WeaponName'], where)
			b = sorted(breach[w['BreachId']], key=lambda b: b['Level'])
			rank_levels = {x['LevelLimit'] for x in b}

			def stat(spec, curve):
				pid = spec['Id']
				p = self.prop(pid, where)
				pct = spec['IsRatio'] or self.props[pid]['IsPercent']
				base = frac(spec['Value']) * 100 if spec['IsRatio'] else (Fraction(spec['Value'], 100) if pct else Fraction(spec['Value']))
				steps = []
				for c in sorted(curves[curve], key=lambda c: (c['Level'], c['BreachLevel'])):
					if c['Level'] in rank_levels or c['Level'] in (1, 90):
						v = base * c['CurveValue'] / 10000
						steps.append({'level': c['Level'], 'rank': c['BreachLevel'], 'value': num(v),
							'shown': shown_percent(v) if pct else shown_flat(v)})
				return {'propertyId': pid, 'key': p['key'], 'names': p['names'], 'kind': 'percent' if pct else 'flat',
					'ratioOfBase': bool(spec['IsRatio']), 'levels': steps}
			rec = {'id': w['ItemId'], 'slug': slugify(names['en']), 'names': names, 'rarity': w['QualityId'],
				'type': {'id': w['WeaponType'], 'names': self.name(WEAPON_TYPE_KEY.format(WEAPON_TYPE_OFFSET + w['WeaponType']), where)},
				'mainStat': stat(w['FirstPropId'], w['FirstCurve']), 'secondaryStat': stat(w['SecondPropId'], w['SecondCurve'])}
			ranks = sorted(reson[w['ResonId']], key=lambda r: r['Level'])
			passive_name = self.gt.text(ranks[0]['Name'], None, where, required=False) if ranks else None
			texts = []
			for i in range(w['ResonLevelLimit']):
				params = [p['ArrayString'][i] if i < len(p['ArrayString']) else None for p in w['DescParams']]
				try:
					t = self.gt.text(w['Desc'], params, f'{where} rank {i + 1}', required=False)
				except TextError as e:
					self.errors.append(f'{e}; rank left out')
					continue
				if t:
					texts.append({'rank': i + 1, 'text': t})
			if passive_name or texts:
				rec['passive'] = {'name': passive_name, 'ranks': texts}
			rec['ascension'] = [{'rank': x['Level'] + 1, 'atLevel': x['LevelLimit'],
				'materials': self.materials(x['Consume'], where, x['GoldConsume'])} for x in b if x['Consume'] or x['GoldConsume']]
			out.append(rec)
		return out

	# ---- echoes and sonatas ----
	def echo_groups(self):
		"""Playable echoes: PhantomType 1 and no ParentMonsterId (a ParentMonsterId marks a
		Phantom appearance of another echo), one entry per MonsterId with its qualities."""
		groups = defaultdict(list)
		for p in table('phantom/phantomitem'):
			if p['PhantomType'] == 1 and p['ParentMonsterId'] == 0:
				groups[p['MonsterId']].append(p)
		return groups

	def echoes(self, released, released_sonatas, fetter_groups):
		skills = {s['PhantomSkillId']: s for s in table('phantom/phantomskill')}
		rarity = {r['Rare']: r for r in table('phantom/phantomrarity')}
		out = []
		for mid, items in sorted(self.echo_groups().items()):
			if str(mid) not in released:
				continue
			items = sorted(items, key=lambda p: p['QualityId'])
			p = items[0]
			where = f'echo {mid}'
			for q in items[1:]:
				assert (q['SkillId'], q['Rarity'], q['FetterGroup'], q['MonsterName']) == (p['SkillId'], p['Rarity'], p['FetterGroup'], p['MonsterName']), where
			names = self.name(p['MonsterName'], where)
			r = rarity[p['Rarity']]
			rec = {'id': mid, 'itemIds': {str(q['QualityId']): q['ItemId'] for q in items}, 'slug': slugify(names['en']), 'names': names,
				'cost': r['Cost'], 'class': {'id': p['Rarity'], 'names': self.name(r['Desc'], where)},
				'sonatas': [{'id': g, 'names': self.name(fetter_groups[g]['FetterGroupName'], where)} for g in p['FetterGroup'] if str(g) in released_sonatas]}
			left = [g for g in p['FetterGroup'] if str(g) not in released_sonatas]
			if left:
				self.errors.append(f'{where}: Sonata sets {left} not in released.json; left out of the echo record')
			s = skills.get(p['SkillId'])
			if s:
				levels = [{'level': i + 1, 'text': self.gt.text(s['DescriptionEx'], a['ArrayString'], f'{where} skill level {i + 1}')}
					for i, a in enumerate(s['LevelDescStrArray'])]
				rec['skill'] = {'id': s['PhantomSkillId'], 'cooldown': s['SkillCD'], 'levels': levels}
				summary = self.gt.text(s['SimplyDescription'], s['CurLevelDescriptionEx'], f'{where} skill summary', required=False)
				if summary:
					rec['skill']['summary'] = summary
			out.append(rec)
		return out

	def echo_stats(self, released):
		"""The main stats of the released echoes by COST and quality, and each quality's level cap and
		substat slots. An echo item names its main stat list in MainProp (RandGroupId, RandNum: how many
		it gets); each row of the list (phantom/phantommainproperty) pairs one stat with the stat every
		echo of the list has (PropGroup); phantom/phantommainpropitem gives each stat's value at level 0
		(StandardProperty: hundredths of a percent for a percent stat and for AddType 2, a percent of the
		base stat) and its growth curve (phantom/phantomgrowth, ten-thousandths). Every released echo of
		one COST and quality must name the same list, with RandNum 1."""
		rarity = {r['Rare']: r for r in table('phantom/phantomrarity')}
		lists = defaultdict(list)
		for r in table('phantom/phantommainproperty'):
			lists[r['RandGroupId']].append(r)
		items = {r['Id']: r for r in table('phantom/phantommainpropitem')}
		growth = defaultdict(dict)
		for g in table('phantom/phantomgrowth'):
			growth[g['GrowthId']][g['Level']] = g['Value']
		qualities = {q['Quality']: q for q in table('phantom/phantomquality')}
		used, classes = defaultdict(set), defaultdict(set)
		for mid, its in self.echo_groups().items():
			if str(mid) not in released:
				continue
			for p in its:
				cost = rarity[p['Rarity']]['Cost']
				if p['MainProp']['RandNum'] != 1:
					raise AssertionError(f'echo {mid} quality {p["QualityId"]}: MainProp.RandNum {p["MainProp"]["RandNum"]}')
				used[(cost, p['QualityId'])].add(p['MainProp']['RandGroupId'])
				classes[cost].add(p['Rarity'])
		max_level = {q: qualities[q]['LevelLimit'] for q in sorted({q for _, q in used})}

		def stat(item_id, quality, where):
			it = items[item_id]
			pid, add = it['PropId'], it['AddType']
			if add not in (1, 2) or (add == 2 and self.props[pid]['IsPercent']):
				raise AssertionError(f'{where}: stat item {item_id} AddType {add} on property {pid}')
			pct = add == 2 or bool(self.props[pid]['IsPercent'])
			base = Fraction(it['StandardProperty'], 100) if pct else Fraction(it['StandardProperty'])
			curve = growth[it['GrowthId']]
			levels = [0, max_level[quality]]
			if any(lv not in curve for lv in levels):
				raise AssertionError(f'{where}: growth {it["GrowthId"]} lacks level {levels}')
			p = self.prop(pid, where)
			return {'propertyId': pid, 'key': p['key'], 'names': p['names'], 'kind': 'percent' if pct else 'flat',
				'ofBase': add == 2, 'growthId': it['GrowthId'],
				'levels': [{'level': lv, 'value': num(base * curve[lv] / 10000)} for lv in levels]}
		costs = []
		for cost in sorted({c for c, _ in used}, reverse=True):
			by_quality = []
			for q in sorted({q for c, q in used if c == cost}, reverse=True):
				ids = used[(cost, q)]
				if len(ids) != 1:
					raise AssertionError(f'COST {cost} quality {q}: released echoes name main stat lists {sorted(ids)}')
				(gid,) = ids
				where = f'echo main stats {gid}'
				rows = lists[gid]
				if not rows or any(len(r['PropGroup']) != 2 for r in rows) or len({r['PropGroup'][1] for r in rows}) != 1:
					raise AssertionError(f'{where}: not one stat plus one shared stat per row')
				by_quality.append({'quality': q, 'list': gid, 'main': [stat(r['PropGroup'][0], q, where) for r in rows],
					'fixed': stat(rows[0]['PropGroup'][1], q, where)})
			costs.append({'cost': cost, 'classes': sorted(classes[cost]), 'qualities': by_quality})
		ratios = sorted(growth.items())
		return {'_about': 'Main stats of the released echoes by COST and quality: "main" lists the stats one of which an echo has, '
			'"fixed" the stat every echo of that COST and quality has; values at level 0 and at the quality\'s level cap, exact '
			'(percent stats in percent; "ofBase": a percent of the base stat). "growth" is each curve\'s multiplier by level; '
			'"qualities" gives each quality\'s level cap and the levels at which its substat slots open; "labels" the client\'s labels the page uses. pipeline/README.md.',
			'labels': {k: {'key': key, 'names': self.name(key, f'echo stats label {k}')} for k, key in ECHO_STAT_LABELS.items()},
			'growth': [{'id': gid, 'levels': [{'level': lv, 'ratio': num(Fraction(v, 10000))} for lv, v in sorted(c.items())]} for gid, c in ratios],
			'qualities': [{'quality': q, 'maxLevel': qualities[q]['LevelLimit'], 'substatSlotLevels': qualities[q]['SlotUnlockLevel']}
				for q in sorted(max_level, reverse=True)],
			'costs': costs}

	def sonatas(self, released, fetter_groups):
		fetters = {f['Id']: f for f in table('phantom/phantomfetter')}
		out = []
		for gid, g in sorted(fetter_groups.items()):
			if str(gid) not in released:
				continue
			where = f'sonata {gid}'
			names = self.name(g['FetterGroupName'], where)
			pieces = []
			for kv in sorted(g['FetterMap'], key=lambda kv: kv['Key']):
				f = fetters[kv['Value']]
				pieces.append({'pieces': kv['Key'], 'fetterId': f['Id'],
					'text': self.gt.text(f['EffectDescription'], f['EffectDescriptionParam'], f'{where} {kv["Key"]}-piece')})
			out.append({'id': gid, 'slug': slugify(names['en']), 'names': names, 'effects': pieces})
		return out

	# ---- candidates ----
	def candidates(self, fetter_groups):
		def n(key):
			return {lang: self.gt.raw(key, lang) for lang in ('en', 'zh-tw')}
		playable_roles = {r['Id'] for g in self.resonator_groups() for r in g}
		roles = [{'id': r['Id'], 'names': n(r['Name']), 'rarity': r['QualityId'], 'RoleType': r['RoleType'], 'IsTrial': r['IsTrial'],
			'ParentId': r['ParentId'], 'SkillId': r['SkillId'], 'favorArchive': r['Id'] in self.favor_info,
			'playable': r['Id'] in playable_roles} for r in table('role/roleinfo')]
		weapons = [{'id': w['ItemId'], 'names': n(w['WeaponName']), 'rarity': w['QualityId'], 'type': w['WeaponType'],
			'IsShow': w['IsShow'], 'playable': bool(w['IsShow'])} for w in table('weapon/weaponconf')]
		groups = self.echo_groups()
		allp = defaultdict(list)
		for p in table('phantom/phantomitem'):
			allp[p['MonsterId']].append(p)
		echoes = []
		for mid, items in sorted(allp.items()):
			p = items[0]
			echoes.append({'id': mid, 'names': n(p['MonsterName']), 'rarity': sorted({q['QualityId'] for q in items}),
				'class': p['Rarity'], 'PhantomType': p['PhantomType'], 'ParentMonsterId': p['ParentMonsterId'],
				'itemIds': sorted(q['ItemId'] for q in items), 'playable': mid in groups})
		used = defaultdict(int)
		for items in groups.values():
			for g in items[0]['FetterGroup']:
				used[g] += 1
		sonatas = [{'id': gid, 'names': n(g['FetterGroupName']), 'rarity': None, 'FetterType': g['FetterType'],
			'pieceCounts': sorted(kv['Key'] for kv in g['FetterMap']), 'playableEchoes': used[gid], 'playable': used[gid] > 0}
			for gid, g in sorted(fetter_groups.items())]
		return {'_about': 'Every resonator, weapon, echo and Sonata set the pinned client holds. "playable" applies the rules in pipeline/README.md; it does not say released.',
			'pin': fetch_data.pin(), 'resonators': roles, 'weapons': weapons, 'echoes': echoes, 'sonatas': sonatas}


def write_json(path, data):
	path.parent.mkdir(parents=True, exist_ok=True)
	path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf8')


def read_released():
	if not RELEASED.exists():
		return None
	try:
		data = json.loads(RELEASED.read_text(encoding='utf8') or '{}')
	except json.JSONDecodeError as e:
		print('records/released.json is not valid JSON:', e)
		return None
	if not any(data.get(k) for k in KINDS):
		return None
	return {k: {str(i): v for i, v in (data.get(k) or {}).items()} for k in KINDS}


def glossary(b, resonators, weapons, echoes, sonatas):
	"""The term explanations that the recorded texts link (<te href=N>), each with its name, its
	text (placeholders filled from Term/termconfig) and the records whose texts link it. Read
	after every entity record is built, so only texts that a record holds count."""
	owners = {f'resonator {r["ids"][0]}': ('resonators', r['slug']) for r in resonators}
	owners.update({f'weapon {w["id"]}': ('weapons', w['id']) for w in weapons})
	owners.update({f'echo {e["id"]}': ('echoes', e['id']) for e in echoes})
	owners.update({f'sonata {x["id"]}': ('sonatas', x['id']) for x in sonatas})
	used = defaultdict(lambda: defaultdict(list))
	for where, ids in list(b.gt.links.items()):
		entity = ' '.join(where.split(' ')[:2])
		if entity in owners and not where.endswith(' summary'):
			kind, key = owners[entity]
			for i in ids:
				if key not in used[i][kind]:
					used[i][kind].append(key)
	params = {t['Id']: t['Placeholder'] for t in table('Term/termconfig')}
	out = []
	for i in sorted(used):
		w = f'term {i}'
		try:
			name = b.gt.text(f'Term{i}_Title', None, w, required=False)
			text = b.gt.text(f'Term{i}_Desc', params.get(i), w, required=False)
		except TextError as e:
			b.errors.append(f'{e}; term left out')
			continue
		if name is None or text is None:
			b.errors.append(f'{w}: no name or text in every language; left out')
			continue
		out.append({'id': i, 'names': name, 'text': text, 'usedBy': {k: v for k, v in used[i].items()}})
	return out


def remove_entities():
	for p in (RECORDS / 'resonators').glob('*.json'):
		p.unlink()
	(RECORDS / 'glossary.json').unlink(missing_ok=True)
	for k in ('weapons', 'echoes', 'sonatas', 'echo-stats'):
		(RECORDS / f'{k}.json').unlink(missing_ok=True)


def main():
	b = Builder()
	fetter_groups = {g['Id']: g for g in table('phantom/phantomfettergroup')}
	b.load_resonator_tables()
	write_json(ROOT / 'cache' / 'candidates.json', b.candidates(fetter_groups))
	if '--candidates-only' in sys.argv:
		return 0
	released = read_released()
	if released is None:
		write_json(RECORDS / 'terms.json', b.terms())
		remove_entities()
		print('records/released.json is missing or lists no id: no entity record written (fail closed); cache/candidates.json and records/terms.json written')
		return 0
	try:
		resonators = []
		known = set()
		for forms in b.resonator_groups():
			known.update(str(f['Id']) for f in forms)
			listed = [f for f in forms if str(f['Id']) in released['resonators']]
			if listed:
				resonators.append(b.resonator(listed))
		weapons = b.weapons(released['weapons'])
		echoes = b.echoes(released['echoes'], released['sonatas'], fetter_groups)
		sonatas = b.sonatas(released['sonatas'], fetter_groups)
		echo_stats = b.echo_stats(released['echoes']) if echoes else None
	except (TextError, AssertionError, KeyError) as e:
		print('FAILED:', e)
		return 1
	unknown = {k: sorted(set(released[k]) - ids) for k, ids in (
		('resonators', known), ('weapons', {str(w['ItemId']) for w in table('weapon/weaponconf')}),
		('echoes', {str(m) for m in b.echo_groups()}), ('sonatas', {str(g) for g in fetter_groups}))}
	for k, ids in unknown.items():
		if ids:
			print(f'released.json lists {k} the client has no playable entry for: {ids}')
	slugs = [r['slug'] for r in resonators]
	dup = {s for s in slugs if slugs.count(s) > 1}
	if dup:
		print('FAILED: resonator slugs not unique:', dup)
		return 1
	remove_entities()
	write_json(RECORDS / 'terms.json', b.terms({t['id'] for r in resonators for t in r['tags']}))
	for r in resonators:
		write_json(RECORDS / 'resonators' / f'{r["slug"]}.json', r)
	for name, data in (('weapons', weapons), ('echoes', echoes), ('sonatas', sonatas)):
		if data:
			write_json(RECORDS / f'{name}.json', data)
	if echo_stats:
		write_json(RECORDS / 'echo-stats.json', echo_stats)
	terms_linked = glossary(b, resonators, weapons, echoes, sonatas)
	write_json(RECORDS / 'glossary.json', terms_linked)
	held = {t['id'] for t in terms_linked}
	for r in resonators:
		r['terms'] = [i for i in r['terms'] if i in held]
		r['profileTerms'] = [i for i in r['profileTerms'] if i in held]
		write_json(RECORDS / 'resonators' / f'{r["slug"]}.json', r)
	counts = {'resonators': len(resonators), 'weapons': len(weapons), 'echoes': len(echoes), 'sonatas': len(sonatas),
		'glossary': len(terms_linked)}
	print('written:', counts, '| text notes:', b.gt.notes)
	for e in b.errors + b.gt.partial:
		print('warning:', e)
	return 0


if __name__ == '__main__':
	sys.exit(main())
