#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Approve or reject a pending paper candidate with an auditable decision."""

import argparse
from datetime import date
import json
import os
from pathlib import Path
import re
import sys

import yaml


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
PAPERS_DIR = PROJECT_ROOT / "papers"
DECISIONS_FILE = PROJECT_ROOT / "_data" / "review_decisions.json"
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.utils.normalizers import normalize_arxiv  # noqa: E402


def find_candidate(arxiv_id: str, papers_dir: Path = PAPERS_DIR) -> Path:
    matches = list(papers_dir.glob(f"[0-9][0-9][0-9][0-9]/{arxiv_id}/abstract.md"))
    if len(matches) != 1:
        raise ValueError(f"无法唯一定位候选论文 {arxiv_id}: 找到 {len(matches)} 个")
    return matches[0]


def parse_abstract(path: Path) -> tuple[dict, str]:
    content = path.read_text(encoding="utf-8")
    parts = content.split("---", 2)
    if not content.startswith("---") or len(parts) < 3:
        raise ValueError(f"缺少完整 YAML front matter: {path}")
    metadata = yaml.safe_load(parts[1]) or {}
    if not isinstance(metadata, dict):
        raise ValueError(f"YAML front matter 必须是对象: {path}")
    return metadata, parts[2].strip()


def render_abstract(metadata: dict, body: str) -> str:
    frontmatter = yaml.safe_dump(
        metadata,
        allow_unicode=True,
        default_flow_style=False,
        sort_keys=False,
    ).strip()
    return f"---\n{frontmatter}\n---\n\n{body.strip()}\n"


def replace_tldr(body: str, summary: str) -> str:
    pattern = re.compile(
        r"(## 一句话总结（TL;DR）\s*)\n.*?(?=\n\n## |\Z)",
        flags=re.DOTALL,
    )
    updated, count = pattern.subn(
        lambda match: f"{match.group(1)}\n> {summary.strip()}",
        body,
        count=1,
    )
    if count != 1:
        raise ValueError("候选正文缺少“一句话总结（TL;DR）”章节")
    return updated


def approve_candidate(
    path: Path,
    *,
    reviewer: str,
    summary: str = "",
    apply: bool = False,
) -> None:
    reviewer = reviewer.strip()
    if not reviewer:
        raise ValueError("批准候选必须记录审核人")
    metadata, body = parse_abstract(path)
    if metadata.get("review_status") != "pending":
        raise ValueError(f"论文不是 pending 状态: {path}")
    has_placeholder = "尚未人工精读" in body
    if has_placeholder and not summary:
        raise ValueError("自动候选必须通过 --summary 提供人工确认的一句话总结")
    if summary:
        body = replace_tldr(body, summary)

    metadata["review_status"] = "approved"
    metadata["reviewed_at"] = date.today().isoformat()
    metadata["reviewed_by"] = reviewer
    metadata.pop("collection_status", None)

    if apply:
        path.write_text(render_abstract(metadata, body), encoding="utf-8")
    print(f"{'已批准' if apply else '将批准'}: {path}")


def load_decisions(path: Path) -> dict:
    if not path.exists():
        return {"version": 1, "rejected": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("rejected", []), list):
        raise ValueError(f"审核记录格式无效: {path}")
    data.setdefault("version", 1)
    data.setdefault("rejected", [])
    return data


def reject_candidate(
    path: Path,
    decisions_path: Path,
    *,
    reason: str,
    reviewer: str,
    apply: bool = False,
) -> None:
    reviewer = reviewer.strip()
    reason = reason.strip()
    if not reviewer:
        raise ValueError("拒绝候选必须记录审核人")
    if not reason:
        raise ValueError("拒绝候选必须记录原因")
    metadata, _ = parse_abstract(path)
    if metadata.get("review_status") != "pending":
        raise ValueError(f"论文不是 pending 状态: {path}")
    paper_dir = path.parent
    unexpected = [item.name for item in paper_dir.iterdir() if item.name != "abstract.md"]
    if unexpected:
        raise ValueError(f"候选目录包含额外文件，拒绝自动删除: {', '.join(unexpected)}")

    arxiv_id = normalize_arxiv(metadata.get("arXiv", ""))
    if not arxiv_id:
        raise ValueError(f"候选缺少合法 arXiv ID: {path}")
    decisions = load_decisions(decisions_path)
    existing = {
        normalize_arxiv(item.get("arxiv_id", ""))
        for item in decisions["rejected"]
        if isinstance(item, dict)
    }
    if arxiv_id not in existing:
        decisions["rejected"].append(
            {
                "arxiv_id": arxiv_id,
                "title": str(metadata.get("title", "")),
                "reason": reason,
                "decided_at": date.today().isoformat(),
                "reviewed_by": reviewer,
            }
        )
        decisions["rejected"].sort(key=lambda item: item.get("arxiv_id", ""))

    if apply:
        decisions_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = decisions_path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(decisions, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        os.replace(temporary, decisions_path)
        path.unlink()
        paper_dir.rmdir()
    print(f"{'已拒绝' if apply else '将拒绝'}: {arxiv_id} ({reason})")


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="审核自动采集或 Issue 投稿候选")
    parser.add_argument("action", choices=("approve", "reject"))
    parser.add_argument("arxiv_id")
    parser.add_argument("--reviewer", default=os.environ.get("GITHUB_ACTOR", ""))
    parser.add_argument("--summary", default="", help="批准时替换候选 TL;DR")
    parser.add_argument("--reason", default="", help="拒绝原因")
    parser.add_argument("--apply", action="store_true", help="实际写入审核结果")
    parser.add_argument("--papers-dir", type=Path, default=PAPERS_DIR)
    parser.add_argument("--decisions-file", type=Path, default=DECISIONS_FILE)
    args = parser.parse_args(argv)
    args.arxiv_id = normalize_arxiv(args.arxiv_id)
    if not args.arxiv_id:
        parser.error("arxiv_id 无效")
    if not args.reviewer.strip():
        parser.error("必须通过 --reviewer 或 GITHUB_ACTOR 指定审核人")
    if args.action == "reject" and not args.reason.strip():
        parser.error("reject 必须提供 --reason")
    return args


def main(argv=None) -> int:
    args = parse_args(argv)
    try:
        candidate = find_candidate(args.arxiv_id, args.papers_dir)
        if args.action == "approve":
            approve_candidate(
                candidate,
                reviewer=args.reviewer,
                summary=args.summary,
                apply=args.apply,
            )
        else:
            reject_candidate(
                candidate,
                args.decisions_file,
                reason=args.reason,
                reviewer=args.reviewer,
                apply=args.apply,
            )
    except (OSError, ValueError, json.JSONDecodeError, yaml.YAMLError) as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 1
    if not args.apply:
        print("预览完成；添加 --apply 才会写入文件")
    return 0


if __name__ == "__main__":
    sys.exit(main())
