"""Run only in an isolated CI checkout. One Git commit after all checks is the transaction."""
from datetime import date
import json
import os

from scripts.admin.athena import abstract_for
from scripts.admin.protocol import OWNER, OWNER_ID, REPO, select
from scripts.ai_generation.minimax import CHOICES, MiniMax
from scripts.ai_generation.priority import prioritize
from scripts.collection import review_radar
from scripts.collection.radar import ArxivSearchBackend, identities


def text(value, limit, required=True):
    if not isinstance(value, str) or len(value) > limit or (required and not value.strip()):
        raise ValueError(f'文字必填且最多 {limit} 字。')
    return ' '.join(value.split())


def edit(row, patch):
    if not isinstance(patch, dict) or not patch:
        raise ValueError('没有编辑内容')
    edited = row.setdefault('editor', {})
    for k, v in patch.items():
        if k in ('title', 'venue'):
            row[k] = text(v, 800 if k == 'title' else 400)
        elif k == 'authors':
            if not isinstance(v, list) or not 1 <= len(v) <= 300:
                raise ValueError('请核实作者')
            row[k] = [text(a, 250) for a in v]
        elif k in ('summary', 'method', 'evidence', 'limit'):
            edited[k] = text(v, 600, required=False)
        elif k == 'task' and v in CHOICES[k]:
            edited[k] = v
        elif k in ('methods', 'applications') and isinstance(v, list) and 1 <= len(v) <= 6 and set(v) <= CHOICES[k].keys():
            edited[k] = list(dict.fromkeys(v))
        else:
            raise ValueError('非法字段或分类')
    if 'title' in patch:
        row.pop('priority', None)
    edited.update(by=OWNER, date=date.today().isoformat())


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


def execute(payload, reviewer):
    if reviewer != OWNER:
        raise PermissionError('需要仓库所有者授权')
    path = review_radar.RADAR
    ledger = review_radar.DATA / 'review_decisions.json'
    rows = json.loads(path.read_text(encoding='utf8'))
    decisions = json.loads(ledger.read_text(encoding='utf8'))
    rejected = decisions['rejected']
    selected = select(payload, rows, rejected)
    action = payload['action']
    if action == 'analyze':
        client = MiniMax(os.environ['MINIMAX_API_KEY'])
        backend = ArxivSearchBackend()
        abstracts = {}
        failures = 0
        for row, _ in selected:
            try:
                abstract = abstract_for(row, backend)
                analysis = client.analyze({'title': row['title'], 'abstract': abstract})
            except Exception as exc:
                failures += 1
                print('::warning::Abstract or model unavailable:', row['paper_url'], type(exc).__name__)
                continue
            row['analysis'] = analysis
            row.pop('priority', None)
            abstracts[row['paper_url']] = abstract
        if failures == len(selected):
            raise ValueError('所有摘要或模型请求失败，未写入任何更改。')
        prioritize([r for r, _ in selected if r['paper_url'] in abstracts], abstracts, os.environ['MINIMAX_API_KEY'])
        print('Successful analyses:', len(abstracts), 'unavailable:', failures)
    elif action == 'restore':
        catalog = json.loads((review_radar.DATA / 'papers.json').read_text(encoding='utf8'))['papers']
        seen = {k for r in catalog + rows for k in identities(r)}
        for row, _ in selected:
            if seen & identities(row):
                raise ValueError('记录已经存在于馆藏或待审列表中')
            seen.update(identities(row))
            rejected.remove(next(d for d in rejected if d.get('record') is row))
            rows.append(row)
        rows.sort(key=lambda r: (r['published_date'], r['score'], r['title']), reverse=True)
        write(ledger, decisions)
    elif action in ('approve', 'reject'):
        comments = [text(i.get('comment'), 600) for _, i in selected]
        if action == 'approve' and any(not r['authors'] for r, _ in selected):
            raise ValueError('请先补充作者')
        for (row, _), comment in zip(selected, comments):
            review_radar.decide(action, row['paper_url'], reviewer, comment, apply=True)
        return
    elif action == 'edit':
        edit(selected[0][0], selected[0][1]['patch'])
    else:
        for row, _ in selected:
            row['featured'] = action == 'feature'
    write(path, rows)


if __name__ == '__main__':
    if (os.environ.get('GITHUB_REPOSITORY') != REPO or os.environ.get('GITHUB_REF') != 'refs/heads/master'
            or os.environ.get('GITHUB_ACTOR_ID') != str(OWNER_ID)):
        raise PermissionError('Not an authorized review run')
    execute(json.loads(os.environ['REVIEW_PAYLOAD']), os.environ['GITHUB_ACTOR'])
