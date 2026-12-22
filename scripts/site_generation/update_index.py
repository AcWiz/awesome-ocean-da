# -*- coding: utf-8 -*-
"""从 abstract.md 更新结构化论文索引。"""

from datetime import date, datetime
import json
import re
import sys
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).parent.parent.parent
PAPERS_DIR = PROJECT_ROOT / "papers"
OUTPUT_FILE = PROJECT_ROOT / "_data" / "papers.json"

sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from utils.normalizers import normalize_arxiv, normalize_tag
from utils.tag_config import get_canonical_tag
from site_generation.taxonomy import (
    classify_applications,
    classify_methods,
    classify_task,
)


def infer_date_from_arxiv(arxiv_id: str) -> str:
    """从 arXiv ID 推断日期 (YYMM.XXXX 格式)"""
    if not arxiv_id:
        return ""
    # 匹配 YYMM.XXXX 或 YYMM.NNNNNvV 格式
    match = re.match(r'(\d{4})', arxiv_id)
    if match:
        yy = int(match.group(1)[:2])
        mm = int(match.group(1)[2:4])
        year = 2000 + yy if yy < 90 else 1900 + yy
        month = max(1, min(12, mm))  # 限制在 1-12
        return f"{year}-{month:02d}-01"
    return ""


def normalize_date(value: object) -> str:
    if isinstance(value, (date, datetime)):
        return value.isoformat()[:10]
    return str(value or "").strip()


