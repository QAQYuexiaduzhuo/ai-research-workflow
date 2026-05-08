# Demo Notes

This example does not claim to reproduce a specific published paper.
It is a minimal demonstration of the workflow:

1. Parse a long technical document.
2. Extract method, equations, and pseudo-code clues.
3. Generate a runnable experiment script template.
4. Run parameter-sweep experiments.
5. Generate a Markdown report.

To adapt it to a real research task, replace:
- `examples/sample_paper.txt` with your own paper or technical document;
- toy simulation functions in `experiment_runner.py` with your real algorithm;
- `examples/sample_experiment.yaml` with your real parameter grid.
