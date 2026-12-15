---
title: Foto portfolio
summary: Moje portfolio z filmové fotografie, rozdělené do datovaných rolek s galerií.
specs:
  Stack: Python, Jinja2, Cloudflare R2
  Hosting: GitHub Pages
---
Fotím na film a chtěl jsem mít jednoduché místo, kde fotky ukážu. Každé focení je "rolka" s pár vybranými fotkami a větší akce mají i celé album se stažením jako zip.

Web je statický. Malý Python skript vykreslí JSON obsah přes šablony Jinja2 a výsledek jde na GitHub Pages. Fotky v repozitáři nejsou, leží na Cloudflare R2 za mou vlastní CDN doménou.

Fotky přidávám přes malé admin rozhraní na serveru. Zmenší obrázky, vytvoří náhledy, nahraje je na R2 a upraví obsahové soubory.
