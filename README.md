# michaelxu01.github.io

Personal site built with [Hugo](https://gohugo.io) and Tailwind CSS. No npm and
no theme: everything lives in this repo.

| Command      | What it does                                                    |
|--------------|-----------------------------------------------------------------|
| `make dev`   | Live preview at http://localhost:1313 (Tailwind watch + Hugo)   |
| `make pubs`  | Rebuild `data/publications.json` from `static/publications.bib` |
| `make css`   | Compile `assets/css/style.css` (generated, not committed)       |
| `make build` | Production build into `public/`                                 |

Tools: `brew install hugo tailwindcss`, plus Python 3.11+ for `make pubs`
(defaults to the `phaser314` conda env; override with `make pubs PYTHON=python3`).

## Where things are

- `content/_index.md` – name, position, affiliation and bio
- `config.toml` – site description, profile links, photo path
- `assets/img/profile.jpg` – profile photo (any size; Hugo resizes it)
- `static/publications.bib` + `data/publications_extra.toml` – publications
  (export the `.bib`, add images/blurbs/extra links in the TOML, run `make pubs`)
- `layouts/` – templates; `assets/css/main.css` – styles; `assets/js/site.js` – dark mode + citation dialogs

## Deploy

Pushing to `main` runs `.github/workflows/deploy.yml`, which installs pinned,
checksum-verified Hugo and Tailwind, builds the site and publishes it to GitHub
Pages. To upgrade Tailwind, bump `TAILWIND_VERSION` and `TAILWIND_SHA256` there.
