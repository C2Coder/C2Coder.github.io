---
title: Bakaláři app
summary: A fast web app for my school timetable, homework and messages from Bakaláři.
specs:
  Stack: FastAPI, JavaScript, PWA
  Hosting: Hetzner VPS, nginx
---
I made it because the official Bakaláři app is slow for what I check every day. It shows today's overview, the week's timetable, homework and messages, and lets me keep my own notes on lessons.

The backend is FastAPI. It talks to the school's Bakaláři REST API, flattens the data into simple JSON and caches it so polling does not hammer the school. Notes stay on their lesson even when the timetable moves. The frontend is plain JavaScript with Czech and English UI, light and dark themes, and works as an installable PWA.

The same backend also feeds a tray indicator on my laptop and a script that syncs the timetable to my calendar. Sign-in is limited to a list of allowed users.
