---
title: Rezervace míst na ples
summary: Stránka, kde si moje třída vybírá místa na maturitní ples na společné mapě.
specs:
  Stack: Flask, SQLite, SVG, vlastní JS
  Hosting: Hetzner VPS, nginx
---
Místa na ples jsme plánovali na papírovém nákresu. Udělal jsem webovou verzi, kde každý klikáním vybírá volné židle na mapě sálu a balkonu.

Každý člověk má limit míst, první místo v přízemí je zdarma jako hlavní a stránka počítá cenu na osobu. Server kontroluje každé kliknutí a stránka se po pár sekundách obnovuje, takže lidé upravující současně zůstanou synchronizovaní.

Mapa je SVG vytvořené podle původního nákresu. Nepřihlášení vidí veřejný pohled jen se zkrácenými jmény. Data jsou v SQLite a celé je to jedna Flask aplikace za nginxem.
