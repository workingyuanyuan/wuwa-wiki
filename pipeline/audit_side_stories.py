"""Compare released exploration and tales quests with every story review. Read only.

Run python3 -I pipeline/audit_side_stories.py after fetch_data.py and released.py.
A review hit is a candidate for inspection, not proof of quest membership or order.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_records import RECORDS, table  # noqa: E402
from build_story import Held, Story, flow_refs  # noqa: E402
from gametext import TextError  # noqa: E402


def playback(obj, removed):
	"""Exclude actions that remove an interaction, even if they name a flow."""
	if isinstance(obj, list):
		for item in obj:
			yield from playback(item, removed)
	elif isinstance(obj, dict):
		if obj.get('Name') == 'RemoveFlowInteractOption':
			removed.append(obj['Params']['Flow'])
		elif obj.get('FlowListName'):
			yield from flow_refs(obj)
		else:
			for value in obj.values():
				yield from playback(value, removed)


def success_position(nodes):
	"""Position among the root sequence's direct children in QuestNodeData file order."""
	root, = [n for n in nodes if n['ParentNodeId'] == 0]
	children = [n['Type'] for n in nodes if n['ParentNodeId'] == root['Id']]
	if root['Type'] != 'Sequence' or children.count('QuestSucceed') != 1:
		return None
	return children.index('QuestSucceed') + 1, len(children)


def main():
	released = json.loads((RECORDS / 'released.json').read_text())['story']
	tree = [n for n in table('QuestTree/questtreenode') if str(n['Id']) in released]
	story = Story()
	steps = [step for review in story.review.values() for step in review]
	objectives = {int(m[1]) for step in steps if (m := re.match(r'Quest_(\d+)_', step.get('TidTip') or ''))}
	review_flows = set(flow_refs(steps))
	print(f'{len(story.review)} reviews. Matches count quest ids, quest ids in TidTip, and distinct flow states.')
	print('QuestSucceed positions use file order among root Sequence children (1-based).')

	for kind in (3, 5):
		nodes = [n for n in tree if n['QuestType'] == kind]
		qids = sorted({q for n in nodes for q in n['QuestArray']})
		removed = []
		flows = {q: set(playback([story.quests[q], story.qnodes[q]], removed)) for q in qids}
		positions = {q: success_position(story.qnodes[q]) for q in qids}
		states = set().union(*flows.values())
		missing = states - story.flows.keys()
		content, held = set(), set()
		for key in sorted(states - missing):
			try:
				if story.state(key, 'audit'):
					content.add(key)
			except (Held, TextError) as error:
				held.add(key)
				print(f'  held {key}: {error}')
		for key in sorted(missing):
			print(f'  missing {key}')
		for ref in removed:
			print(f'  excluded RemoveFlowInteractOption {ref}')

		def report(label, quests):
			keys = set().union(*(flows[q] for q in quests))
			early = sum(bool(positions[q] and positions[q][0] < positions[q][1]) for q in quests)
			print(f'{label}: quests={len(quests)} matches={len(quests & story.review.keys())}/'
				f'{len(quests & objectives)}/{len(keys & review_flows)} states={len(keys)} '
				f'with_lines_or_movies={len(keys & content)} '
				f'empty={len(keys - content - held - missing)} held={len(keys & held)} '
				f'missing={len(keys & missing)} success_before_end={early}')

		report(f'type {kind} ({len(nodes)} nodes)', set(qids))
		for node in nodes:
			report(f"  node {node['Id']}", set(node['QuestArray']))
			for q in node['QuestArray']:
				pos = positions[q]
				place = f'{pos[0]}/{pos[1]}' if pos else 'unknown'
				print(f'    {q} QuestSucceed {place}')


if __name__ == '__main__':
	main()
