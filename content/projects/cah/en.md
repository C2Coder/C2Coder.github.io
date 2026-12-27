---
title: Cards Against Humanity
summary: Cards Against Humanity in the browser, in Czech and English, no accounts.
specs:
  Stack: FastAPI, WebSockets, SQLite, Tailwind
  Hosting: Hetzner VPS, nginx
---
A web version of Cards Against Humanity that follows the full 2.4 ruleset from the official print-and-play PDF. Anyone can create a room, the others join with a 6 digit code or a link. It works on a phone and on a computer, and nobody needs an account.

It has the optional house rules as per-game toggles, like Rando Cardrissian, Wheaton's Law and Gambling. There are three decks that can be mixed: English, Czech and the Family Edition.

All game rules are pure logic with no I/O, which makes them easy to test. The game state is kept in memory and saved to SQLite on every change, so a restart does not end running games. Players are connected over WebSockets.
