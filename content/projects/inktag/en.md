---
title: InkTag
summary: Send pictures to an e-ink price tag over Bluetooth from the browser.
specs:
  Stack: JavaScript, Web Bluetooth, C, nRF52811
  Hosting: Hetzner VPS, nginx
  Hardware: Solum M3 e-ink tag, 2.6" black/white/red
---
InkTag is a web page that sends a picture to an e-ink price tag. I replaced the firmware of a Solum M3 tag with my own. On a phone with Chrome I pick a picture, crop it, see a 3 color preview and send it over Bluetooth. No server sees the picture and the tag needs no network.

The page is static, with own JS and Tailwind. Crop, contrast and dithering run in the browser, then the transfer goes over Web Bluetooth. A service worker caches it for offline use. The firmware is bare C on the S112 SoftDevice for the nRF52811. Because of RAM the picture is written to SPI flash, checked with CRC32 and drawn only after a good transfer, so a broken transfer keeps the old picture.

The project also has flash backup and restore of the stock firmware, a `tag.sh` script around OpenOCD and a hardware test firmware. 2.6" and 4.2" panels are supported.
