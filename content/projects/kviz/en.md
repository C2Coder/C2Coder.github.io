---
title: Quiz
summary: A Kahoot-style multiplayer quiz for a class party, played on phones and a projector.
specs:
  Stack: FastAPI, WebSockets, own JS
  Hosting: Hetzner VPS, nginx
---
A live quiz made for our class party. The host opens a screen on the projector, players join with a 6-digit code and a nickname on their phones, and everyone answers four colored tiles against a timer.

Questions are built from funny teacher quotes collected on another of my sites. Some ask who said a quote, some ask which quote was said by a given person, and some are multi-pick.

The server is FastAPI with WebSockets. Games live in memory only and are dropped after a few hours idle. Players get a token in the browser, so a refresh rejoins the same player. The layout was tested from a small phone up to a projector.
