"""The default keys: records/controls.json from the pinned client, and systems/controls in five languages.

  python3 -I pipeline/controls.py records   read the cached tables (fetch_data.py) and write records/controls.json
  python3 -I pipeline/controls.py pages     write src/content/docs/<lang>/systems/controls.md from that record and the text below

`menu/keysetting` is the list of the settings screen: each row's name (a text key), the action it sets, the
device (`InputControllerType` 1 keyboard and mouse, 2 controller, 0 both) and `IsLock`, a key that cannot be
changed (at the launch commit the locked rows are the ones players saw with a lock). The keys of an action are
in `input_settings/actionmapping` (`PcKeys`, `FrancePcKeys`, `ThaiPcKeys`, `GamepadKeys`), those of a
direction in `input_settings/axismapping`, and a controller's two-button keys in
`input_settings/combinationaction`. No key in the page's text is typed by hand: `pc()` and `pad()` write it
from the record. Change the page here, then run build_community.py, whose guide pages open with the same keys.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_data  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / 'src' / 'content' / 'docs'
REC = ROOT / 'records' / 'controls.json'
LANGS = ('en', 'zh-tw', 'zh-cn', 'ja', 'ko')
PRE = {'en': '', 'zh-tw': 'zh-tw/', 'zh-cn': 'zh-cn/', 'ja': 'ja/', 'ko': 'ko/'}
VERIFIED = '2026-12-23'

# our name -> the row of menu/keysetting for the keyboard, the one for a controller (0: none), and
# for a direction the axis and the sign of its value.
ROWS = {
	'forward': (1, 0, 'MoveForward', 1), 'backward': (2, 0, 'MoveForward', -1), 'left': (3, 0, 'MoveRight', -1), 'right': (4, 0, 'MoveRight', 1),
	'move': (0, 110), 'walk': (5, 0), 'attack': (6, 120), 'dodge': (9, 122), 'skill': (11, 124), 'liberation': (12, 126), 'utility': (13, 130),
	'wheel': (14, 146), 'echo': (15, 132), 'aim': (16, 134), 'jump': (17, 123), 'drop': (18, 152), 'interact': (19, 127),
	'one': (21, 148), 'two': (22, 149), 'three': (23, 150), 'four': (24, 151), 'track': (25, 156), 'quit': (26, 0), 'modifier': (0, 128), 'camera': (0, 118),
	'terminal': (204, 204), 'quick': (198, 0), 'mail': (200, 0), 'map': (201, 0), 'quests': (203, 0), 'team': (205, 0), 'backpack': (206, 0), 'resonator': (207, 0),
	'utilities': (208, 0), 'tutorial': (209, 0), 'cursor': (210, 0), 'chat': (211, 217), 'events': (212, 0), 'guidebook': (213, 0), 'convene': (214, 0),
	'podcast': (215, 0), 'coop': (216, 0), 'wavesline': (218, 0),
	'accelerate': (341, 401, 'MotorMoveForward', 1), 'brake': (342, 402, 'MotorMoveForward', -1), 'bikeLeft': (343, 0, 'MotorMoveRight', -1), 'bikeRight': (344, 0, 'MotorMoveRight', 1),
	'steer': (0, 404), 'drift': (345, 405), 'bounce': (346, 406), 'bounce2': (347, 0), 'boost': (348, 407), 'dismount': (352, 410), 'wheelie': (353, 0), 'pov': (354, 411), 'bikeUtility': (351, 409),
}
# Actions the settings screen has no row for, by the name the client gives them.
EXTRA = {'lock': '锁定目标', 'wheelPage': '轮盘切换', 'zoomIn': 'ZoomIn', 'zoomOut': 'ZoomOut'}


def build_records():
	root = fetch_data.path_of('BinData')
	table = lambda p: json.loads((root / (p + '.json')).read_text(encoding='utf8'))
	settings = {r['Id']: r for r in table('menu/keysetting')}
	actions = {r['ActionName']: r for r in table('input_settings/actionmapping')}
	axes = {r['AxisName']: r for r in table('input_settings/axismapping')}
	combos = {}
	for r in table('input_settings/combinationaction'):
		combos.setdefault(r['ActionName'], []).extend(f"{k['Key']}+{k['Value']}" for k in r['GamepadKeys'])
	params = {r['KeyName']: r for r in table('common_param/commonparam')}
	texts = {}
	for folder, lang in fetch_data.LANGS.items():
		texts[lang] = {}
		for t in fetch_data.TEXTMAPS:
			for r in json.loads((fetch_data.path_of('Textmaps') / folder / (t + '.json')).read_text(encoding='utf8')):
				texts[lang].setdefault(r['Id'], r['Content'])

	def names(key):
		return {lang: re.sub(r'<[^>]+>', '', texts[lang][key]) for lang in LANGS}

	def keys(row, action, sign):
		out = {}
		if sign:
			a = axes[action]
			for name, col in (('pc', 'PcKeys'), ('french', 'FrancePcKeys'), ('thai', 'ThaiPcKeys'), ('pad', 'GamepadKeys')):
				out[name] = [k['Key'] for k in a[col] if k['Value'] * sign > 0]
		elif action in actions:
			a = actions[action]
			for name, col in (('pc', 'PcKeys'), ('french', 'FrancePcKeys'), ('thai', 'ThaiPcKeys'), ('pad', 'GamepadKeys')):
				out[name] = [k for k in a[col] if k]
		else:
			out = {'pc': [], 'french': [], 'thai': [], 'pad': []}
		if not sign:
			out['pad'] += combos.get(action, [])
		for name in ('french', 'thai'):  # only where the layout has another key
			if out[name] == out['pc']:
				del out[name]
		return out

	rows = {}
	for name, spec in ROWS.items():
		pc, pad = (settings[i] if i else None for i in spec[:2])
		main = pc or pad
		rec = {'names': names(main['Name']), 'action': main['ActionOrAxisName'], **keys(name, main['ActionOrAxisName'], spec[3] if len(spec) > 2 else 0)}
		if pad and pc and pad['ActionOrAxisName'] != pc['ActionOrAxisName']:
			raise SystemExit(f'{name}: the keyboard and controller rows set two actions')
		if pc:
			rec['pcFixed'] = pc['IsLock']
		if pad:
			rec['padFixed'] = pad['IsLock']
		rows[name] = rec
	for name, action in EXTRA.items():
		rows[name] = {'action': action, **keys(name, action, 0)}
	terms = {k: names(v) for k, v in {
		'settings': 'FunctionMenu_20003_FunctionName', 'controlsTab': 'MainType_3_MainName', 'combatKeys': 'KeyType_1_Name', 'shortcuts': 'KeyType_4_Name',
		'lockMode': 'LockEnemyModeTitle', 'reset': 'PrefabTextItem_KeyConfigChangeDefault_Text', 'motorbike': 'MotorFunctionName'}.items()}
	out = {'_about': 'The default keys (pipeline/controls.py): each row of the settings screen the controls page shows, with its name, its keys as the client names them, and whether it is fixed. A pad key with + is a button held and another pressed.',
		'switchCooldownSeconds': params['change_role_cooldown']['Value'], 'terms': terms, 'rows': rows}
	REC.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
	print('records/controls.json:', len(rows), 'rows')


# ---- key names

PC = {
	'en': {'LeftMouseButton': 'Left click', 'RightMouseButton': 'Right click', 'MiddleMouseButton': 'Middle click', 'LeftShift': 'Left Shift', 'LeftControl': 'Left Ctrl', 'LeftAlt': 'Left Alt', 'SpaceBar': 'Space', 'CapsLock': 'Caps Lock'},
	'zh-tw': {'LeftMouseButton': '滑鼠左鍵', 'RightMouseButton': '滑鼠右鍵', 'MiddleMouseButton': '滑鼠中鍵', 'LeftShift': '左 Shift', 'LeftControl': '左 Ctrl', 'LeftAlt': '左 Alt', 'SpaceBar': '空白鍵', 'CapsLock': 'Caps Lock'},
	'zh-cn': {'LeftMouseButton': '鼠标左键', 'RightMouseButton': '鼠标右键', 'MiddleMouseButton': '鼠标中键', 'LeftShift': '左 Shift', 'LeftControl': '左 Ctrl', 'LeftAlt': '左 Alt', 'SpaceBar': '空格键', 'CapsLock': 'Caps Lock'},
	'ja': {'LeftMouseButton': '左クリック', 'RightMouseButton': '右クリック', 'MiddleMouseButton': 'ホイールクリック', 'LeftShift': '左Shift', 'LeftControl': '左Ctrl', 'LeftAlt': '左Alt', 'SpaceBar': 'スペースキー', 'CapsLock': 'Caps Lock'},
	'ko': {'LeftMouseButton': '마우스 좌클릭', 'RightMouseButton': '마우스 우클릭', 'MiddleMouseButton': '마우스 휠 클릭', 'LeftShift': '왼쪽 Shift', 'LeftControl': '왼쪽 Ctrl', 'LeftAlt': '왼쪽 Alt', 'SpaceBar': '스페이스 바', 'CapsLock': 'Caps Lock'},
}
PC_ALL = {'One': '1', 'Two': '2', 'Three': '3', 'Four': '4', 'Escape': 'Esc', 'Ampersand': '`&`', 'E_AccentAigu': '`é`', 'Quote': '`"`', 'Apostrophe': "`'`", 'Slash': '`/`', 'Hyphen': '`-`', 'Comma': '`,`'}
PAD = {  # Unreal's button names -> PlayStation, Xbox
	'FaceButton_Bottom': ('✕', 'A'), 'FaceButton_Right': ('○', 'B'), 'FaceButton_Left': ('□', 'X'), 'FaceButton_Top': ('△', 'Y'),
	'LeftShoulder': ('L1', 'LB'), 'RightShoulder': ('R1', 'RB'), 'LeftTrigger': ('L2', 'LT'), 'RightTrigger': ('R2', 'RT'),
	'LeftTriggerAxis': ('L2', 'LT'), 'RightTriggerAxis': ('R2', 'RT'), 'LeftThumbstick': ('L3', 'LS'), 'RightThumbstick': ('R3', 'RS'), 'Special_Right': ('OPTIONS', 'menu'),
	'Special_Left': ('touch', 'view'), 'DPad_Up': ('up', 'up'), 'DPad_Down': ('down', 'down'), 'DPad_Left': ('left', 'left'), 'DPad_Right': ('right', 'right'),
}
PAD_WORDS = {
	'en': {'LS': 'Left stick button', 'RS': 'Right stick button', 'menu': 'Menu button', 'view': 'View button', 'touch': 'Touch pad', 'up': 'D-pad up', 'down': 'D-pad down', 'left': 'D-pad left', 'right': 'D-pad right'},
	'zh-tw': {'LS': '左搖桿按鍵', 'RS': '右搖桿按鍵', 'menu': '選單鍵', 'view': '檢視鍵', 'touch': '觸控板', 'up': '方向鍵上', 'down': '方向鍵下', 'left': '方向鍵左', 'right': '方向鍵右'},
	'zh-cn': {'LS': '左摇杆按键', 'RS': '右摇杆按键', 'menu': '菜单键', 'view': '视图键', 'touch': '触摸板', 'up': '方向键上', 'down': '方向键下', 'left': '方向键左', 'right': '方向键右'},
	'ja': {'LS': '左スティックボタン', 'RS': '右スティックボタン', 'menu': 'メニューボタン', 'view': 'ビューボタン', 'touch': 'タッチパッド', 'up': '方向キー上', 'down': '方向キー下', 'left': '方向キー左', 'right': '方向キー右'},
	'ko': {'LS': '왼쪽 스틱 버튼', 'RS': '오른쪽 스틱 버튼', 'menu': '메뉴 버튼', 'view': '보기 버튼', 'touch': '터치패드', 'up': '방향키 위', 'down': '방향키 아래', 'left': '방향키 왼쪽', 'right': '방향키 오른쪽'},
}
OR = {'en': ' or ', 'zh-tw': '或', 'zh-cn': '或', 'ja': 'または', 'ko': ' 또는 '}
SEP = {'en': ', ', 'zh-tw': '、', 'zh-cn': '、', 'ja': '、', 'ko': ', '}
HOLD = {'en': 'Hold {k}', 'zh-tw': '按住{k}', 'zh-cn': '按住{k}', 'ja': '{k}長押し', 'ko': '{k} 길게 누르기'}


def lower(k, lang):
	"""A key's name inside an English phrase ("Hold left click")."""
	return k[0].lower() + k[1:] if lang == 'en' and re.match(r'(Left|Right|Middle) click|(Left|Right) stick|Touch|Menu|View', k) else k


