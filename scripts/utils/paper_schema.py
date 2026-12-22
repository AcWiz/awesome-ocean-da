# -*- coding: utf-8 -*-
"""论文数据模型"""

from dataclasses import asdict, dataclass, field
from datetime import datetime
import re
from typing import List, Optional


VALID_REVIEW_STATUSES = {"pending", "approved"}
VALID_DISCOVERY_SOURCES = {"legacy", "manual", "automated_arxiv", "github_issue"}
VALID_READ_STATUSES = {"unread", "skim", "read", "deep_read", "priority-read"}


@dataclass
class PaperMetadata:
    """论文元数据"""
    title: str
    arxiv_id: str
    authors: List[str]
    year: int
    source: str = "arXiv"
    venue: str = "arXiv"
    doi: Optional[str] = None
    abstract: str = ""
    method_tags: List[str] = field(default_factory=list)
    application_tags: List[str] = field(default_factory=list)
    difficulty: str = "★★★☆☆"
    importance: str = "★★★☆☆"
    read_status: str = "skim"
    date_collected: str = ""
    paper_url: str = ""
    pdf_url: str = ""
    arxiv_categories: List[str] = field(default_factory=list)
    primary_category: str = ""
    published_date: str = ""
    updated_date: str = ""
    relevance_score: Optional[int] = None
    collection_queries: List[str] = field(default_factory=list)
    collection_reasons: List[str] = field(default_factory=list)
    task: str = ""
    method_categories: List[str] = field(default_factory=list)
    application_categories: List[str] = field(default_factory=list)
    review_status: str = "approved"
    discovery_source: str = "manual"
    reviewed_at: str = ""
    reviewed_by: str = ""
    # Deprecated compatibility field for candidates created by older tooling.
    collection_status: str = ""

    def __post_init__(self):
        if not self.date_collected:
            self.date_collected = datetime.now().strftime("%Y-%m-%d")
        if self.arxiv_id and not self.paper_url:
            self.paper_url = f"https://arxiv.org/abs/{self.arxiv_id}"
        if self.arxiv_id and not self.pdf_url:
            self.pdf_url = f"https://arxiv.org/pdf/{self.arxiv_id}.pdf"

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def short_name(self) -> str:
        """生成短名称（URL-safe）"""
        # 移除特殊字符，只保留字母数字和连字符
        name = self.title.lower()
        # 移除常见前缀
        for prefix in ["a ", "an ", "the "]:
            if name.startswith(prefix):
                name = name[len(prefix):]
        # 只保留字母数字和空格
        import re
        name = re.sub(r'[^a-z0-9\s-]', '', name)
        # 替换空格为下划线，取前50字符
        name = '_'.join(name.split())[:50]
        return name

    def to_yaml_front_matter(self) -> str:
        """生成 YAML front matter"""
        import yaml
        data = {
            'title': self.title,
            'arXiv': self.arxiv_id,
            'authors': self.authors,
            'year': self.year,
            'source': self.source,
            'method_tags': self.method_tags,
            'application_tags': self.application_tags,
            'difficulty': self.difficulty,
            'importance': self.importance,
            'read_status': self.read_status,
            'date_collected': self.date_collected,
        }
        if self.venue:
            data['venue'] = self.venue
        if self.doi:
            data['doi'] = self.doi
        if self.paper_url:
            data['paper_url'] = self.paper_url
        if self.pdf_url:
            data['pdf_url'] = self.pdf_url
        if self.arxiv_categories:
            data['arxiv_categories'] = self.arxiv_categories
        if self.primary_category:
            data['primary_category'] = self.primary_category
        if self.published_date:
            data['published_date'] = self.published_date
        if self.updated_date:
            data['updated_date'] = self.updated_date
        if self.relevance_score is not None:
            data['relevance_score'] = self.relevance_score
        if self.collection_queries:
            data['collection_queries'] = self.collection_queries
        if self.collection_reasons:
            data['collection_reasons'] = self.collection_reasons
        if self.task:
            data['task'] = self.task
        if self.method_categories:
            data['method_categories'] = self.method_categories
        if self.application_categories:
            data['application_categories'] = self.application_categories
        if self.review_status:
            data['review_status'] = self.review_status
        if self.discovery_source:
            data['discovery_source'] = self.discovery_source
        if self.reviewed_at:
            data['reviewed_at'] = self.reviewed_at
        if self.reviewed_by:
            data['reviewed_by'] = self.reviewed_by
        if self.collection_status:
            data['collection_status'] = self.collection_status

        yaml_str = yaml.safe_dump(data, allow_unicode=True, default_flow_style=False, sort_keys=False)
        return f"---\n{yaml_str}---\n"

    def to_markdown(self, include_abstract: bool = True) -> str:
        """生成带 YAML front matter 的 Markdown 内容"""
        content = self.to_yaml_front_matter()
        content += f"# {self.title}\n\n"
        content += "## 基本信息\n\n"
        content += f"- **arXiv**: [{self.arxiv_id}]({self.paper_url})\n"
        if self.venue:
            content += f"- **发表**: {self.venue}\n"
        if self.doi:
            content += f"- **DOI**: {self.doi}\n"
        content += f"- **作者**: {', '.join(self.authors[:5])}"
        if len(self.authors) > 5:
            content += f" et al."
        content += "\n"
        content += f"- **年份**: {self.year}\n"
        content += f"- **来源**: {self.source}\n\n"

        if include_abstract and self.abstract:
            first_sentence = re.split(r"(?<=[.!?])\s+", " ".join(self.abstract.split()), maxsplit=1)[0]
            if len(first_sentence) > 360:
                first_sentence = first_sentence[:357].rstrip() + "..."
            content += "## 一句话总结（TL;DR）\n\n"
            if self.review_status == "pending":
                content += "> 自动收集候选，尚未人工精读。原始摘要首句："
            else:
                content += "> 原始摘要首句："
            content += first_sentence + "\n\n"

            content += "## 原始摘要\n\n"
            content += self.abstract.strip() + "\n\n"

        if self.collection_queries or self.collection_reasons:
            content += "## 自动收集依据\n\n"
            content += f"- **审核状态**: {self.review_status}\n"
            content += f"- **发现来源**: {self.discovery_source}\n"
            if self.relevance_score is not None:
                content += f"- **相关性评分**: {self.relevance_score}\n"
            if self.collection_queries:
                content += f"- **命中查询**: {', '.join(self.collection_queries)}\n"
            if self.collection_reasons:
                content += f"- **评分信号**: {', '.join(self.collection_reasons)}\n"
            if self.arxiv_categories:
                content += f"- **arXiv 分类**: {', '.join(self.arxiv_categories)}\n"
            if self.published_date:
                content += f"- **首次提交**: {self.published_date}\n"
            if self.updated_date and self.updated_date != self.published_date:
                content += f"- **最近更新**: {self.updated_date}\n"
            content += "\n"

        if self.method_tags or self.application_tags:
            content += "## 标签\n\n"
            if self.method_tags:
                content += f"**方法**: {', '.join(self.method_tags)}\n"
            if self.application_tags:
                content += f"**应用**: {', '.join(self.application_tags)}\n"

        return content


def extract_tags_from_text(text: str, tag_dict: dict) -> List[str]:
    """从文本中提取标签"""
    found_tags = []

    for tag, keywords in tag_dict.items():
        for keyword in keywords:
            pattern = r"(?<!\w)" + re.escape(keyword).replace(r"\ ", r"\s+") + r"(?!\w)"
            if re.search(pattern, text, flags=re.IGNORECASE):
                found_tags.append(tag)
                break

    return found_tags
