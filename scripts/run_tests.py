# -*- coding: utf-8 -*-
"""
测试方案 - 验证论文库的完整性和正确性

运行方式:
    python scripts/run_tests.py           # 运行所有测试
    python scripts/run_tests.py --verbose # 详细输出
    python scripts/run_tests.py -t T1    # 只运行 T1 测试
"""

import json
import re
import sys
import argparse
from datetime import date
from pathlib import Path
from collections import Counter, defaultdict

import yaml

PROJECT_ROOT = Path(__file__).parent.parent
PAPERS_DIR = PROJECT_ROOT / "papers"
DATA_DIR = PROJECT_ROOT / "_data"

sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
from utils.normalizers import normalize_arxiv
from site_generation.regenerate_main_readme import LATEST_PAPER_LIMIT, paper_sort_key
from site_generation.taxonomy import (
    APPLICATION_CATEGORIES,
    METHOD_CATEGORIES,
    TASK_CATEGORIES,
    classify_task,
)
from utils.paper_schema import (
    VALID_DISCOVERY_SOURCES,
    VALID_READ_STATUSES,
    VALID_REVIEW_STATUSES,
)


class TestRunner:
    def __init__(self, verbose=False):
        self.verbose = verbose
        self.results = []
        self.passed = 0
        self.failed = 0

    def log(self, msg):
        if self.verbose:
            print(msg)

    def test(self, name, condition, error_msg=""):
        """执行单个测试"""
        result = {"name": name, "passed": condition, "error": error_msg}
        self.results.append(result)
        if condition:
            self.passed += 1
            status = "✓ PASS"
        else:
            self.failed += 1
            status = "✗ FAIL"

        print(f"  [{status}] {name}")
        if not condition and error_msg:
            print(f"         {error_msg}")
        return condition


def external_record(paper):
    url = paper.get('paper_url', '')
    return not paper.get('arxiv', paper.get('arXiv')) and (
        (paper.get('source') == 'OpenReview' and re.fullmatch(r'https://openreview\.net/forum\?id=[a-zA-Z0-9_-]+', url))
        or (paper.get('source') == 'OpenAlex' and re.fullmatch(r'10\.\d{4,9}/[^\s<>]+', paper.get('doi', ''))
            and url == 'https://doi.org/' + paper['doi'])
    )


def T1_arxiv_format_validation(runner):
    """T1: arXiv ID 格式验证"""
    print("\n=== T1: arXiv ID 格式验证 ===")

    with open(DATA_DIR / "papers.json") as f:
        data = json.load(f)

    papers = data.get('papers', [])
    invalid_count = 0
    invalid_examples = []

    for p in papers:
        arxiv = p.get('arxiv', '')
        # 检查格式：YYMM.NNNNN 或 YYYY.NNNNN
        if arxiv and not re.match(r'^\d{2,4}\.\d{4,5}$', arxiv):
            invalid_count += 1
            if len(invalid_examples) < 3:
                invalid_examples.append(f"  - {p['path']}: '{arxiv}'")

    runner.test(
        "所有论文arXiv ID格式正确",
        invalid_count == 0,
        f"{invalid_count} 篇论文格式错误\n" + "\n".join(invalid_examples)
    )

    # 检查无占位符
    placeholder_count = 0
    placeholders = []
    for p in papers:
        arxiv = p.get('arxiv', '')
        if not external_record(p) and arxiv in ['XXXXX', '待补充', 'Not Available', 'Not available', '', '暂无']:
            placeholder_count += 1
            if len(placeholders) < 3:
                placeholders.append(f"  - {p['path']}: '{arxiv}'")

    runner.test(
        "无占位符arXiv ID",
        placeholder_count == 0,
        f"{placeholder_count} 篇使用占位符\n" + "\n".join(placeholders)
    )

    path_mismatches = [
        p['path'] for p in papers
        if not external_record(p) and Path(p['path']).name != normalize_arxiv(p.get('arxiv', ''))
    ]
    runner.test(
        "论文目录名与 arXiv ID 一致",
        not path_mismatches,
        "\n".join(f"  - {path}" for path in path_mismatches[:5])
    )

    return invalid_count == 0 and placeholder_count == 0 and not path_mismatches


