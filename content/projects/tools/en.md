---
title: Tools
summary: QR codes and small electronics and programming tools that run in the browser.
specs:
  Stack: Python, JavaScript
  Hosting: Hetzner VPS, nginx
  License: MIT
---
A collection of small tools I needed for electronics and programming: QR code generator, resistor color code, PCB trace width (IPC-2221), LED series resistor, RC, RL and LC filters with a Bode plot, crystal load capacitors and more. It is in Czech and English.

Everything runs in the browser, nothing is sent to a server. Inputs accept SI prefixes (`4k7`, `100n`) and decimal commas.

The site is static and built by one dependency-free Python script. A tool is a folder with HTML, strings and `app.js`, and adding one means a folder and a line in `tools.json`. The build fails when a translation is missing. The code is public under MIT.
