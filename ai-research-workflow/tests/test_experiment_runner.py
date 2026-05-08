import tempfile
import unittest
from pathlib import Path

from ai_research_workflow.experiment_runner import run_experiments


class TestExperimentRunner(unittest.TestCase):
    def test_run_experiments_creates_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            config = tmp_path / "config.yaml"
            output = tmp_path / "results.csv"

            config.write_text(
                "problem_sizes: [32]\nwindow_sizes: [16, 32]\nnoise_values: [0.01]\ntrials: 3\n",
                encoding="utf-8",
            )

            run_experiments(config, output)
            content = output.read_text(encoding="utf-8")
            self.assertIn("baseline_mean", content)
            self.assertIn("adaptive_mean", content)


if __name__ == "__main__":
    unittest.main()