def T2_papers_json_integrity(runner):
    """T2: papers.json 完整性验证"""
    print("\n=== T2: papers.json 完整性验证 ===")

    with open(DATA_DIR / "papers.json") as f:
        data = json.load(f)

    papers = data.get('papers', [])

    runner.test(
        "papers.json 存在且可读",
        len(papers) > 0,
        f"论文数量: {len(papers)}"
    )

    # 检查页面生成依赖的全部核心字段
    required_fields = [
        'path', 'year', 'title', 'arxiv', 'authors', 'source', 'venue',
        'method_tags', 'application_tags', 'task', 'method_categories',
        'application_categories', 'review_status', 'discovery_source',
    ]
    missing_field_count = 0
    for p in papers:
        for field in required_fields:
            if field == 'arxiv' and external_record(p):
                continue
            if field not in p or not p[field]:
                missing_field_count += 1
                break

    runner.test(
        "所有论文包含核心字段",
        missing_field_count == 0,
        f"{missing_field_count} 篇论文缺少核心字段"
    )

    # 检查论文总数
    runner.test(
        "论文总数 >= 100",
        len(papers) >= 100,
        f"论文总数: {len(papers)}"
    )

    stats_total = data.get('statistics', {}).get('total')
    runner.test(
        "统计总数与论文列表一致",
        stats_total == len(papers),
        f"statistics.total={stats_total}, papers={len(papers)}"
    )

    return len(papers) > 0 and missing_field_count == 0 and stats_total == len(papers)


def T3_arxiv_links_validity(runner):
    """T3: arXiv 链接有效性验证"""
    print("\n=== T3: arXiv 链接有效性验证 ===")

    import urllib.request
    import urllib.error

    with open(DATA_DIR / "papers.json") as f:
        data = json.load(f)

    papers = data.get('papers', [])

    # 抽样验证（前 10 篇）
    sample_size = min(10, len(papers))
    checked = 0
    failed = 0

    for p in papers[:sample_size]:
        arxiv = p.get('arxiv', '')
        if not arxiv:
            continue

        url = f"https://arxiv.org/abs/{arxiv}"
        checked += 1
        try:
            req = urllib.request.Request(url)
            req.add_header('User-Agent', 'Mozilla/5.0')
            with urllib.request.urlopen(req, timeout=10) as response:
                if response.status != 200:
                    failed += 1
                    runner.log(f"  {arxiv}: HTTP {response.status}")
        except urllib.error.HTTPError as e:
            failed += 1
            runner.log(f"  {arxiv}: HTTP {e.code}")
        except Exception as e:
            failed += 1
            runner.log(f"  {arxiv}: {e}")

    runner.test(
        f"抽样 {checked} 篇arXiv链接可访问",
        failed == 0,
        f"{failed} 篇链接无效"
    )

    return failed == 0


