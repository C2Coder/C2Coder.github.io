---
title: Web PicoPU
summary: Web pro projekt PicoPU, GPU z mikrokontrolérů RP2350.
specs:
  Stack: Python, Jinja2, HTML, CSS
  Hosting: Hetzner VPS, nginx
  Pro: projekt PicoPU kamaráda Caszua
---
PicoPU je open-source GPGPU z mikrokontrolérů RP2350 od mého kamaráda Caszua. Web jsem mu udělal já. Popisuje hardware od první verze desky po kartu PCIe, architekturu (hostitel, broker, shadery, vykreslovací řetězec) a firmware a software.

Web je statický, česky a anglicky. Python skript s Jinja2 sestaví stránky z JSON obsahu a šablon. Je tam prohlížeč vrstev desek (každá verze má vykreslené vrstvy jako SVG), světlý a tmavý režim a výběr jazyka podle prohlížeče.
