.PHONY: docs-site docs-serve

docs-site:
	python -m pip install -r requirements.txt
	mkdocs build -f docs/mkdocs_Version5.yml

docs-serve:
	python -m pip install -r requirements.txt
	mkdocs serve -f docs/mkdocs_Version5.yml -a 127.0.0.1:8001


