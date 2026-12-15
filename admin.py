"""Local admin for c2coder.eu content. http://127.0.0.1:8123/admin/

Edits content/projects/<slug>/ (project.json, cs.md, en.md, img/, files/) and
serves the built site (drafts included) at http://127.0.0.1:8123/ for preview.
Commit by hand.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import markdown
import yaml
from flask import Flask, abort, jsonify, redirect, render_template_string, request, send_from_directory, url_for
from werkzeug.utils import secure_filename

import build

ROOT = build.ROOT
PROJECTS = build.PROJECTS
LANGS = build.LANGS
CATEGORIES = build.CATEGORIES
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,60}$")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024


def folder(slug: str) -> Path:
    if not SLUG_RE.match(slug):
        abort(404)
    return PROJECTS / slug


def rebuild() -> str | None:
    try:
        build.build(drafts=True)
        return None
    except Exception as e:
        return str(e)


def read_project(slug: str) -> dict:
    d = folder(slug)
    meta = json.loads((d / "project.json").read_text(encoding="utf-8")) if (d / "project.json").exists() else {}
    texts = {}
    for lang in LANGS:
        f = d / f"{lang}.md"
        if f.exists():
            t = build.parse_md(f)
            t["specs"] = "\n".join(f"{k}: {v}" for k, v in t["specs"])
        else:
            t = {"title": "", "summary": "", "specs": "", "body": ""}
        texts[lang] = t
    uploads = {k: sorted(p.name for p in (d / k).iterdir() if p.is_file()) if (d / k).is_dir() else [] for k in ["img", "files"]}
    return {"slug": slug, "meta": meta, "texts": texts, "uploads": uploads}


def write_md(path: Path, title: str, summary: str, specs: str, body: str) -> None:
    fm: dict = {"title": title.strip(), "summary": " ".join(summary.split())}
    spec_map = {}
    for line in specs.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            if k.strip():
                spec_map[k.strip()] = v.strip()
    if spec_map:
        fm["specs"] = spec_map
    head = yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, width=1000).strip()
    body = body.replace("\r\n", "\n").strip()
    path.write_text(f"---\n{head}\n---\n{body}\n" if body else f"---\n{head}\n---\n", encoding="utf-8")


def list_projects() -> list[dict]:
    out = []
    for d in sorted(PROJECTS.iterdir()):
        if not d.is_dir():
            continue
        p = read_project(d.name)
        out.append({
            "slug": d.name,
            "title": p["texts"]["cs"]["title"] or p["texts"]["en"]["title"] or d.name,
            "langs": [l for l in LANGS if (d / f"{l}.md").exists()],
            **p["meta"],
        })
    out.sort(key=lambda p: str(p.get("date", "")), reverse=True)
    return out


@app.get("/admin/")
def index():
    return render_template_string(INDEX, projects=list_projects(), routes=build.ROUTES["cs"])


@app.post("/admin/new")
def new():
    slug = request.form.get("slug", "").strip().lower()
    if not SLUG_RE.match(slug) or (PROJECTS / slug).exists():
        return "Bad or existing slug (a-z, 0-9, -)", 400
    d = PROJECTS / slug
    d.mkdir(parents=True)
    (d / "project.json").write_text(json.dumps({"categories": [], "tags": [], "date": "", "status": "wip", "draft": True}, indent=2) + "\n", encoding="utf-8")
    for lang in LANGS:
        write_md(d / f"{lang}.md", slug, "", "", "")
    return redirect(url_for("edit", slug=slug))


@app.get("/admin/p/<slug>")
def edit(slug):
    if not folder(slug).is_dir():
        abort(404)
    return render_template_string(EDIT, p=read_project(slug), categories=CATEGORIES, langs=LANGS,
                                  view=build.ROUTES["cs"]["project"].format(slug), saved=request.args.get("saved"),
                                  error=request.args.get("error"))


@app.post("/admin/p/<slug>")
def save(slug):
    d = folder(slug)
    if not d.is_dir():
        abort(404)
    f = request.form
    old = read_project(slug)["meta"]
    meta = {
        "categories": [c for c in CATEGORIES if f.get(f"cat_{c}")],
        "tags": [t.strip() for t in f.get("tags", "").split(",") if t.strip()],
        "date": f.get("date", "").strip(),
        "status": f.get("status", "done"),
        "featured": bool(f.get("featured")),
        "draft": bool(f.get("draft")),
    }
    for key in ["live", "github", "link", "cover"]:
        if f.get(key, "").strip():
            meta[key] = f[key].strip()
    for key, value in old.items():  # keep keys the form does not know about
        if key not in meta and key not in ["live", "github", "link", "cover"]:
            meta[key] = value
    (d / "project.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for lang in LANGS:
        title, body = f.get(f"{lang}_title", ""), f.get(f"{lang}_body", "")
        path = d / f"{lang}.md"
        if not title.strip() and not body.strip():
            path.unlink(missing_ok=True)  # no text in this language: the site shows the "not translated" note
            continue
        write_md(path, title, f.get(f"{lang}_summary", ""), f.get(f"{lang}_specs", ""), body)
    err = rebuild()
    return redirect(url_for("edit", slug=slug, saved=None if err else 1, error=err))


@app.post("/admin/p/<slug>/upload")
def upload(slug):
    d = folder(slug)
    kind = request.form.get("kind")
    if kind not in ["img", "files"] or not d.is_dir():
        abort(400)
    names = []
    for file in request.files.getlist("file"):
        name = secure_filename(file.filename or "")
        if name:
            (d / kind).mkdir(exist_ok=True)
            file.save(d / kind / name)
            names.append(name)
    rebuild()
    return jsonify(names=names, kind=kind)


@app.post("/admin/p/<slug>/delete")
def delete_upload(slug):
    d = folder(slug)
    kind, name = request.form.get("kind"), secure_filename(request.form.get("name", ""))
    if kind not in ["img", "files"] or not name:
        abort(400)
    (d / kind / name).unlink(missing_ok=True)
    rebuild()
    return redirect(url_for("edit", slug=slug))


@app.post("/admin/p/<slug>/shots")
def shots(slug):
    folder(slug)
    r = subprocess.run([sys.executable, str(ROOT / "shots.py"), slug], capture_output=True, text=True, timeout=180)
    rebuild()
    return jsonify(out=(r.stdout + r.stderr).strip() or "no live URL")


@app.post("/admin/preview")
def preview():
    return build.render_md(request.get_json()["body"], request.get_json().get("slug", "x"))


@app.get("/p/<slug>/<kind>/<path:name>")
def project_asset(slug, kind, name):
    # straight from content/, so new uploads show without a rebuild
    if kind not in build.ASSET_DIRS:
        abort(404)
    return send_from_directory(folder(slug) / kind, name)


@app.get("/")
@app.get("/<path:path>")
def site(path=""):
    target = build.DIST / path
    if target.is_dir():
        return send_from_directory(target, "index.html")
    return send_from_directory(build.DIST, path)


STYLE = """
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font: 14px/1.5 "Roboto Mono", monospace; background: #f2f4f1; color: #12181c; }
  a { color: #bf5b2a; }
  header { display: flex; gap: 20px; align-items: center; padding: 12px 24px; border-bottom: 3px double #12181c; position: sticky; top: 0; background: #f2f4f1; z-index: 5; }
  header b { font-size: 16px; }
  main { padding: 20px 24px 80px; max-width: 1600px; }
  table { border-collapse: collapse; width: 100%; }
  th, td { text-align: left; padding: 7px 10px; border-bottom: 1px solid #ccd2cf; }
  input, select, textarea { font: inherit; padding: 6px 8px; border: 1px solid #12181c; background: #fff; width: 100%; }
  input[type=checkbox] { width: auto; }
  textarea { resize: vertical; }
  button { font: inherit; font-weight: 700; padding: 7px 14px; border: 1px solid #12181c; background: #fff; cursor: pointer; }
  button.main { background: #bf5b2a; color: #fff; border-color: #bf5b2a; }
  label { display: block; font-size: 12px; text-transform: uppercase; letter-spacing: .06em; color: #4c555c; margin: 10px 0 3px; }
  .grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0 16px; }
  .langs { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-top: 20px; }
  .lang { border: 1px solid #12181c; padding: 12px 16px; background: #fff8; }
  .lang h2 { margin: 0; font-size: 15px; }
  .body { min-height: 520px; font-size: 13px; }
  .prev { border: 1px dashed #ccd2cf; padding: 8px 14px; margin-top: 8px; font-family: Roboto, sans-serif; max-height: 600px; overflow: auto; background: #fff; }
  .prev img { max-width: 100%; }
  .chips { display: flex; flex-wrap: wrap; gap: 14px; }
  .chips label { display: flex; gap: 5px; align-items: center; margin: 0; }
  .uploads { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-top: 20px; }
  .up { border: 1px solid #12181c; padding: 12px 16px; }
  .up li { display: flex; justify-content: space-between; gap: 8px; padding: 3px 0; }
  .up ul { list-style: none; padding: 0; margin: 8px 0; }
  .ok { color: #2a7a3a; } .err { color: #b23c34; }
  .tag { font-size: 11px; border: 1px solid #ccd2cf; padding: 1px 6px; margin-right: 4px; }
  .muted { color: #7e858b; }
  @media (max-width: 1000px) { .grid, .langs, .uploads { grid-template-columns: 1fr; } }
</style>
"""

INDEX = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>Admin - c2coder.eu</title>""" + STYLE + """</head><body>
<header><b>c2coder.eu admin</b><a href="/" target="_blank">site preview (with drafts)</a></header>
<main>
  <form method="post" action="/admin/new" style="display:flex; gap:10px; max-width:500px; margin-bottom:20px">
    <input name="slug" placeholder="new-project-slug" pattern="[a-z0-9][a-z0-9-]*" required>
    <button class="main">New project</button>
  </form>
  <table>
    <tr><th>Project</th><th>Date</th><th>Categories</th><th>Lang</th><th>State</th></tr>
    {% for p in projects %}
    <tr>
      <td><a href="/admin/p/{{ p.slug }}">{{ p.title }}</a> <span class="muted">{{ p.slug }}</span></td>
      <td>{{ p.date }}</td>
      <td>{% for c in p.categories or [] %}<span class="tag">{{ c }}</span>{% endfor %}</td>
      <td>{{ p.langs | join(" ") }}</td>
      <td>{% if p.draft %}<b>draft</b>{% endif %} {% if p.status == "wip" %}wip{% endif %} {% if p.featured %}featured{% endif %}</td>
    </tr>
    {% endfor %}
  </table>
</main></body></html>"""

EDIT = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>{{ p.slug }} - admin</title>""" + STYLE + """</head><body>
<form method="post" id="form">
<header>
  <a href="/admin/">&larr; all</a><b>{{ p.slug }}</b>
  <button class="main">Save + build</button>
  <a href="{{ view }}" target="_blank">view CZ</a><a href="/en{{ view | replace('/projekty/', '/projects/') }}" target="_blank">view EN</a>
  {% if saved %}<span class="ok">saved</span>{% endif %}{% if error %}<span class="err">build failed: {{ error }}</span>{% endif %}
</header>
<main>
  <div class="grid">
    <div><label>Categories</label><div class="chips">
      {% for c in categories %}<label><input type="checkbox" name="cat_{{ c }}" {% if c in (p.meta.categories or []) %}checked{% endif %}>{{ c }}</label>{% endfor %}
    </div></div>
    <div><label>Tags (comma separated)</label><input name="tags" value="{{ (p.meta.tags or []) | join(', ') }}"></div>
    <div><label>Date (YYYY-MM)</label><input name="date" value="{{ p.meta.date or '' }}" placeholder="2026-12"></div>
    <div><label>Status / flags</label><div class="chips">
      <select name="status" style="width:auto"><option value="done">done</option><option value="wip" {% if p.meta.status == 'wip' %}selected{% endif %}>wip</option></select>
      <label><input type="checkbox" name="featured" {% if p.meta.featured %}checked{% endif %}>featured</label>
      <label><input type="checkbox" name="draft" {% if p.meta.draft %}checked{% endif %}>draft</label>
    </div></div>
    <div><label>Live URL (web showcase)</label><input name="live" value="{{ p.meta.live or '' }}" placeholder="https://..."></div>
    <div><label>GitHub</label><input name="github" value="{{ p.meta.github or '' }}"></div>
    <div><label>Outside link (card only, no page)</label><input name="link" value="{{ p.meta.link or '' }}"></div>
    <div><label>Screenshots</label><button type="button" id="shots">Retake screenshots</button> <span id="shotsOut" class="muted"></span></div>
  </div>

  <div class="langs">
    {% for lang in langs %}{% set t = p.texts[lang] %}
    <div class="lang">
      <h2>{{ lang | upper }} {% if not t.title %}<span class="muted">(empty - site shows the "not translated" note)</span>{% endif %}</h2>
      <label>Title</label><input name="{{ lang }}_title" value="{{ t.title }}">
      <label>Summary (one or two sentences, card + meta description)</label><textarea name="{{ lang }}_summary" rows="2">{{ t.summary }}</textarea>
      <label>Specs (one "Key: value" per line)</label><textarea name="{{ lang }}_specs" rows="4">{{ t.specs }}</textarea>
      <label>Write-up (Markdown, ## for sections, upload images below)</label>
      <textarea name="{{ lang }}_body" class="body" data-lang="{{ lang }}">{{ t.body }}</textarea>
      <div class="prev" id="prev_{{ lang }}"></div>
    </div>
    {% endfor %}
  </div>
</main>
</form>

<main style="padding-top:0">
  <div class="uploads">
    {% for kind, label in [("img", "Images - click a name to insert it into the last focused text"), ("files", "Files - downloads on the project page")] %}
    <div class="up">
      <label>{{ label }}</label>
      <input type="file" multiple data-kind="{{ kind }}" class="upload">
      <ul>
        {% for name in p.uploads[kind] %}
        <li><a href="#" class="ins" data-kind="{{ kind }}" data-name="{{ name }}">{{ name }}</a>
          <form method="post" action="/admin/p/{{ p.slug }}/delete" style="display:inline"><input type="hidden" name="kind" value="{{ kind }}"><input type="hidden" name="name" value="{{ name }}"><button>delete</button></form></li>
        {% endfor %}
      </ul>
    </div>
    {% endfor %}
  </div>
</main>

<script>
  var slug = {{ p.slug | tojson }};
  var lastArea = document.querySelector(".body");
  function insert(text) {
    var a = lastArea, s = a.selectionStart;
    a.value = a.value.slice(0, s) + text + a.value.slice(a.selectionEnd);
    a.focus(); a.selectionStart = a.selectionEnd = s + text.length;
    render(a);
  }
  function snippet(kind, name) {
    return kind === "img" ? "\\n![" + name.replace(/\\.[^.]+$/, "").replace(/[-_]/g, " ") + "](img/" + name + ")\\n" : "[" + name + "](files/" + name + ")";
  }
  var timers = {};
  function render(area) {
    clearTimeout(timers[area.dataset.lang]);
    timers[area.dataset.lang] = setTimeout(function () {
      fetch("/admin/preview", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ body: area.value, slug: slug }) })
        .then(function (r) { return r.text(); })
        .then(function (html) { document.getElementById("prev_" + area.dataset.lang).innerHTML = html; });
    }, 250);
  }
  document.querySelectorAll(".body").forEach(function (a) {
    a.addEventListener("focus", function () { lastArea = a; });
    a.addEventListener("input", function () { render(a); });
    render(a);
  });
  document.querySelectorAll(".ins").forEach(function (l) {
    l.addEventListener("click", function (e) { e.preventDefault(); insert(snippet(l.dataset.kind, l.dataset.name)); });
  });
  document.querySelectorAll(".upload").forEach(function (input) {
    input.addEventListener("change", function () {
      var fd = new FormData();
      fd.append("kind", input.dataset.kind);
      Array.from(input.files).forEach(function (f) { fd.append("file", f); });
      fetch("/admin/p/" + slug + "/upload", { method: "POST", body: fd }).then(function (r) { return r.json(); }).then(function (res) {
        if (res.kind === "img") res.names.forEach(function (n) { insert(snippet("img", n)); });
        // save text first so the reload does not lose it
        document.getElementById("form").submit();
      });
    });
  });
  document.getElementById("shots").addEventListener("click", function () {
    var out = document.getElementById("shotsOut");
    out.textContent = "working...";
    fetch("/admin/p/" + slug + "/shots", { method: "POST" }).then(function (r) { return r.json(); }).then(function (res) { out.textContent = res.out; });
  });
  document.addEventListener("keydown", function (e) {
    if ((e.ctrlKey || e.metaKey) && e.key === "s") { e.preventDefault(); document.getElementById("form").submit(); }
  });
</script>
</body></html>"""


if __name__ == "__main__":
    rebuild()
    app.run(host="127.0.0.1", port=8123, debug=False)