def T4_tag_pages_format(runner):
    """T4: 标签页格式验证"""
    print("\n=== T4: 标签页格式验证 ===")

    tag_files = list(PAPERS_DIR.glob("*.md"))
    # 排除 README.md 和分类索引页（这些页面格式不同）
    tag_files = [f for f in tag_files if f.name not in ['README.md', 'CONTRIBUTING.md', 'by-method.md', 'by-application.md']]

    runner.test(
        "标签页数量 >= 5",
        len(tag_files) >= 5,
        f"找到 {len(tag_files)} 个标签页"
    )

    # 验证表头格式
    expected_header = "| 年份 | 论文 | arXiv | Venue | 方法标签 | 应用 | 总结 |"
    format_errors = []

    for tag_file in tag_files:
        content = tag_file.read_text(encoding='utf-8')
        if expected_header not in content:
            format_errors.append(f"  - {tag_file.name}: 表头格式不正确")

    runner.test(
        "所有标签页表头格式一致",
        len(format_errors) == 0,
        "\n".join(format_errors) if format_errors else ""
    )

    # 验证总结链接格式
    abstract_link_pattern = re.compile(r'\[总结\]\(\./(\d{4}/[^)]+/abstract\.md)\)')
    link_errors = []

    for tag_file in tag_files:
        content = tag_file.read_text(encoding='utf-8')
        links = abstract_link_pattern.findall(content)
        if not links:
            link_errors.append(f"  - {tag_file.name}: 未找到 abstract.md 总结链接")
            continue
        for relative_path in links:
            target = PAPERS_DIR / relative_path
            if not target.is_file():
                link_errors.append(f"  - {tag_file.name}: {relative_path} 不存在")

    runner.test(
        "标签页总结链接指向存在的 abstract.md",
        len(link_errors) == 0,
        "\n".join(link_errors[:5]) if link_errors else ""
    )

    return len(tag_files) >= 5 and len(format_errors) == 0 and len(link_errors) == 0


def T5_tag_pages_completeness(runner):
    """T5: 标签页论文完整性验证"""
    print("\n=== T5: 标签页论文完整性验证 ===")

    with open(DATA_DIR / "papers.json") as f:
        data = json.load(f)

    papers = data.get('papers', [])

    # 按标签统计论文数
    tag_counts = defaultdict(int)
    for p in papers:
        for tag in p.get('method_tags', []) + p.get('application_tags', []):
            tag_counts[tag.lower().replace('_', '-')] += 1

    # 检查主要标签（包括别名映射）
    main_tags_check = [
        ('pinn', ['pinn', 'physics-informed', 'physics-informed-neural-networks']),
        ('koopman', ['koopman', 'koopman-operator']),
        ('neural-operator', ['neural-operator', 'fno', 'fourier-neural-operator']),
        ('gnn', ['gnn', 'graph-neural-network']),
        ('sst', ['sst', 'sea-surface-temperature']),
        ('enso', ['enso']),
    ]

    missing_tags = []
    for main_tag, aliases in main_tags_check:
        found = any(tag_counts.get(a, 0) > 0 for a in aliases)
        if not found:
            missing_tags.append(main_tag)

    runner.test(
        "主要标签都有对应论文",
        len(missing_tags) == 0,
        f"缺失标签: {missing_tags}" if missing_tags else ""
    )

    # 验证标签页论文数 >= 1（基本完整性检查）
    tag_pages = ['pinn.md', 'koopman.md', 'gnn.md', 'neural-operator.md', 'sst.md', 'enso.md']

    empty_pages = []
    for filename in tag_pages:
        filepath = PAPERS_DIR / filename
        if filepath.exists():
            content = filepath.read_text(encoding='utf-8')
            # 统计论文行数（排除表头和分隔符）
            paper_rows = len([l for l in content.split('\n') if l.startswith('| 20')])
            if paper_rows == 0:
                empty_pages.append(filename)

    runner.test(
        "主要标签页都有论文",
        len(empty_pages) == 0,
        f"空标签页: {empty_pages}" if empty_pages else ""
    )

    return len(missing_tags) == 0 and len(empty_pages) == 0


