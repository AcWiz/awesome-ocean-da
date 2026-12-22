# -*- coding: utf-8 -*-
"""使用共享分类规则生成按方法、按应用的完整索引。"""

from collections import defaultdict
from datetime import date
import json
from pathlib import Path
import re
import sys
from typing import Callable, Mapping, Sequence


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from site_generation.common import get_last_updated_date  # noqa: E402
from site_generation.taxonomy import (  # noqa: E402
    APPLICATION_CATEGORIES,
    METHOD_CATEGORIES,
    Category,
    classify_applications,
    classify_methods,
    classify_task,
)
from utils.normalizers import normalize_arxiv  # noqa: E402


PAPERS_JSON = PROJECT_ROOT / "_data" / "papers.json"
OUTPUT_METHOD = PROJECT_ROOT / "papers" / "by-method.md"
OUTPUT_APPLICATION = PROJECT_ROOT / "papers" / "by-application.md"


def escape_cell(value: object) -> str:
    return " ".join(str(value or "").split()).replace("|", r"\|")


def heading_anchor(label: str) -> str:
    """近似 GitHub Markdown 的标题锚点规则。"""
    anchor = re.sub(r"[^\w\s\-\u3400-\u9fff]", "", label.lower(), flags=re.UNICODE)
    return re.sub(r"[\s_]+", "-", anchor).strip("-")


def paper_sort_key(paper: Mapping) -> tuple:
    selected = date.min
    for field in ("date_collected", "published_date"):
        try:
            selected = date.fromisoformat(str(paper.get(field, "")))
            break
        except ValueError:
            continue
    return (
        selected,
        int(paper.get("year") or 0),
        normalize_arxiv(paper.get("arxiv", "")) or "",
    )


def title_link(paper: Mapping) -> str:
    title = escape_cell(paper.get("title", "Untitled"))
    arxiv_id = normalize_arxiv(paper.get("arxiv", ""))
    return f"[{title}](https://arxiv.org/abs/{arxiv_id})" if arxiv_id else f"[{title}]({paper['paper_url']})"


def note_link(paper: Mapping) -> str:
    folder = str(paper.get("path", "")).removeprefix("papers/")
    return f"[笔记](./{folder}/abstract.md)" if folder else "-"


def venue_display(paper: Mapping) -> str:
    venue = escape_cell(paper.get("venue", ""))
    if venue and venue != "-":
        return venue
    return "arXiv" if paper.get("source") == "arXiv" else "-"


def compact_labels(categories: Sequence[Category], limit: int = 3) -> str:
    labels = [category.label for category in categories[:limit]]
    if len(categories) > limit:
        labels.append(f"+{len(categories) - limit}")
    return " / ".join(labels) if labels else "-"


def method_row(paper: Mapping) -> str:
    return (
        f"| {paper.get('year', '')} | {title_link(paper)} | {venue_display(paper)} | "
        f"{classify_task(paper).label} | {compact_labels(classify_applications(paper))} | "
        f"{note_link(paper)} |"
    )


def application_row(paper: Mapping) -> str:
    return (
        f"| {paper.get('year', '')} | {title_link(paper)} | {venue_display(paper)} | "
        f"{classify_task(paper).label} | {compact_labels(classify_methods(paper))} | "
        f"{note_link(paper)} |"
    )


def group_papers(
    papers: Sequence[Mapping],
    classifier: Callable[[Mapping], Sequence[Category]],
) -> dict[str, list[Mapping]]:
    grouped = defaultdict(list)
    for paper in papers:
        for category in classifier(paper):
            grouped[category.key].append(paper)
    return grouped


def generate_overview(
    categories: Sequence[Category],
    grouped: Mapping[str, Sequence[Mapping]],
    dimension_name: str,
) -> list[str]:
    lines = [
        "## 分类概览",
        "",
        f"| {dimension_name} | 论文数 | 范围 |",
        "|----------|-------:|------|",
    ]
    for category in categories:
        lines.append(
            f"| [{category.label}](#{heading_anchor(category.label)}) | "
            f"{len(grouped[category.key])} | {category.description} |"
        )
    lines.extend(["", "---", ""])
    return lines


def generate_method_index(papers: Sequence[Mapping], updated_date: str) -> str:
    grouped = group_papers(papers, classify_methods)
    lines = [
        "# 按技术路线分类索引",
        "",
        "> 方法分类允许重叠；一篇论文可同时采用多种技术路线。",
        "",
        "[返回主页](../README.md) · [按任务](./by-task.md) · [按应用](./by-application.md)",
        "",
    ]
    lines.extend(generate_overview(METHOD_CATEGORIES, grouped, "技术路线"))
    for category in METHOD_CATEGORIES:
        category_papers = sorted(grouped[category.key], key=paper_sort_key, reverse=True)
        lines.extend(
            [
                f"## {category.label}",
                "",
                f"> {category.description}，共 {len(category_papers)} 篇。",
                "",
                "| 年份 | 论文 | Venue | 主任务 | 主要应用 | 笔记 |",
                "|------|------|-------|--------|----------|------|",
            ]
        )
        lines.extend(method_row(paper) for paper in category_papers)
        lines.extend(["", "---", ""])
    lines.append(f"*最后更新: {updated_date}*")
    return "\n".join(lines)


def generate_application_index(papers: Sequence[Mapping], updated_date: str) -> str:
    grouped = group_papers(papers, classify_applications)
    lines = [
        "# 按应用场景分类索引",
        "",
        "> 应用分类允许重叠；一篇论文可覆盖多个海洋变量或区域。",
        "",
        "[返回主页](../README.md) · [按任务](./by-task.md) · [按方法](./by-method.md)",
        "",
    ]
    lines.extend(generate_overview(APPLICATION_CATEGORIES, grouped, "应用场景"))
    for category in APPLICATION_CATEGORIES:
        category_papers = sorted(grouped[category.key], key=paper_sort_key, reverse=True)
        lines.extend(
            [
                f"## {category.label}",
                "",
                f"> {category.description}，共 {len(category_papers)} 篇。",
                "",
                "| 年份 | 论文 | Venue | 主任务 | 主要方法 | 笔记 |",
                "|------|------|-------|--------|----------|------|",
            ]
        )
        lines.extend(application_row(paper) for paper in category_papers)
        lines.extend(["", "---", ""])
    lines.append(f"*最后更新: {updated_date}*")
    return "\n".join(lines)


def main() -> int:
    if not PAPERS_JSON.exists():
        print(f"错误: {PAPERS_JSON} 不存在，请先运行 update_index.py")
        return 1

    data = json.loads(PAPERS_JSON.read_text(encoding="utf-8"))
    papers = data.get("papers", [])
    updated_date = get_last_updated_date(data)
    print(f"加载 {len(papers)} 篇论文")

    OUTPUT_METHOD.write_text(generate_method_index(papers, updated_date), encoding="utf-8")
    OUTPUT_APPLICATION.write_text(
        generate_application_index(papers, updated_date),
        encoding="utf-8",
    )
    print(f"生成: {OUTPUT_METHOD}")
    print(f"生成: {OUTPUT_APPLICATION}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
