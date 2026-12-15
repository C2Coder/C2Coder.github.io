# c2coder.eu redesign

Same "build log" look (DESIGN.md), same GitHub Pages deploy, same Python + Jinja2 build.

## Languages

- Czech at `/`, English at `/en/`. Language switch `CZ / EN` in the masthead, pointing at the same page in the other language. `hreflang` alternates + both in the sitemap.
- UI strings in `content/cs.json` and `content/en.json` (current `site.json`, `skills.json`, `setup.json` merged and split by language).
- If a project has only one language, the other page shows it with a note: "Sorry, this page is not translated yet, working on it." / "Omlouvám se, tahle stránka zatím není přeložená, pracuji na tom."

## Projects

One folder per project, replaces `projects.json`:

```
content/projects/minipnp/
  project.json   # categories, tags, date, status, github, live, cover, featured
  cs.md          # frontmatter (title, summary, specs) + the write-up in Markdown
  en.md
  img/           # images used in the write-up
  files/         # downloads (PDF, STEP, gerbers...)
  shots/         # desktop.webp, phone.webp (web projects, auto)
```

- Categories: `software`, `web`, `electronics`, `mechanical`, a project can be in several.
- A project with no `.md` body is a card with an outside link (like PicoPU now).
- Pages: `/projekty/<slug>/` and `/en/projects/<slug>/`. Write-up on the left, spec box, links and files on the right, image gallery under it.
- Markdown via `markdown` + `pyyaml` for frontmatter. Tables, code blocks, images.

## Pages

- `/` homepage, all in one: hero, short block per category (intro + 3 featured projects + "all ->"), web showcase strip, skills / how I work, contact.
- Category pages: `/software/ /web/ /elektronika/ /mechanika/` and `/en/software/ /en/web/ /en/electronics/ /en/mechanical/`. Full log list, filter chips by tag.
- `/web/` is the showcase: per site a desktop screenshot with a phone screenshot overlapping it, live link, stack, short text, link to the write-up.

## Screenshots

- `shots.py` (Playwright, Chromium) opens each project's `live` URL at 1440x900 and 390x844, saves `shots/desktop.webp` and `shots/phone.webp`.
- Git `pre-commit` hook (installed by `make hooks`) runs `shots.py` for web projects with missing shots or shots older than 30 days and `git add`s them. Runs only on my machine, CI only builds.
- `make shots` retakes all. A site that fails to load keeps its old shots and prints a warning, the commit goes through.

## Admin

Local Flask app `admin.py` on 127.0.0.1:8123, like the photo admin:
- project list, new project, edit `project.json` fields as a form
- CS and EN Markdown side by side with live preview
- image / file upload into the project folder, inserts the Markdown link
- "retake screenshots" button for web projects
- writes only files in `content/`, commit by hand.

Dev server moves from :8000 (CykloJansky) to :8122. Both ports go into `ports.md`.

## Content

- Current projects and texts moved over, translated to Czech.
- MiniPnP write-up (CS + EN) from its `docs/`: what and why, mechanics (frame, rails, belts, head), control board (block diagram, choices), firmware / OpenPnP, BOM summary, status. Categories electronics + mechanical + software, status WIP. Images from `docs/drawings/`.
- Web showcase seeded with my public sites that are live (photo, link, qr, cajovna, ples...) - I'll list them, you confirm which to show.
