#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""使用 Claude 为缺少详细分析的 abstract.md 生成中文正文。

YAML front matter 始终由本地代码保留，模型只生成 Markdown 正文。
默认不写文件；正式覆盖必须显式传入 ``--apply``。
"""

import argparse
import os
import sys
import time
from pathlib import Path
from typing import Optional

import yaml

PROJECT_ROOT = Path(__file__).parent.parent.parent
PAPERS_DIR = PROJECT_ROOT / "papers"


def get_api_key(argument: Optional[str] = None) -> str:
    """只从显式参数或环境变量读取 API key。"""
    if argument:
        return argument
    return os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN", "")


def parse_abstract_md(abstract_path: Path) -> tuple[dict, str]:
    content = abstract_path.read_text(encoding="utf-8")
    if not content.startswith("---"):
        raise ValueError(f"缺少 YAML front matter: {abstract_path}")

    parts = content.split("---", 2)
    if len(parts) < 3:
        raise ValueError(f"YAML front matter 未闭合: {abstract_path}")

    metadata = yaml.safe_load(parts[1]) or {}
    if not isinstance(metadata, dict):
        raise ValueError(f"YAML front matter 必须是对象: {abstract_path}")
    return metadata, parts[2].strip()


def read_content_file(paper_dir: Path) -> str:
    for filename in ("arxiv_content.txt", "paper_content.txt"):
        content_path = paper_dir / filename
        if content_path.exists():
            return content_path.read_text(encoding="utf-8", errors="ignore")
    return ""


def build_prompt(metadata: dict, existing_body: str, source_content: str) -> str:
    paper_info = yaml.safe_dump(
        metadata, allow_unicode=True, default_flow_style=False, sort_keys=False
    ).strip()
    return f"""你是海洋科学与机器学习交叉领域的研究助手。请依据给出的论文材料，生成严谨的中文论文分析正文。

要求：
1. 只输出 Markdown 正文，不输出 YAML front matter，也不要使用包裹全文的代码块。
2. 不得编造数据集、硬件、数值结果、代码链接或作者机构；原文没有说明时明确写“论文未说明”。
3. 使用以下二级标题，顺序保持一致：
   - 基本信息
   - 一句话总结（TL;DR）
   - 研究问题（Problem Definition）
   - 核心贡献（Contributions）
   - 方法详解（Methodology）
   - 实验配置（Experimental Setup）
   - 数学与物理建模（Math & Physics）
   - 实验分析（Experiments）
   - 优缺点分析（Critical Review）
   - 对我的启发（For My Research）
   - Idea 扩展与下一步（Next Steps）
   - 引用格式（BibTeX）
4. 内容以论文证据为准，批判性评价与论文报告的事实明确区分。

论文元数据：
{paper_info}

现有正文（可能不完整）：
{existing_body[:6000]}

