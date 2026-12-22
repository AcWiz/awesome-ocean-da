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


def source_for(row, backend=None, need_authors=False):
    """Only take bibliographic data from an exact ID match. A missing abstract need not hide authors."""
    result = {'abstract': '', 'authors': [], 'venue': '', 'title': ''}

    def add(abstract, authors, venue, title):
        if not result['abstract'] and len(clean(abstract)) > 100:
            result['abstract'] = clean(abstract)[:6500]
        if not result['authors']:
            result['authors'] = [clean(a) for a in authors if clean(a)]
        result['venue'] = result['venue'] or clean(venue)
        result['title'] = result['title'] or clean(title)
        return result['abstract'] and (result['authors'] or not need_authors)

    arxiv = normalize_arxiv(row.get('arxiv'))
    if arxiv:
        try:
            backend = backend or ArxivSearchBackend()
            query = backend.arxiv.Search(id_list=[arxiv], max_results=1)
            paper = next(backend.client.results(query))
            if normalize_arxiv(paper.entry_id) == arxiv and add(
                    paper.summary, [str(a) for a in paper.authors], paper.journal_ref or 'arXiv', paper.title):
                return result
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
                    ref = data['message']
                    if ref['DOI'].lower() != doi:
                        continue
                    authors = [a.get('name') or ' '.join(filter(None, (a.get('given'), a.get('family'))))
                               for a in ref.get('author', [])]
                    if add(ref.get('abstract'), authors, (ref.get('container-title') or [''])[0],
                           (ref.get('title') or [''])[0]):
                        break
                else:
                    work = from_alex(data)
                    if work and work['doi'] == doi and add(work['abstract'], work['authors'], work['venue'], work['title']):
                        break
            except (requests.RequestException, ValueError, KeyError, TypeError, AttributeError):
                continue
    return result


def abstract_for(row, backend=None):
    abstract = source_for(row, backend)['abstract']
    if not abstract:
        raise ValueError('来源没有可用摘要或暂时无法访问，请打开原文核对。')
    return abstract


def main():
    # Single request over SSH stdin, no public port or GitHub credentials on Athena.
    try:
        request = json.load(sys.stdin)
        with redirect_stdout(sys.stderr):
            result = source_for(request, need_authors=True)
            abstract = result['abstract']
            if not abstract:
                result['notice'] = '暂时没有可核实的原始摘要，可手填总结。'
            elif request.get('analyze') is True:
                key = (Path.cwd().parent / 'minimax.key').read_text().strip()
                try:
                    result['analysis'] = MiniMax(key).analyze({'title': request['title'][:800], 'abstract': abstract})
                except Exception:
                    result['notice'] = 'AI 解读暂时不可用，请重试或手填。'
    except Exception:
        result = {'error': '未能读取摘要或完成解读，请核对原文，或稍后重新尝试。'}
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
