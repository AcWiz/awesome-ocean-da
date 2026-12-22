# -*- coding: utf-8 -*-
"""从 papers.json 生成简洁主页和按研究任务索引。"""

from collections import Counter, defaultdict
from datetime import date
import json
from pathlib import Path
import re
import sys
from typing import Callable, Iterable, Mapping, Sequence


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from site_generation.common import get_last_updated_date  # noqa: E402
from site_generation.taxonomy import (  # noqa: E402
    APPLICATION_CATEGORIES,
    METHOD_CATEGORIES,
    TASK_CATEGORIES,
    Category,
    classify_applications,
    classify_methods,
    classify_task,
)
from utils.normalizers import normalize_arxiv  # noqa: E402


PAPERS_JSON = PROJECT_ROOT / "_data" / "papers.json"
README_FILE = PROJECT_ROOT / "README.md"
TASK_INDEX_FILE = PROJECT_ROOT / "papers" / "by-task.md"
LATEST_PAPER_LIMIT = 6


def escape_cell(value: object) -> str:
    return " ".join(str(value or "").split()).replace("|", r"\|")


def heading_anchor(label: str) -> str:
    """近似 GitHub Markdown 的标题锚点规则，分类标题只使用简单字符。"""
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


def paper_date_display(paper: Mapping) -> str:
    collected = str(paper.get("date_collected", "")).strip()
    if collected:
        return f"{collected} (收录)"
    published = str(paper.get("published_date", "")).strip()
    if paper.get('date_precision') == 'month':
        return published[:7]
    return f"{published} (提交)" if published else str(paper.get("year", ""))


def get_venue_display(paper: Mapping) -> str:
    venue = escape_cell(paper.get("venue", ""))
    if venue and venue != "-":
        return venue
    return "arXiv" if paper.get("source") == "arXiv" else "-"


def local_note_link(paper: Mapping, *, from_papers_dir: bool = False) -> str:
    folder = str(paper.get("path", "")).removeprefix("papers/")
    prefix = "./" if from_papers_dir else "./papers/"
    return f"[笔记]({prefix}{folder}/abstract.md)" if folder else "-"


def external_title_link(paper: Mapping) -> str:
    title = escape_cell(paper.get("title", "Untitled"))
    arxiv_id = normalize_arxiv(paper.get("arxiv", ""))
    if not arxiv_id:
        return f"[{title}]({paper['paper_url']})"
    return f"[{title}](https://arxiv.org/abs/{arxiv_id})"


def compact_labels(categories: Sequence[Category], limit: int = 2) -> str:
    labels = [category.label for category in categories[:limit]]
    if len(categories) > limit:
        labels.append(f"+{len(categories) - limit}")
    return " / ".join(labels) if labels else "-"


def generate_latest_section(papers: Sequence[Mapping]) -> list[str]:
    latest = sorted(papers, key=paper_sort_key, reverse=True)[:LATEST_PAPER_LIMIT]
    lines = ["## 最近论文", "", "> 正式馆藏按收录时间排列；缺失时使用首次提交月份。", "",
             "| 日期 | 论文与笔记 | 研究任务 |", "|---|---|---|"]
    for paper in latest:
        lines.append(f"| {paper_date_display(paper)} | {external_title_link(paper)} · {local_note_link(paper)} | {classify_task(paper).label} |")
    lines.extend(["", "---", ""])
    return lines


def count_multi_categories(
    papers: Sequence[Mapping],
    classifier: Callable[[Mapping], Sequence[Category]],
) -> Counter:
    counts = Counter()
    for paper in papers:
        counts.update(category.key for category in classifier(paper))
    return counts


def generate_task_navigation(papers: Sequence[Mapping]) -> list[str]:
    counts = Counter(classify_task(paper).key for paper in papers)
    lines = [
        "### 按研究任务",
        "",
        "> 每篇论文只分配一个主任务，四类合计等于论文总数。",
        "",
        "| 研究任务 | 论文数 | 范围 |",
        "|----------|-------:|------|",
    ]
    for category in TASK_CATEGORIES:
        anchor = heading_anchor(category.label)
        link = f"[**{category.label}**](./papers/by-task.md#{anchor})"
        lines.append(f"| {link} | {counts[category.key]} | {category.description} |")
    lines.append("")
    return lines


