from __future__ import annotations

from pathlib import Path
from .utils import write_text


GENERATED_SCRIPT = """\
\"\"\"
Generated experiment script.

This file is produced by ai-research-workflow as a starter template.
Edit the objective function and parameter grid according to your paper.
\"\"\"

from __future__ import annotations

import csv
import random
from pathlib import Path


def objective_score(problem_size: int, window_size: int, noise: float, seed: int) -> float:
    \"\"\"Toy objective function for demonstration.

    Replace this function with the algorithm or simulator described in your paper.
    \"\"\"
    rng = random.Random(seed)
    load_factor = problem_size / max(window_size, 1)
    base = 1.0 / (1.0 + abs(load_factor - 1.0))
    perturbation = rng.uniform(-noise, noise)
    return max(0.0, min(1.0, base + perturbation))


def run(output: str = "outputs/generated_script_results.csv") -> None:
    out = Path(output)
    out.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for problem_size in [32, 64, 128, 256]:
        for window_size in [16, 32, 64, 128, 256]:
            scores = [
                objective_score(problem_size, window_size, noise=0.03, seed=i)
                for i in range(20)
            ]
            rows.append({
                "problem_size": problem_size,
                "window_size": window_size,
                "mean_score": round(sum(scores) / len(scores), 6),
            })

    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["problem_size", "window_size", "mean_score"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved results to {out}")


if __name__ == "__main__":
    run()
"""


def generate_experiment_script(summary_markdown: str, output_path: str | Path) -> Path:
    preview = summary_markdown[:600].replace("\n", "\n# ")
    header = f"""# This script was generated from a paper summary.
# Summary preview:
# {preview}

"""
    return write_text(output_path, header + GENERATED_SCRIPT)