论文原文节选：
{source_content[:12000]}
"""


def call_claude_api(prompt: str, api_key: str) -> Optional[str]:
    try:
        from anthropic import Anthropic
    except ImportError as exc:
        raise RuntimeError("缺少 anthropic 依赖，请安装 scripts/requirements.txt") from exc

    base_url = os.environ.get("ANTHROPIC_BASE_URL", "")
    model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
    if base_url:
        client = Anthropic(api_key=api_key, base_url=base_url)
    else:
        client = Anthropic(api_key=api_key)

    try:
        response = client.messages.create(
            model=model,
            max_tokens=8192,
            messages=[{"role": "user", "content": prompt}],
        )
    except Exception as exc:
        print(f"  [API ERROR] {exc}")
        return None

    text_blocks = [
        block.text for block in response.content
        if getattr(block, "text", None)
    ]
    return "\n".join(text_blocks).strip() or None


def clean_generated_body(content: str) -> str:
    cleaned = content.strip()
    wrapped = False
    if cleaned.startswith("```markdown"):
        wrapped = True
        cleaned = cleaned[len("```markdown"):].strip()
    elif cleaned.startswith("```"):
        wrapped = True
        cleaned = cleaned[3:].strip()
    if wrapped and cleaned.endswith("```"):
        cleaned = cleaned[:-3].strip()
    if cleaned.startswith("---"):
        parts = cleaned.split("---", 2)
        if len(parts) >= 3:
            cleaned = parts[2].strip()
    if "TL;DR" not in cleaned and "一句话总结" not in cleaned:
        raise ValueError("模型输出缺少 TL;DR 章节")
    return cleaned


def render_abstract(metadata: dict, body: str) -> str:
    frontmatter = yaml.safe_dump(
        metadata, allow_unicode=True, default_flow_style=False, sort_keys=False
    ).strip()
    return f"---\n{frontmatter}\n---\n\n{body.strip()}\n"


def needs_regeneration(content: str) -> bool:
    return "TL;DR" not in content and "一句话总结" not in content


def find_papers_to_process(base_dir: Path, force: bool = False) -> list[Path]:
    papers = []
    for abstract_path in sorted(base_dir.glob("[0-9][0-9][0-9][0-9]/*/abstract.md")):
        paper_dir = abstract_path.parent
        if not read_content_file(paper_dir):
            continue
        content = abstract_path.read_text(encoding="utf-8")
        if force or needs_regeneration(content):
            papers.append(paper_dir)
    return papers


def process_paper(paper_dir: Path, api_key: str) -> bool:
    abstract_path = paper_dir / "abstract.md"
    try:
        metadata, existing_body = parse_abstract_md(abstract_path)
        source_content = read_content_file(paper_dir)
        print(f"  Processing: {metadata.get('title', paper_dir.name)}")
        generated = call_claude_api(
            build_prompt(metadata, existing_body, source_content), api_key
        )
        if not generated:
            return False
        body = clean_generated_body(generated)
        abstract_path.write_text(render_abstract(metadata, body), encoding="utf-8")
        print(f"  [OK] Updated: {abstract_path}")
        return True
    except (OSError, ValueError, yaml.YAMLError, RuntimeError) as exc:
        print(f"  [ERROR] {paper_dir.name}: {exc}")
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="使用 Claude 完善 abstract.md 中文分析")
    parser.add_argument("--api-key", default=None, help="Anthropic API key，推荐使用环境变量")
    parser.add_argument("--limit", type=int, default=0, help="处理数量上限，0 表示全部")
    parser.add_argument("--dry-run", action="store_true", help="仅列出待处理论文")
    parser.add_argument("--apply", action="store_true", help="调用 API 并覆盖 abstract.md")
    parser.add_argument("--force", action="store_true", help="包括已有 TL;DR 的论文")
    parser.add_argument("--base-dir", type=Path, default=PAPERS_DIR)
    args = parser.parse_args()

    if args.dry_run == args.apply:
        parser.error("必须且只能指定 --dry-run 或 --apply")
    if not args.base_dir.exists():
        parser.error(f"论文目录不存在: {args.base_dir}")

    papers = find_papers_to_process(args.base_dir, force=args.force)
    if args.limit > 0:
        papers = papers[:args.limit]
    print(f"找到 {len(papers)} 篇待处理论文")

    if args.dry_run:
        for paper_dir in papers:
            print(f"  {paper_dir.relative_to(args.base_dir)}")
        return 0

    api_key = get_api_key(args.api_key)
    if not api_key:
        print("错误: 请设置 ANTHROPIC_API_KEY", file=sys.stderr)
        return 1

    succeeded = 0
    for index, paper_dir in enumerate(papers):
        succeeded += int(process_paper(paper_dir, api_key))
        if index < len(papers) - 1:
            time.sleep(1.5)

    failed = len(papers) - succeeded
    print(f"完成: {succeeded} 成功, {failed} 失败")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
