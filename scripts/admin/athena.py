"""Re-fetch an abstract by a stable identifier, never by a caller-supplied URL."""
from contextlib import redirect_stdout
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote

import requests
from scripts.ai_generation.minimax import MiniMax
from scripts.collection.radar import ArxivSearchBackend, clean, from_alex
from scripts.utils.normalizers import normalize_arxiv


def abstract_for(row, backend=None):
    arxiv = normalize_arxiv(row.get('arxiv'))
    if arxiv:
        try:
            backend = backend or ArxivSearchBackend()
            query = backend.arxiv.Search(id_list=[arxiv], max_results=1)
            paper = next(backend.client.results(query))
            if normalize_arxiv(paper.entry_id) == arxiv and len(clean(paper.summary)) > 100:
                return clean(paper.summary)[:6500]
        except Exception:
            pass
    doi = row.get('doi', '').strip().lower()
    if re.fullmatch(r'10\.\d{4,9}/[^\s<>]{1,220}', doi):
        encoded = quote(doi, safe='/')
        for url in ('https://api.openalex.org/works/https://doi.org/' + encoded,
                    'https://api.crossref.org/works/' + encoded):
            try:
                response = requests.get(url, timeout=(8, 25), allow_redirects=False)
                response.raise_for_status()
                data = response.json()
                if 'message' in data:
                    if data['message']['DOI'].lower() != doi:
                        continue
                    abstract = clean(data['message'].get('abstract'))
                else:
                    work = from_alex(data)
                    if not work or work['doi'] != doi:
                        continue
                    abstract = work['abstract']
                if len(abstract) > 100:
                    return abstract[:6500]
            except (requests.RequestException, ValueError, KeyError, TypeError, AttributeError):
                continue
    raise ValueError('来源没有可用摘要或暂时无法访问，请打开原文核对。')


def main():
    # Single request over SSH stdin, no public port or GitHub credentials on Athena.
    try:
        request = json.load(sys.stdin)
        with redirect_stdout(sys.stderr):
            abstract = abstract_for(request)
            result = {'abstract': abstract}
            if request.get('analyze') is True:
                key = (Path.cwd().parent / 'minimax.key').read_text().strip()
                result['analysis'] = MiniMax(key).analyze({'title': request['title'][:800], 'abstract': abstract})
    except Exception:
        result = {'error': '未能读取摘要或完成解读，请核对原文，或稍后重新尝试。'}
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
