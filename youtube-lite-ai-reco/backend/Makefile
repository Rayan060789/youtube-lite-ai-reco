
SHELL := /bin/bash
.PHONY: venv run test

venv:
	python3 -m venv .venv && source .venv/bin/activate && pip install -U pip && pip install -r requirements.txt

run:
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

test:
	pytest -q
