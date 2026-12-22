#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 arXiv 搜索、筛选并保存 AI + 海洋数据同化论文候选。"""

import argparse
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, time as datetime_time, timedelta, timezone
from functools import lru_cache
import json
import logging
import os
from pathlib import Path
import re
import sys
from typing import Any, Dict, Iterable, List, Optional, Protocol, Sequence, Set, Tuple


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.search_strategy import (  # noqa: E402
    AI_SIGNAL_TERMS,
    APPLICATION_TAGS,
    ARXIV_CATEGORIES,
    ASSIMILATION_SIGNAL_TERMS,
    EXCLUDE_TERMS,
    FORECAST_SIGNAL_TERMS,
    METHOD_TAGS,
    OCEAN_SIGNAL_TERMS,
    SEARCH_TOPICS,
    SearchTopic,
)
from scripts.utils.normalizers import normalize_arxiv  # noqa: E402
from scripts.utils.paper_schema import PaperMetadata, extract_tags_from_text  # noqa: E402
from scripts.site_generation.taxonomy import (  # noqa: E402
    classify_applications,
    classify_methods,
    classify_task,
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)
REVIEW_DECISIONS_FILE = PROJECT_ROOT / "_data" / "review_decisions.json"


@lru_cache(maxsize=None)
def _term_pattern(term: str) -> re.Pattern:
    escaped = re.escape(term).replace(r"\ ", r"[\s-]+")
    return re.compile(r"(?<!\w)" + escaped + r"(?!\w)", flags=re.IGNORECASE)


def _matched_terms(text: str, weighted_terms: Dict[str, int]) -> List[Tuple[str, int]]:
    return [
        (term, weight)
        for term, weight in weighted_terms.items()
        if _term_pattern(term).search(text)
    ]


def _normalise_text(value: Any) -> str:
    return " ".join(str(value or "").split())


def _coerce_datetime(value: Any) -> Optional[datetime]:
    if isinstance(value, datetime):
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
    if isinstance(value, date):
        return datetime.combine(value, datetime_time.min, tzinfo=timezone.utc)
    return None


def _date_string(value: Any) -> str:
    converted = _coerce_datetime(value)
    return converted.date().isoformat() if converted else ""


@dataclass(frozen=True)
class RelevanceDecision:
    accepted: bool
    score: int
    reasons: Tuple[str, ...] = ()
    rejection: str = ""
    ocean_hits: Tuple[str, ...] = ()
    ai_hits: Tuple[str, ...] = ()
    assimilation_hits: Tuple[str, ...] = ()
    forecast_hits: Tuple[str, ...] = ()


