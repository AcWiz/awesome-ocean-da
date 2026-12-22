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

    @patch.dict('os.environ', {'MINIMAX_API_KEY':'fixture', 'GITHUB_STEP_SUMMARY':''})
    @patch('scripts.admin.apply.MiniMax')
    @patch('scripts.admin.apply.source_for')
    def test_complete_only_empty_summary(self, source, client):
        self.a['authors'] = []
        self.b['editor'] = {'summary':'已有编辑内容'}
        write(self.radar, [self.a, self.b])
        source.return_value = {'abstract':'real abstract', 'authors':['Verified Author']}
        client.return_value.analyze.return_value = {'summary':'自动补齐', 'method':'同化分析', 'model':'MiniMax-M4'}
        execute(request('approve', self.a, self.b, complete=True, comment=''), OWNER)
        self.assertEqual(self.read(), [])
        self.assertEqual(source.call_count, 1)
        self.assertEqual(client.return_value.analyze.call_count, 1)
        notes = ''.join(p.read_text(encoding='utf8') for p in self.data.parent.rglob('abstract.md'))
        for text in ['Verified Author','自动补齐','同化分析','已有编辑内容']:
            self.assertIn(text, notes)

    @patch.dict('os.environ', {'GITHUB_STEP_SUMMARY':''})
    @patch('scripts.admin.apply.source_for', side_effect=ValueError('no source'))
    @patch('builtins.print')
    def test_partial_approval_and_retry(self, output, source):
        self.b['authors'] = []
        write(self.radar, [self.a, self.b])
        payload = request('approve', self.a, self.b, complete=True, comment='')
        payload['items'][0]['comment'] = '保留手填总结'
        execute(payload, OWNER)
        self.assertEqual(self.read(), [self.b])
        with self.assertRaises(ValueError):
            execute(request('approve', self.b, complete=True), OWNER)
        self.assertEqual(self.read(), [self.b])
        execute(request('approve', self.b, complete=True, authors=['Author'],comment='人工补充'), OWNER)
        self.assertEqual(self.read(), [])
        self.assertEqual(source.call_count, 2)

    @patch.dict('os.environ', {'GITHUB_STEP_SUMMARY':''})
    @patch('scripts.admin.apply.source_for')
    def test_checked_preview_is_reused_and_manual_summary_wins(self, source):
        draft = dict(summary='模型原句', method='研究方法', evidence='研究结果', limit='研究局限',
                     task='assimilation', methods=['assimilation-methods'], applications=['sst'], model='MiniMax-M4')
        execute(request('approve', self.a, complete=True, draft=draft, comment='我的改写'), OWNER)
        source.assert_not_called()
        note = next(self.data.parent.rglob('abstract.md')).read_text(encoding='utf8')
        self.assertIn('我的改写', note)
        self.assertIn('研究结果', note)
        self.assertNotIn('模型原句', note)

    @patch('scripts.admin.athena.requests.get')
    def test_crossref_rejects_mismatched_authors(self, get):
        from scripts.admin.athena import source_for
        response = Mock()
        response.json.return_value = {'message':{'DOI':self.b['doi'], 'author':[{'name':'Wrong'}]}}
        get.return_value = response
        self.assertEqual(source_for(self.a, need_authors=True)['authors'], [])
        response.json.return_value = {'message':{'DOI':self.a['doi'], 'author':[{'given':'First','family':'Last'}]}}
        self.assertEqual(source_for(self.a, need_authors=True)['authors'], ['First Last'])
