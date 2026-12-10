# No npm. Needs: hugo (brew install hugo), tailwindcss (brew install tailwindcss),
# and Python 3.11+ for the publications script.
PYTHON ?= /opt/miniconda3/envs/phaser314/bin/python
CSS_IN  = assets/css/main.css
CSS_OUT = assets/css/style.css

.PHONY: dev css pubs build clean

# Live preview at http://localhost:1313: Tailwind watcher + Hugo server.
dev:
	@trap 'kill 0' INT TERM EXIT; \
	tailwindcss -i $(CSS_IN) -o $(CSS_OUT) --watch=always & \
	hugo server

# Compile the stylesheet (generated, not committed; CI builds it too).
css:
	tailwindcss -i $(CSS_IN) -o $(CSS_OUT) --minify

# Regenerate data/publications.json after editing static/publications.bib
# or data/publications_extra.toml. Commit the result.
pubs:
	$(PYTHON) scripts/bib_to_data.py

# Production build into public/ (what CI does).
build: css
	hugo --gc --minify

clean:
	rm -rf public resources $(CSS_OUT) .hugo_build.lock
