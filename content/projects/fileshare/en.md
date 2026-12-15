---
title: File share
summary: My own file sharing service with time-limited links.
specs:
  Stack: Flask, SQLite, Tailwind, WebAuthn
  Hosting: Hetzner VPS, nginx
---
I use it to send files to people with a link that expires. I log in, drag files in, pick a limit from one hour to never, and copy the link. Expired links stop working at once and the files are deleted soon after.

Login is a passkey, with password and one-time code as a fallback. There is only one user and no public registration. Shared HTML and SVG never render in the browser, they always download, so a shared file cannot act as the logged-in user.

Large shares go to my home server and are streamed through the public one under the same link. There is also a `share` command for uploading from a terminal.
