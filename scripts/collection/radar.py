"""Collect a persistent, unreviewed feed; never modify curated paper notes."""
import argparse
from datetime import date, datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import time
import unicodedata

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from scripts.ai_generation.minimax import MiniMax
from scripts.ai_generation.priority import prioritize
from scripts.collection.collect_papers import ArxivSearchBackend, score_relevance
from scripts.search_strategy import SearchTopic, METHOD_TAGS, APPLICATION_TAGS
from scripts.site_generation.taxonomy import classify_task, classify_applications, classify_methods
from scripts.utils.normalizers import normalize_arxiv
from scripts.utils.paper_schema import extract_tags_from_text

DATA = Path(__file__).resolve().parents[2] / '_data'
RADAR = DATA / 'radar.json'
ARXIV = {
    'assimilation': '(abs:ocean OR abs:oceanic OR abs:"sea surface") AND (abs:"data assimilation" OR abs:"state estimation" OR abs:reanalysis OR abs:4DVarNet)',
    'forecast': '(ti:ocean OR ti:oceanic OR ti:oceans) AND (abs:learning OR abs:neural OR abs:forecasting OR abs:prediction OR abs:generative)',
    'surface': '(ti:"sea surface" OR ti:altimetry OR ti:SWOT OR ti:"sea level" OR ti:SST) AND (abs:learning OR abs:neural OR abs:reconstruction OR abs:interpolation)',
    'subsurface': '(abs:"ocean state" OR abs:"ocean currents" OR abs:"ocean temperature" OR abs:"Argo floats") AND (abs:learning OR abs:neural OR abs:reconstruction)',
    'coastal': '(ti:coastal OR ti:"storm surge" OR ti:"ocean wave" OR ti:"wave height" OR ti:"sea ice") AND (abs:learning OR abs:neural OR abs:assimilation)',
    'climate': '(ti:ENSO OR ti:"El Nino" OR ti:"marine heatwaves" OR ti:"marine heatwave") AND (abs:learning OR abs:neural OR abs:forecast)',
    'operators': 'abs:ocean AND (abs:"neural operator" OR abs:Koopman OR abs:"foundation model" OR abs:"graph neural" OR abs:"diffusion model" OR abs:"physics informed")',
}
OPENALEX = {
    'assimilation': 'ocean data assimilation|ocean reanalysis|ocean state estimation|ocean state reconstruction',
    'forecast': 'ocean forecasting|ocean prediction|ocean modeling deep learning|ocean foundation model',
    'surface': 'sea surface temperature prediction|sea surface height reconstruction|sea surface height mapping|sea level deep learning',
    'coastal': 'marine heatwave prediction|storm surge deep learning|sea ice forecasting|wave height prediction',
}


def clean(text):
    return ' '.join(re.sub('<[^>]+>', ' ', text or '').split())


def identities(paper):
    title = re.sub(r'[\W_]', '', unicodedata.normalize('NFKC', paper['title']).casefold())
    keys = {'title:' + title} if title else set()
    doi = re.sub(r'^https?://(?:dx\.)?doi.org/', '', paper.get('doi', '').lower().strip())
    if doi:
        keys.add('doi:' + doi)
    for value in (paper.get('arxiv'), doi.removeprefix('10.48550/arxiv.')):
        arxiv = normalize_arxiv(value)
        if arxiv:
            keys.add('arxiv:' + arxiv)
    return keys


def from_arxiv(row):
    ident = normalize_arxiv(row.entry_id)
    if not ident:
        return None
    return dict(arxiv=ident, doi=row.doi or '', title=clean(row.title), abstract=clean(row.summary),
                authors=[str(a) for a in row.authors], published_date=row.published.date().isoformat(),
                paper_url='https://arxiv.org/abs/' + ident, source='arXiv', venue=row.journal_ref or 'arXiv')


def from_alex(row):
    doi = (row.get('doi') or '').lower().removeprefix('https://doi.org/')
    if not re.fullmatch(r'10\.\d{4,9}/[^\s<>]+', doi):
        return None
    words = [(pos, word) for word, indices in (row.get('abstract_inverted_index') or {}).items() for pos in indices]
    abstract = clean(' '.join(word for _, word in sorted(words)))
    source = (row.get('primary_location') or {}).get('source') or {}
    arxiv = normalize_arxiv(doi.removeprefix('10.48550/arxiv.')) or ''
    return dict(arxiv=arxiv, doi=doi, title=clean(row.get('title')), abstract=abstract,
                authors=[a['author']['display_name'] for a in row['authorships'] if a['author'].get('display_name')],
                published_date=row['publication_date'], paper_url='https://doi.org/' + doi,
                source='OpenAlex', venue=source.get('display_name') or 'DOI')


