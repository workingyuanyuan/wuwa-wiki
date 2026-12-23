"""Fetch the client tables and text maps the records are built from, at the pinned commit.

Source: github.com/Arikatsu/WutheringWaves_Data, the datamined tables (BinData/) and
text maps (Textmaps/<lang>/) of the global release client. The commit is the one in
records/pins.json (key "arikatsu"). Files go to cache/arikatsu/<commit>/<path>, which is
not committed; the repository has no licence, so records restate facts and the game's
text, never the files.

  python3 -I pipeline/fetch_data.py          fetch the files that are not cached yet
  python3 -I pipeline/fetch_data.py --list   print the paths, fetch nothing
Exit 0 on success, 2 when a file could not be fetched.
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PINS = ROOT / 'records' / 'pins.json'
CACHE = ROOT / 'cache' / 'arikatsu'
REPO = 'Arikatsu/WutheringWaves_Data'

# Client language folder -> site language.
LANGS = {'en': 'en', 'zh-Hant': 'zh-tw', 'zh-Hans': 'zh-cn', 'ja': 'ja', 'ko': 'ko'}

TABLES = [
	# resonators
	'role/roleinfo', 'role/roletag', 'role_level/rolebreach', 'element_info/elementinfo',
	'property/baseproperty', 'property/rolepropertygrowth', 'property/propertyindex',
	'skill/skill', 'skill/skilllevel', 'skill/skilldescription', 'skill/skilltype',
	'skillTree/skilltree', 'resonate_chain/resonantchain',
	'favor/favorroleinfo', 'favor/favorstory', 'favor/favorgoods', 'favor/favorword',
	# weapons
	'weapon/weaponconf', 'weapon/weaponbreach', 'weapon/weaponreson', 'property/weaponpropertygrowth',
	# echoes and Sonata sets
	'phantom/phantomitem', 'phantom/phantomskill', 'phantom/phantomrarity',
	'phantom/phantomfetter', 'phantom/phantomfettergroup',
	# echo main stats (the list an echo's MainProp.RandGroupId names, the stats and the growth by
	# level), and each quality's level cap and substat slots (build_records.py, echo_stats)
	'phantom/phantommainproperty', 'phantom/phantommainpropitem', 'phantom/phantomgrowth', 'phantom/phantomquality',
	# item names (materials), the groups the inventory sorts them into, and how each is obtained
	'item/iteminfo', 'item/itemshowtype', 'accesspath/accesspath',
	# enemies: the Data Bank's list (class, sort, variant flag, the echo it links) and each enemy's
	# name and attributes (build_lookup.py)
	'handbook/monsterhandbook', 'monster_Info/monsterinfo',
	# the parameters of the term explanations that game texts link (<te href=N>)
	'Term/termconfig',
	# the main story: the quest tree, its quests, the story review's order of each quest, the
	# dialogue flows, speakers and cutscene captions (build_story.py)
	'QuestTree/questtreechapter', 'QuestTree/questtreenode', 'QuestData/questdata', 'QuestNodeData/questnodedata',
	'PlotHandBook/plothandbookconfig', 'flow/flow', 'flowState/flowstate', 'speaker/speaker', 'cgVedio/videocaption', 'cgVedio/videodata',
	# the quest types (a quest's Type): their names, as the quest menu shows them, title the story
	# sections beyond the main story (build_story.py)
	'questtype/questtype',
	# the default keys, the settings screen's list of them, and the cooldown of switching (controls.py)
	'input_settings/actionmapping', 'input_settings/axismapping', 'input_settings/combinationaction', 'menu/keysetting', 'common_param/commonparam',
	# the damage formula: the growth of an enemy's stats by level, and each hit's stat and random range (damage.py)
	'property/monsterpropertygrowth', 'damage/damage',
]
# multi_text_1sthalf holds the text of entries that multi_text marks RedirectDbIndex 1.
TEXTMAPS = ['multi_text/MultiText', 'multi_text_1sthalf/MultiText']


def files():
	out = [f'BinData/{t}.json' for t in TABLES]
	for lang in LANGS:
		out += [f'Textmaps/{lang}/{t}.json' for t in TEXTMAPS]
	return out


def pin():
	return json.loads(PINS.read_text(encoding='utf8'))['arikatsu']


def path_of(rel, commit=None):
	return CACHE / (commit or pin()['commit']) / rel


def main():
	commit = pin()['commit']
	if '--list' in sys.argv:
		print('\n'.join(files()))
		return 0
	failed = 0
	for rel in files():
		dest = path_of(rel, commit)
		if dest.exists() and dest.stat().st_size > 0:
			continue
		dest.parent.mkdir(parents=True, exist_ok=True)
		url = f'https://raw.githubusercontent.com/{REPO}/{commit}/{rel}'
		for attempt in range(3):
			try:
				with urllib.request.urlopen(url, timeout=300) as r:
					data = r.read()
				json.loads(data)  # a truncated download is not kept
				tmp = dest.with_suffix('.part')
				tmp.write_bytes(data)
				tmp.replace(dest)
				print('fetched', rel, len(data))
				break
			except Exception as e:  # noqa: BLE001
				if attempt == 2:
					print('FAILED', rel, e, file=sys.stderr)
					failed += 1
				else:
					time.sleep(5)
	return 2 if failed else 0


if __name__ == '__main__':
	sys.exit(main())
