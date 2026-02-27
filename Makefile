.PHONY: venv install run test clean

venv:
	python -m venv .venv

install:
	pip install -r requirements.txt

run:
	streamlit run app/ui.py

test:
	pytest -q

clean:
	rm -rf __pycache__ */__pycache__ */*/__pycache__
	rm -rf .pytest_cache
	rm -rf *.egg-info
