---
title: PicoPU website
summary: Website for PicoPU, a GPU made of RP2350 microcontrollers.
specs:
  Stack: Python, Jinja2, HTML, CSS
  Hosting: Hetzner VPS, nginx
  For: PicoPU project by my friend Caszuu
---
PicoPU is an open-source GPGPU made of RP2350 microcontrollers, by my friend Caszuu. I made the website for it. It covers the hardware from the first board to the PCIe card, the architecture (host, broker, shaders, render pipeline) and the firmware and software.

The site is static, in English and Czech. A Python script with Jinja2 builds the pages from JSON content and templates. It has a board layer viewer (each version has its layers rendered as SVG), light and dark mode and language choice from the browser.
