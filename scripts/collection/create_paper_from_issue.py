#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 GitHub Issue Form event 安全创建论文目录和 abstract.md。"""

import argparse
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.utils.normalizers import normalize_arxiv
from scripts.site_generation.taxonomy import (
    classify_applications,
    classify_methods,
    classify_task,
)


FIELD_LABELS = {
    "论文标题": "title",
    "arXiv ID": "arxiv",
    "作者列表": "authors",
    "归档年份": "year",
    "发表年份": "year",
    "发表场所": "venue",
    "方法标签（可多选）": "method_tags",
    "应用标签（可多选）": "application_tags",
    "论文摘要": "abstract",
    "为什么这篇论文适合本项目？": "reason",
}

METHOD_TAGS = {
    "PINN", "Koopman", "Neural-Operator", "GNN", "Transformer",
    "4D-Var", "EnKF", "Deep-Learning", "Physics-Informed",
}
APPLICATION_TAGS = {
    "SST", "SSH", "ENSO", "Wave", "Global-Forecast",
    "Regional-Forecast", "Ocean-DA", "Deep-Ocean", "Climate",
}


def parse_issue_form(body: str) -> dict:
    """解析 GitHub Issue Form 渲染出的三级标题区块。"""
    matches = [
        match
        for match in re.finditer(r'^###\s+(.+?)\s*$', body, re.MULTILINE)
        if match.group(1).strip() in FIELD_LABELS
    ]
    parsed = {}
    for index, match in enumerate(matches):
        field = FIELD_LABELS.get(match.group(1).strip())
        if not field:
            continue
        end = matches[index + 1].start() if index + 1 < len(matches) else len(body)
        parsed[field] = body[match.end():end].strip()
    return parsed


def parse_selected_tags(value: str, allowed: set) -> list:
    selected = []
    for match in re.finditer(r'^- \[[xX]\]\s+(.+?)\s*$', value, re.MULTILINE):
        label = re.split(r'[（(]', match.group(1), maxsplit=1)[0].strip()
        if label in allowed and label not in selected:
            selected.append(label)
    return selected


def parse_authors(value: str) -> list:
    return [author.strip() for author in re.split(r'[,，;；]', value) if author.strip()]


def arxiv_year(arxiv_id: str) -> int:
    yy = int(arxiv_id[:2])
    return 2000 + yy if yy < 90 else 1900 + yy


def validate_submission(fields: dict) -> dict:
    required = ["title", "arxiv", "authors", "year", "venue", "abstract", "reason"]
    missing = [key for key in required if not fields.get(key) or fields[key] == "_No response_"]
    if missing:
        raise ValueError(f"Issue 缺少必填字段: {', '.join(missing)}")

    arxiv_id = normalize_arxiv(fields['arxiv'])
    if not arxiv_id:
        raise ValueError(f"无效 arXiv ID: {fields['arxiv']!r}")

    year = int(fields['year']) if re.fullmatch(r'\d{4}', fields['year']) else 0
    expected_year = arxiv_year(arxiv_id)
    if year != expected_year:
        raise ValueError(f"归档年份 {year or fields['year']!r} 与 arXiv ID 年份 {expected_year} 不一致")

    authors = parse_authors(fields['authors'])
    method_tags = parse_selected_tags(fields.get('method_tags', ''), METHOD_TAGS)
    application_tags = parse_selected_tags(fields.get('application_tags', ''), APPLICATION_TAGS)
    if not authors:
        raise ValueError("作者列表不能为空")
    if not method_tags or not application_tags:
        raise ValueError("方法标签和应用标签都至少选择一项")

    return {
        **fields,
        "arxiv": arxiv_id,
        "year": year,
        "authors": authors,
        "method_tags": method_tags,
        "application_tags": application_tags,
    }


def render_abstract(data: dict) -> str:
    classification_input = {
        "title": data['title'],
        "abstract_preview": data['abstract'],
        "method_tags": data['method_tags'],
        "application_tags": data['application_tags'],
    }
    metadata = {
        "title": data['title'],
        "arXiv": data['arxiv'],
        "authors": data['authors'],
        "year": data['year'],
        "source": "arXiv",
        "venue": data['venue'],
        "method_tags": data['method_tags'],
        "application_tags": data['application_tags'],
        "difficulty": "★★★☆☆",
        "importance": "★★★☆☆",
        "read_status": "unread",
        "date_collected": date.today().isoformat(),
        "task": classify_task(classification_input).key,
        "method_categories": [
            category.key for category in classify_methods(classification_input)
        ],
        "application_categories": [
            category.key for category in classify_applications(classification_input)
        ],
        "review_status": "pending",
        "discovery_source": "github_issue",
    }
    frontmatter = yaml.safe_dump(
        metadata, allow_unicode=True, default_flow_style=False, sort_keys=False
    ).strip()
    authors = ", ".join(data['authors'])
    methods = ", ".join(data['method_tags'])
    applications = ", ".join(data['application_tags'])

    return f"""---
{frontmatter}
---

# {data['title']}

## 基本信息

- **论文链接**: https://arxiv.org/abs/{data['arxiv']}
- **作者**: {authors}
- **年份**: {data['year']}
- **Venue**: {data['venue']}

## 一句话总结（TL;DR）

{data['reason']}

## 投稿摘要

{data['abstract']}

## 标签

- **方法**: {methods}
- **应用**: {applications}
"""


def create_paper(event_path: Path, output_root: Path) -> Path:
    event = json.loads(event_path.read_text(encoding='utf-8'))
    body = event.get('issue', {}).get('body', '')
    data = validate_submission(parse_issue_form(body))

    paper_dir = output_root / "papers" / str(data['year']) / data['arxiv']
    abstract_path = paper_dir / "abstract.md"
    if abstract_path.exists():
        print(f"论文已存在，跳过: {abstract_path}")
        return abstract_path

    paper_dir.mkdir(parents=True, exist_ok=True)
    abstract_path.write_text(render_abstract(data), encoding='utf-8')
    print(f"已创建: {abstract_path}")
    return abstract_path


def main() -> int:
    parser = argparse.ArgumentParser(description="从 GitHub Issue Form 创建论文条目")
    parser.add_argument(
        "--event-path",
        default=os.environ.get("GITHUB_EVENT_PATH", ""),
        help="GitHub event JSON 路径（默认读取 GITHUB_EVENT_PATH）",
    )
    parser.add_argument("--output-root", type=Path, default=PROJECT_ROOT)
    args = parser.parse_args()

    if not args.event_path:
        parser.error("必须提供 --event-path 或 GITHUB_EVENT_PATH")

    try:
        create_paper(Path(args.event_path), args.output_root.resolve())
    except (OSError, json.JSONDecodeError, ValueError, TypeError) as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
