"""Move one pending radar result to the curated notes or the rejection ledger."""
import argparse
from datetime import date
import json
from pathlib import Path
import re

from scripts.collection.radar import DATA, RADAR
from scripts.collection.review_candidate import render_abstract, load_decisions


def decide(action, identifier, reviewer, comment, apply=False, *, enrichment=None):
    if not reviewer.strip() or not comment.strip():
        raise ValueError('请填写审核人和人工总结或拒绝原因')
    rows = json.loads(RADAR.read_text(encoding='utf8'))
    matches = [r for r in rows if identifier and identifier in (r['arxiv'], r['doi'], r['paper_url'])]
    if len(matches) != 1 or matches[0]['review_status'] != 'pending':
        raise ValueError('未找到唯一的待审条目')
    row = {**matches[0], **(enrichment or {})}
    today = date.today().isoformat()
    if action == 'reject':
        dest = DATA / 'review_decisions.json'
        decisions = load_decisions(dest)
        decisions['rejected'].append(dict(title=row['title'], arxiv_id=row['arxiv'], doi=row['doi'],
                                          reason=comment, decided_at=today, reviewed_by=reviewer, record=row))
        text = json.dumps(decisions, ensure_ascii=False, indent=2) + '\n'
    else:
        ai = {**row.get('analysis', {}), **row.get('editor', {})}
        year = date.fromisoformat(row['published_date']).year
        ident = row['arxiv'] or 'doi-' + re.sub('[^a-z0-9]+', '-', row['doi'].lower()).strip('-')[:140]
        if not re.fullmatch(r'\d{4}\.\d{4,5}|doi-[a-z0-9-]+', ident):
            raise ValueError('标识符不合法')
        dest = DATA.parent / 'papers' / str(year) / ident / 'abstract.md'
        if dest.parent.exists():
            raise FileExistsError(dest.parent)
        meta = {k: row[k] for k in ('title','authors','venue','doi','source','paper_url','published_date')}
        if not meta['authors']:
            raise ValueError('缺少作者，请先核实并补充元数据')
        methods = ai.get('methods', row['methods'])
        applications = ai.get('applications', row['applications'])
        meta.update(arXiv=row['arxiv'], year=year, method_tags=methods, application_tags=applications,
                    method_categories=methods, application_categories=applications, task=ai.get('task', row['task']),
                    reviewed_at=today, reviewed_by=reviewer, date_collected=today, read_status='skim',
                    discovery_source='manual', review_status='approved', collection_queries=row['queries'])
        body = f"# {row['title']}\n\n[论文原文]({row['paper_url']})\n\n## 一句话总结（TL;DR）\n\n{comment}"
        sections = [f'- {label}：{ai[k]}' for k, label in [('method', '方法'), ('evidence', '结果'), ('limit', '局限')] if ai.get(k)]
        if sections:
            credit = ai.get('model', '') + (' · 人工编辑' if row.get('editor') else ' 自动生成')
            body += '\n\n## 摘要解读（' + credit.strip(' ·') + '）\n\n' + '\n'.join(sections)
        text = render_abstract(meta, body)
    print(action, row['title'], '→', dest)
    if apply:
        if action == 'approve':
            dest.parent.mkdir(parents=True)
        dest.write_text(text, encoding='utf8')
        rows.remove(matches[0])
        RADAR.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['approve','reject'])
    parser.add_argument('identifier')
    parser.add_argument('--reviewer', required=True)
    parser.add_argument('--comment', required=True)
    parser.add_argument('--apply', action='store_true')
    decide(**vars(parser.parse_args()))
