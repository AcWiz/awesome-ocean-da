"""Build a standalone page with a small searchable index and no runtime dependencies."""
import json
from pathlib import Path
from taxonomy import TASK_CATEGORIES, METHOD_CATEGORIES, APPLICATION_CATEGORIES

ROOT = Path(__file__).resolve().parents[2]
WEB = Path(__file__).parent / 'web'
REPO = 'https://github.com/AcWiz/awesome-ocean-da'


def compact(row):
    pending = row['review_status'] == 'pending'
    analysis = {**row.get('analysis', {}), **row.get('editor', {})}
    date = row['published_date'] or str(row.get('year', ''))
    if row.get('date_precision') == 'month':
        date = date[:7]
    url = row.get('paper_url') or ''
    if not url.startswith(('https://arxiv.org/abs/', 'https://doi.org/', 'https://openreview.net/forum?id=')):
        raise ValueError('Unknown source URL: ' + url)
    return dict(id=row.get('arxiv') or url, url=url, date=date,
                title=row['title'], authors=row['authors'], venue=row['venue'] or row['source'],
                task=analysis.get('task', row['task']), methods=analysis.get('methods') or row.get('methods') or row['method_categories'],
                applications=analysis.get('applications') or row.get('applications') or row['application_categories'],
                tags=row.get('method_tags', []) + row.get('application_tags', []),
                note='' if pending else REPO + '/blob/master/' + row['path'] + '/abstract.md',
                preview=analysis.get('summary') or row.get('abstract_preview', '').lstrip('> '),
                analysis=analysis if any(analysis.get(k) for k in ('method','limit','evidence')) else None,
                priority=row.get('priority'), featured=row.get('featured', False),
                doi=row.get('doi', ''), sources=sorted({q.split('/')[0] for q in row.get('queries', [])}))


def main():
    catalog = json.loads((ROOT / '_data/papers.json').read_text(encoding='utf8'))
    feed = json.loads((ROOT / '_data/radar.json').read_text(encoding='utf8'))
    labels = [{c.key: c.label for c in group} for group in (TASK_CATEGORIES, METHOD_CATEGORIES, APPLICATION_CATEGORIES)]
    status_path = ROOT / '_data/collection.json'
    status = json.loads(status_path.read_text(encoding='utf8')) if status_path.exists() else {}
    data = {'lastScan': status.get('collected_at', '')[:10], 'papers': [compact(p) for p in catalog['papers'] + feed], 'labels': labels}
    html = (WEB / 'index.html').read_text(encoding='utf8')
    html = html.replace('/*CSS*/', (WEB / 'site.css').read_text(encoding='utf8'))
    html = html.replace('/*JS*/', (WEB / 'site.js').read_text(encoding='utf8'))
    html = html.replace('/*DATA*/', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c'))
    output = ROOT / '_site'
    output.mkdir(exist_ok=True)
    (output / 'index.html').write_text(html, encoding='utf8')
    # Single public snapshot for the standby: no API token or git access needed.
    mirror = dict(papers=catalog, radar=feed, collection=status,
                  review_decisions=json.loads((ROOT / '_data/review_decisions.json').read_text(encoding='utf8')))
    (output / 'mirror.json').write_text(json.dumps(mirror, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
    print('Built site:', len(data['papers']), 'entries')


if __name__ == '__main__':
    main()