def score_relevance(
    title: str,
    abstract: str,
    categories: Iterable[str] = (),
    *,
    min_score: int = 8,
    query_priority: int = 0,
) -> RelevanceDecision:
    """返回可解释的主题相关性评分，不依赖外部模型或网络。"""

    title = _normalise_text(title)
    text = f"{title} {_normalise_text(abstract)}"
    excluded = [term for term in EXCLUDE_TERMS if _term_pattern(term).search(text)]
    if excluded:
        return RelevanceDecision(
            accepted=False,
            score=0,
            rejection=f"excluded:{excluded[0]}",
        )

    ocean = _matched_terms(text, OCEAN_SIGNAL_TERMS)
    ai = _matched_terms(text, AI_SIGNAL_TERMS)
    assimilation = _matched_terms(text, ASSIMILATION_SIGNAL_TERMS)
    forecast = _matched_terms(text, FORECAST_SIGNAL_TERMS)

    ocean_score = min(sum(weight for _, weight in ocean), 8)
    ai_score = min(sum(weight for _, weight in ai), 8)
    assimilation_score = min(sum(weight for _, weight in assimilation), 6)
    forecast_score = min(sum(weight for _, weight in forecast), 4)

    if ocean_score < 2:
        return RelevanceDecision(
            accepted=False,
            score=ocean_score + ai_score + assimilation_score + forecast_score,
            rejection="missing-strong-ocean-signal",
            ocean_hits=tuple(term for term, _ in ocean),
            ai_hits=tuple(term for term, _ in ai),
            assimilation_hits=tuple(term for term, _ in assimilation),
            forecast_hits=tuple(term for term, _ in forecast),
        )
    if ai_score < 2 and assimilation_score < 3:
        return RelevanceDecision(
            accepted=False,
            score=ocean_score + ai_score + assimilation_score + forecast_score,
            rejection="missing-ai-or-assimilation-signal",
            ocean_hits=tuple(term for term, _ in ocean),
            ai_hits=tuple(term for term, _ in ai),
            assimilation_hits=tuple(term for term, _ in assimilation),
            forecast_hits=tuple(term for term, _ in forecast),
        )

    title_groups = (
        _matched_terms(title, OCEAN_SIGNAL_TERMS),
        _matched_terms(title, AI_SIGNAL_TERMS),
        _matched_terms(title, ASSIMILATION_SIGNAL_TERMS),
        _matched_terms(title, FORECAST_SIGNAL_TERMS),
    )
    title_bonus = sum(1 for matches in title_groups if matches)
    category_hits = sorted(set(categories).intersection(ARXIV_CATEGORIES))
    category_bonus = 1 if category_hits else 0
    score = (
        ocean_score
        + ai_score
        + assimilation_score
        + forecast_score
        + title_bonus
        + category_bonus
        + max(query_priority, 0)
    )

    reasons = []
    reasons.extend(f"ocean:{term}" for term, _ in ocean[:3])
    reasons.extend(f"ai:{term}" for term, _ in ai[:3])
    reasons.extend(f"assimilation:{term}" for term, _ in assimilation[:3])
    reasons.extend(f"task:{term}" for term, _ in forecast[:3])
    reasons.extend(f"category:{category}" for category in category_hits[:2])
    if title_bonus:
        reasons.append(f"title-bonus:{title_bonus}")
    if query_priority:
        reasons.append(f"query-priority:{query_priority}")

    return RelevanceDecision(
        accepted=score >= min_score,
        score=score,
        reasons=tuple(reasons),
        rejection="" if score >= min_score else f"below-threshold:{score}<{min_score}",
        ocean_hits=tuple(term for term, _ in ocean),
        ai_hits=tuple(term for term, _ in ai),
        assimilation_hits=tuple(term for term, _ in assimilation),
        forecast_hits=tuple(term for term, _ in forecast),
    )


class SearchBackend(Protocol):
    def search(self, topic: SearchTopic, max_results: int) -> Iterable[Any]:
        """搜索一个主题，失败时抛出异常。"""


class ArxivSearchBackend:
    """对 arxiv 包的薄封装，便于离线测试和集中配置重试。"""

    def __init__(self) -> None:
        try:
            import arxiv
            import requests
        except ImportError as exc:
            raise RuntimeError(
                "缺少 arxiv/requests 依赖，请安装 scripts/requirements-core.txt"
            ) from exc

        class TimeoutSession(requests.Session):
            def request(self, method, url, **kwargs):
                kwargs.setdefault("timeout", (10, 30))
                return super().request(method, url, **kwargs)

        self.arxiv = arxiv
        client_options = {"page_size": 100, "delay_seconds": 3.5}
        try:
            self.client = arxiv.Client(num_retries=2, **client_options)
        except TypeError:
            # arxiv 1.x 不接受 num_retries，保留最低兼容性。
            self.client = arxiv.Client(**client_options)
        if hasattr(self.client, "_session"):
            # arxiv 4.x 未设置 requests 超时；避免 runner 在半开连接上无限等待。
            self.client._session = TimeoutSession()

    def search(self, topic: SearchTopic, max_results: int) -> Iterable[Any]:
        search = self.arxiv.Search(
            query=topic.query,
            max_results=max_results,
            sort_by=self.arxiv.SortCriterion.SubmittedDate,
            sort_order=self.arxiv.SortOrder.Descending,
        )
        return list(self.client.results(search))