def T6_year_pages_validity(runner):
    """T6: 年份页面有效性验证"""
    print("\n=== T6: 年份页面有效性验证 ===")

    year_dirs = [d for d in PAPERS_DIR.iterdir() if d.is_dir() and d.name.isdigit()]

    runner.test(
        "年份目录数量 >= 5",
        len(year_dirs) >= 5,
        f"找到 {len(year_dirs)} 个年份目录"
    )

    # 检查每个年份目录都有 index.md
    missing_index = []
    for year_dir in year_dirs:
        index_file = year_dir / "index.md"
        if not index_file.exists():
            missing_index.append(f"  - {year_dir.name}/index.md 不存在")

    runner.test(
        "所有年份目录都有 index.md",
        len(missing_index) == 0,
        "\n".join(missing_index) if missing_index else ""
    )

    # 验证 index.md 格式
    with open(DATA_DIR / "papers.json") as f:
        data = json.load(f)
    papers_by_year = defaultdict(list)
    for p in data.get('papers', []):
        papers_by_year[p['year']].append(p)

    format_errors = []
    for year_dir in year_dirs:
        year = int(year_dir.name)
        index_file = year_dir / "index.md"
        if index_file.exists():
            content = index_file.read_text(encoding='utf-8')
            # 统计论文行数
            paper_rows = len([l for l in content.split('\n') if l.startswith('| 20')])
            expected = len(papers_by_year.get(year, []))
            if paper_rows != expected:
                format_errors.append(f"  - {year}: 显示{paper_rows}篇, 期望{expected}篇")

    runner.test(
        "年份页论文数与实际匹配",
        len(format_errors) == 0,
        "\n".join(format_errors) if format_errors else ""
    )

    return len(year_dirs) >= 5 and len(missing_index) == 0 and len(format_errors) == 0


def T7_readme_validity(runner):
    """T7: README 有效性验证"""
    print("\n=== T7: README 有效性验证 ===")

    readme = PROJECT_ROOT / "README.md"

    runner.test(
        "README.md 存在",
        readme.exists(),
        ""
    )

    if not readme.exists():
        return False

    content = readme.read_text(encoding='utf-8')

    # 检查无占位符
    has_placeholder = 'XXXXX' in content or '待补充' in content
    runner.test(
        "README 无占位符",
        not has_placeholder,
        "发现占位符文本"
    )

    # 检查无直接指向年份文件夹的链接（不带文件名）
    # 正确: ./papers/2026/index.md, ./papers/2025/2510.17756/abstract.md
    # 错误: ./papers/2026/ (直接指向年份文件夹，无文件名)
    # 匹配 ./papers/YEAR/ 后面不跟任何有效文件路径的
    year_folder_links = re.findall(r'\./papers/\d{4}/(?![0-9a-zA-Z])', content)
    runner.test(
        "README 无直接指向年份文件夹的链接（需跟文件名）",
        len(year_folder_links) == 0,
        f"发现 {len(year_folder_links)} 处无效年份文件夹链接"
    )

    required_indexes = (
        "./papers/by-task.md",
        "./papers/by-method.md",
        "./papers/by-application.md",
        "./papers/README.md",
    )
    missing_indexes = [link for link in required_indexes if link not in content]
    runner.test(
        "README 提供任务、方法、应用和年份入口",
        not missing_indexes,
        f"缺少入口: {', '.join(missing_indexes)}",
    )

    latest_match = re.search(
        r"## 最近论文\n(?P<section>.*?)(?=\n---\n)",
        content,
        flags=re.DOTALL,
    )
    latest_section = latest_match.group("section") if latest_match else ""
    latest_rows = [
        line for line in latest_section.splitlines()
        if re.match(r"^\| \d{4}(?:-\d{2}(?:-\d{2})?)?(?: \((?:收录|提交)\))? \|", line)
    ]

    # 验证 arXiv 链接格式（在论文标题链接中）
    arxiv_links = re.findall(r'\[.+\]\(https://arxiv\.org/abs/\d{2,4}\.\d{4,5}\)', content)
    source_links = re.findall(r'\]\(https://(?:arxiv\.org/abs/|doi\.org/|openreview\.net/forum\?id=)', latest_section)
    all_valid = all(re.match(r'\[.+\]\(https://arxiv\.org/abs/\d{2,4}\.\d{4,5}\)$', l) for l in arxiv_links)
    runner.test(
        "README 论文链接到arXiv正确",
        all_valid and len(source_links) == len(latest_rows) > 0,
        f"找到 {len(arxiv_links)} 个论文arXiv链接"
    )

    with open(DATA_DIR / "papers.json", encoding="utf-8") as f:
        data = json.load(f)
    papers = data.get('papers', [])
    expected_latest = min(LATEST_PAPER_LIMIT, len(papers))
    latest_ids = re.findall(r'\(\./(papers/[^)]+)/abstract\.md\)', '\n'.join(latest_rows))
    expected_latest_ids = [
        paper['path'] for paper in sorted(papers, key=paper_sort_key, reverse=True)[:expected_latest]
    ]
    latest_valid = (
        len(latest_rows) == expected_latest
        and len(latest_ids) == expected_latest
        and len(set(latest_ids)) == expected_latest
        and latest_ids == expected_latest_ids
    )
    runner.test(
        "README 仅展示不重复的最近论文",
        latest_valid,
        f"期望 {expected_latest} 篇，找到 {len(latest_rows)} 行、{len(set(latest_ids))} 个唯一笔记路径",
    )

    task_counts = Counter(classify_task(paper).key for paper in papers)
    task_navigation_valid = all(
        re.search(
            rf"\[\*\*{re.escape(category.label)}\*\*\]\([^)]+\) \| "
            rf"{task_counts[category.key]} \|",
            content,
        )
        for category in TASK_CATEGORIES
    ) and sum(task_counts.values()) == len(papers)
    runner.test(
        "README 任务分类覆盖全部论文",
        task_navigation_valid,
        f"任务分类合计 {sum(task_counts.values())}，论文总数 {len(papers)}",
    )

    line_count = len(content.splitlines())
    homepage_compact = line_count <= 130
    runner.test(
        "README 保持精简",
        homepage_compact,
        f"当前 {line_count} 行，预期不超过 130 行",
    )

    latest_year = max(p['year'] for p in papers)
    latest_count = sum(1 for p in papers if p['year'] == latest_year)
    badges_valid = (
        f"Papers-{len(papers)}-blue.svg" in content
        and f"{latest_year}-{latest_count}-green.svg" in content
    )
    runner.test(
        "README 徽章数量来自 papers.json",
        badges_valid,
        f"期望总数 {len(papers)}、{latest_year} 年 {latest_count} 篇"
    )

    anchors_valid = "#papers-by-year" not in content and "(#按年份浏览)" in content
    runner.test(
        "README 年份导航锚点有效",
        anchors_valid,
        "发现旧的 papers-by-year 锚点"
    )

    return (
        not has_placeholder
        and len(year_folder_links) == 0
        and not missing_indexes
        and latest_valid
        and task_navigation_valid
        and homepage_compact
        and all_valid
        and len(source_links) == len(latest_rows) > 0
        and badges_valid
        and anchors_valid
    )