def generate_paired_navigation(
    title: str,
    categories: Sequence[Category],
    counts: Counter,
    index_file: str,
    column_name: str,
) -> list[str]:
    entries = []
    for category in categories:
        anchor = heading_anchor(category.label)
        entries.append(
            (f"[{category.label}](./papers/{index_file}#{anchor})", counts[category.key])
        )
    if len(entries) % 2:
        entries.append(("", ""))

    lines = [
        f"### {title}",
        "",
        f"| {column_name} | 论文数 | {column_name} | 论文数 |",
        "|----------|-------:|----------|-------:|",
    ]
    for index in range(0, len(entries), 2):
        left, right = entries[index:index + 2]
        lines.append(f"| {left[0]} | {left[1]} | {right[0]} | {right[1]} |")
    lines.append("")
    return lines


def generate_browse_section(papers: Sequence[Mapping]) -> list[str]:
    method_counts = count_multi_categories(papers, classify_methods)
    application_counts = count_multi_categories(papers, classify_applications)
    lines = [
        "## 分类浏览",
        "",
        "任务是互斥主分类；技术路线和应用场景允许一篇论文同时属于多个类别。",
        "",
    ]
    lines.extend(generate_task_navigation(papers))
    lines.extend(
        generate_paired_navigation(
            "按技术路线",
            METHOD_CATEGORIES,
            method_counts,
            "by-method.md",
            "技术路线",
        )
    )
    lines.extend(
        generate_paired_navigation(
            "按应用场景",
            APPLICATION_CATEGORIES,
            application_counts,
            "by-application.md",
            "应用场景",
        )
    )
    lines.extend(["---", ""])
    return lines


def generate_year_section(papers: Sequence[Mapping]) -> list[str]:
    counts = Counter(int(paper["year"]) for paper in papers)
    entries = [
        (f"[{year}](./papers/{year}/index.md)", counts[year])
        for year in sorted(counts, reverse=True)
    ]
    if len(entries) % 2:
        entries.append(("", ""))
    lines = [
        "## 按年份浏览",
        "",
        "| 年份 | 论文数 | 年份 | 论文数 |",
        "|------|-------:|------|-------:|",
    ]
    for index in range(0, len(entries), 2):
        left, right = entries[index:index + 2]
        lines.append(f"| {left[0]} | {left[1]} | {right[0]} | {right[1]} |")
    lines.extend(["", "[查看完整年份索引](./papers/README.md)", "", "---", ""])
    return lines


def raw_tags(tags: Iterable[object]) -> str:
    values = [escape_cell(tag).replace("_", "-") for tag in tags if str(tag).strip()]
    return ", ".join(values) if values else "-"


def task_index_row(paper: Mapping) -> str:
    arxiv_id = normalize_arxiv(paper.get("arxiv", "")) or ""
    arxiv_link = f"[{arxiv_id}](https://arxiv.org/abs/{arxiv_id})" if arxiv_id else "-"
    return (
        f"| {paper.get('year', '')} | {external_title_link(paper)} | {arxiv_link} | "
        f"{get_venue_display(paper)} | {raw_tags(paper.get('method_tags', []))} | "
        f"{raw_tags(paper.get('application_tags', []))} | "
        f"{local_note_link(paper, from_papers_dir=True).replace('[笔记]', '[总结]')} |"
    )


