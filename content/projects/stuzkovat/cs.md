---
title: Hlášky učitelů
summary: Stránka, kam moje třída sbírá vtipné hlášky učitelů.
specs:
  Stack: Flask, SQLite, Gunicorn, vlastní JS
  Hosting: Hetzner VPS, nginx
---
Jednoduchá sbírka hlášek učitelů pro naši třídu. Veřejná stránka vypisuje učitele, kteří mají hlášky, s políčkem pro hledání.

Kamarádi přidávají hlášky přes jeden sdílený tajný odkaz, bez účtů a bez cookies. Druhý hlavní odkaz mi navíc dovolí hlášky upravovat a mazat a spravovat seznam učitelů. Klíč se kontroluje při každém volání API a špatný klíč vrátí 404.

Je to malá Flask aplikace s SQLite a hodinovými zálohami databáze. Data z hlášek používá i můj kvíz.
