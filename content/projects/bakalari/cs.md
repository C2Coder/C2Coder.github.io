---
title: Bakaláři aplikace
summary: Rychlá webová aplikace pro můj rozvrh, úkoly a zprávy z Bakalářů.
specs:
  Stack: FastAPI, JavaScript, PWA
  Hosting: Hetzner VPS, nginx
---
Udělal jsem ji, protože oficiální aplikace Bakaláři je na to, co kontroluju každý den, pomalá. Ukazuje dnešní přehled, týdenní rozvrh, úkoly a zprávy a dovoluje mi psát vlastní poznámky k hodinám.

Backend je FastAPI. Mluví s REST API školních Bakalářů, data převede na jednoduché JSON a cachuje je, aby se škola nezahlcovala dotazy. Poznámky zůstanou u své hodiny, i když se rozvrh posune. Frontend je čisté JavaScript s českým a anglickým rozhraním, světlým i tmavým motivem a funguje jako instalovatelná PWA.

Stejný backend krmí i ikonu v liště na mém notebooku a skript, který synchronizuje rozvrh do kalendáře. Přihlášení je omezené na seznam povolených uživatelů.
