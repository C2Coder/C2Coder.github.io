---
title: InkTag
summary: Posílání obrázků do e-ink cenovky přes Bluetooth z prohlížeče.
specs:
  Stack: JavaScript, Web Bluetooth, C, nRF52811
  Hosting: Hetzner VPS, nginx
  Hardware: e-ink cenovka Solum M3, 2,6" černá/bílá/červená
---
InkTag je webová stránka, která pošle obrázek do e-ink cenovky. Cenovku Solum M3 jsem přepsal vlastním firmwarem. Na telefonu s Chromem vyberu obrázek, ořežu ho, ve 3 barvách vidím náhled a pošlu ho přes Bluetooth. Žádný server obrázek nevidí a cenovka nepotřebuje síť.

Stránka je statická, vlastní JS a Tailwind. Ořez, kontrast a rozptylování barev (dithering) běží v prohlížeči, pak přenos přes Web Bluetooth. Service worker ji uloží i pro offline. Firmware je v čistém C na SoftDevice S112 pro nRF52811. Obrázek se kvůli RAM zapisuje do SPI flash, kontroluje se CRC32 a kreslí se až po úspěšném přenosu, takže chybný přenos nechá starý obrázek.

Projekt zahrnuje i dumpy a obnovení původního firmwaru, skript `tag.sh` přes OpenOCD a testovací firmware pro desku. Podporované jsou panely 2,6" a 4,2".
