---
title: Generátor QR kódů
summary: Generátor QR kódů s mnoha typy obsahu, popiskem a HTTP API.
specs:
  Stack: JavaScript, FastAPI, segno
  Hosting: Hetzner VPS, nginx
---
Chtěl jsem generátor QR kódů bez reklam a s typy, které opravdu používám. Dělá kódy pro text a URL, Wi-Fi, kontakty, e-mail, SMS, telefon, polohu a platby. Platby zahrnují českou QR Platbu a SEPA. U QR Platby se české číslo účtu převede na IBAN a zkontroluje.

Kódy se generují v prohlížeči, nic se neposílá na server. Jde zvolit barvy, úroveň opravy chyb, hranaté nebo zaoblené moduly a přidat popisek nad nebo pod kód. Export je SVG nebo PNG.

K tomu je malé HTTP API (FastAPI a segno), které bere stejná data jako webový formulář, s omezením počtu požadavků v nginxu.
