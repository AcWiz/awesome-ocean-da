"""Shared, dependency-free protocol for the local console and the authorized Actions run."""
import hashlib
import json

OWNER = 'AcWiz'
OWNER_ID = 85085135
REPO = OWNER + '/awesome-ocean-da'
ACTIONS = {'approve', 'reject', 'restore', 'edit', 'analyze', 'feature', 'unfeature'}


def version(row):
    data = json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    return hashlib.sha256(data.encode()).hexdigest()[:24]


def select(payload, radar, rejected):
    action = payload['action']
    items = payload['items']
    if action not in ACTIONS or not isinstance(items, list) or not 1 <= len(items) <= (8 if action == 'analyze' else 20):
        raise ValueError('每次选择 1–20 篇；重新分析最多 8 篇。')
    if action == 'edit' and len(items) != 1:
        raise ValueError('一次只能编辑一篇。')
    rows = [r['record'] for r in rejected if r.get('record')] if action == 'restore' else radar
    index = {r['paper_url']: r for r in rows if r.get('review_status') == 'pending'}
    selected = []
    for request in items:
        row = index.pop(request['url'], None)
        if not row or request['version'] != version(row):
            raise ValueError('候选已被更新、处理或重复选择。请刷新列表再试。')
        selected.append((row, request))
    return selected