@dataclass
class QueryStats:
    name: str
    query: str
    status: str = "ok"
    fetched: int = 0
    existing: int = 0
    review_rejected: int = 0
    duplicate_candidates: int = 0
    rejected: int = 0
    rejection_reasons: Dict[str, int] = field(default_factory=dict)
    outside_lookback: int = 0
    invalid: int = 0
    accepted: int = 0
    error: str = ""


@dataclass
class PaperCandidate:
    paper: PaperMetadata
    score: int
    activity_at: datetime
    matched_queries: Set[str] = field(default_factory=set)
    reasons: Set[str] = field(default_factory=set)

    def merge(
        self,
        paper: PaperMetadata,
        decision: RelevanceDecision,
        topic_name: str,
        activity_at: datetime,
    ) -> None:
        self.matched_queries.add(topic_name)
        self.reasons.update(decision.reasons)
        if activity_at > self.activity_at:
            self.paper = paper
            self.activity_at = activity_at
        self.score = max(self.score, decision.score)

    def finalise_metadata(self) -> None:
        self.paper.relevance_score = self.score
        self.paper.collection_queries = sorted(self.matched_queries)
        self.paper.collection_reasons = sorted(self.reasons)


@dataclass
class CollectionRunResult:
    dry_run: bool
    started_at: str
    finished_at: str = ""
    existing_papers: int = 0
    candidate_count: int = 0
    selected: List[PaperCandidate] = field(default_factory=list)
    saved: int = 0
    save_errors: List[str] = field(default_factory=list)
    query_stats: List[QueryStats] = field(default_factory=list)
    configuration: Dict[str, Any] = field(default_factory=dict)
    fatal_error: str = ""

    def to_dict(self) -> dict:
        query_totals = {
            key: sum(getattr(stats, key) for stats in self.query_stats)
            for key in (
                "fetched",
                "existing",
                "review_rejected",
                "duplicate_candidates",
                "rejected",
                "outside_lookback",
                "invalid",
                "accepted",
            )
        }
        return {
            "dry_run": self.dry_run,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "existing_papers": self.existing_papers,
            "candidate_count": self.candidate_count,
            "selected_count": len(self.selected),
            "saved": self.saved,
            "save_errors": self.save_errors,
            "fatal_error": self.fatal_error,
            "configuration": self.configuration,
            "query_totals": query_totals,
            "queries": [asdict(stats) for stats in self.query_stats],
            "selected": [
                {
                    "arxiv_id": candidate.paper.arxiv_id,
                    "title": candidate.paper.title,
                    "score": candidate.score,
                    "queries": sorted(candidate.matched_queries),
                    "reasons": sorted(candidate.reasons),
                    "published_date": candidate.paper.published_date,
                }
                for candidate in self.selected
            ],
        }


class CollectionError(RuntimeError):
    def __init__(self, message: str, result: CollectionRunResult) -> None:
        super().__init__(message)
        self.result = result


