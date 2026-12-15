"""Catalogue acceptance must bind a decode audit to the exact reviewed pack."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import catalogue
from common import digest_json


class CatalogueIntegrityTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.work = self.root / 'build'
        (self.root / 'assets/data').mkdir(parents=True)
        (self.work / 'metadata').mkdir(parents=True)
        original = json.loads((catalogue.ROOT / 'assets/data/life_building_blocks_plan.json').read_text())
        source = original['lessons'][0]
        (self.root / 'assets/data/life_building_blocks_plan.json').write_text(
            json.dumps({**original, 'lessons': [source]}))
        archive = self.work / 'bb-01-r1.zip'
        archive.write_bytes(b'previously independently verified archive fixture')
        course = {**copy.deepcopy(source), 'durationMs': 1800000, 'targetMinutes': 30,
                  'production': {'sourcePlanSha256': digest_json(source)}}
        self.pack = {'id': 'bb-01', 'revision': 1,
                     'sha256': catalogue.digest(archive), 'course': course}
        self.metadata = self.work / 'metadata/bb-01.json'
        self.metadata.write_text(json.dumps(self.pack))
        self.report = {'id': 'bb-01', 'sha256': self.pack['sha256'], 'minutes': 30,
                       'allAudioDecoded': True, 'packMetadataSha256': digest_json(self.pack)}
        self.report_path = self.work / 'verification-1-1.json'
        self.report_path.write_text(json.dumps({'lessons': [self.report]}))
        self.bonus = {'schema': 1, 'voiceRevision': 'original-voice',
                      'course': [{'id': 'life-01', 'original': True}],
                      'packs': [{'id': 'life-01', 'sha256': 'original', 'course': {'original': True}}]}

    def compose(self):
        with patch.object(catalogue, 'ROOT', self.root), patch.object(catalogue, 'WORK', self.work), \
                patch.object(catalogue, 'validate_legacy', return_value=self.bonus):
            return catalogue.compose(complete=False)

    def test_unchanged_verified_pack_preserves_bonus_metadata(self):
        result = self.compose()
        self.assertEqual(result['packs'][-1], self.bonus['packs'][0])
        self.assertEqual(result['course'][-1], self.bonus['course'][0])
        self.assertEqual(result['packs'][0], self.pack)

    def test_rejects_changed_metadata_even_when_archive_is_unchanged(self):
        changed = copy.deepcopy(self.pack)
        changed['course']['grammar'][0]['explanation'] += ' Unreviewed edit.'
        self.metadata.write_text(json.dumps(changed))
        with self.assertRaisesRegex(AssertionError, 'current metadata'):
            self.compose()

    def test_old_unbound_decode_report_is_not_sufficient(self):
        del self.report['packMetadataSha256']
        self.report_path.write_text(json.dumps({'lessons': [self.report]}))
        with self.assertRaisesRegex(AssertionError, 'current metadata'):
            self.compose()


if __name__ == '__main__':
    unittest.main()
