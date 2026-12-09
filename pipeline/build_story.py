"""Write records/story/<node>.json: the main story, one record per act, as the client gives it.

An act is a node of the in-game quest tree (BinData/QuestTree/questtreenode.json) with QuestType 1
that records/released.json lists under "story" (fail closed). Its quests are the node's
QuestArray, in that order. For each quest:

- steps: the story review's order of the quest (BinData/PlotHandBook/plothandbookconfig.json):
  each step is either a quest objective (TidTip) or a flow state, whose ShowTalk actions give the
  lines and whose PlayMovie actions give a cutscene with its captions (BinData/cgVedio).
- other: the flow states that the quest's own nodes (BinData/QuestNodeData) play and the story
  review does not list, in the order of the quest's nodes.

A line is {speaker, text}: the speaker's name is Speaker_<WhoId>_Name, absent for narration. A
choice is {options: [{text, lines}]}: each option with the lines of its branch up to the first
line that every option reaches, where the dialogue goes on. Branches follow JumpTalk and
FinishTalk; an option without either goes on to the next talk item.

An act is held back (no record, a line on stdout) when a quest has no story review entry, when a
flow state the story review names is not in flowstate.json, or when a text of the act is missing
in a language. A text that only the mainland (zh-Hans) text map holds is left out: the global
client, whose four languages lack it, does not show it. Texts go through gametext.py like every
other record.

Usage: python3 -I pipeline/build_story.py [--report] [--acts <node id>,...]
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_records import RECORDS, slugify, table, write_json  # noqa: E402
from gametext import GameText, TextError  # noqa: E402

STORY = RECORDS / 'story'
GLOBAL = ('en', 'zh-tw', 'ja', 'ko')


class Held(Exception):
	pass


class Story:
	def __init__(self):
		self.gt = GameText()
		self.flows = {e['StateKey']: e['Actions'] for e in table('flowState/flowstate')}
		self.review = {e['QuestId']: json.loads(e['Data']) for e in table('PlotHandBook/plothandbookconfig')}
		self.quests = {e['QuestId']: e['Data'] for e in table('QuestData/questdata')}
		self.qnodes = {}
		for e in table('QuestNodeData/questnodedata'):
			self.qnodes.setdefault(int(e['Key'].split('_')[0]), []).append(e['Data'])
		self.captions = {}
		for c in sorted(table('cgVedio/videocaption'), key=lambda c: (c['CgName'], c['ShowMoment'], c['CaptionId'])):
			self.captions.setdefault(c['CgName'], []).append(c)
		self.notes = Counter()

	def text(self, key, where):
		"""A five-language text, None when absent in every language of the global service (the
		mainland text alone is not a line the global client shows); Held when some lack it."""
		if all(self.gt.raw(key, lang) is None for lang in GLOBAL):
			if self.gt.raw(key, 'zh-cn') is not None:
				self.notes['mainland text only, left out'] += 1
			return None
		before = len(self.gt.partial)
		t = self.gt.text(key, None, where, required=False)
		if len(self.gt.partial) > before:
			raise Held(self.gt.partial[-1])
		return t

	def speaker(self, who, where):
		if not who:
			return None
		return self.text(f'Speaker_{who}_Name', f'{where} speaker {who}')

	# ---- one ShowTalk: its talk items as lines and choices
	def talk(self, items, where):
		at = {t['Id']: k for k, t in enumerate(items)}

		def jump(actions, k):
			for a in actions or []:
				if a['Name'] == 'JumpTalk':
					tid = a['Params'].get('TalkId')
					if tid not in at:
						raise Held(f'{where}: JumpTalk to {tid}, not an item of the talk')
					return at[tid]
				if a['Name'] == 'FinishTalk':
					return None
			return k + 1 if k + 1 < len(items) else None

		def succ(k):
			opts = items[k].get('Options')
			return [jump(o.get('Actions'), k) for o in opts] if opts else [jump(items[k].get('Actions'), k)]

		def reach(start, block):
			order, todo = [], [start]
			while todo:
				k = todo.pop(0)
				if k is None or k in block or k in order:
					continue
				order.append(k)
				todo += succ(k)
			return order

		def seq(k, stop):
			out, seen = [], set()
			while k is not None and k not in stop and k not in seen:
				seen.add(k)
				t = items[k]
				w = f'{where} item {t["Id"]}'
				if t.get('TidTalk'):
					line = self.text(t['TidTalk'], w)
					if line is not None:
						out.append({'speaker': self.speaker(t.get('WhoId'), w), 'text': line})
					else:
						self.notes['line without text'] += 1
				opts = t.get('Options')
				if not opts:
					k = jump(t.get('Actions'), k)
					continue
				targets = [jump(o.get('Actions'), k) for o in opts]
				reached = [reach(x, {k}) for x in targets]
				common = [x for x in reached[0] if all(x in r for r in reached[1:])] if all(reached) else []
				join = common[0] if common else None
				self.notes['choice joins' if join is not None else 'choice ends'] += 1
				branches = []
				for n, (o, x) in enumerate(zip(opts, targets)):
					label = self.text(o['TidTalkOption'], f'{w} option {n}') if o.get('TidTalkOption') else None
					if label is None:
						self.notes['option without text'] += 1
						continue
					branches.append({'text': label, 'lines': seq(x, stop | {k, join} - {None})})
				if branches:
					out.append({'options': branches})
				k = join
			return out

		return seq(0, set()) if items else []

	# ---- one flow state: its lines, choices and cutscenes in order
	def state(self, key, where):
		raw = self.flows.get(key)
		if raw is None:
			raise Held(f'{where}: flow state {key} is not in flowstate.json')
		out = []
		for a in json.loads(raw):
			if a['Name'] == 'ShowTalk':
				out += self.talk(a['Params'].get('TalkItems') or [], f'{where} {key}')
			elif a['Name'] == 'PlayMovie':
				name = a['Params'].get('VideoName')
				caps = [self.text(c['CaptionText'], f'{where} movie {name} {c["CaptionId"]}') for c in self.captions.get(name, [])]
				out.append({'movie': name, 'captions': [c for c in caps if c is not None]})
				self.notes['cutscene with captions' if caps else 'cutscene without captions'] += 1
		return out

	def quest(self, qid, where):
		if qid not in self.review:
			raise Held(f'{where}: quest {qid} has no story review entry')
		w = f'{where} quest {qid}'
		rec = {'id': qid, 'names': self.text(self.quests[qid]['TidName'], w), 'steps': [], 'other': []}
		listed = set()
		for s in self.review[qid]:
			if s.get('TidTip'):
				tip = self.text(s['TidTip'], f'{w} tip')
				if tip is not None:
					rec['steps'].append({'tip': tip})
			f = s['Flow']
			if f['FlowListName']:
				key = f"{f['FlowListName']}_{f['FlowId']}_{f['StateId']}"
				listed.add(key)
				lines = self.state(key, w)
				if lines:
					rec['steps'].append({'flow': key, 'lines': lines})
		for node in self.qnodes.get(qid, []):
			for key in flow_refs(node):
				if key in listed or key not in self.flows:
					continue
				listed.add(key)
				lines = self.state(key, w)
				if lines:
					rec['other'].append({'flow': key, 'lines': lines})
		return rec


def flow_refs(o):
	"""The flow states a quest node plays, in the order they appear in it."""
	out = []
	if isinstance(o, dict):
		if o.get('FlowListName'):
			out.append(f"{o['FlowListName']}_{o.get('FlowId') or 0}_{o.get('StateId') or 0}")
		for v in o.values():
			out += flow_refs(v)
	elif isinstance(o, list):
		for v in o:
			out += flow_refs(v)
	return out


def tree_order(nodes):
	"""Node ids in the quest tree's order: each chapter from its first node along NextNode."""
	by_id = {x['Id']: x for x in nodes}
	pointed = {x['NextNode'] for x in nodes if x['NextNode']}
	order = []
	for x in sorted(nodes, key=lambda x: (x['ChapterId'], x['Id'])):
		if x['Id'] in pointed or x['Id'] in order:
			continue
		k = x['Id']
		while k and k in by_id and k not in order:
			order.append(k)
			k = by_id[k]['NextNode']
	return order + [x['Id'] for x in nodes if x['Id'] not in order]


