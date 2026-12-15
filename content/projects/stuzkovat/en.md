---
title: Teacher quotes
summary: A page where my class collects funny teacher quotes.
specs:
  Stack: Flask, SQLite, Gunicorn, own JS
  Hosting: Hetzner VPS, nginx
---
A simple collection of teacher quotes for our class. The public page lists teachers who have quotes, with a search box.

Friends add quotes through one shared secret link, with no accounts and no cookies. A second master link also lets me edit and delete quotes and manage the teacher list. The key is checked on every API call and a wrong key gives a 404.

It is a small Flask app with SQLite and hourly database backups. The quote data also feeds my quiz site.
