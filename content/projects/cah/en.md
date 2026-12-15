---
title: Cards Against Humanity
summary: A mobile-first web version of Cards Against Humanity for playing with friends.
specs:
  Stack: FastAPI, WebSockets, SQLite, Tailwind
  Hosting: Hetzner VPS, nginx
---
A web version of Cards Against Humanity that follows the full 2.4 ruleset from the official print-and-play PDF. A host signs in with Google and creates a game. Players join from a link on their phone and need no account.

It has the optional house rules as per-game toggles, like Rando Cardrissian, Wheaton's Law and Gambling. The cards were transcribed once from the PDF into JSON and are imported into SQLite.

All game rules are pure logic with no I/O, which makes them easy to test. The game state is kept in memory and saved to SQLite on every change, so a restart does not end running games. Players are connected over WebSockets.
