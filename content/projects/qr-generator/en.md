---
title: QR generator
summary: A QR code generator with many content types, a caption and an HTTP API.
specs:
  Stack: JavaScript, FastAPI, segno
  Hosting: Hetzner VPS, nginx
---
I wanted a QR generator without ads and with the types I actually use. It makes codes for text and URLs, Wi-Fi, contacts, email, SMS, phone, location and payments. Payments cover the Czech QR Platba and SEPA. For QR Platba a Czech account number is converted to IBAN and checked.

Codes are generated in the browser, nothing is sent to a server. You can choose colors, error correction, square or rounded modules and add a caption above or below the code. Export is SVG or PNG.

There is also a small HTTP API (FastAPI and segno) that takes the same payloads as the web form, with rate limiting in nginx.