class PaperCollector:
    """聚合多个搜索主题，去重、排序并保存候选论文。"""

    PAPERS_DIR = PROJECT_ROOT / "papers"

    def __init__(
        self,
        max_results: int = 5,
        *,
        min_score: int = 8,
        lookback_days: int = 120,
        papers_dir: Optional[Path] = None,
        review_decisions_file: Optional[Path] = None,
        search_backend: Optional[SearchBackend] = None,
        now: Optional[datetime] = None,
    ) -> None:
        self.max_results = max_results
        self.min_score = min_score
        self.lookback_days = lookback_days
        self.papers_dir = Path(papers_dir) if papers_dir else self.PAPERS_DIR
        self.review_decisions_file = (
            Path(review_decisions_file)
            if review_decisions_file
            else REVIEW_DECISIONS_FILE
        )
        self.search_backend = search_backend
        self.now = _coerce_datetime(now) or datetime.now(timezone.utc)
        self.collected_ids: Set[str] = set()
        self.rejected_ids: Set[str] = set()
        self.newly_collected: List[PaperMetadata] = []
        self.last_result: Optional[CollectionRunResult] = None
        self._load_collected_ids()
        self._load_review_decisions()

    def _load_collected_ids(self) -> None:
        """从受版本控制的 abstract.md 扫描已收集 ID。"""
        import yaml

        for abstract_path in self.papers_dir.glob("[0-9][0-9][0-9][0-9]/*/abstract.md"):
            try:
                content = abstract_path.read_text(encoding="utf-8")
                if not content.startswith("---"):
                    continue
                metadata = yaml.safe_load(content.split("---", 2)[1]) or {}
                arxiv_id = normalize_arxiv(metadata.get("arXiv", ""))
                if arxiv_id:
                    self.collected_ids.add(arxiv_id)
            except (OSError, yaml.YAMLError, AttributeError, TypeError):
                logger.warning("无法读取已有论文元数据: %s", abstract_path)

        logger.info("从论文目录加载 %d 篇已收集论文", len(self.collected_ids))

    def _load_review_decisions(self) -> None:
        """Load human rejections so closed candidates are not rediscovered."""
        if not self.review_decisions_file.exists():
            return
        try:
            data = json.loads(self.review_decisions_file.read_text(encoding="utf-8"))
            rejected = data.get("rejected", [])
            for entry in rejected:
                raw_id = entry.get("arxiv_id", "") if isinstance(entry, dict) else entry
                arxiv_id = normalize_arxiv(raw_id)
                if arxiv_id:
                    self.rejected_ids.add(arxiv_id)
        except (OSError, json.JSONDecodeError, AttributeError, TypeError) as exc:
            raise RuntimeError(f"无法读取人工审核记录 {self.review_decisions_file}: {exc}") from exc
        logger.info("加载 %d 篇人工拒绝论文", len(self.rejected_ids))

    @staticmethod
    def _year_from_arxiv_id(arxiv_id: str) -> int:
        match = re.match(r"(\d{2})(\d{2})\.\d+", arxiv_id)
        if match:
            yy = int(match.group(1))
            return 2000 + yy if yy < 90 else 1900 + yy
        return datetime.now().year

    def _result_to_candidate(
        self,
        result: Any,
        topic: SearchTopic,
    ) -> Tuple[Optional[PaperCandidate], str]:
        arxiv_id = normalize_arxiv(getattr(result, "entry_id", ""))
        if not arxiv_id:
            return None, "invalid"
        if arxiv_id in self.collected_ids:
            return None, "existing"
        if arxiv_id in self.rejected_ids:
            return None, "review-rejected"

        title = _normalise_text(getattr(result, "title", "")) or "Untitled"
        abstract = _normalise_text(getattr(result, "summary", ""))
        categories = list(getattr(result, "categories", None) or [])
        decision = score_relevance(
            title,
            abstract,
            categories,
            min_score=self.min_score,
            query_priority=topic.priority,
        )
        if not decision.accepted:
            return None, f"rejected:{decision.rejection}"

        published = _coerce_datetime(getattr(result, "published", None))
        updated = _coerce_datetime(getattr(result, "updated", None))
        activity_at = max(
            value for value in (published, updated, datetime(1970, 1, 1, tzinfo=timezone.utc)) if value
        )
        if self.lookback_days > 0:
            cutoff = self.now - timedelta(days=self.lookback_days)
            if activity_at < cutoff:
                return None, "outside-lookback"

        method_tags = extract_tags_from_text(f"{title} {abstract}", METHOD_TAGS)
        application_tags = extract_tags_from_text(f"{title} {abstract}", APPLICATION_TAGS)
        if not method_tags:
            method_tags = ["Data-Assimilation" if decision.assimilation_hits else "Deep-Learning"]
        if not application_tags:
            if decision.assimilation_hits:
                application_tags = ["Ocean-DA"]
            elif decision.forecast_hits:
                application_tags = ["Ocean-Forecast"]
            else:
                application_tags = ["Ocean-Modeling"]

        classification_input = {
            "title": title,
            "abstract_preview": abstract,
            "method_tags": method_tags,
            "application_tags": application_tags,
        }
        task = classify_task(classification_input).key
        method_categories = [
            category.key for category in classify_methods(classification_input)
        ]
        application_categories = [
            category.key for category in classify_applications(classification_input)
        ]

        authors = [_normalise_text(author) for author in (getattr(result, "authors", None) or [])]
        authors = [author for author in authors if author] or ["Unknown"]
        year = published.year if published else self._year_from_arxiv_id(arxiv_id)
        journal_ref = _normalise_text(getattr(result, "journal_ref", ""))
        primary_category = _normalise_text(getattr(result, "primary_category", ""))

        paper = PaperMetadata(
            title=title,
            arxiv_id=arxiv_id,
            authors=authors,
            year=year,
            source="arXiv",
            venue=journal_ref or "arXiv",
            doi=_normalise_text(getattr(result, "doi", "")) or None,
            abstract=abstract,
            method_tags=method_tags,
            application_tags=application_tags,
            read_status="unread",
            date_collected=self.now.date().isoformat(),
            paper_url=f"https://arxiv.org/abs/{arxiv_id}",
            pdf_url=f"https://arxiv.org/pdf/{arxiv_id}.pdf",
            arxiv_categories=categories,
            primary_category=primary_category,
            published_date=_date_string(published),
            updated_date=_date_string(updated),
            relevance_score=decision.score,
            collection_queries=[topic.name],
            collection_reasons=list(decision.reasons),
            task=task,
            method_categories=method_categories,
            application_categories=application_categories,
            review_status="pending",
            discovery_source="automated_arxiv",
        )
        return (
            PaperCandidate(
                paper=paper,
                score=decision.score,
                activity_at=activity_at,
                matched_queries={topic.name},
                reasons=set(decision.reasons),
            ),
            "accepted",
        )

    def _create_paper_dir(self, paper: PaperMetadata) -> Path:
        year_dir = self.papers_dir / str(paper.year)
        year_dir.mkdir(parents=True, exist_ok=True)
        paper_dir = year_dir / paper.arxiv_id
        if paper_dir.exists():
            raise FileExistsError(f"论文目录已存在: {paper_dir}")
        paper_dir.mkdir(parents=True)
        return paper_dir

    def save_paper(self, paper: PaperMetadata) -> Path:
        paper_dir = self._create_paper_dir(paper)
        abstract_path = paper_dir / "abstract.md"
        try:
            abstract_path.write_text(paper.to_markdown(), encoding="utf-8")
        except Exception:
            # 只清理由本次调用新建的路径，避免残留目录阻塞下次重试。
            abstract_path.unlink(missing_ok=True)
            paper_dir.rmdir()
            raise
        logger.info("已保存: %s", paper_dir)
        return abstract_path

    def run(
        self,
        *,
        dry_run: bool = False,
        max_per_query: int = 25,
        query_offset: int = 0,
        query_limit: int = 0,
        topics: Optional[Sequence[SearchTopic]] = None,
    ) -> CollectionRunResult:
        started = datetime.now(timezone.utc)
        result = CollectionRunResult(
            dry_run=dry_run,
            started_at=started.isoformat(),
            existing_papers=len(self.collected_ids),
            configuration={
                "max_results": self.max_results,
                "max_per_query": max_per_query,
                "min_score": self.min_score,
                "lookback_days": self.lookback_days,
                "query_offset": query_offset,
                "query_limit": query_limit,
            },
        )
        self.last_result = result
        selected_topics = list(topics or SEARCH_TOPICS)
        if query_offset > 0:
            selected_topics = selected_topics[query_offset:]
        if query_limit > 0:
            selected_topics = selected_topics[:query_limit]
        if not selected_topics:
            result.finished_at = datetime.now(timezone.utc).isoformat()
            result.fatal_error = "查询范围为空，请检查 --query-offset 和 --query-limit"
            raise CollectionError(result.fatal_error, result)
        backend = self.search_backend or ArxivSearchBackend()

        candidates: Dict[str, PaperCandidate] = {}
        logger.info("开始检索 %d 个主题，每个主题最多 %d 条结果", len(selected_topics), max_per_query)

        for topic in selected_topics:
            stats = QueryStats(name=topic.name, query=topic.query)
            result.query_stats.append(stats)
            logger.info("搜索主题: %s", topic.name)
            try:
                search_results = list(backend.search(topic, max_per_query))
            except Exception as exc:
                stats.status = "error"
                stats.error = _normalise_text(exc)
                logger.error("搜索失败 [%s]: %s", topic.name, exc)
                continue

            stats.fetched = len(search_results)
            for raw_result in search_results:
                candidate, outcome = self._result_to_candidate(raw_result, topic)
                if outcome == "invalid":
                    stats.invalid += 1
                    continue
                if outcome == "existing":
                    stats.existing += 1
                    continue
                if outcome == "review-rejected":
                    stats.review_rejected += 1
                    continue
                if outcome == "outside-lookback":
                    stats.outside_lookback += 1
                    continue
                if outcome.startswith("rejected:"):
                    stats.rejected += 1
                    rejection_reason = outcome.split(":", 1)[1]
                    stats.rejection_reasons[rejection_reason] = (
                        stats.rejection_reasons.get(rejection_reason, 0) + 1
                    )
                    continue
                if candidate is None:
                    stats.invalid += 1
                    continue

                existing_candidate = candidates.get(candidate.paper.arxiv_id)
                if existing_candidate:
                    existing_candidate.merge(
                        candidate.paper,
                        score_relevance(
                            candidate.paper.title,
                            candidate.paper.abstract,
                            candidate.paper.arxiv_categories,
                            min_score=self.min_score,
                            query_priority=topic.priority,
                        ),
                        topic.name,
                        candidate.activity_at,
                    )
                    stats.duplicate_candidates += 1
                else:
                    candidates[candidate.paper.arxiv_id] = candidate
                    stats.accepted += 1

        result.candidate_count = len(candidates)
        ranked = sorted(
            candidates.values(),
            key=lambda item: (item.score, item.activity_at, len(item.matched_queries), item.paper.arxiv_id),
            reverse=True,
        )
        result.selected = ranked[: self.max_results]
        for candidate in result.selected:
            candidate.finalise_metadata()
            logger.info(
                "%s候选 [%s] score=%d %s",
                "[DRY RUN] " if dry_run else "",
                candidate.paper.arxiv_id,
                candidate.score,
                candidate.paper.title,
            )
            if dry_run:
                continue
            try:
                self.save_paper(candidate.paper)
            except Exception as exc:
                message = f"{candidate.paper.arxiv_id}: {_normalise_text(exc)}"
                result.save_errors.append(message)
                logger.error("保存论文失败: %s", message)
                continue
            self.collected_ids.add(candidate.paper.arxiv_id)
            self.newly_collected.append(candidate.paper)
            result.saved += 1

        result.finished_at = datetime.now(timezone.utc).isoformat()
        failed_queries = sum(stats.status == "error" for stats in result.query_stats)
        logger.info(
            "采集完成: fetched=%d, candidates=%d, selected=%d, saved=%d, failed_queries=%d",
            sum(stats.fetched for stats in result.query_stats),
            result.candidate_count,
            len(result.selected),
            result.saved,
            failed_queries,
        )

        if result.query_stats and failed_queries == len(result.query_stats):
            result.fatal_error = "全部 arXiv 查询失败，未将本次运行视为成功"
            raise CollectionError(result.fatal_error, result)
        return result


