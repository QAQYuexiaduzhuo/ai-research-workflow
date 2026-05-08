from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import csv
import math
import random
from statistics import mean, pstdev
from typing import Any

import yaml


@dataclass
class ExperimentCase:
    problem_size: int
    window_size: int
    noise: float
    trials: int


def load_experiment_config(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return data


def expand_cases(config: dict[str, Any]) -> list[ExperimentCase]:
    problem_sizes = config.get("problem_sizes", [32, 64, 128])
    window_sizes = config.get("window_sizes", [16, 32, 64, 128])
    noise_values = config.get("noise_values", [0.02])
    trials = int(config.get("trials", 30))

    cases: list[ExperimentCase] = []
    for problem_size in problem_sizes:
        for window_size in window_sizes:
            for noise in noise_values:
                cases.append(
                    ExperimentCase(
                        problem_size=int(problem_size),
                        window_size=int(window_size),
                        noise=float(noise),
                        trials=trials,
                    )
                )
    return cases


def baseline_score(problem_size: int, window_size: int, noise: float, seed: int) -> float:
    """A deterministic toy simulation.

    Interpretation:
    - problem_size: scale of the task or number of items to process.
    - window_size: resource window, batch size, or scheduling capacity.
    - noise: environmental uncertainty.

    The best score appears when window_size is close to problem_size.
    Replace this function with a real simulator when adapting the repo.
    """
    rng = random.Random(seed)
    load_factor = problem_size / max(window_size, 1)
    balance = math.exp(-abs(math.log(load_factor)))
    penalty = 0.04 * max(0.0, load_factor - 2.0)
    return max(0.0, min(1.0, balance - penalty + rng.uniform(-noise, noise)))


def adaptive_score(problem_size: int, window_size: int, noise: float, seed: int) -> float:
    """A toy adaptive variant that adjusts the window toward the problem size."""
    adjusted_window = int(0.65 * window_size + 0.35 * problem_size)
    return baseline_score(problem_size, adjusted_window, noise * 0.8, seed)


def run_experiments(config_path: str | Path, output_path: str | Path) -> Path:
    config = load_experiment_config(config_path)
    cases = expand_cases(config)

    rows: list[dict[str, Any]] = []
    for case in cases:
        baseline_values = [
            baseline_score(case.problem_size, case.window_size, case.noise, seed=i)
            for i in range(case.trials)
        ]
        adaptive_values = [
            adaptive_score(case.problem_size, case.window_size, case.noise, seed=i)
            for i in range(case.trials)
        ]
        rows.append(
            {
                "problem_size": case.problem_size,
                "window_size": case.window_size,
                "noise": case.noise,
                "trials": case.trials,
                "baseline_mean": round(mean(baseline_values), 6),
                "baseline_std": round(pstdev(baseline_values), 6),
                "adaptive_mean": round(mean(adaptive_values), 6),
                "adaptive_std": round(pstdev(adaptive_values), 6),
                "relative_gain": round(
                    (mean(adaptive_values) - mean(baseline_values))
                    / max(mean(baseline_values), 1e-9),
                    6,
                ),
            }
        )

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "problem_size",
        "window_size",
        "noise",
        "trials",
        "baseline_mean",
        "baseline_std",
        "adaptive_mean",
        "adaptive_std",
        "relative_gain",
    ]
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return out
