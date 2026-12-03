kb:
	python scripts/build_knowledge_base.py

app:
	uvicorn app.api.main:app --reload --port 8000

test:
	pytest -q
