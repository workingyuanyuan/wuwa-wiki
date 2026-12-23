"""The damage formula: records/damage.json from the pinned client, and the sections on it at the end of systems/combat.

  python3 -I pipeline/damage.py records   read the cached tables (fetch_data.py) and write records/damage.json

`build_pages.py` calls `sections(lang, base)` for the text. The record holds what the client's tables give:
the growth of an enemy's DEF by level (`property/monsterpropertygrowth`, CurveId 0), the base DEF and the
RES to the seven kinds of damage of the enemies' rows (`property/baseproperty`, rows with the RES columns in
use), and that no hit of a Resonator has a random range (`damage/damage`, FluctuationLower and
FluctuationUpper). The tables hold no formula: the zones, the DEF formula and the RES bands rest on the
players' texts in SOURCES (SOURCES.md, "The damage formula"). Every number of the example is computed here; the measured
hits are compared with the formula each time the page is written, and a hit that no longer agrees stops it.
"""
import collections
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_data  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REC = ROOT / 'records' / 'damage.json'
RES_COLUMNS = ['DamageResistancePhys'] + [f'DamageResistanceElement{i}' for i in range(1, 7)]


def build_records():
	table = lambda p: json.loads((fetch_data.path_of('BinData') / (p + '.json')).read_text(encoding='utf8'))
	growth = [r for r in table('property/monsterpropertygrowth') if r['CurveId'] == 0]
	step = {r['DefRatio'] - 10000 - 100 * (r['Level'] - 1) for r in growth}
	if step != {0}:
		raise SystemExit('damage.py: the DEF of an enemy no longer grows by 1% of its base per level')
	# An enemy's row: a base DEF of an enemy (800 and, since 4.0, 1600 or 0) with RES to every kind of damage.
	rows = [r for r in table('property/baseproperty') if r['Def'] in (0, 800, 1600) and all(r[c] for c in RES_COLUMNS)]
	res = collections.Counter()
	for r in rows:
		general, n = collections.Counter(r[c] for c in RES_COLUMNS).most_common(1)[0]
		raised = sorted({r[c] for c in RES_COLUMNS} - {general})
		if n >= 5 and len(raised) <= 1:
			res[(general // 100, raised[0] // 100 if raised else None)] += 1
	hits = [r for r in table('damage/damage') if len(str(r['Id'])) >= 9 and 1000 <= int(str(r['Id'])[:4]) < 2000]
	ranged = [r['Id'] for r in hits if r['FluctuationLower'] != [10000] or r['FluctuationUpper'] != [10000]]
	if ranged:
		raise SystemExit(f'damage.py: hits of Resonators with a random range: {ranged}')
	record = {
		'pin': json.loads((ROOT / 'records' / 'pins.json').read_text(encoding='utf8'))['arikatsu']['commit'],
		'enemyDef': {'growthPerLevelPercentOfBase': 1, 'levels': [min(r['Level'] for r in growth), max(r['Level'] for r in growth)],
			'baseRows': {str(k): v for k, v in sorted(collections.Counter(r['Def'] for r in rows).items())}},
		'enemyRes': [{'general': g, 'raised': h, 'rows': n} for (g, h), n in res.most_common(8)],
		'resonatorHits': {'rows': len(hits), 'withRandomRange': 0},
	}
	REC.write_text(json.dumps(record, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
	print(json.dumps(record))


# ---------------------------------------------------------------- the example and the tables

CLIENT, TEST, ZONES, MEASURED, CRIT = '[^client]', '[^test]', '[^zones]', '[^measured]', '[^crit]'
NOTES = {
	'client': ('명조 데미지 계산식, taken from the game client (arca.live, 캐로다, 2024-06-09)', 'https://arca.live/b/wutheringwaves/108274181'),
	'test': ('중국 테스트 기반 데미지 공식, from Chinese tests of the second closed beta (arca.live, Silmupuu, 2024-05-14)', 'https://arca.live/b/wutheringwaves/106048841'),
	'zones': ('鸣潮伤害计算 (Bilibili, 四川干部网络学院, 2024-08-07)', 'https://www.bilibili.com/opus/962594792024309830'),
	'measured': ('伤害公式计算和声骸词条优先级选择, hits measured in the game (GameKee, 小鹿搬笔, 2024-06-06)', 'https://www.gamekee.com/mc/624204.html'),
	'crit': ('关于鸣潮的爆伤，实测有发现, a hit with and without a critical hit (TapTap, 炖土豆, 2024-06-02)', 'https://www.taptap.cn/moment/546243692617271469'),
}


def sources(commit, version):
	base = f'https://github.com/Arikatsu/WutheringWaves_Data/blob/{commit}/BinData'
	return [
		{'title': f"Arikatsu/WutheringWaves_Data, enemies' growth by level (property/monsterpropertygrowth), client {version}", 'url': f'{base}/property/monsterpropertygrowth.json'},
		{'title': f'Arikatsu/WutheringWaves_Data, base DEF and RES (property/baseproperty), client {version}', 'url': f'{base}/property/baseproperty.json'},
		{'title': f'Arikatsu/WutheringWaves_Data, the stat and random range of each hit (damage/damage), client {version}', 'url': f'{base}/damage/damage.json'},
	] + [{'title': t, 'url': u} for t, u in NOTES.values()]


def def_zone(attacker, enemy, base=800, ignore=0.0):
	k = 800 + 8 * attacker
	return k / (k + base * (1 + (enemy - 1) / 100) * (1 - ignore))


def res_zone(res):
	return 1 - res / 2 if res <= 0 else 1 - res if res < 0.8 else 1 / (1 + 5 * res)


def num(x, digits=2):
	s = f'{x:,.{digits}f}'
	return s.rstrip('0').rstrip('.') if '.' in s else s


def pct(x):
	return f'{x * 100:.1f}%'


ATK = (437 + 587) * 2 + 350
HIT = 1.0636 * ATK
DEF90 = def_zone(90, 90)
PLAIN = HIT * 1.8 * 1.15 * DEF90 * 0.9
# Jianxin's hits in the game (NOTES, measured): enemy level, Aero RES, damage shown.
MHIT = 1467 * 0.3494 * 1.58
MEASURED_HITS = [(51, .1, 377), (52, .1, 375), (53, .1, 374), (54, .1, 373), (55, .1, 372), (56, .1, 371), (52, .4, 250), (54, .4, 249)]
MEASURED_ROWS = []
for _level, _res, _shown in MEASURED_HITS:
	_damage = MHIT * def_zone(60, _level) * res_zone(_res)
	if math.ceil(_damage) != _shown:
		raise SystemExit(f'damage.py: the formula gives {_damage:.2f} for a measured hit of {_shown}')
	MEASURED_ROWS.append([str(_level), f'{_res * 100:.0f}%', f'{def_zone(60, _level):.4f}', f'{_damage:.2f}', str(_shown)])
FILL = {
	'atk': num(ATK), 'hit': num(HIT), 'def': f'{DEF90:.6f}', 'plain': num(PLAIN), 'crit': num(PLAIN * 2), 'mean': num(PLAIN * 1.6),
	'mhit': num(MHIT), 'ignok': pct(def_zone(90, 90, ignore=0.2)), 'ign': pct(DEF90 / 0.8),
	'c': CLIENT, 't': TEST, 'z': ZONES, 'm': MEASURED, 'k': CRIT,
}
# A row of the DEF table: enemy level, then the zone for base DEF 800, 800 with 20% ignored, 1600.
DEF_ROWS = [[str(e), pct(def_zone(90, e)), pct(def_zone(90, e, ignore=0.2)), pct(def_zone(90, e, 1600))] for e in (80, 90, 100, 120)]
RES_ROWS = [('neg', (-0.1, -0.2)), ('mid', (0.1, 0.2, 0.4, 0.6)), ('high', (0.8, 1.0))]


def table(header, rows):
	return '\n'.join(['| ' + ' | '.join(header) + ' |', '|' + ' --- |' * len(header)] + ['| ' + ' | '.join(r) + ' |' for r in rows])


def sections(lang):
	from damage_text import TEXT
	x = TEXT[lang]
	f = lambda s: s.format(**FILL)
	colon, joint = x['colon'], x['joint']
	examples = lambda values: joint.join(f'{num(v * 100)}%{colon}{num(res_zone(v), 3)}'.replace('-', '−') for v in values)
	parts = [f"## {x['title']}", f(x['formula']), f(x['rules']), f(x['labels']),
		table(x['zoneHead'], [[f(c) for c in r] for r in x['zones']]),
		'\n'.join('- ' + f(s) for s in x['notes']),
		f"### {x['defTitle']}", f(x['def']), table(x['defHead'], DEF_ROWS), f(x['defAfter']),
		f"### {x['resTitle']}", f(x['res']),
		table(x['resHead'], [[x['resBand'][k][0], x['resBand'][k][1], examples(v)] for k, v in RES_ROWS]), f(x['resAfter']),
		f"### {x['testTitle']}", f(x['test']), table(x['testHead'], MEASURED_ROWS), f(x['testAfter']),
		f"### {x['exTitle']}", f(x['ex']), table(x['exHead'], [[f(c) for c in r] for r in x['exRows']]),
		'\n'.join(f'[^{k}]: [{t}]({u})' for k, (t, u) in NOTES.items())]
	return '\n\n'.join(parts)


if __name__ == '__main__':
	if sys.argv[1:] != ['records']:
		raise SystemExit(__doc__)
	build_records()
