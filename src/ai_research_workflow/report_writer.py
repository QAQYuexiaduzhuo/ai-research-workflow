from __future__ import annotations

from pathlib import Path
import csv
from statistics import mean
from .utils import timestamp, write_text


def load_csv_rows(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def summarize_results(rows: list[dict[str, str]]) -> str:
    if not rows:
        return "没有可用实验结果。"

    gains = [float(row["relative_gain"]) for row in rows if row.get("relative_gain")]
    best = max(rows, key=lambda row: float(row["adaptive_mean"]))
    avg_gain = mean(gains) if gains else 0.0

    return (
        f"- 实验组数：{len(rows)}\n"
        f"- 平均相对提升：{avg_gain:.2%}\n"
        f"- 最佳 adaptive_mean：{float(best['adaptive_mean']):.4f}\n"
        f"- 最佳参数：problem_size={best['problem_size']}, "
        f"window_size={best['window_size']}, noise={best['noise']}\n"
    )


def result_table(rows: list[dict[str, str]], max_rows: int = 12) -> str:
    if not rows:
        return ""

    headers = [
        "problem_size",
        "window_size",
        "noise",
        "baseline_mean",
        "adaptive_mean",
        "relative_gain",
    ]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in rows[:max_rows]:
        lines.append("| " + " | ".join(row.get(h, "") for h in headers) + " |")
    return "\n".join(lines)


def generate_report(summary_path: str | Path, results_path: str | Path, output_path: str | Path) -> Path:
    summary = Path(summary_path).read_text(encoding="utf-8")
    rows = load_csv_rows(results_path)

    report = f"""# AI-Assisted Research Report

生成时间：{timestamp()}

## 1. 文档解析摘要

{summary}

## 2. 实验结果概览

{summarize_results(rows)}

## 3. 部分结果表

{result_table(rows)}

## 4. 初步结论

当前 Demo 使用一个可替换的 toy simulator 展示参数扫描、结果统计和报告生成流程。
在真实研究中，应将 `experiment_runner.py` 中的评分函数替换为论文中的算法实现，
并将指标替换为真实评价指标，例如准确率、吞吐率、时延、资源消耗、成功率等。

## 5. 可复现性记录

- 输入文档：`{summary_path}`
- 实验结果：`{results_path}`
- 报告文件：`{output_path}`
- 运行方式：`airw pipeline --input examples/sample_paper.txt --config examples/sample_experiment.yaml --outdir outputs`
"""
    return write_text(output_path, report)
