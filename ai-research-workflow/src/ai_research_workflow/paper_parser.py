from __future__ import annotations

from dataclasses import dataclass, asdict
from collections import Counter
import re
from typing import Iterable


STOPWORDS = {
    "the", "and", "for", "that", "with", "this", "from", "are", "was", "were",
    "have", "has", "had", "into", "their", "there", "where", "which", "when",
    "then", "than", "using", "use", "used", "can", "our", "its", "such",
    "我们", "一个", "一种", "进行", "通过", "可以", "以及", "为了", "本文", "方法",
    "实验", "结果", "模型", "算法", "系统",
}


@dataclass
class Section:
    title: str
    content: str


@dataclass
class PaperAnalysis:
    title: str
    sections: list[Section]
    keywords: list[str]
    equations: list[str]
    algorithm_clues: list[str]
    short_summary: str

    def to_dict(self) -> dict:
        data = asdict(self)
        return data


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def guess_title(text: str) -> str:
    for line in text.splitlines():
        line = line.strip(" #\t")
        if len(line) >= 8:
            return line[:120]
    return "Untitled Document"


def split_sections(text: str) -> list[Section]:
    text = normalize_text(text)
    heading_pattern = re.compile(
        r"^(#{1,6}\s+.+|[0-9IVXivx]+[.)]\s+.+|[A-Z][A-Z \-/]{5,})$",
        flags=re.MULTILINE,
    )

    matches = list(heading_pattern.finditer(text))
    if not matches:
        return [Section(title="Full Text", content=text)]

    sections: list[Section] = []
    for idx, match in enumerate(matches):
        title = match.group(0).strip(" #")
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        content = text[start:end].strip()
        if content:
            sections.append(Section(title=title, content=content))

    return sections or [Section(title="Full Text", content=text)]


def extract_keywords(text: str, top_k: int = 12) -> list[str]:
    tokens = re.findall(r"[A-Za-z][A-Za-z0-9_\-]{2,}|[\u4e00-\u9fff]{2,}", text.lower())
    tokens = [t for t in tokens if t not in STOPWORDS and not t.isdigit()]
    counts = Counter(tokens)
    return [word for word, _ in counts.most_common(top_k)]


def extract_equations(text: str, max_items: int = 8) -> list[str]:
    candidates = []
    for line in text.splitlines():
        stripped = line.strip()
        if 8 <= len(stripped) <= 180 and any(sym in stripped for sym in ["=", "≤", ">=", "<=", "∑", "≈"]):
            if not stripped.lower().startswith(("http", "table")):
                candidates.append(stripped)
    return candidates[:max_items]


def extract_algorithm_clues(text: str, max_items: int = 10) -> list[str]:
    clues: list[str] = []
    patterns = [
        r"Algorithm\s+\d+[:：]?.*",
        r"Step\s+\d+[:：]?.*",
        r"Input[:：].*",
        r"Output[:：].*",
        r"for\s+.+\s+in\s+.+:",
        r"while\s+.+:",
        r"if\s+.+:",
    ]
    for pattern in patterns:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            line = match.group(0).strip()
            if line not in clues:
                clues.append(line)
            if len(clues) >= max_items:
                return clues
    return clues


def first_sentences(text: str, max_sentences: int = 5) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    sentences = re.split(r"(?<=[。！？.!?])\s+", cleaned)
    return [s.strip() for s in sentences if len(s.strip()) > 20][:max_sentences]


def local_summary(text: str, sections: Iterable[Section]) -> str:
    intro: list[str] = []
    for section in sections:
        if section.title.lower() in {"abstract", "摘要", "introduction", "引言"}:
            intro.extend(first_sentences(section.content, 3))
    if not intro:
        intro = first_sentences(text, 4)

    if not intro:
        return "未能从文档中抽取稳定摘要，请检查输入文档是否包含可解析文本。"

    return " ".join(intro)


def analyze_paper(text: str) -> PaperAnalysis:
    normalized = normalize_text(text)
    sections = split_sections(normalized)
    return PaperAnalysis(
        title=guess_title(normalized),
        sections=sections,
        keywords=extract_keywords(normalized),
        equations=extract_equations(normalized),
        algorithm_clues=extract_algorithm_clues(normalized),
        short_summary=local_summary(normalized, sections),
    )


def analysis_to_markdown(analysis: PaperAnalysis, llm_summary: str | None = None) -> str:
    section_lines = []
    for section in analysis.sections[:12]:
        preview = re.sub(r"\s+", " ", section.content).strip()[:260]
        section_lines.append(f"- **{section.title}**：{preview}")

    equations = "\n".join(f"- `{eq}`" for eq in analysis.equations) or "- 未检测到明显公式线索"
    clues = "\n".join(f"- `{item}`" for item in analysis.algorithm_clues) or "- 未检测到明显伪代码线索"
    keywords = ", ".join(analysis.keywords) if analysis.keywords else "未提取到关键词"

    llm_block = ""
    if llm_summary:
        llm_block = f"""

## LLM 辅助总结

{llm_summary}
"""

    return f"""# Paper Analysis Report

## 标题

{analysis.title}

## 本地规则摘要

{analysis.short_summary}

{llm_block}

## 关键词

{keywords}

## 章节概览

{chr(10).join(section_lines)}

## 公式 / 指标线索

{equations}

## 算法 / 伪代码线索

{clues}

## 下一步建议

1. 根据章节概览确认算法的输入、输出和核心变量；
2. 将伪代码线索转化为可运行脚本；
3. 设计参数扫描实验，保存 CSV 日志；
4. 对实验结果进行统计，生成 Markdown/LaTeX 报告。
"""
