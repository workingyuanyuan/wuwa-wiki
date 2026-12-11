"""The game's text in five languages, as the game shows it.

Reads the text maps of the pinned client in cache/arikatsu/<commit>/Textmaps/<lang>/
(see fetch_data.py) and turns a text key plus its parameters into the text a player
reads, in each language's own edition. Nothing is translated or reworded here; this
module only fills placeholders and removes the game's markup. build_records.py and
check_records.py import it.

Text maps: Textmaps/<lang>/multi_text/MultiText.json is a list of {Id, Content,
RedirectDbIndex}. An entry with RedirectDbIndex 1 holds a placeholder; its text is in
multi_text_1sthalf/MultiText.json under the same Id.

What a text value becomes (decided per markup; README.md repeats it):
  {0} {1} ...         filled with the parameter of that index, exactly as the client
                      gives it ("15%", "8", "22.50%*2"). A stray space inside the braces
                      ("{0 }") is read as the same placeholder.
  <color=X>..</color> presentation: tag dropped, text kept.
  <size=N>..</size>   presentation (a heading drawn larger, or a spacer line): tag
                      dropped, text kept; a spacer leaves an empty line.
  <i> <b> <u> <word>  presentation (<word>: keep the words on one line): tag dropped, text kept.
  <te href=N>..</te>  a link to a term's explanation: tag dropped, the term kept; the
                      term id is noted in self.links under the text's `where`.
  <ano=A>B</ano>      an annotation A drawn above B (furigana in Japanese, a second
                      reading elsewhere): B kept, A dropped, as ruby base text is kept.
  <s>B</s>            strikethrough carries meaning (an affiliation the character left):
                      written as Markdown ~~B~~, the one markup kept.
  <SapTag=X>V</SapTag> marks the number V that {Cus:Sap,S=a P=b SapTag=X} agrees with:
                      the tag is dropped and the plural word chosen (a when V is 1, else b).
  {Cus:Ipt,Touch=a PC=b Gamepad=c}   the verb for the input device: the PC form b.
  {Male=a;Female=b}   and, in Chinese, {TA} (他/她): the Rover's gender. A text that has
                      either is recorded twice, {"male": {...}, "female": {...}}.
  {PlayerName}        the name the player chose: the game's own name for the player
                      character in that language (Rover / 漂泊者 / 방랑자), text key
                      OccupationConfig_漂泊者_Name.
  {Cus:Var,VarType=Global Key=K}  a value the player set earlier (a team name picked
                      from a choice): with the values the caller registered in self.vars[K]
                      (five-language texts), the text is recorded once per value,
                      {"forms": [{"when": value, "text": {...}}]}; without them, an error.
  {q_count}           in a quest objective, the count of parts done so far, which the
                      game fills in as the player goes ("Cover up signs of struggle
                      ({q_count}/2)"): written as 0, as the objective reads when it is
                      given. Its partner {q_countMax} is not read (an error).
A key whose text in a language is the client's error stub ("... contact Customer
Service", 存在異常..., エラーが発生しました..., 오류 발생...) or empty counts as absent.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_data  # noqa: E402

# Site language -> client language folder.
LANGS = {'en': 'en', 'zh-tw': 'zh-Hant', 'zh-cn': 'zh-Hans', 'ja': 'ja', 'ko': 'ko'}
PLAYER_NAME_KEY = 'OccupationConfig_漂泊者_Name'
TA = {'male': '他', 'female': '她'}

STUB = re.compile(r'Customer Service|官方客服|サポートにお問い合わせ|고객센터로 연락')
GENDER = re.compile(r'\{Male=([^;{}]*);Female=([^{}]*)\}')
NUM = re.compile(r'\{ ?(\d+) ?\}')
SAPTAG = re.compile(r'<SapTag=(\w+)>(.*?)</SapTag>', re.S)
SAP = re.compile(r'\{Cus:Sap,S=(.*?) P=(.*?) SapTag=(\w+)\}')
IPT = re.compile(r'\{Cus:Ipt,Touch=(.*?) PC=(.*?) Gamepad=(.*?)\}')
VAR = re.compile(r'\{Cus:Var,VarType=Global Key=(\w+)\}')
QCOUNT = '{q_count}'
ANO = re.compile(r'<ano=[^>]*>(.*?)</ano>', re.S)
STRIKE = re.compile(r'<s>(.*?)</s>', re.S)
TERM = re.compile(r'<te href=(\d+)>')
DROP = re.compile(r'</?(?:color|size|te|i|b|u|word)(?:[= ][^<>]*)?>')
# What may not remain in a record: any of the game's tags, any brace placeholder.
LEFT = re.compile(r'</?[A-Za-z][A-Za-z0-9]*(?:[= ][^<>]*)?>|[{}]')  # any tag, not only those read above


class TextError(Exception):
	pass


class GameText:
	def __init__(self, commit=None):
		base = fetch_data.CACHE / (commit or fetch_data.pin()['commit']) / 'Textmaps'
		self.maps = {}
		for lang, folder in LANGS.items():
			main = json.loads((base / folder / 'multi_text' / 'MultiText.json').read_text(encoding='utf8'))
			first = json.loads((base / folder / 'multi_text_1sthalf' / 'MultiText.json').read_text(encoding='utf8'))
			first = {e['Id']: e['Content'] for e in first}
			m = {}
			for e in main:
				m[e['Id']] = first.get(e['Id'], e['Content']) if e.get('RedirectDbIndex') == 1 else e['Content']
			self.maps[lang] = m
		self.player = {lang: self.maps[lang][PLAYER_NAME_KEY] for lang in LANGS}
		self.notes = {'ano': 0, 'strike': 0, 'playerName': 0, 'gender': 0, 'var': 0, 'qCount': 0}
		self.partial = []  # optional texts some language lacks, left out
		self.vars = {}  # K of {Cus:Var,...Key=K} -> the five-language values the player can set
		self.links = {}  # `where` of a text -> ids of the terms it links, in the order they appear

	def raw(self, key, lang):
		"""The client's string for a key in one language, or None when absent or a stub."""
		if not key:
			return None
		v = self.maps[lang].get(key)
		if v is None or not v.strip() or STUB.search(v):
			return None
		return v

	def has(self, key):
		return all(self.raw(key, lang) is not None for lang in LANGS)

	def _render(self, s, params, lang, gender, where):
		s = s.replace('\r\n', '\n')
		if '{PlayerName}' in s:
			self.notes['playerName'] += 1
			s = s.replace('{PlayerName}', self.player[lang])
		s = GENDER.sub(lambda m: m.group(1) if gender == 'male' else m.group(2), s)
		s = s.replace('{TA}', TA[gender])

		def num(m):
			i = int(m.group(1))
			if params is None or i >= len(params) or params[i] is None:
				raise TextError(f'{where} [{lang}]: placeholder {m.group(0)} has no parameter ({params})')
			return str(params[i])
		s = NUM.sub(num, s)
		tagged = {m.group(1): m.group(2) for m in SAPTAG.finditer(s)}

		def sap(m):
			v = tagged.get(m.group(3))
			if v is None:
				raise TextError(f'{where} [{lang}]: {m.group(0)} has no SapTag value')
			plain = re.sub(r'<[^<>]*>', '', v).strip()
			try:
				one = float(plain.rstrip('%')) == 1
			except ValueError:
				raise TextError(f'{where} [{lang}]: SapTag value {v!r} is not a number')
			return m.group(1) if one else m.group(2)
		s = SAP.sub(sap, s)
		s = SAPTAG.sub(r'\2', s)
		s = IPT.sub(r'\2', s)
		if QCOUNT in s:
			self.notes['qCount'] += 1
			s = s.replace(QCOUNT, '0')
		if ANO.search(s):
			self.notes['ano'] += 1
		s = ANO.sub(r'\1', s)
		if STRIKE.search(s):
			self.notes['strike'] += 1
		s = STRIKE.sub(r'~~\1~~', s)
		s = DROP.sub('', s)
		s = '\n'.join(line.rstrip() for line in s.split('\n')).strip()
		left = LEFT.search(s)
		if left:
			raise TextError(f'{where} [{lang}]: markup left: {left.group(0)!r} in {s[:120]!r}')
		return s

	def text(self, key, params=None, where='', required=True):
		"""The text of a key in five languages, placeholders filled and markup removed:
		{lang: str}, or {"male": {lang: str}, "female": {lang: str}} when the text
		depends on the Rover's gender, {"forms": [...]} when it holds a value the player set. None when the key is absent in a language: an
		error when required, else the text is left out and noted in self.partial."""
		raws = {lang: self.raw(key, lang) for lang in LANGS}
		if all(v is None for v in raws.values()):
			if required:
				raise TextError(f'{where}: no text for {key}')
			return None
		missing = [lang for lang, v in raws.items() if v is None]
		if missing:
			if required:
				raise TextError(f'{where}: {key} missing in {missing}')
			self.partial.append(f'{where}: {key} missing in {missing}; left out')
			return None
		for v in raws.values():
			for m in TERM.finditer(v):
				ids = self.links.setdefault(where, [])
				if int(m.group(1)) not in ids:
					ids.append(int(m.group(1)))
		gendered = any(GENDER.search(v) or '{TA}' in v for v in raws.values())
		var = {k for v in raws.values() for k in VAR.findall(v)}
		if var:
			k = var.pop()
			if var or gendered or k not in self.vars:
				raise TextError(f'{where}: variable {k} has no registered values, or the text also has another variable or the gender')
			self.notes['var'] += 1
			return {'forms': [{'when': val, 'text': {lang: self._render(VAR.sub(lambda m: val[lang], v), params, lang, 'male', where or key)
				for lang, v in raws.items()}} for val in self.vars[k]]}
		if not gendered:
			return {lang: self._render(v, params, lang, 'male', where or key) for lang, v in raws.items()}
		self.notes['gender'] += 1
		return {g: {lang: self._render(v, params, lang, g, where or key) for lang, v in raws.items()}
			for g in ('male', 'female')}

	def name(self, key, where=''):
		return self.text(key, None, where)


def strings(value):
	"""Every string inside a record value (for checks)."""
	if isinstance(value, str):
		yield value
	elif isinstance(value, dict):
		for v in value.values():
			yield from strings(v)
	elif isinstance(value, list):
		for v in value:
			yield from strings(v)


def is_text(value):
	"""True for a five-language text value, gendered, with forms, or neither."""
	if not isinstance(value, dict):
		return False
	if set(value) == {'forms'}:
		return bool(value['forms']) and all(is_text(f['when']) and is_text(f['text']) for f in value['forms'])
	if set(value) == {'male', 'female'}:
		return all(is_text(v) for v in value.values())
	return set(value) == set(LANGS) and all(isinstance(v, str) for v in value.values())
