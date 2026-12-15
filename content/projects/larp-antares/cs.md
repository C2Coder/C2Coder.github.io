---
title: LARP Antares
summary: Web letního LARP tábora Antares.
specs:
  Stack: Vite, Tailwind CSS 4, Handlebars, JavaScript
  Hosting: GitHub Pages
  Pro: letní LARP tábor Antares
---
Web jsem udělal pro letní LARP tábor Antares. Je pro děti a mládež a jejich rodiče. Najdou tam, co LARP je, jak se na tábor připravit, termín a místo, přihlášku a informace o organizátorech.

Je to statický web z Vite a Tailwindu 4. Stránky se píšou jako obyčejné HTML, opakující se části jsou Handlebars partialy. Termíny, cena, kontakty a seznamy fotek jsou v jednom souboru `site.json`, takže se nový ročník mění na jednom místě. Fotky mají vlastní prohlížeč. K tomu je sitemap, metadata pro sdílení a měření návštěvnosti.
