"""Run with python3 -I tests/test_version_update.py. No cache or network needed."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pipeline'))
import check_versions
import fetch_notices
import released


class VersionUpdate(unittest.TestCase):
    def test_contiguous(self):
        known = check_versions.KNOWN
        for tail in ([], ['3.9'], ['4.0'], ['4.0', '4.1'], ['3.9', '3.10']):
            self.assertIsNone(check_versions.sequence_fault(known + tail))
        for tail in (['3.8'], ['4.1'], ['5.0'], ['4.0', '4.0'], ['4.0', '3.9'], ['4.00'], ['bad']):
            self.assertIsNotNone(check_versions.sequence_fault(known + tail))
        self.assertIsNotNone(check_versions.sequence_fault(known[:-1] + ['4.0']))

    def test_notice_dependencies(self):
        rows = check_versions.load('version-notices.json')['versions']
        for lang in check_versions.LANGS:
            want = set()
            for row in rows:
                for key, values in row.items():
                    if key != 'version' and values.get(lang):
                        ids = values[lang]
                        want.update(ids if isinstance(ids, list) else [ids])
            self.assertEqual(fetch_notices.recorded_ids(rows, lang), sorted(want))

    def test_reordered_translation_is_not_release_evidence(self):
        version = next(v for v in check_versions.load('versions.json') if len(v['new']['resonators']) == 2)
        candidates = {kind: [dict(item, playable=True) for item in version['new'][kind]]
                      for kind in ('resonators', 'weapons', 'echoes')}
        index = released.notice_items([version], candidates)
        first, other = version['new']['resonators']
        first['names'] = dict(first['names'], **{'zh-tw': other['names']['zh-tw']})
        self.assertFalse(set(released.item_keys('resonators', first['names'])) & index['resonators'].keys())
        with self.assertRaisesRegex(SystemExit, 'matches both'):
            released.notice_items([version], candidates)

    def test_wrong_client_or_stale_candidates_stop_before_writing(self):
        pin = check_versions.load('pins.json')['arikatsu']
        inputs = {'records/pins.json': {'arikatsu': pin}, 'records/versions.json': [{'version': '1.0'}]}
        with patch.object(released, 'load', side_effect=inputs.__getitem__):
            with self.assertRaisesRegex(SystemExit, 'latest patch notes'):
                released.main()
            inputs['records/versions.json'] = check_versions.load('versions.json')
            inputs['cache/candidates.json'] = {'pin': dict(pin, commit='stale')}
            with self.assertRaisesRegex(SystemExit, 'candidates-only'):
                released.main()


if __name__ == '__main__':
    unittest.main()