def search(start, end, pages):
    arxiv = ArxivSearchBackend()
    session = requests.Session()
    session.mount('https://', HTTPAdapter(max_retries=Retry(total=2, backoff_factor=2,
                  status_forcelist=[429, 500, 502, 503, 504], respect_retry_after_header=False)))
    for name, query in ARXIV.items():
        window = f'submittedDate:[{start:%Y%m%d}0000 TO {end:%Y%m%d}2359]'
        topic = SearchTopic(name, f'({query}) AND {window}')
        yield 'arXiv/' + name, lambda t=topic: map(from_arxiv, arxiv.search(t, pages * 100))
    for name, query in OPENALEX.items():
        def fetch(q=query):
            for page in range(1, pages + 1):
                time.sleep(1)
                params = {'filter': f'from_publication_date:{start},to_publication_date:{end},title.search:{q},is_retracted:false,type:article|preprint|review|book-chapter',
                          'per_page': 100, 'page': page, 'sort': 'publication_date:desc',
                          'select': 'title,doi,publication_date,authorships,abstract_inverted_index,primary_location'}
                response = session.get('https://api.openalex.org/works', params=params, timeout=(10, 45))
                response.raise_for_status()
                rows = response.json()['results']
                yield from map(from_alex, rows)
                if len(rows) < 100:
                    break
        yield 'OpenAlex/' + name, fetch


def classify(row):
    title, abstract = row['title'], row['abstract']
    d = score_relevance(title, abstract, min_score=10)
    if not title or not d.accepted or not (d.forecast_hits or d.assimilation_hits):
        return False
    ocean = r'ocean|sea[ -]|marine heat|coastal|altimetr|\b(ENSO|SWOT|El Ni.o|Argo floats)\b|wave height|storm surge|air.sea'
    if not re.search(ocean, title, re.I):
        if not re.search(ocean, abstract, re.I) or not re.search(
            r'assimilation|4D.var|4DVar|state estimation|\b(SSH|SST)\b|reconstruction|interpolation|salinity', title, re.I
        ):
            return False
    if re.search(r'\b(supplementary|supporting information|correction:|erratum|code for|data for the|'
                 r'source data|ship detection|object detection|oil spill|marine debris|marine robotics|'
                 r'path planning|fuel waste|fishing|epidemic|pediatric|asthma|rainfall|precipitation|'
                 r'fish species|phytoplankton density|traffic|autonomous underwater vehicle maneuvering)\b', title, re.I):
        return False
    if re.match(r'^(correction|retraction|corrigendum)\s*:', title, re.I):
        return False
    text = title + ' ' + abstract
    fields = {'title': title, 'abstract_preview': abstract, 'method_tags': extract_tags_from_text(text, METHOD_TAGS),
              'application_tags': extract_tags_from_text(text, APPLICATION_TAGS)}
    row.update(task=classify_task(fields).key, methods=[c.key for c in classify_methods(fields)],
               applications=[c.key for c in classify_applications(fields)], score=d.score,
               signals=list(d.reasons), review_status='pending')
    return True


def merge(records, blocked, searches, start, end):
    by_key, abstracts, report = {}, {}, {}
    result = []
    for row in records:
        keys = identities(row)
        if not keys & blocked:
            result.append(row)
            by_key.update(dict.fromkeys(keys, row))
    for topic, fetch in searches:
        stats = report[topic] = {'scanned': 0, 'new': 0}
        try:
            for row in fetch():
                stats['scanned'] += 1
                if not row or not (str(start) <= row['published_date'] <= str(end)):
                    continue
                keys = identities(row)
                if keys & blocked:
                    continue
                existing = next((by_key[k] for k in sorted(keys) if k in by_key), None)
                if existing is None:
                    if not classify(row):
                        continue
                    existing = row.copy()
                    existing.pop('abstract')
                    existing['queries'] = []
                    result.append(existing)
                    stats['new'] += 1
                for key in ('arxiv', 'doi'):
                    if not existing[key] and row[key]:
                        existing[key] = row[key]
                by_key.update(dict.fromkeys(keys, existing))
                existing['queries'] = sorted(set(existing['queries']) | {topic})
                url = existing['paper_url']
                if len(row['abstract']) > len(abstracts.get(url, '')):
                    abstracts[url] = row['abstract'][:6500]
        except Exception as exc:
            stats['error'] = type(exc).__name__
            print('::warning::', topic, stats['error'])
        print(topic, stats, flush=True)
    if not any('error' not in r for r in report.values()) or not any(r['scanned'] for r in report.values()):
        raise RuntimeError('All sources failed; preserving previous feed')
    result.sort(key=lambda r: (r['published_date'], r['score'], r['title']), reverse=True)
    return result, abstracts, report


