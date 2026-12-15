---
title: Cards Against Humanity
summary: Webová verze hry Cards Against Humanity pro mobily, na hraní s kamarády.
specs:
  Stack: FastAPI, WebSockets, SQLite, Tailwind
  Hosting: Hetzner VPS, nginx
---
Webová verze Cards Against Humanity podle kompletních pravidel 2.4 z oficiálního PDF k vytištění. Hostitel se přihlásí přes Google a vytvoří hru. Hráči se připojí z odkazu na mobilu a nepotřebují účet.

Volitelná domácí pravidla jsou přepínače pro každou hru, třeba Rando Cardrissian, Wheaton's Law nebo Gambling. Karty jsem jednou přepsal z PDF do JSON a importují se do SQLite.

Pravidla hry jsou čistá logika bez vstupů a výstupů, takže se dobře testují. Stav hry je v paměti a při každé změně se ukládá do SQLite, takže restart běžící hry neukončí. Hráči jsou připojení přes WebSockety.
