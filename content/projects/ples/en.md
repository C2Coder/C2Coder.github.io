---
title: Ball seat reservation
summary: A page where my class picks seats for our school ball on a shared map.
specs:
  Stack: Flask, SQLite, SVG, own JS
  Hosting: Hetzner VPS, nginx
---
We were planning seats for our ball on a paper drawing. I made a web version where everyone clicks free chairs on a map of the hall and the balcony.

Each person has a seat limit, the first ground seat is a free master seat and the page counts the price per person. The server checks every click, and the page polls every few seconds so people editing at the same time stay in sync.

The map is an SVG built from the original drawing. Logged-out visitors see a public view with shortened names only. State is in SQLite and the whole thing is one Flask app behind nginx.
