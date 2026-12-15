---
title: c2coder.eu
summary: Můj osobní web s projekty, psaný vlastním generátorem.
specs:
  Stack: Python, Jinja2, Flask, Playwright
  Hosting: GitHub Pages
---
Tohle je můj osobní web: projekty ze softwaru, webu, elektroniky a mechaniky a popis, jak jsem je dělal. Je česky a anglicky.

Web je statický. Python skript s Jinja2 sestaví šablony a obsah do složky `dist/`. Každý projekt je složka s `project.json` a Markdown soubory `cs.md` a `en.md`, takže přidat projekt znamená přidat složku. Texty stránek jsou v JSON souborech.

Projekty se upravují v malém lokálním adminu ve Flasku, který ukazuje i koncepty. Snímky živých webů dělá Playwright. Spouští je git pre-commit hook, když chybí nebo jsou starší než 30 dní. Po pushi web sestaví a publikuje GitHub Pages.
