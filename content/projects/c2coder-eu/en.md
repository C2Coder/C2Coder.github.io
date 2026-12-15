---
title: c2coder.eu
summary: My personal site with projects, built with my own generator.
specs:
  Stack: Python, Jinja2, Flask, Playwright
  Hosting: GitHub Pages
---
This is my personal site: projects in software, web, electronics and mechanical, with write-ups of how I made them. It is in Czech and English.

The site is static. A Python script renders Jinja2 templates and content into `dist/`. Each project is a folder with `project.json` and Markdown files `cs.md` and `en.md`, so adding a project means adding a folder. Page texts live in JSON files.

Projects are edited in a small local Flask admin that also previews drafts. Screenshots of live sites are taken by Playwright, run by a git pre-commit hook when they are missing or older than 30 days. After a push, GitHub Pages builds and publishes the site.
