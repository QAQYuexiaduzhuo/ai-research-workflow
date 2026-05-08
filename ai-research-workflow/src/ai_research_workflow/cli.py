from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .config import get_llm_config
from .document_loader import load_document
from .paper_parser import analyze_paper, analysis_to_markdown
from .llm_client import OpenAICompatibleClient, summarize_with_llm, LLMCallError
from .code_generator import generate_experiment_script
from .experiment_runner import run_experiments
from .report_writer import generate_report
from .utils import write_text


def cmd_parse(args: argparse.Namespace) -> None:
    text = load_document(args.input)
    analysis = analyze_paper(text)

    llm_summary = None
    if args.use_llm:
        config = get_llm_config()
        client = OpenAICompatibleClient(config)
        try:
            llm_summary = summarize_with_llm(client, text)
        except LLMCallError as exc:
            print(f"[WARN] LLM summary skipped: {exc}", file=sys.stderr)

    markdown = analysis_to_markdown(analysis, llm_summary=llm_summary)
    write_text(args.output, markdown)
    print(f"Saved paper summary to {args.output}")


def cmd_generate_code(args: argparse.Namespace) -> None:
    summary = Path(args.summary).read_text(encoding="utf-8")
    out = generate_experiment_script(summary, args.output)
    print(f"Saved generated experiment script to {out}")


def cmd_experiment(args: argparse.Namespace) -> None:
    out = run_experiments(args.config, args.output)
    print(f"Saved experiment results to {out}")


def cmd_report(args: argparse.Namespace) -> None:
    out = generate_report(args.summary, args.results, args.output)
    print(f"Saved report to {out}")


def cmd_pipeline(args: argparse.Namespace) -> None:
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    summary_path = outdir / "paper_summary.md"
    generated_script_path = outdir / "generated_experiment.py"
    results_path = outdir / "experiment_results.csv"
    report_path = outdir / "final_report.md"

    parse_args = argparse.Namespace(input=args.input, output=str(summary_path), use_llm=args.use_llm)
    cmd_parse(parse_args)

    generate_args = argparse.Namespace(summary=str(summary_path), output=str(generated_script_path))
    cmd_generate_code(generate_args)

    experiment_args = argparse.Namespace(config=args.config, output=str(results_path))
    cmd_experiment(experiment_args)

    report_args = argparse.Namespace(summary=str(summary_path), results=str(results_path), output=str(report_path))
    cmd_report(report_args)

    print("\nPipeline completed.")
    print(f"- Summary: {summary_path}")
    print(f"- Generated code: {generated_script_path}")
    print(f"- Results: {results_path}")
    print(f"- Report: {report_path}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="airw",
        description="AI-assisted research workflow: parse papers, generate code, run experiments, and draft reports.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_parse = sub.add_parser("parse", help="Parse a paper or technical document.")
    p_parse.add_argument("--input", required=True, help="Input .txt/.md/.pdf file.")
    p_parse.add_argument("--output", required=True, help="Output Markdown summary.")
    p_parse.add_argument("--use-llm", action="store_true", help="Use OpenAI-compatible LLM if configured.")
    p_parse.set_defaults(func=cmd_parse)

    p_gen = sub.add_parser("generate-code", help="Generate an experiment script template from a summary.")
    p_gen.add_argument("--summary", required=True, help="Input Markdown summary.")
    p_gen.add_argument("--output", required=True, help="Output Python script.")
    p_gen.set_defaults(func=cmd_generate_code)

    p_exp = sub.add_parser("experiment", help="Run parameter-sweep experiments.")
    p_exp.add_argument("--config", required=True, help="YAML experiment config.")
    p_exp.add_argument("--output", required=True, help="Output CSV path.")
    p_exp.set_defaults(func=cmd_experiment)

    p_report = sub.add_parser("report", help="Generate a Markdown report.")
    p_report.add_argument("--summary", required=True, help="Paper summary Markdown.")
    p_report.add_argument("--results", required=True, help="Experiment result CSV.")
    p_report.add_argument("--output", required=True, help="Output Markdown report.")
    p_report.set_defaults(func=cmd_report)

    p_pipe = sub.add_parser("pipeline", help="Run parse -> generate-code -> experiment -> report.")
    p_pipe.add_argument("--input", required=True, help="Input .txt/.md/.pdf file.")
    p_pipe.add_argument("--config", required=True, help="YAML experiment config.")
    p_pipe.add_argument("--outdir", default="outputs", help="Output directory.")
    p_pipe.add_argument("--use-llm", action="store_true", help="Use OpenAI-compatible LLM if configured.")
    p_pipe.set_defaults(func=cmd_pipeline)

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
