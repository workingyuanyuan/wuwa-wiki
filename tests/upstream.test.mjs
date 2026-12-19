import assert from 'node:assert/strict';
import test from 'node:test';
import { dataBranches, pendingPatch } from '../scripts/upstream.mjs';

test('a version branch can arrive before the default changes and receive later fixes', () => {
	const branches = ['3.7', '3.8', '4.0', 'unrelated'].map((name) => ({ name }));
	const watched = (pin, def) => dataBranches(branches, def, pin).map((b) => b.name);
	assert.deepEqual(watched('3.8.0', '3.8'), ['3.8', '4.0']);
	assert.deepEqual(watched('4.0.0', '3.8'), ['4.0']);
	assert.deepEqual(watched('4.0.0', '4.0'), ['4.0']);
	assert.throws(() => watched('3.8.0', 'missing'), /not in the branch list/);
});

test('a note flush cannot hide pending patch notes or promote an advance notice', () => {
	for (const title of ['Patch Notes for Version 3.8: …', 'Patch Notes for Wuthering Waves Version 3.7: …',
		'Version 3.5 … Content Overview', 'Version 2.3: … Patch Notes']) {
		assert.equal(pendingPatch(title, '2.2'), true);
		assert.equal(pendingPatch(title, '3.8'), false);
	}
	for (const title of ['Wuthering Waves Update Content | Version 3.8 …', 'Wuthering Waves Version 3.8 Update Maintenance Notice',
		'[Version 3.8 Featured Resonator/Weapon Convene: Phase Ⅱ]']) {
		assert.equal(pendingPatch(title, '3.7'), false);
	}
});