def hold(k, lang):
	k = lower(k, lang)
	return HOLD[lang].format(k=(' ' + k) if lang in ('zh-tw', 'zh-cn') and re.match(r'[A-Za-z0-9□△○✕]', k) else k)


class Keys:
	def __init__(self, lang):
		self.rec, self.lang = json.loads(REC.read_text(encoding='utf8')), lang

	def one(self, k):
		return PC[self.lang].get(k) or PC_ALL.get(k, k)

	def pc(self, *rows, layout='pc'):
		"""The keys of a row; of several rows, their keys in a list."""
		got = []
		for r in rows:
			row = self.rec['rows'][r]
			k = [self.one(x) for x in row.get(layout, row['pc'])]
			got.append(k[0] + ''.join(OR[self.lang] + lower(x, self.lang) for x in k[1:]))
		return SEP[self.lang].join(got)

	def pad(self, i, *rows):
		"""The button of a row on PlayStation (i 0) or Xbox (i 1)."""
		got = []
		for r in rows:
			b = [x for x in self.rec['rows'][r]['pad'] if 'GenericUSB' not in x]
			if not b:
				raise SystemExit(f'{r}: no controller button')
			parts = [PAD[x.replace('Gamepad_', '')][i] for x in b[0].split('+')]
			words = [PAD_WORDS[self.lang].get(x, x) for x in parts]
			got.append(' + '.join([words[0]] + [lower(w, self.lang) for w in words[1:]]))
		return SEP[self.lang].join(got)

	def name(self, row):
		return self.rec['rows'][row]['names'][self.lang]

	def fixed(self, row):
		return self.rec['rows'][row]['pcFixed']