def generate_task_index(papers: Sequence[Mapping], updated_date: str) -> str:
    grouped = defaultdict(list)
    for paper in papers:
        grouped[classify_task(paper).key].append(paper)

    lines = [
        "# 按研究任务分类索引",
        "",
        "> 每篇论文按主要研究目标分入一个任务；技术方法和应用场景请使用对应索引。",
        "",
        "[返回主页](../README.md) · [按方法](./by-method.md) · [按应用](./by-application.md)",
        "",
    ]
    for category in TASK_CATEGORIES:
        category_papers = sorted(grouped[category.key], key=paper_sort_key, reverse=True)
        lines.extend(
            [
                f"## {category.label}",
                "",
                f"> {category.description}，共 {len(category_papers)} 篇。",
                "",
                "| 年份 | 论文 | arXiv | Venue | 方法标签 | 应用 | 总结 |",
                "|------|------|-------|-------|----------|------|------|",
            ]
        )
        lines.extend(task_index_row(paper) for paper in category_papers)
        lines.extend(["", "---", ""])
    lines.append(f"*最后更新: {updated_date}*")
    return "\n".join(lines)


def generate_readme(papers: Sequence[Mapping], updated_date: str) -> str:
    total = len(papers)
    year_counts = Counter(int(paper["year"]) for paper in papers)
    latest_year = max(year_counts) if year_counts else date.today().year

    radar_path = PAPERS_JSON.with_name('radar.json')
    radar = json.loads(radar_path.read_text(encoding='utf8')) if radar_path.exists() else []
    site = 'https://acwiz.github.io/awesome-ocean-da/'
    lines = [
        "# AI 与海洋数据同化论文库", "",
        f"[**打开可搜索的论文库 →**]({site}) · [最新发现]({site}#radar) · [分类浏览](#分类浏览) · [按年份浏览](#按年份浏览) · [贡献指南](./CONTRIBUTING.md)", "",
        f"![Papers](https://img.shields.io/badge/Papers-{total}-blue.svg) "
        f"![{latest_year}](https://img.shields.io/badge/{latest_year}-{year_counts[latest_year]}-green.svg) "
        "[![Collect](https://github.com/AcWiz/awesome-ocean-da/actions/workflows/collect.yml/badge.svg)](https://github.com/AcWiz/awesome-ocean-da/actions/workflows/collect.yml)", "",
        f"正式馆藏 **{total}** 篇，覆盖海洋状态重建、预报、同化与预报一体化及基础方法。点击论文标题读原文，点击笔记查看中文解读。", "",
        "## 最新发现", "",
        f"arXiv 与 OpenAlex 自动筛选，**{len(radar)}** 篇待审核，含 **{sum('analysis' in r for r in radar)}** 篇 AI 摘要解读。以下内容不计入正式馆藏。", "",
    ]
    for row in radar[:4]:
        title = re.sub(r'[\[\]<>`*|\\]', '', escape_cell(row['title']))
        url = row['paper_url'].replace('(', '%28').replace(')', '%29')
        if url.startswith(('https://arxiv.org/abs/', 'https://doi.org/')):
            lines.append(f"- {row['published_date']} · [{title}]({url})")
    lines.extend(['', f'[浏览全部候选与 AI 解读 →]({site}#radar)', '', '---', ''])
    lines.extend(generate_latest_section(papers))
    lines.extend(generate_browse_section(papers))
    lines.extend(generate_year_section(papers))
    lines.extend(
        [
            "## 参与维护",
            "",
            "- [提交新论文](./CONTRIBUTING.md)",
            "- [按任务检查分类](./papers/by-task.md)",
            "- [按方法检查分类](./papers/by-method.md)",
            "- [按应用检查分类](./papers/by-application.md)",
            "",
            f"*最后更新: {updated_date}*",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    print("加载 papers.json...")
    if not PAPERS_JSON.exists():
        print(f"错误: {PAPERS_JSON} 不存在，请先运行 update_index.py")
        return 1

    data = json.loads(PAPERS_JSON.read_text(encoding="utf-8"))
    papers = data.get("papers", [])
    updated_date = get_last_updated_date(data)
    print(f"找到 {len(papers)} 篇论文")

    README_FILE.write_text(generate_readme(papers, updated_date), encoding="utf-8")
    TASK_INDEX_FILE.write_text(generate_task_index(papers, updated_date), encoding="utf-8")
    print(f"生成: {README_FILE}")
    print(f"生成: {TASK_INDEX_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
