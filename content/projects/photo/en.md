---
title: Photo portfolio
summary: My film photography portfolio, organized as dated rolls with a lightbox gallery.
specs:
  Stack: Python, Jinja2, Cloudflare R2
  Hosting: GitHub Pages
---
I shoot film and wanted a simple place to show it. Each shoot is a "roll" with a few picked photos, and bigger events also get a full album with a zip download.

The site is static. A small Python script renders JSON content through Jinja2 templates and the result goes to GitHub Pages. The images are not in the repo. They live on Cloudflare R2 behind my own CDN domain.

I add photos through a small admin UI on my server. It resizes the images, makes thumbnails, uploads them to R2 and updates the content files.