def T8_local_links_validation(runner):
    """T8: 本地链接完整性验证"""
    print("\n=== T8: 本地链接完整性验证 ===")

    # abstract.md 是每篇论文唯一的内容文件
    all_papers_have_abstract = True
    missing_abstracts = []
    metadata_errors = []
    required_metadata = {
        'title', 'arXiv', 'authors', 'year', 'source', 'venue',
        'method_tags', 'application_tags',
    }

    for year_dir in PAPERS_DIR.iterdir():
        if not year_dir.is_dir() or not year_dir.name.isdigit():
            continue
        for paper_dir in year_dir.iterdir():
            if not paper_dir.is_dir():
                continue
            abstract_file = paper_dir / "abstract.md"
            if not abstract_file.exists():
                all_papers_have_abstract = False
                if len(missing_abstracts) < 5:
                    missing_abstracts.append(f"  - {paper_dir.relative_to(PAPERS_DIR)}/abstract.md 不存在")
                continue

            try:
                content = abstract_file.read_text(encoding='utf-8')
                parts = content.split('---', 2)
                if not content.startswith('---') or len(parts) < 3:
                    raise ValueError("缺少完整 front matter")
                metadata = yaml.safe_load(parts[1]) or {}
                missing = sorted(required_metadata - set(metadata))
                if missing:
                    raise ValueError(f"缺少字段: {', '.join(missing)}")
                arxiv = normalize_arxiv(metadata.get('arXiv', ''))
                if not external_record(metadata) and arxiv != paper_dir.name:
                    raise ValueError(f"目录名 {paper_dir.name} 与 arXiv {arxiv} 不一致")
                if int(metadata.get('year')) != int(year_dir.name):
                    raise ValueError("front matter 年份与目录不一致")
            except (OSError, TypeError, ValueError, yaml.YAMLError) as exc:
                if len(metadata_errors) < 10:
                    metadata_errors.append(
                        f"  - {paper_dir.relative_to(PAPERS_DIR)}/abstract.md: {exc}"
                    )

    runner.test(
        "所有论文目录都有 abstract.md",
        all_papers_have_abstract,
        "\n".join(missing_abstracts) if missing_abstracts else f"共 {len(missing_abstracts)} 篇缺失"
    )

    runner.test(
        "所有 abstract.md 的核心 front matter 有效",
        not metadata_errors,
        "\n".join(metadata_errors)
    )

    link_errors = []
    index_files = (
        [PROJECT_ROOT / "README.md"]
        + list(PAPERS_DIR.glob("*.md"))
        + list(PAPERS_DIR.glob("[0-9][0-9][0-9][0-9]/index.md"))
    )
    local_link_pattern = re.compile(r'\[[^\]]*\]\((\./[^)#]+)(?:#[^)]+)?\)')
    for index_file in index_files:
        content = index_file.read_text(encoding='utf-8')
        for relative_link in local_link_pattern.findall(content):
            target = index_file.parent / relative_link
            if not target.exists() and len(link_errors) < 10:
                link_errors.append(
                    f"  - {index_file.relative_to(PROJECT_ROOT)} -> {relative_link}"
                )

    runner.test(
        "所有生成索引的本地链接有效",
        not link_errors,
        "\n".join(link_errors),
    )

    return all_papers_have_abstract and not metadata_errors and not link_errors


