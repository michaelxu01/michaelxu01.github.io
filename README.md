# michaelxu01.github.io

Personal site built with [Hugo](https://gohugo.io) and a customized copy of the
Astatine theme. No npm: CSS and publication data are generated locally and
committed, so the GitHub Actions deploy only runs Hugo.

| Command      | What it does                                                      |
|--------------|-------------------------------------------------------------------|
| `make dev`   | Live preview at http://localhost:1313 (Tailwind watch + Hugo)     |
| `make css`   | Rebuild `style.css` after changing template classes — commit it   |
| `make pubs`  | Rebuild `data/publications.json` from `static/publications.bib`   |
| `make build` | Production build into `public/`                                   |

Tools: `brew install hugo tailwindcss`, plus Python 3.11+ for `make pubs`
(defaults to the `phaser314` conda env; override with `make pubs PYTHON=python3`).

Publications: export the `.bib` to `static/publications.bib`, add images /
blurbs / extra links in `data/publications_extra.toml`, run `make pubs`.

Deploys on push to `main` via `.github/workflows/deploy.yml`
(Settings → Pages → Source: GitHub Actions).
