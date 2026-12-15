.PHONY: build serve serve-live drafts admin shots hooks

build:
	.venv/bin/python build.py

serve: build
	.venv/bin/python -m http.server 8122 --bind 127.0.0.1 --directory dist

serve-live:
	.venv/bin/python build.py --serve

drafts:
	.venv/bin/python build.py --serve --drafts

admin:
	.venv/bin/python admin.py

shots:
	.venv/bin/python shots.py

hooks:
	git config core.hooksPath hooks
