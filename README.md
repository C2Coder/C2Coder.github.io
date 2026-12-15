# c2coder.eu

Source for [c2coder.eu](https://c2coder.eu) - my personal site: projects in software, web,
electronics and mechanical, with write-ups of how each was made. Czech at `/`, English at
`/en/`. Static site built by Python + Jinja2, deployed to GitHub Pages. Look and feel: `DESIGN.md`.

## Layout

```
content/
  shared.json            # contact, footer sites, quote
  cs.json, en.json       # all page texts per language: hero, categories, skills, setup, UI strings
  projects/<slug>/
    project.json         # categories, tags, date, status, featured, draft, live, github, link, cover
    cs.md, en.md         # frontmatter (title, summary, specs) + write-up in Markdown
    img/                 # images used in the write-up: ![alt](img/x.png)
    files/               # downloads, listed on the project page automatically
    shots/               # desktop.webp + phone.webp of the live site (shots.py)
templates/               # base, home, list (category + all projects), web (showcase), project
assets/                  # css, js, favicon
build.py                 # content -> dist/
shots.py                 # screenshots of live sites (Playwright)
admin.py                 # local editor, 127.0.0.1:8123/admin/
hooks/pre-commit         # retakes stale screenshots on commit
```

## Projects

- `categories`: any of `software`, `web`, `electronics`, `mechanical`.
- A project with a Markdown body gets a page (`/projekty/<slug>/`, `/en/projects/<slug>/`).
  Without a body it is just a card linking to `link` / `live` / `github`.
- Missing `cs.md` or `en.md`: the page shows the other language with a "not translated yet" note.
- `draft: true` is left out of the build (shown with `--drafts` and in the admin preview).
- `featured: true` puts it first in the homepage blocks.
- `live` makes it a web showcase entry, with screenshots from `shots.py`.

## Commands

```
make admin       # editor + preview with drafts on 127.0.0.1:8123 (/admin/)
make serve-live  # build + rebuild on change, 127.0.0.1:8122
make drafts      # same, drafts included
make build       # dist/ only
make shots       # retake all screenshots
make hooks       # use hooks/ as git hooks (once per clone)
```

Setup: `python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt && .venv/bin/playwright install chromium`.
CI only needs `requirements.txt`.

## Deployment

Push to `main` -> `.github/workflows/pages.yml` builds and publishes `dist/`. Screenshots are
made locally by the pre-commit hook (missing or older than 30 days) and committed, CI never
takes them.
