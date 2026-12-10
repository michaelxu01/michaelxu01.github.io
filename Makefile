# No npm. Needs: hugo (brew install hugo), tailwindcss (brew install tailwindcss),
# and Python 3.11+ for the publications script.
PYTHON ?= /opt/miniconda3/envs/phaser314/bin/python
CSS_IN  = themes/hugo-astatine-theme/assets/css/main.css
CSS_OUT = themes/hugo-astatine-theme/assets/css/style.css

.PHONY: dev css pubs build

# Live preview: Tailwind watcher + Hugo server together.
dev:
	@trap 'kill 0' INT TERM EXIT; \
	tailwindcss -i $(CSS_IN) -o $(CSS_OUT) --watch=always & \
	hugo server

# Rebuild style.css after changing classes in templates. Commit the result.
css:
	tailwindcss -i $(CSS_IN) -o $(CSS_OUT) --minify

# Regenerate data/publications.json after editing static/publications.bib
# or data/publications_extra.toml. Commit the result.
pubs:
	$(PYTHON) scripts/bib_to_data.py

# Production build into public/ (what CI does).
build:
	hugo --gc --minify
