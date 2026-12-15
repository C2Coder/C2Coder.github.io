---
title: Sdílení souborů
summary: Moje vlastní služba na sdílení souborů odkazy s časovým limitem.
specs:
  Stack: Flask, SQLite, Tailwind, WebAuthn
  Hosting: Hetzner VPS, nginx
---
Používám ji na posílání souborů lidem přes odkaz, který vyprší. Přihlásím se, přetáhnu soubory, vyberu limit od hodiny po nikdy a zkopíruju odkaz. Prošlé odkazy přestanou fungovat hned a soubory se brzy smažou.

Přihlášení je přes passkey, záložně heslo a jednorázový kód. Je jen jeden uživatel a žádná veřejná registrace. Sdílené HTML a SVG se v prohlížeči nikdy nevykreslí, vždy se stáhnou, takže sdílený soubor nemůže jednat jako přihlášený uživatel.

Velké soubory jdou na můj domácí server a veřejný server je přes stejný odkaz přeposílá. K tomu je příkaz `share` na nahrávání z terminálu.
