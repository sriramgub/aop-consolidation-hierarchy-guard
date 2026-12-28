.PHONY: hygiene lint test numbers verify experiments visuals clean

hygiene:
	python3 tools/check_repo_hygiene.py

lint:
	python3 tools/check_lint.py

test:
	PYTHONPATH=src python3 tools/run_tests.py

numbers:
	python3 tools/check_numbers.py

verify: hygiene lint test numbers

experiments:
	PYTHONPATH=src:. python3 experiments/run_all.py

visuals:
	python3 tools/render_diagrams.py
	python3 tools/record_demo.py
	python3 tools/build_explorer.py

clean:
	rm -rf junit.xml coverage.json .pytest_cache .ruff_cache
