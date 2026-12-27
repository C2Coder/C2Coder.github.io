---
title: Cards Against Humanity
summary: Cards Against Humanity v prohlížeči, česky i anglicky, bez účtů.
specs:
  Stack: FastAPI, WebSockets, SQLite, Tailwind
  Hosting: Hetzner VPS, nginx
---
Webová verze Cards Against Humanity podle kompletních pravidel 2.4 z oficiálního PDF k vytištění. Místnost může založit kdokoli, ostatní se připojí šestimístným kódem nebo odkazem. Funguje na mobilu i na počítači a nikdo nepotřebuje účet.

Volitelná domácí pravidla jsou přepínače pro každou hru, třeba Rando Cardrissian, Wheaton's Law nebo Gambling. Balíčky karet jsou tři a dají se míchat: anglický, český a Family Edition.

Pravidla hry jsou čistá logika bez vstupů a výstupů, takže se dobře testují. Stav hry je v paměti a při každé změně se ukládá do SQLite, takže restart běžící hry neukončí. Hráči jsou připojení přes WebSockety.
