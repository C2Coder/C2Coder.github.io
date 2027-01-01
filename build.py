from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / "templates"
CONTENT = ROOT / "content"
PROJECTS = CONTENT / "projects"
DIST = ROOT / "dist"

LANGS = ["cs", "en"]
CATEGORIES = ["software", "web", "electronics", "mechanical"]
ROUTES = {
    "cs": {
        "home": "/", "projects": "/projekty/", "project": "/projekty/{}/",
        "software": "/software/", "web": "/web/", "electronics": "/elektronika/", "mechanical": "/mechanika/",
    },
    "en": {
        "home": "/en/", "projects": "/en/projects/", "project": "/en/projects/{}/",
        "software": "/en/software/", "web": "/en/web/", "electronics": "/en/electronics/", "mechanical": "/en/mechanical/",
    },
}
# old urls that Google still has; GitHub Pages can't do a 301, so these are instant meta refresh pages
REDIRECTS = {
    "/projects/": "/en/projects/",
    "/projects/portable-power-supply/": "/en/projects/portable-power-supply/",
    "/projects/diy-photography-light/": "/en/projects/diy-photography-light/",
    "/projekty/qr-generator/": "https://qr.c2coder.eu/cs/",
    "/en/projects/qr-generator/": "https://qr.c2coder.eu/en/",
}
ASSET_DIRS = ["img", "files", "shots"]


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def asset_version() -> str:
    """Goes into ?v= of css/js links, so a deploy is never mixed with cached files."""
    files = sorted(f for f in (ROOT / "assets").rglob("*") if f.suffix in (".css", ".js"))
    return hashlib.sha1(b"".join(f.read_bytes() for f in files)).hexdigest()[:8]


