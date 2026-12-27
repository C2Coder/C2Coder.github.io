"""Screenshots of web projects (desktop + phone), saved as content/projects/<slug>/shots/*.webp.

python shots.py            all projects with a "live" URL
python shots.py --stale    only missing shots or older than 30 days (used by the git hook)
python shots.py photo qr   only these slugs
"""
from __future__ import annotations

import io
import json
import sys
import time
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
PROJECTS = ROOT / "content" / "projects"
MAX_AGE = 30 * 24 * 3600
VIEWS = {
    "desktop": {"viewport": {"width": 1440, "height": 900}, "device_scale_factor": 1, "is_mobile": False},
    "phone": {"viewport": {"width": 390, "height": 844}, "device_scale_factor": 2, "is_mobile": True, "has_touch": True},
}


def targets(args: list[str]) -> list[tuple[str, str]]:
    stale = "--stale" in args
    slugs = [a for a in args if not a.startswith("--")]
    out = []
    for meta in sorted(PROJECTS.glob("*/project.json")):
        slug = meta.parent.name
        live = json.loads(meta.read_text(encoding="utf-8")).get("live")
        if not live or (slugs and slug not in slugs):
            continue
        if stale:
            files = [meta.parent / "shots" / f"{k}.webp" for k in VIEWS]
            if all(f.exists() and time.time() - f.stat().st_mtime < MAX_AGE for f in files):
                continue
        out.append((slug, live))
    return out


def main() -> int:
    todo = targets(sys.argv[1:])
    if not todo:
        return 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for slug, url in todo:
            out = PROJECTS / slug / "shots"
            out.mkdir(exist_ok=True)
            for name, opts in VIEWS.items():
                ctx = browser.new_context(**opts, color_scheme="light")
                # hide the cookie bar on my own sites
                ctx.add_init_script("try { ['c2coder-consent', 'photo-consent', 'qr-consent', 'link-consent', 'tools-consent', 'cah-consent'].forEach(k => localStorage.setItem(k, 'no')); } catch (e) {}")
                page = ctx.new_page()
                try:
                    page.goto(url, wait_until="networkidle", timeout=30000)
                    page.wait_for_timeout(800)
                    png = page.screenshot()
                    img = Image.open(io.BytesIO(png)).convert("RGB")
                    img.save(out / f"{name}.webp", "WEBP", quality=82)
                    print(f"shots: {slug} {name} ok")
                except Exception as e:
                    print(f"shots: {slug} {name} failed, keeping old one: {e}", file=sys.stderr)
                finally:
                    ctx.close()
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