def T9_issue_submission_parser(runner):
    """T9: GitHub Issue Form 投稿解析验证"""
    print("\n=== T9: Issue 投稿解析验证 ===")

    from collection.create_paper_from_issue import (
        parse_issue_form,
        render_abstract,
        validate_submission,
    )

    body = """### 论文标题

Example Ocean Paper

### arXiv ID

2503.19160v2

### 作者列表

Alice Example, Bob Example

### 归档年份

2025

### 发表场所

arXiv

### 方法标签（可多选）

- [X] PINN（物理信息神经网络）
- [ ] GNN（图神经网络）

### 应用标签（可多选）

- [X] Ocean-DA（海洋数据同化）

### 论文摘要

An evidence-based abstract.

### 为什么这篇论文适合本项目？

研究海洋数据同化中的物理约束学习。
"""

    data = validate_submission(parse_issue_form(body))
    runner.test(
        "Issue 字段和复选框可正确解析",
        data['arxiv'] == '2503.19160'
        and data['authors'] == ['Alice Example', 'Bob Example']
        and data['method_tags'] == ['PINN']
        and data['application_tags'] == ['Ocean-DA'],
        str(data),
    )

    rendered = render_abstract(data)
    parts = rendered.split('---', 2)
    metadata = yaml.safe_load(parts[1]) if len(parts) >= 3 else {}
    runner.test(
        "Issue 投稿生成合法 abstract.md",
        metadata.get('arXiv') == '2503.19160'
        and metadata.get('year') == 2025
        and metadata.get('review_status') == 'pending'
        and metadata.get('discovery_source') == 'github_issue'
        and bool(metadata.get('method_categories'))
        and bool(metadata.get('application_categories'))
        and "## 一句话总结（TL;DR）" in rendered,
        "生成内容缺少核心元数据或 TL;DR",
    )

    invalid_fields = parse_issue_form(body)
    invalid_fields['year'] = '2024'
    try:
        validate_submission(invalid_fields)
        rejects_bad_year = False
    except ValueError:
        rejects_bad_year = True
    runner.test(
        "Issue 投稿拒绝与 arXiv ID 不一致的年份",
        rejects_bad_year,
        "无效归档年份未被拒绝",
    )

    return rejects_bad_year