def main():
	released = json.loads((RECORDS / 'released.json').read_text(encoding='utf8')).get('story', {})
	s = Story()
	nodes = table('QuestTree/questtreenode')
	chapters = {c['Id']: c for c in table('QuestTree/questtreechapter')}
	order = tree_order(nodes)
	by_id = {x['Id']: x for x in nodes}
	acts = [by_id[i] for i in order if by_id[i]['QuestType'] == 1 and str(i) in released]
	if '--acts' in sys.argv:
		only = {int(x) for x in sys.argv[sys.argv.index('--acts') + 1].split(',')}
		acts = [x for x in acts if x['Id'] in only]
	for p in STORY.glob('*.json'):
		p.unlink()
	written, held = [], []
	for n, x in enumerate(acts):
		where = f'story {x["Id"]}'
		try:
			rec = {'id': x['Id'], 'order': n,
				'chapter': {'id': x['ChapterId'], 'names': s.text(chapters[x['ChapterId']]['Name'], f'{where} chapter')},
				'label': s.text(x['QuestChapterName'], f'{where} label'),
				'names': s.text(x['Name'], f'{where} name'),
				'release': released[str(x['Id'])],
				'quests': [s.quest(q, where) for q in x['QuestArray']]}
			if not all(rec[k] for k in ('names', 'label')) or not rec['chapter']['names']:
				raise Held(f'{where}: no name, label or chapter name in some language')
			if isinstance(rec['names'], dict) and 'male' in rec['names']:
				raise Held(f'{where}: the act title depends on the Rover\'s gender')
			rec['slug'] = slugify(rec['names']['en'])
		except (Held, TextError) as e:
			held.append(str(e))
			continue
		written.append(rec)
	slugs = Counter((r['chapter']['id'], r['slug']) for r in written)
	dup = [k for k, c in slugs.items() if c > 1]
	if dup:
		print('FAILED: act slugs not unique:', dup)
		return 1
	for r in written:
		write_json(STORY / f'{r["id"]}.json', r)
	lines = sum(len(json.dumps(r, ensure_ascii=False)) for r in written)
	print(f'story: {len(written)} acts written, {len(held)} held back; {lines:,} characters of JSON')
	for h in held:
		print('held back:', h)
	if '--report' in sys.argv:
		print(dict(s.notes))
	return 0


if __name__ == '__main__':
	sys.exit(main())
