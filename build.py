from __future__ import annotations

import json
import sys
import shutil
from datetime import date
from pathlib import Path

from jinja2 import Environment, FileSystemLoader


ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / "templates"
CONTENT = ROOT / "content"
DIST = ROOT / "dist"


def load_json(name: str):
    with open(CONTENT / name, "r", encoding="utf-8") as handle:
        return json.load(handle)


def base_url() -> str:
    return "https://" + (ROOT / "CNAME").read_text().strip()


def ld(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")


def write_seo_files(base: str, paths: list[str]) -> None:
    today = date.today().isoformat()
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n", encoding="utf-8")
    urls = "".join(f"  <url><loc>{base}{p}</loc><lastmod>{today}</lastmod></url>\n" for p in paths)
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n',
        encoding="utf-8",
    )


def project_href(slug: str) -> str:
    return f"/projects/{slug}/"


def build() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True, exist_ok=True)

    env = Environment(loader=FileSystemLoader(TEMPLATES))
    data = load_json("site.json")
    projects = load_json("projects.json")
    skills = load_json("skills.json")
    setup = load_json("setup.json")

    site = dict(data["site"])
    site["shared"] = data["shared"]

    base = base_url()
    image = base + "/assets/favicon.png"
    same_as = [site["shared"]["contact"]["github"]] + [s["href"] for s in site["shared"]["sites"]]
    seo = {
        "title": "C2Coder - Electronics, Software and Photography",
        "description": "C2Coder is a student maker from the Czech Republic building electronics, PCBs, Raspberry Pi and ESP32 projects, Python tools and film photography.",
        "url": base + "/",
        "type": "website",
        "image": image,
        "card": "summary",
        "jsonld": ld({
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Person",
                    "@id": base + "/#person",
                    "name": site["title"],
                    "url": base + "/",
                    "image": image,
                    "description": site["tagline"],
                    "email": site["shared"]["contact"]["email"],
                    "sameAs": same_as,
                    "jobTitle": "Student, maker, photographer",
                },
                {
                    "@type": "WebSite",
                    "@id": base + "/#website",
                    "name": site["title"],
                    "url": base + "/",
                    "inLanguage": "en",
                    "alternateName": ["c2coder", "C2Coder.eu"],
                    "publisher": {"@id": base + "/#person"},
                    "relatedLink": [s["href"] for s in site["shared"]["sites"]],
                },
            ],
        }),
    }
    paths = ["/"]

    html = env.get_template("index.html").render(
        seo=seo,
        site=site,
        projects=projects,
        skills=skills,
        setup=setup,
        project_href=project_href,
    )
    (DIST / "index.html").write_text(html, encoding="utf-8")

    for project in projects["projects"]:
        slug = project.get("slug")
        if not slug:
            continue
        detail = project.get("detail")
        if detail is None:
            print(f"warning: project '{slug}' has a slug but no detail block, skipping its page", file=sys.stderr)
            continue
        page_dir = DIST / "projects" / slug
        page_dir.mkdir(parents=True, exist_ok=True)
        paths.append(project_href(slug))
        page_html = env.get_template("project.html").render(
            seo={
                "title": f"{project['title']} - {site['title']}",
                "description": detail["summary"],
                "url": base + project_href(slug),
                "type": "article",
                "image": image,
                "card": "summary",
                "jsonld": ld({
                    "@context": "https://schema.org",
                    "@type": "CreativeWork",
                    "name": project["title"],
                    "description": detail["summary"],
                    "url": base + project_href(slug),
                    "author": {"@id": base + "/#person"},
                }),
            },
            site=site,
            project=project,
            detail=detail,
            project_href=project_href,
        )
        (page_dir / "index.html").write_text(page_html, encoding="utf-8")

    write_seo_files(base, paths)

    c_name = ROOT / "CNAME"
    if c_name.exists():
        shutil.copy2(c_name, DIST / "CNAME")

    assets = ROOT / "assets"
    if assets.exists():
        shutil.copytree(assets, DIST / "assets", dirs_exist_ok=True)


def serve() -> None:
    from livereload import Server

    build()
    server = Server()
    server.watch(str(TEMPLATES / "*.html"), build)
    server.watch(str(CONTENT / "*.json"), build)
    if (ROOT / "assets").exists():
        server.watch(str(ROOT / "assets" / "**"), build)
    server.serve(root=str(DIST), host="0.0.0.0", port=8000)


if __name__ == "__main__":
    if "--serve" in sys.argv:
        serve()
    else:
        build()
