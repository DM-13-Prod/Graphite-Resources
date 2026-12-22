import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from generate_funding import ROOT, apply_totals, generate


class FundingTest(unittest.TestCase):
    def test_partial_update_and_reset(self):
        config = json.loads((ROOT / 'config.json').read_bytes())
        for track in config['tracks']:
            track['raised'] = 42
        apply_totals(config, {'CORE_AMOUNT': ' 19.97 ', 'ANDROID_AMOUNT': '', 'IPAD_AMOUNT': '0'})
        self.assertEqual([t['raised'] for t in config['tracks']], [19.97, 42, 0])

    def test_invalid_dispatch_leaves_snapshot_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = (ROOT / 'config.json').read_bytes()
            (root / 'config.json').write_bytes(raw)
            for bad in ['-1', '0.009', '10,50', '1e2', '10000000', 'NaN']:
                with self.subTest(value=bad), self.assertRaises(ValueError):
                    generate(root, {'CORE_AMOUNT': '25', 'IPAD_AMOUNT': bad})
            self.assertEqual((root / 'config.json').read_bytes(), raw)
            self.assertFalse((root / 'data').exists())

    def test_render_and_republish(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ['README.md', 'config.json']:
                (root / name).write_bytes((ROOT / name).read_bytes())
            previous = None
            for value, revision in [('123.45', 1), ('0', 2), ('0', 2)]:
                generate(root, {'CORE_AMOUNT': value, 'ANDROID_AMOUNT': '0', 'IPAD_AMOUNT': '1500'})
                feed = json.loads((root / 'data/funding.json').read_bytes())
                self.assertEqual(feed['revision'], revision)
                self.assertEqual(feed['tracks'][0]['raised'], float(value))
                self.assertEqual(feed['tracks'], json.loads((root / 'config.json').read_bytes())['tracks'])
                pair = [feed['banner'][key] for key in ('loop', 'still')]
                digest = hashlib.sha256(b''.join((root / f).read_bytes() for f in pair)).hexdigest()
                self.assertEqual(digest, feed['banner']['sha256'])
                if previous is not None:
                    self.assertEqual(previous == digest, value == previous_value)
                previous = digest
                previous_value = value
                self.assertEqual(len(list((root / 'output').glob('*.webp'))), 2)
                for kind, name in zip(('loop', 'still'), pair):
                    self.assertIn(digest[:16], name)
                    self.assertIn(name, (root / 'README.md').read_text(encoding='utf-8'))
                    self.assertEqual((root / 'output/current' / f'{kind}.webp').read_bytes(),
                                     (root / name).read_bytes())