def T10_review_and_schema_validation(runner, allow_pending=False):
    """T10: 审核状态、受控分类和人工拒绝记录。"""
    print("\n=== T10: 审核状态与数据契约 ===")

    task_keys = {category.key for category in TASK_CATEGORIES}
    method_keys = {category.key for category in METHOD_CATEGORIES}
    application_keys = {category.key for category in APPLICATION_CATEGORIES}
    invalid_metadata = []
    pending = []
    catalog_ids = set()

    for abstract_file in PAPERS_DIR.glob("[0-9][0-9][0-9][0-9]/*/abstract.md"):
        try:
            content = abstract_file.read_text(encoding="utf-8")
            metadata = yaml.safe_load(content.split('---', 2)[1]) or {}
            arxiv_id = normalize_arxiv(metadata.get('arXiv', ''))
            if arxiv_id:
                catalog_ids.add(arxiv_id)
            if metadata.get('doi'):
                catalog_ids.add(metadata['doi'].lower())

            review_status = metadata.get('review_status', 'approved')
            discovery_source = metadata.get('discovery_source', 'legacy')
            read_status = metadata.get('read_status', '')
            if review_status not in VALID_REVIEW_STATUSES:
                raise ValueError(f"review_status={review_status!r}")
            if discovery_source not in VALID_DISCOVERY_SOURCES:
                raise ValueError(f"discovery_source={discovery_source!r}")
            if read_status and read_status not in VALID_READ_STATUSES:
                raise ValueError(f"read_status={read_status!r}")
            if review_status == 'pending':
                pending.append(str(abstract_file.relative_to(PROJECT_ROOT)))
            elif discovery_source != 'legacy':
                reviewed_at = str(metadata.get('reviewed_at', '')).strip()
                reviewed_by = str(metadata.get('reviewed_by', '')).strip()
                if not reviewed_by:
                    raise ValueError("非历史来源的 approved 条目缺少 reviewed_by")
                try:
                    date.fromisoformat(reviewed_at)
                except ValueError as exc:
                    raise ValueError(
                        "非历史来源的 approved 条目缺少合法 reviewed_at"
                    ) from exc

            explicit_task = metadata.get('task')
            if explicit_task and explicit_task not in task_keys:
                raise ValueError(f"task={explicit_task!r}")
            explicit_methods = set(metadata.get('method_categories', []))
            explicit_applications = set(metadata.get('application_categories', []))
            if explicit_methods - method_keys:
                raise ValueError(f"未知 method_categories={sorted(explicit_methods - method_keys)}")
            if explicit_applications - application_keys:
                raise ValueError(
                    f"未知 application_categories={sorted(explicit_applications - application_keys)}"
                )
        except (OSError, IndexError, TypeError, ValueError, yaml.YAMLError) as exc:
            if len(invalid_metadata) < 10:
                invalid_metadata.append(
                    f"{abstract_file.relative_to(PROJECT_ROOT)}: {exc}"
                )

    runner.test(
        "审核状态和显式分类字段合法",
        not invalid_metadata,
        "\n".join(invalid_metadata),
    )
    runner.test(
        "主分支不包含待审核候选" if not allow_pending else "自动 PR 允许包含待审核候选",
        allow_pending or not pending,
        "\n".join(pending[:10]),
    )

    decisions_path = DATA_DIR / "review_decisions.json"
    decision_errors = []
    rejected_ids = []
    try:
        decisions = json.loads(decisions_path.read_text(encoding="utf-8"))
        if decisions.get('version') != 1 or not isinstance(decisions.get('rejected'), list):
            raise ValueError("必须包含 version=1 和 rejected 数组")
        for index, entry in enumerate(decisions['rejected']):
            if not isinstance(entry, dict):
                decision_errors.append(f"rejected[{index}] 必须是对象")
                continue
            arxiv_id = normalize_arxiv(entry.get('arxiv_id', ''))
            if not arxiv_id and re.fullmatch(r'10\.\d{4,9}/[^\s<>]+', entry.get('doi', '')):
                arxiv_id = entry['doi'].lower()
            if not arxiv_id:
                decision_errors.append(f"rejected[{index}] arXiv ID 或 DOI 无效")
                continue
            rejected_ids.append(arxiv_id)
            if not str(entry.get('reason', '')).strip():
                decision_errors.append(f"{arxiv_id} 缺少拒绝原因")
            if not str(entry.get('reviewed_by', '')).strip():
                decision_errors.append(f"{arxiv_id} 缺少审核人")
            try:
                date.fromisoformat(str(entry.get('decided_at', '')))
            except ValueError:
                decision_errors.append(f"{arxiv_id} decided_at 无效")
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        decision_errors.append(str(exc))

    duplicates = sorted(arxiv_id for arxiv_id, count in Counter(rejected_ids).items() if count > 1)
    overlap = sorted(catalog_ids.intersection(rejected_ids))
    if duplicates:
        decision_errors.append(f"重复拒绝记录: {', '.join(duplicates)}")
    if overlap:
        decision_errors.append(f"拒绝记录与论文库冲突: {', '.join(overlap)}")
    runner.test(
        "人工拒绝记录合法且不与论文库冲突",
        not decision_errors,
        "\n".join(decision_errors[:10]),
    )
    return not invalid_metadata and (allow_pending or not pending) and not decision_errors


