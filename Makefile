.PHONY: install demo test clean

install:
	pip install -e .

demo:
	airw pipeline --input examples/sample_paper.txt --config examples/sample_experiment.yaml --outdir outputs

test:
	python -m unittest discover -s tests

clean:
	rm -rf outputs/*
	touch outputs/.gitkeep