def parse_abstract_md(file_path: Path) -> dict:
    """解析 abstract.md，提取 YAML front matter 和内容"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    if not content.startswith('---'):
        raise ValueError(f"缺少 YAML front matter: {file_path}")

    parts = content.split('---', 2)
    if len(parts) < 3:
        raise ValueError(f"YAML front matter 未闭合: {file_path}")

    try:
        metadata = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as exc:
        raise ValueError(f"YAML front matter 无效: {file_path}: {exc}") from exc

    if not isinstance(metadata, dict):
        raise ValueError(f"YAML front matter 必须是对象: {file_path}")

    return metadata, parts[2].strip()


def _extract_preview(body: str) -> str:
    """从论文摘要/总结内容中提取预览文本。

    优先提取 TL;DR 部分（abstract.md 的第2节），否则取前200字。
    """
    import re
    lines = body.split('\n')
    for i, line in enumerate(lines):
        if 'TL;DR' in line or 'tl;dr' in line.lower():
            # 找到 TL;DR 行后，找下一段非空内容
            for j in range(i + 1, len(lines)):
                next_line = lines[j].strip()
                if next_line and not next_line.startswith('#'):
                    # 清理 Markdown 格式符号
                    preview = re.sub(r'[#*`]', '', next_line).strip()
                    return preview[:200]

    # 回退：找第一个非标题段落
    for line in lines:
        line = line.strip()
        if line and not line.startswith('#') and len(line) > 20:
            preview = re.sub(r'[#*`]', '', line).strip()
            return preview[:200]

    # 最后回退：前200字
    preview = re.sub(r'[#*`]', '', body).strip()[:200]
    return preview


def scan_papers() -> list:
    """扫描所有论文目录"""
    papers = []

    for year_dir in sorted(PAPERS_DIR.iterdir(), reverse=True):
        if not year_dir.is_dir() or not year_dir.name.isdigit():
            continue

        year = int(year_dir.name)

        for paper_dir in sorted(year_dir.iterdir()):
            if not paper_dir.is_dir():
                continue

            abstract_file = paper_dir / "abstract.md"
            if not abstract_file.exists():
                continue

            metadata, body = parse_abstract_md(abstract_file)

            arxiv_id = normalize_arxiv(metadata.get('arXiv', '')) or ''
            date_collected = normalize_date(metadata.get('date_collected', ''))
            published_date = normalize_date(metadata.get('published_date', ''))
            if not published_date and arxiv_id:
                published_date = infer_date_from_arxiv(arxiv_id)

            paper_info = {
                'path': paper_dir.relative_to(PROJECT_ROOT).as_posix(),
                'year': year,
                'title': metadata.get('title', paper_dir.name),
                'arxiv': arxiv_id,
                'authors': metadata.get('authors', []),
                'source': metadata.get('source', 'arXiv'),
                'venue': metadata.get('venue', ''),
                'method_tags': metadata.get('method_tags', []),
                'application_tags': metadata.get('application_tags', []),
                'date_collected': date_collected,
                'published_date': published_date,
                'date_precision': 'day' if metadata.get('published_date') else ('month' if arxiv_id else 'year'),
                'updated_date': normalize_date(metadata.get('updated_date', '')),
                'paper_url': metadata.get('paper_url', '') or (
                    f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else ''
                ),
                'pdf_url': metadata.get('pdf_url', '') or (
                    f"https://arxiv.org/pdf/{arxiv_id}.pdf" if arxiv_id else ''
                ),
                'doi': metadata.get('doi') or '',
                'read_status': metadata.get('read_status', ''),
                'review_status': metadata.get('review_status', 'approved'),
                'discovery_source': metadata.get('discovery_source', 'legacy'),
                'reviewed_at': normalize_date(metadata.get('reviewed_at', '')),
                'reviewed_by': metadata.get('reviewed_by', ''),
                'arxiv_categories': metadata.get('arxiv_categories', []),
                'primary_category': metadata.get('primary_category', ''),
                'relevance_score': metadata.get('relevance_score'),
                'collection_queries': metadata.get('collection_queries', []),
                'collection_reasons': metadata.get('collection_reasons', []),
                'task': metadata.get('task', ''),
                'method_categories': metadata.get('method_categories', []),
                'application_categories': metadata.get('application_categories', []),
            }

            # 提取摘要预览：优先从 TL;DR 部分提取，否则取前200字
            abstract_preview = _extract_preview(body)
            paper_info['abstract_preview'] = abstract_preview
            paper_info['task'] = classify_task(paper_info).key
            paper_info['method_categories'] = [
                category.key for category in classify_methods(paper_info)
            ]
            paper_info['application_categories'] = [
                category.key for category in classify_applications(paper_info)
            ]

            papers.append(paper_info)

    return papers


def generate_statistics(papers: list) -> dict:
    """生成统计信息"""
    stats = {
        'total': len(papers),
        'by_year': {},
        'by_method': {},
        'by_application': {},
    }

    for paper in papers:
        # 按年份统计
        year = paper['year']
        stats['by_year'][year] = stats['by_year'].get(year, 0) + 1

        # 按方法统计
        method_tags = {
            get_canonical_tag(normalize_tag(tag)) for tag in paper['method_tags']
        }
        for canonical in sorted(method_tags):
            stats['by_method'][canonical] = stats['by_method'].get(canonical, 0) + 1

        # 按应用统计
        application_tags = {
            get_canonical_tag(normalize_tag(tag)) for tag in paper['application_tags']
        }
        for canonical in sorted(application_tags):
            stats['by_application'][canonical] = stats['by_application'].get(canonical, 0) + 1

    return stats


def _resolve_last_updated(papers: list) -> str:
    """内容未变化时保留时间戳，使生成过程保持幂等。"""
    if OUTPUT_FILE.exists():
        try:
            existing = json.loads(OUTPUT_FILE.read_text(encoding='utf-8'))
            if existing.get('papers') == papers and existing.get('last_updated'):
                return existing['last_updated']
        except (OSError, json.JSONDecodeError):
            pass

    return datetime.now().astimezone().isoformat(timespec='seconds')


def update_index():
    """更新索引文件"""
    print("扫描论文目录...")
    papers = scan_papers()
    print(f"找到 {len(papers)} 篇论文")

    stats = generate_statistics(papers)

    # 确保输出目录存在
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    # 写入 JSON 索引
    data = {
        'papers': papers,
        'statistics': stats,
        'last_updated': _resolve_last_updated(papers),
    }

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"索引已更新: {OUTPUT_FILE}")
    print(f"  - 总论文数: {stats['total']}")
    print(f"  - 年份分布: {stats['by_year']}")
    print(f"  - 方法分布: {list(stats['by_method'].keys())[:5]}...")
    print(f"  - 应用分布: {list(stats['by_application'].keys())[:5]}...")


if __name__ == "__main__":
    update_index()