def table(head, rows):
	for r in rows:
		assert len(r) == len(head), (head, r)
	return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + ' --- |' * len(head)] + ['| ' + ' | '.join(r) + ' |' for r in rows])


AND = {'en': ' and ', 'zh-tw': '與', 'zh-cn': '与', 'ja': 'と', 'ko': '와 '}


def res_links(slugs, lang, last=None):
	out = []
	for s in slugs:
		names = json.loads((ROOT / 'records' / 'resonators' / f'{s}.json').read_text(encoding='utf8'))['names']
		out.append(f'[{names[lang]}](/{PRE[lang]}resonators/{s}/)')
	return (last or SEP[lang]).join(out)


from controls_text import INPUTS, SOURCES, TEXT, body  # noqa: E402  (the page's text in five languages)


def sources():
	"""[(title, url)] of the page's sources, the client's files at the pinned commit."""
	pin = fetch_data.pin()
	return [(s['title'].format(version=f"{pin['game_version']} ({pin['res_version']})"), s['url'].format(commit=pin['commit'])) for s in SOURCES]


def pages():
	titles = [TEXT[lang]['title'] for lang in LANGS]
	names = list(dict.fromkeys(titles + [a for lang in LANGS for a in TEXT[lang]['aliases']]))
	q = lambda x: json.dumps(x, ensure_ascii=False)
	pin = fetch_data.pin()
	for lang in LANGS:
		t, k = TEXT[lang], Keys(lang)
		srcs = sources()
		fm = ['---', f"title: {q(t['title'])}", f"description: {q(t['description'])}", f"appliesTo: {q(t['appliesTo'].format(v=pin['game_version'], r=pin['res_version']))}",
			f"caveat: {q(t['caveat'])}", f'lastVerified: {VERIFIED}', 'aliases:', *[f'  - {q(a)}' for a in names if a != t['title']], 'sources:']
		for title, url in srcs:
			fm += [f'  - title: {q(title)}', f'    url: {url}']
		inputs = {name: res_links(slugs, lang, AND[lang] if name == 'noEnergy' else None) for name, slugs in INPUTS.items()}
		out = DOCS / PRE[lang] / 'systems' / 'controls.md'
		out.write_text('\n'.join(fm + ['---', '']) + '\n' + body(t, k, inputs, lang, table, hold, lower, dict((u, ti) for ti, u in srcs)).strip() + '\n', encoding='utf8')
		print('wrote', out.relative_to(ROOT))


if __name__ == '__main__':
	cmd = sys.argv[1:]
	if cmd == ['records']:
		build_records()
	elif cmd == ['pages']:
		pages()
	else:
		raise SystemExit(__doc__)
