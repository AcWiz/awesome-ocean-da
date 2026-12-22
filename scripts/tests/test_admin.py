"""Owner-only review transactions; no network, live repository writes or model calls."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from scripts.admin.apply import execute, write
from scripts.admin.protocol import OWNER, select, version
from scripts.ai_generation.priority import priority_batch
from scripts.collection import review_radar


def sample(n):
    doi = f'10.1234/oda-{n}'
    return dict(title=f'Ocean analysis {n}', authors=['A. B.'], doi=doi, arxiv='',
                paper_url='https://doi.org/' + doi, source='OpenAlex', venue='Journal',
                task='assimilation', methods=['assimilation-methods'], applications=['sst'],
                published_date='2026-01-02', queries=['OpenAlex/test'], score=10, review_status='pending')


def request(action, *rows, **fields):
    return dict(action=action, items=[dict(url=r['paper_url'], version=version(r), **fields) for r in rows])


class ReviewTest(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.data = Path(tmp.name) / '_data'
        self.data.mkdir()
        self.radar = self.data / 'radar.json'
        self.ledger = self.data / 'review_decisions.json'
        self.a, self.b = sample(1), sample(2)
        write(self.radar, [self.a, self.b])
        write(self.ledger, {'version': 1, 'rejected': []})
        write(self.data / 'papers.json', {'papers': []})
        paths = patch.multiple(review_radar, DATA=self.data, RADAR=self.radar)
        paths.start()
        self.addCleanup(paths.stop)

    def read(self, path=None):
        return json.loads((path or self.radar).read_text(encoding='utf8'))

    def test_owner_and_stale_or_duplicate(self):
        payload = request('feature', self.a)
        with self.assertRaises(PermissionError):
            execute(payload, 'other')
        with self.assertRaises(ValueError):
            execute(request('feature', self.a, self.a), OWNER)
        execute(payload, OWNER)
        self.assertTrue(self.read()[0]['featured'])
        with self.assertRaises(ValueError):
            execute(payload, OWNER)
        with self.assertRaises(ValueError):
            select(request('analyze', *[sample(i) for i in range(9)]), [sample(i) for i in range(9)], [])

    def test_invalid_batch_is_not_partially_approved(self):
        payload = request('approve', self.a, self.b, comment='人工总结')
        payload['items'][1]['comment'] = '  '
        with self.assertRaises(ValueError):
            execute(payload, OWNER)
        self.assertEqual(self.read(), [self.a, self.b])
        self.assertFalse((self.data.parent / 'papers').exists())

    def test_edit_and_approve(self):
        with self.assertRaises(ValueError):
            execute(request('edit', self.a, patch={'methods':['unknown']}), OWNER)
        execute(request('edit', self.a, patch={'title':'Ocean DA', 'method':'人工方法', 'applications':['sst']}), OWNER)
        row = self.read()[0]
        execute(request('approve', row, comment='核实后的总结'), OWNER)
        note = next((self.data.parent / 'papers').rglob('abstract.md')).read_text(encoding='utf8')
        for expected in ['人工方法', '核实后的总结', 'Ocean DA', 'approved', OWNER]:
            self.assertIn(expected, note)
        self.assertEqual(self.read(), [self.b])

    def test_reject_restore_and_prevent_duplicates(self):
        execute(request('reject', self.a, comment='不相关'), OWNER)
        self.assertEqual(self.read(), [self.b])
        self.assertEqual(self.read(self.ledger)['rejected'][0]['record'], self.a)
        write(self.data / 'papers.json', {'papers':[self.a]})
        with self.assertRaises(ValueError):
            execute(request('restore', self.a), OWNER)
        write(self.data / 'papers.json', {'papers':[]})
        execute(request('restore', self.a), OWNER)
        self.assertCountEqual(self.read(), [self.a, self.b])
        self.assertEqual(self.read(self.ledger)['rejected'], [])

    def test_invalid_score_does_not_modify_first_entry(self):
        client = Mock(models=['test'])
        client.complete.return_value = '[[0,98,"相关"],[1,105,"无效"]]'
        with self.assertRaises(ValueError):
            priority_batch(client, [self.a, self.b], {})
        self.assertNotIn('priority', self.a)
        client.complete.return_value = '[[0,91,"同化方法"]]'
        priority_batch(client, [self.a], {})
        self.assertEqual(self.a['priority']['basis'], '仅标题')
        self.assertEqual(self.a['review_status'], 'pending')
