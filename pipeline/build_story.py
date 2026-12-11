"""Write records/story/<node>.json: the story, one record per node of the in-game quest tree, as
the client gives it: the main story (one record per act) and the companion stories.

A node of the quest tree (BinData/QuestTree/questtreenode.json) is written when its QuestType is
in WRITTEN (1 main story, 2 companion stories) and records/released.json lists it under "story"
(fail closed). `type` names its quests' type (QuestData Type; its QuestTypeName in
BinData/questtype/questtype.json: Main Quests, Companion Stories); a main-story act also has its
`label` (Chapter I Act I). Its quests are the node's QuestArray, in that order. For each quest:

- steps: the story review's order of the quest (BinData/PlotHandBook/plothandbookconfig.json):
  each step is either a quest objective (TidTip) or a flow state, whose ShowTalk actions give the
  lines and whose PlayMovie actions give a cutscene with its captions (BinData/cgVedio). A step
  naming a state that its flow does not have (BinData/flow/flow.json lists each flow's states)
  plays nothing in the client and is skipped. An objective missing in a language of the global
  client is left out (a heading; the lines around it stay).
  Where the act's quests have no story review entry of their own, an entry whose quest is in no
  act gives them: each of its steps belongs to the quest of the act whose objective (the quest id
  in the TidTip key) or quest nodes (the flow state) it names, in the act's order; a step that
  names none stays with the quest before it. Where they have none either, the entry of another
  quest of the node gives them in the same way (a companion story's whole review can stand in the
  entry of its last quest).
- other: the flow states that the quest's own nodes (BinData/QuestNodeData) play and the story
  review does not list, in the order of the quest's nodes.

A line is {speaker, text}: the speaker's name is Speaker_<WhoId>_Name, absent for narration; a
talk item of a type the client shows without text (NoTextItem) is skipped. A text that holds a
value the player set ({Cus:Var...Key=K}) is recorded once per value that the flows' SetVar
actions give K from a text (a team name picked from a choice). A
choice is {options: [{text, lines}]}: each option with the lines of its branch up to the first
line that every option reaches, where the dialogue goes on. Branches follow JumpTalk and
FinishTalk; an option without either goes on to the next talk item. A talk item of type QTE is a
quick-time event, not a choice: its options are the event's outcomes, whose labels the client does
not show (zh-Hans marks them dnt/, do not translate); the dialogue goes on where every outcome
leads, and a node whose outcomes lead to different lines is held back.

A quest with no story review entry, none from such an entry, no flow state with lines in its nodes
and no objective text holds no story and is left out of its act. An act is held back (no record,
a line on stdout) when another quest has no story review entry, when a flow state the story
review names is not in flowstate.json while flow.json lists the state or lacks its flow
altogether, or when a line of the node is missing in a language. A text that only the mainland (zh-Hans) text map holds is left out: the global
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
# The quest tree types written (questtreenode QuestType): 1 the main story, one record per act; 2 the
# companion stories. Types 3 (exploration quests) and 5 (tales quests) have no story review entry,
# and the order the quests' own nodes give did not reproduce the story review's order of the main
# quests (pipeline/README.md), so they are not written; type 4 (side quests) is not written either.
WRITTEN = (1, 2)
GLOBAL = ('en', 'zh-tw', 'ja', 'ko')
NO_TEXT = ('NoTextItem', 'VisualNovelNoTextItem')
SETVAR = re.compile(r'"Name":"SetVar","Params":\{"VarLeft":\{"Type":"String","Source":"Global","Keyword":"(\w+)"\},'
	r'"VarRight":\{"Type":"String","Source":"(\w+)","Value":"([^"]*)"\}')


class Held(Exception):
	pass


class Story:
	def __init__(self):
		self.gt = GameText()
		self.flows = {e['StateKey']: e['Actions'] for e in table('flowState/flowstate')}
		self.flow_states = {f['Id']: set(f['States']) for f in table('flow/flow')}
		self.review = {e['QuestId']: json.loads(e['Data']) for e in table('PlotHandBook/plothandbookconfig')}
		in_act = {q for x in table('QuestTree/questtreenode') for q in x['QuestArray']}
		self.orphans = sorted(q for q in self.review if q not in in_act)
		self.quests = {e['QuestId']: e['Data'] for e in table('QuestData/questdata')}
		self.qnodes = {}
		for e in table('QuestNodeData/questnodedata'):
			self.qnodes.setdefault(int(e['Key'].split('_')[0]), []).append(e['Data'])
		self.captions = {}
		for c in sorted(table('cgVedio/videocaption'), key=lambda c: (c['CgName'], c['ShowMoment'], c['CaptionId'])):
			self.captions.setdefault(c['CgName'], []).append(c)
		self.notes = Counter()
		self.qflows = {q: set(flow_refs(ns)) for q, ns in self.qnodes.items()}
		self.register_vars()

	def register_vars(self):
		"""The values a flow sets each global variable to, when every one is a text the five languages
		hold; a variable set any other way is not registered, and a text naming it is an error."""
		vals, bad = {}, set()
		for raw in self.flows.values():
			if '"SetVar"' not in raw:
				continue
			read = SETVAR.findall(raw)
			for k, src, v in read:
				t = self.gt.text(v, None, f'variable {k}', required=False) if src == 'Constant' else None
				if t is None or not all(isinstance(x, str) for x in t.values()):
					bad.add(k)
				elif t not in vals.setdefault(k, []):
					vals[k].append(t)
			# a SetVar of another shape (not a global string) makes its variable unknown
			every = Counter(re.findall(r'"Name":"SetVar","Params":\{"VarLeft":\{[^{}]*"Keyword":"(\w+)"', raw))
			bad |= {k for k, n in every.items() if n != sum(1 for x in read if x[0] == k)}
		self.gt.vars = {k: v for k, v in vals.items() if k not in bad}

	def text(self, key, where, partial=None):
		"""A five-language text, None when absent in every language of the global service (the
		mainland text alone is not a line the global client shows); when some lack it, Held, or
		None noted under `partial` when the caller names one."""
		if all(self.gt.raw(key, lang) is None for lang in GLOBAL):
			if self.gt.raw(key, 'zh-cn') is not None:
				self.notes['mainland text only, left out'] += 1
			return None
		before = len(self.gt.partial)
		t = self.gt.text(key, None, where, required=False)
		if len(self.gt.partial) > before:
			if partial:
				self.notes[partial] += 1
				return None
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
				if t.get('Type') in NO_TEXT:
					self.notes['talk item the client shows without text'] += 1
				elif t.get('TidTalk'):
					line = self.text(t['TidTalk'], w)
					if line is not None:
						out.append({'speaker': self.speaker(t.get('WhoId'), w), 'text': line})
					else:
						self.notes['line without text'] += 1
				opts = t.get('Options')
				if opts and t.get('Type') == 'QTE':
					# a quick-time event: its options are the event's outcomes (success, failure), whose
					# labels the client does not show (zh-Hans marks them dnt/, do not translate; en
					# leaves them empty); the dialogue goes on where every outcome leads
					targets = [jump(o.get('Actions'), k) for o in opts]
					reached = [reach(x, {k}) for x in targets]
					common = [x for x in reached[0] if all(x in r for r in reached[1:])] if all(reached) else []
					join = common[0] if common else None
					if any(seq(x, stop | {k, join} - {None}) for x in targets if x != join):
						raise Held(f'{w}: the outcomes of a quick-time event lead to different lines')
					self.notes['quick-time event, outcomes not shown'] += 1
					k = join
					continue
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
			flow, sid = key.rsplit('_', 1)
			if flow in self.flow_states and int(sid) not in self.flow_states[flow]:
				self.notes['review step naming a state its flow does not have'] += 1
				return []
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

	def claim(self, step, qids, where):
		"""The quest of the act that a story review step names, None when it names none."""
		m = re.match(r'Quest_(\d+)_', step.get('TidTip') or '')
		who = {int(m.group(1))} & set(qids) if m else set()
		f = step['Flow']
		if f['FlowListName']:
			key = f"{f['FlowListName']}_{f['FlowId']}_{f['StateId']}"
			who |= {q for q in qids if key in self.qflows.get(q, ())}
		if len(who) > 1:
			raise Held(f'{where}: a story review step names quests {sorted(who)}')
		return next(iter(who), None)

	def named(self, rid, qids, where):
		"""The quests of the act that the steps of story review entry `rid` name."""
		return {self.claim(st, qids, f'{where} review {rid}') for st in self.review[rid]} - {None}

	def split(self, rid, qids, where):
		"""The steps of story review entry `rid` per quest of the act: each step goes to the quest it
		names (claim), a step that names none to the quest before it."""
		parts, cur = {}, None
		for st in self.review[rid]:
			o = self.claim(st, qids, f'{where} review {rid}')
			if o is not None:
				if cur is not None and qids.index(o) < qids.index(cur):
					raise Held(f'{where}: story review {rid} goes back from quest {cur} to {o}')
				cur = o
			if cur is None:
				raise Held(f'{where}: story review {rid} opens with a step that names no quest of the act')
			parts.setdefault(cur, []).append(st)
		return parts

	def reviews(self, qids, where):
		"""Each quest's story review steps: its own entry, else its part of an entry no act lists,
		else its part of the entry of another quest of the same node."""
		out = {q: self.review[q] for q in qids if q in self.review}
		lacking = {q for q in qids if q not in out}
		for rid in self.orphans if lacking else []:
			if not lacking & self.named(rid, qids, where):
				continue
			parts = self.split(rid, qids, where)
			if set(parts) & set(out):
				raise Held(f'{where}: story review {rid} gives steps to quests {sorted(set(parts) & set(out))}, which have their own')
			out.update(parts)
			self.notes['quests from a story review entry of no act'] += len(parts)
		# a node's story can stand in the entry of one of its quests (the last quest of a companion
		# story), whose steps name the node's other quests, which have no entry of their own
		still = {q for q in qids if q not in out}
		for rid in [q for q in qids if q in self.review] if still else []:
			if not still & self.named(rid, qids, where):
				continue
			parts = self.split(rid, qids, where)
			if set(parts) - still - {rid}:
				raise Held(f'{where}: story review {rid} gives steps to quests {sorted(set(parts) - still - {rid})}, which have their own')
			del out[rid]
			out.update(parts)
			still -= set(parts)
			self.notes['quests from the story review entry of another quest of the node'] += len(set(parts) - {rid})
		return out

	def quest(self, qid, where, review):
		w = f'{where} quest {qid}'
		if review is None:
			tips = [n['TidTip'] for n in self.qnodes.get(qid, []) if n.get('TidTip')]
			if any(self.text(t, f'{w} tip', 'objective missing in some languages, left out') for t in tips) or \
				any(self.flows.get(k) and self.state(k, w) for k in self.qflows.get(qid, ())):
				raise Held(f'{where}: quest {qid} has no story review entry')
			self.notes['quest without story text, left out'] += 1
			return None
		rec = {'id': qid, 'names': self.text(self.quests[qid]['TidName'], w), 'steps': [], 'other': []}
		listed = set()
		for s in review:
			if s.get('TidTip'):
				tip = self.text(s['TidTip'], f'{w} tip', 'objective missing in some languages, left out')
				if tip is not None:
					rec['steps'].append({'tip': tip})
			f = s['Flow']
			if f['FlowListName']:
				key = f"{f['FlowListName']}_{f['FlowId']}_{f['StateId']}"
				listed.add(key)
				lines = self.state(key, w)
				if lines:
					rec['steps'].append({'flow': key, 'lines': lines})
		for key in flow_refs(self.qnodes.get(qid, [])):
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
	qtypes = {t['Id']: t for t in table('questtype/questtype')}
	order = tree_order(nodes)
	by_id = {x['Id']: x for x in nodes}
	todo = [by_id[i] for i in order if by_id[i]['QuestType'] in WRITTEN and str(i) in released]
	if '--acts' in sys.argv:
		only = {int(x) for x in sys.argv[sys.argv.index('--acts') + 1].split(',')}
		todo = [x for x in todo if x['Id'] in only]
	for p in STORY.glob('*.json'):
		p.unlink()
	written, held, n = [], [], Counter()
	for x in todo:
		where = f'story {x["Id"]}'
		k, n[x['QuestType']] = n[x['QuestType']], n[x['QuestType']] + 1
		try:
			kinds = {s.quests[q]['Type'] for q in x['QuestArray']}
			if len(kinds) != 1:
				raise Held(f'{where}: quests of the types {sorted(kinds)}')
			kind = kinds.pop()
			rec = {'id': x['Id'], 'order': k,
				'type': {'tree': x['QuestType'], 'quest': kind, 'names': s.text(qtypes[kind]['QuestTypeName'], f'{where} type')},
				'chapter': {'id': x['ChapterId'], 'names': s.text(chapters[x['ChapterId']]['Name'], f'{where} chapter')}}
			if x['QuestType'] == 1:
				rec['label'] = s.text(x['QuestChapterName'], f'{where} label')
			rec.update({'names': s.text(x['Name'], f'{where} name'), 'release': released[str(x['Id'])], 'quests': []})
			reviews = s.reviews(x['QuestArray'], where)
			rec['quests'] = [q for q in (s.quest(q, where, reviews.get(q)) for q in x['QuestArray']) if q]
			if not rec['quests']:
				raise Held(f'{where}: no quest with story text')
			if not all(rec[k] for k in ('names', 'type') + (('label',) if 'label' in rec else ())) or not rec['chapter']['names']:
				raise Held(f'{where}: no name, type name, label or chapter name in some language')
			if isinstance(rec['names'], dict) and 'male' in rec['names']:
				raise Held(f'{where}: the title depends on the Rover\'s gender')
			rec['slug'] = slugify(rec['names']['en'])
		except (Held, TextError) as e:
			held.append(str(e))
			continue
		written.append(rec)
	slugs = Counter((r['type']['tree'], r['chapter']['id'] if r['type']['tree'] == 1 else 0, r['slug']) for r in written)
	dup = [k for k, c in slugs.items() if c > 1]
	if dup:
		print('FAILED: slugs not unique:', dup)
		return 1
	for r in written:
		write_json(STORY / f'{r["id"]}.json', r)
	lines = sum(len(json.dumps(r, ensure_ascii=False)) for r in written)
	by_type = Counter(r['type']['tree'] for r in written)
	print(f'story: {len(written)} nodes written ({", ".join(f"type {t}: {c}" for t, c in sorted(by_type.items()))}), '
		f'{len(held)} held back; {lines:,} characters of JSON')
	for h in held:
		print('held back:', h)
	if '--report' in sys.argv:
		print(dict(s.notes))
		left = Counter(by_id[int(i)]['QuestType'] for i in released if i.isdigit() and int(i) in by_id and by_id[int(i)]['QuestType'] not in WRITTEN)
		print('dated in released.json but of a type not written here:', dict(sorted(left.items())))
	return 0


if __name__ == '__main__':
	sys.exit(main())