def write_report(result: CollectionRunResult, path: Optional[Path]) -> None:
    if not path:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(result.to_dict(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    logger.info("采集报告: %s", path)


def append_github_summary(result: CollectionRunResult) -> None:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary_path:
        return

    def clean(value: Any) -> str:
        return _normalise_text(value).replace("|", r"\|")

    lines = [
        "## arXiv paper collection",
        "",
        f"- Existing papers: {result.existing_papers}",
        f"- Candidates after filtering: {result.candidate_count}",
        f"- Skipped after human rejection: {sum(item.review_rejected for item in result.query_stats)}",
        f"- Selected: {len(result.selected)}",
        f"- Saved: {result.saved}",
        f"- Failed queries: {sum(item.status == 'error' for item in result.query_stats)}",
        "",
    ]
    if result.selected:
        lines.extend(["| arXiv | Score | Title |", "| --- | ---: | --- |"])
        lines.extend(
            f"| {clean(item.paper.arxiv_id)} | {item.score} | {clean(item.paper.title)} |"
            for item in result.selected
        )
        lines.append("")
    if result.fatal_error:
        lines.extend([f"**Error:** {clean(result.fatal_error)}", ""])

    with Path(summary_path).open("a", encoding="utf-8") as summary_file:
        summary_file.write("\n".join(lines))


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="搜集 AI + 海洋数据同化论文候选")
    parser.add_argument("--max-results", type=int, default=5, help="本次最多保存的候选数 (默认: 5)")
    parser.add_argument("--max-per-query", type=int, default=25, help="每个主题最多拉取的结果数 (默认: 25)")
    parser.add_argument("--query-limit", type=int, default=0, help="只运行前 N 个主题，0 表示全部")
    parser.add_argument("--query-offset", type=int, default=0, help="跳过前 N 个检索主题 (默认: 0)")
    parser.add_argument("--lookback-days", type=int, default=120, help="只考虑最近 N 天有更新的论文，0 表示不限")
    parser.add_argument("--min-score", type=int, default=8, help="相关性最低分 (默认: 8)")
    parser.add_argument("--report", type=Path, help="将本次采集详情写入 JSON 文件")
    parser.add_argument("--dry-run", action="store_true", help="只搜索和筛选，不写入 papers 目录")
    args = parser.parse_args(argv)
    if args.max_results < 1:
        parser.error("--max-results 必须大于 0")
    if args.max_per_query < 1:
        parser.error("--max-per-query 必须大于 0")
    if args.query_limit < 0 or args.query_offset < 0 or args.lookback_days < 0 or args.min_score < 0:
        parser.error("--query-limit、--query-offset、--lookback-days 和 --min-score 不能为负数")
    return args


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    try:
        collector = PaperCollector(
            max_results=args.max_results,
            min_score=args.min_score,
            lookback_days=args.lookback_days,
            search_backend=ArxivSearchBackend(),
        )
    except RuntimeError as exc:
        logger.error("%s", exc)
        result = CollectionRunResult(
            dry_run=args.dry_run,
            started_at=datetime.now(timezone.utc).isoformat(),
            finished_at=datetime.now(timezone.utc).isoformat(),
            fatal_error=str(exc),
        )
        write_report(result, args.report)
        append_github_summary(result)
        return 2

    try:
        result = collector.run(
            dry_run=args.dry_run,
            max_per_query=args.max_per_query,
            query_offset=args.query_offset,
            query_limit=args.query_limit,
        )
    except CollectionError as exc:
        result = exc.result
        logger.error("%s", exc)
        write_report(result, args.report)
        append_github_summary(result)
        return 2

    write_report(result, args.report)
    append_github_summary(result)
    return 1 if result.save_errors else 0


if __name__ == "__main__":
    sys.exit(main())