def main():
    parser = argparse.ArgumentParser(description='论文库测试方案')
    parser.add_argument('--verbose', '-v', action='store_true', help='详细输出')
    parser.add_argument('-t', '--test', dest='test', help='只运行指定测试 (如 T1, T2)')
    parser.add_argument('--offline', action='store_true', help='跳过需要网络的 T3')
    parser.add_argument('--allow-pending', action='store_true', help='允许自动生成 PR 包含 pending 候选')
    args = parser.parse_args()

    runner = TestRunner(verbose=args.verbose)

    tests = [
        ("T1", T1_arxiv_format_validation),
        ("T2", T2_papers_json_integrity),
        ("T3", T3_arxiv_links_validity),
        ("T4", T4_tag_pages_format),
        ("T5", T5_tag_pages_completeness),
        ("T6", T6_year_pages_validity),
        ("T7", T7_readme_validity),
        ("T8", T8_local_links_validation),
        ("T9", T9_issue_submission_parser),
        ("T10", T10_review_and_schema_validation),
    ]

    print("=" * 60)
    print("AI+海洋数据同化论文库 - 测试方案")
    print("=" * 60)

    if args.test:
        # 运行指定测试
        test_map = {t[0]: t[1] for t in tests}
        if args.test in test_map:
            if args.test == "T10":
                test_map[args.test](runner, allow_pending=args.allow_pending)
            else:
                test_map[args.test](runner)
        else:
            print(f"未知测试: {args.test}")
            print(f"可用测试: {', '.join(t[0] for t in tests)}")
            return 1
    else:
        # 运行所有测试
        for test_id, test_func in tests:
            if args.offline and test_id == "T3":
                print("\n=== T3: arXiv 链接有效性验证（离线模式跳过） ===")
                continue
            if test_id == "T10":
                test_func(runner, allow_pending=args.allow_pending)
            else:
                test_func(runner)

    # 打印汇总
    print("\n" + "=" * 60)
    print(f"测试结果: {runner.passed} 通过, {runner.failed} 失败")
    print("=" * 60)

    return 0 if runner.failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
