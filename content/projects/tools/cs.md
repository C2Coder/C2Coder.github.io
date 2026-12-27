---
title: Nástroje
summary: QR kódy a malé nástroje pro elektroniku a programování, které běží v prohlížeči.
specs:
  Stack: Python, JavaScript
  Hosting: Hetzner VPS, nginx
  Licence: MIT
---
Sbírka malých nástrojů, které jsem potřeboval při práci s elektronikou a programování: generátor QR kódů, barevný kód rezistorů, šířka cesty na PCB (IPC-2221), rezistor k LED, filtry RC, RL a LC s Bodeho grafem, kondenzátory ke krystalu a další. Je česky a anglicky.

Vše běží v prohlížeči, nic se neposílá na server. Vstupy berou předpony SI (`4k7`, `100n`) a desetinnou čárku.

Web je statický a generuje ho jeden skript v Pythonu bez závislostí. Nástroj je složka s HTML, texty a `app.js`, přidání nového je složka a řádek v `tools.json`. Build selže, když chybí překlad. Kód je veřejný pod MIT.
