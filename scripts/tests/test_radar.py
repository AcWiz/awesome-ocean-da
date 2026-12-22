import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from scripts.ai_generation.minimax import MiniMax, parse_content, rank_models
from scripts.collection import review_radar
from scripts.collection.radar import DATA, classify, from_alex, identities, merge


def example():
    return dict(title='Ocean data assimilation with neural operators', authors=['A. Wave'],
                doi='10.1234/ocean', arxiv='', abstract='Ocean state estimation with neural operators.',
                paper_url='https://doi.org/10.1234/ocean', published_date='2026-09-10',
                source='OpenAlex', venue='Ocean')


def collect(searches, blocked=None, old=None):
    return merge(old or [], blocked or set(), searches, '2026-09-01', '2026-09-30')


class RadarTests(unittest.TestCase):
    def test_merge_sources_and_drop_curated_or_rejected(self):
        a = example()
        b = dict(a, arxiv='2609.00010', doi='', source='arXiv', title=a['title'].upper()+'!')
        rows, _, _ = collect([('arXiv/x', lambda: [b]), ('OpenAlex/y', lambda: [a])])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['doi'], a['doi'])
        self.assertEqual(rows[0]['review_status'], 'pending')
        self.assertNotIn('abstract', rows[0])
        self.assertEqual(collect([('x', lambda: [a])], identities(a), rows)[0], [])
        self.assertIn('arxiv:2609.00010', identities(dict(a, doi='https://doi.org/10.48550/arXiv.2609.00010v2')))

    def test_openalex_abstract(self):
        row = from_alex(dict(example(), authorships=[], publication_date='2026-09-01',
                             abstract_inverted_index={'state':[1], 'ocean':[0,2]}))
        self.assertEqual(row['abstract'], 'ocean state ocean')

    @patch('builtins.print')
    def test_failures_never_erase_existing_rows(self, _print):
        def fail():
            raise RuntimeError('failed source')
        rows, _, report = collect([('failed', fail), ('ok', lambda: [example()])])
        self.assertEqual(report['failed']['error'], 'RuntimeError')
        self.assertEqual(len(rows), 1)
        self.assertRaises(RuntimeError, collect, [('none', fail)], None, rows)
        self.assertRaises(RuntimeError, collect, [('empty', lambda: [])], None, rows)

    def test_scope(self):
        self.assertTrue(classify(example()))
        self.assertFalse(classify(dict(example(), title='Supplementary material for Ocean data assimilation')))
        self.assertFalse(classify(dict(example(), title='EPI-SST: epidemic forecasting with transformers', abstract='SST modeling with deep learning')))

    def test_review_doi(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / '_data'
            data.mkdir()
            target = data / 'radar.json'
            target.write_text(json.dumps(collect([('OpenAlex/a', lambda: [example()])])[0]))
            with patch.multiple(review_radar, DATA=data, RADAR=target):
                review_radar.decide('approve', '10.1234/ocean', 'editor', '已核实。', apply=True)
                self.assertEqual(json.loads(target.read_text()), [])
                self.assertTrue((data.parent / 'papers/2026/doi-10-1234-ocean/abstract.md').exists())

    def test_live_data_contract(self):
        seen = set()
        for row in json.loads((DATA / 'papers.json').read_text(encoding='utf8'))['papers']:
            seen.update(identities(row))
        for row in json.loads((DATA / 'radar.json').read_text(encoding='utf8')):
            self.assertEqual(row['review_status'], 'pending')
            self.assertFalse(identities(row) & seen, row['title'])
            seen.update(identities(row))
            if 'analysis' in row:
                parse_content(json.dumps(row['analysis']))


class ModelTests(unittest.TestCase):
    def test_numeric_model_order_and_whitelist(self):
        data = [{'id': 'MiniMax-'+m} for m in ('M3.9','M3.10','M3.10-Flash','M5-preview','Speech-12')]
        self.assertEqual(rank_models(data), ['MiniMax-M3.10', 'MiniMax-M3.10-Flash', 'MiniMax-M3.9'])

    @patch.dict('os.environ', {'MINIMAX_MODEL': ''})
    @patch('scripts.ai_generation.minimax.requests.post')
    @patch('scripts.ai_generation.minimax.requests.get')
    def test_model_fallback_and_output_validation(self, get, post):
        get.return_value.json.return_value = {'data':[{'id':'MiniMax-M4'},{'id':'MiniMax-M5'}]}
        answer = dict(summary='摘要', evidence='实验证据', method='方法', limit='局限', task='assimilation',
                      methods=['neural-operators'], applications=['other'])
        self.assertRaises(ValueError, parse_content, json.dumps(dict(answer, task='not-a-task')))
        from scripts.ai_generation.minimax import CHOICES
        answer['applications'] = [next(iter(CHOICES['applications']))]
        response = Mock(status_code=200)
        response.json.return_value = {'choices':[{'message':{'content':'<think>private</think>```json\n'+json.dumps(answer)+'\n```'}}]}
        post.side_effect = [Mock(status_code=403), response]
        result = MiniMax('dummy').analyze(example())
        self.assertEqual(result, dict(answer, model='MiniMax-M4'))
