---
title: Kvíz
summary: Multiplayerový kvíz ve stylu Kahootu pro třídní párty, hraje se na mobilech a projektoru.
specs:
  Stack: FastAPI, WebSockets, vlastní JS
  Hosting: Hetzner VPS, nginx
---
Živý kvíz, který jsem udělal na třídní party. Hostitel otevře obrazovku na projektoru, hráči se na mobilech připojí šestimístným kódem a přezdívkou a všichni odpovídají na čtyři barevné dlaždice na čas.

Otázky se skládají z vtipných hlášek učitelů, které sbírám na jiném mém webu. Některé se ptají, kdo hlášku řekl, jiné, kterou hlášku řekl daný člověk, a část je s výběrem více odpovědí.

Server je FastAPI s WebSockety. Hry jsou jen v paměti a po pár hodinách nečinnosti se zahodí. Hráč dostane token v prohlížeči, takže po obnovení stránky se vrátí jako stejný hráč. Vzhled jsem zkoušel od malého mobilu po projektor.
