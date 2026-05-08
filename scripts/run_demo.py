from ai_research_workflow.cli import main

if __name__ == "__main__":
    main([
        "pipeline",
        "--input", "examples/sample_paper.txt",
        "--config", "examples/sample_experiment.yaml",
        "--outdir", "outputs",
    ])