def analyze(rows, abstracts, limit, key):
    if limit and not key:
        print('::warning::MINIMAX_API_KEY missing; collecting without AI')
    if not key or not limit:
        return 0
    last = next((r['analysis']['model'] for r in rows if 'analysis' in r), None)
    client = MiniMax(key, last)
    candidates = [r for r in rows if 'analysis' not in r and len(abstracts.get(r['paper_url'], '')) > 100]
    # Prioritize current work, reserving slots for high-scoring earlier papers.
    recent = candidates[:(limit + 1) // 2]
    backlog = sorted(candidates[len(recent):], key=lambda r: r['score'], reverse=True)
    errors = 0
    for row in (recent + backlog)[:limit]:
        try:
            analysis = client.analyze({'title': row['title'], 'abstract': abstracts[row['paper_url']]})
            row['analysis'] = analysis
            print('Analyzed', row['paper_url'], analysis['model'], flush=True)
        except (requests.RequestException, RuntimeError, ValueError) as exc:
            errors += 1
            print('::warning::Analysis deferred:', type(exc).__name__, flush=True)
            if errors >= 2:
                break
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--backfill', action='store_true')
    parser.add_argument('--days', type=int, default=45)
    parser.add_argument('--until', type=date.fromisoformat, default=datetime.now(timezone.utc).date())
    parser.add_argument('--pages', type=int, choices=range(1, 6), default=2)
    parser.add_argument('--limit', type=int, choices=range(0, 41), default=8)
    args = parser.parse_args()
    if not 1 <= args.days <= 730:
        parser.error('days must be 1..730')
    start, end = args.until - timedelta(days=args.days - 1), args.until
    catalog = json.loads((DATA / 'papers.json').read_text(encoding='utf8'))['papers']
    decisions = json.loads((DATA / 'review_decisions.json').read_text(encoding='utf8'))['rejected']
    blocked = {k for row in catalog for k in identities(row)}
    for decision in decisions:
        blocked.update(identities({'title': decision.get('title', ''), 'arxiv': decision.get('arxiv_id'), 'doi': decision.get('doi', '')}))
    old = json.loads(RADAR.read_text(encoding='utf8')) if RADAR.exists() else []
    rows, abstracts, report = merge(old, blocked, search(start, end, args.pages), start, end)
    # Revisit an earlier month on each run so older candidates can receive analyses too.
    if args.backfill:
        end2 = start - timedelta(days=1 + (end.toordinal() % 12) * 30)
        start2 = end2 - timedelta(days=29)
        try:
            rows, older, extra = merge(rows, blocked, search(start2, end2, args.pages), start2, end2)
            abstracts.update(older)
            report.update({'archive/' + k: v for k, v in extra.items()})
        except RuntimeError:
            print('::warning::Backfill unavailable; keeping current results')
    errors = analyze(rows, abstracts, args.limit, os.getenv('MINIMAX_API_KEY'))
    if args.limit:
        prioritize(rows, abstracts, os.getenv('MINIMAX_API_KEY'))
    temp = RADAR.with_suffix('.tmp')
    temp.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    temp.replace(RADAR)
    status = {'collected_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
              'start': str(start), 'end': str(end), 'analysis_errors': errors, 'queries': report}
    (DATA / 'collection.json').write_text(json.dumps(status, indent=2) + '\n', encoding='utf8')
    summary = f'{start} → {end}: {sum(r["scanned"] for r in report.values())} hits, {len(rows)} candidates, {sum("analysis" in r for r in rows)} analyzed, {errors} AI errors.'
    print(summary)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf8') as output:
            print(summary, '\n```json', json.dumps(report, indent=2), '```', sep='\n', file=output)


if __name__ == '__main__':
    main()