def ld(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")


def parse_md(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    meta, body = {}, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if m:
        meta = yaml.safe_load(m.group(1)) or {}
        body = m.group(2)
    return {
        "title": meta.get("title", path.parent.name),
        "summary": meta.get("summary", ""),
        "specs": [(str(k), str(v)) for k, v in (meta.get("specs") or {}).items()],
        "body": body.strip(),
    }


def render_md(body: str, slug: str) -> str:
    html = markdown.markdown(body, extensions=["tables", "fenced_code", "attr_list", "sane_lists"])
    for d in ASSET_DIRS:
        html = re.sub(rf'(src|href)="(\./)?{d}/', rf'\1="/p/{slug}/{d}/', html)
    # images open full size in a new tab
    return re.sub(r'<img ([^>]*?)src="([^"]+)"([^>]*)>', r'<a class="img-link" href="\2" target="_blank"><img loading="lazy" \1src="\2"\3></a>', html)


def human_size(n: int) -> str:
    for unit in ["B", "kB", "MB", "GB"]:
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024


def load_project(folder: Path) -> dict | None:
    meta_path = folder / "project.json"
    if not meta_path.exists():
        print(f"warning: {folder.name} has no project.json, skipping", file=sys.stderr)
        return None
    meta = load_json(meta_path)
    texts = {lang: parse_md(folder / f"{lang}.md") for lang in LANGS if (folder / f"{lang}.md").exists()}
    if not texts:
        print(f"warning: {folder.name} has no cs.md or en.md, skipping", file=sys.stderr)
        return None
    slug = folder.name
    for t in texts.values():
        t["html"] = render_md(t["body"], slug)
    files = []
    if (folder / "files").is_dir():
        for f in sorted((folder / "files").iterdir()):
            if f.is_file():
                files.append({"name": f.name, "href": f"/p/{slug}/files/{f.name}", "size": human_size(f.stat().st_size)})
    shots = {k: f"/p/{slug}/shots/{k}.webp" for k in ["desktop", "phone"] if (folder / "shots" / f"{k}.webp").exists()}
    cover = meta.get("cover")
    return {
        "slug": slug,
        "folder": folder,
        "categories": [c for c in meta.get("categories", []) if c in CATEGORIES],
        "tags": meta.get("tags", []),
        "date": str(meta.get("date", "")),
        "status": meta.get("status", "done"),
        "featured": bool(meta.get("featured")),
        "draft": bool(meta.get("draft")),
        "link": meta.get("link"),
        "github": meta.get("github"),
        "live": meta.get("live"),
        "cover": f"/p/{slug}/{cover}" if cover else None,
        "texts": texts,
        "has_page": any(t["body"] for t in texts.values()),
        "files": files,
        "shots": shots,
    }


def load_projects(drafts: bool = False) -> list[dict]:
    projects = []
    if PROJECTS.exists():
        for folder in sorted(PROJECTS.iterdir()):
            if folder.is_dir():
                p = load_project(folder)
                if p and (drafts or not p["draft"]):
                    projects.append(p)
    projects.sort(key=lambda p: (p["date"], p["slug"]))
    for i, p in enumerate(projects, 1):
        p["log"] = i  # stable-ish id in date order, shown as LOG 001
    projects.reverse()
    return projects


def view(p: dict, lang: str) -> dict:
    """Project as seen in one language, falling back to the other one."""
    other = [l for l in LANGS if l != lang][0]
    t = p["texts"].get(lang) or p["texts"][other]
    untranslated = lang not in p["texts"] or (p["has_page"] and not p["texts"][lang]["body"])
    if untranslated and p["has_page"] and lang in p["texts"]:
        t = dict(t, html=p["texts"][other]["html"], specs=t["specs"] or p["texts"][other]["specs"])
    href = ROUTES[lang]["project"].format(p["slug"]) if p["has_page"] else (p["link"] or p["live"] or p["github"])
    return dict(p, **t, href=href, external=not p["has_page"], untranslated=untranslated)


def plural(forms: list[str], n: int) -> str:
    """forms = [one, few (2-4), many], Czech style; English uses the same list."""
    return (forms[0] if n == 1 else forms[1] if 2 <= n <= 4 else forms[2]).replace("{n}", str(n))


def pick(projects: list[dict], n: int) -> list[dict]:
    return sorted(projects, key=lambda p: (p["featured"], p["date"]), reverse=True)[:n]


def build(drafts: bool = False) -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=False)
    shared = load_json(CONTENT / "shared.json")
    strings = {lang: load_json(CONTENT / f"{lang}.json") for lang in LANGS}
    projects = load_projects(drafts)
    base = "https://" + (ROOT / "CNAME").read_text().strip()
    image = base + "/assets/icons/og.png"
    version = asset_version()
    today = date.today().isoformat()
    sitemap: list[list[str]] = []  # each entry: alternate paths, one per language

    def write(path: str, html: str) -> None:
        out = DIST / path.lstrip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")

    def page(template: str, key: str, lang: str, alt: dict[str, str], title: str, description: str, ptype: str = "website", jsonld: dict | None = None, **ctx) -> None:
        s = strings[lang]
        seo = {
            "title": title, "description": description, "url": base + alt[lang], "type": ptype, "image": image,
            "alternates": [{"lang": l, "url": base + alt[l]} for l in LANGS] + [{"lang": "x-default", "url": base + alt["cs"]}],
            "jsonld": ld(jsonld) if jsonld else None,
        }
        other = [l for l in LANGS if l != lang][0]
        nav = [{"label": s["categories"][c]["label"], "href": ROUTES[lang][c], "key": c} for c in CATEGORIES]
        nav.append({"label": s["nav"]["contact"], "href": ROUTES[lang]["home"] + "#contact", "key": "contact"})
        html = env.get_template(template).render(
            seo=seo, s=s, ui=s["ui"], shared=shared, lang=lang, routes=ROUTES[lang], nav=nav, active=key,
            alt_lang=other, alt_href=alt[other], v=version, categories=CATEGORIES, **ctx,
        )
        write(alt[lang], html)

    for lang in LANGS:
        s = strings[lang]
        views = [view(p, lang) for p in projects]
        by_cat = {c: [v for v in views if c in v["categories"]] for c in CATEGORIES}
        alt = {l: ROUTES[l]["home"] for l in LANGS}

        page(
            "home.html", "home", lang, alt, s["seo_title"], s["seo_description"],
            jsonld={
                "@context": "https://schema.org",
                "@graph": [
                    {"@type": "Person", "@id": base + "/#person", "name": shared["title"], "url": base + "/", "image": base + "/assets/icons/icon-512.png",
                     "description": s["tagline"], "email": shared["contact"]["email"],
                     "sameAs": [shared["contact"]["github"]] + [x["href"] for x in shared["sites"]]},
                    {"@type": "WebSite", "@id": base + "/#website", "name": shared["title"], "url": base + "/",
                     "inLanguage": ["cs", "en"], "publisher": {"@id": base + "/#person"}},
                ],
            },
            blocks=[{"key": c, "cat": s["categories"][c], "href": ROUTES[lang][c], "count": len(by_cat[c]), "more": plural(s["home"]["all"], len(by_cat[c])), "list": pick(by_cat[c], 4)} for c in CATEGORIES],
            webs=pick([v for v in by_cat["web"] if v["shots"]], 4),
            web_count=len(by_cat["web"]),
        )

        alt = {l: ROUTES[l]["projects"] for l in LANGS}
        page("list.html", "projects", lang, alt, f"{s['ui']['projects_title']} - {shared['title']}", s["ui"]["projects_intro"],
             heading=s["ui"]["projects_title"], intro=s["ui"]["projects_intro"], items=views)

        for c in CATEGORIES:
            alt = {l: ROUTES[l][c] for l in LANGS}
            cat = s["categories"][c]
            page("web.html" if c == "web" else "list.html", c, lang, alt, f"{cat['title']} - {shared['title']}", cat["intro"],
                 heading=cat["title"], intro=cat["intro"], items=by_cat[c])

        for v in views:
            if not v["has_page"]:
                continue
            alt = {l: ROUTES[l]["project"].format(v["slug"]) for l in LANGS}
            page("project.html", "project", lang, alt, f"{v['title']} - {shared['title']}", v["summary"], ptype="article",
                 jsonld={"@context": "https://schema.org", "@type": "CreativeWork", "name": v["title"], "description": v["summary"],
                         "url": base + alt[lang], "inLanguage": lang, "author": {"@id": base + "/#person"}},
                 p=v, cats=[{"label": s["categories"][c]["label"], "href": ROUTES[lang][c]} for c in v["categories"]])

    for old, new in REDIRECTS.items():
        url = new if new.startswith("https://") else base + new
        write(old, f'<!DOCTYPE html>\n<title>C2Coder</title>\n<meta http-equiv="refresh" content="0; url={url}">\n<link rel="canonical" href="{url}">\n<a href="{url}">{url}</a>\n')

    shutil.copy(ROOT / "assets" / "icons" / "favicon.ico", DIST / "favicon.ico")

    sitemap = [[ROUTES[l]["home"] for l in LANGS], [ROUTES[l]["projects"] for l in LANGS]]
    sitemap += [[ROUTES[l][c] for l in LANGS] for c in CATEGORIES]
    sitemap += [[ROUTES[l]["project"].format(p["slug"]) for l in LANGS] for p in projects if p["has_page"]]
    urls = ""
    for alts in sitemap:
        links = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{base}{a}"/>' for l, a in zip(LANGS, alts))
        for a in alts:
            urls += f"  <url><loc>{base}{a}</loc><lastmod>{today}</lastmod>{links}</url>\n"
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        f"{urls}</urlset>\n", encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n", encoding="utf-8")

    for p in projects:
        for d in ASSET_DIRS:
            if (p["folder"] / d).is_dir():
                shutil.copytree(p["folder"] / d, DIST / "p" / p["slug"] / d)
    shutil.copy2(ROOT / "CNAME", DIST / "CNAME")
    shutil.copytree(ROOT / "assets", DIST / "assets", dirs_exist_ok=True)
    (DIST / "404.html").write_text((DIST / "index.html").read_text(encoding="utf-8"), encoding="utf-8")


def serve(drafts: bool) -> None:
    from livereload import Server

    def rebuild():
        try:
            build(drafts)
        except Exception as e:  # keep serving while editing
            print(f"build failed: {e}", file=sys.stderr)

    rebuild()
    server = Server()
    for pattern in ["templates/*.html", "content/*.json", "content/projects/**/*", "assets/**/*"]:
        server.watch(str(ROOT / pattern), rebuild)
    server.serve(root=str(DIST), host="127.0.0.1", port=8122)


if __name__ == "__main__":
    drafts = "--drafts" in sys.argv
    if "--serve" in sys.argv:
        serve(drafts)
    else:
        build(drafts)
