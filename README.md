# Maren · Jul 2026 · runde 2

Round 2 of Det lille pusterommet's Christmas campaign: the live session «Lunsjpause med Maren» (Wednesday 9 December, 12.00 to 12.45) and the two sale days after it. Everything for the round lives here and is published on GitHub Pages for review.

| Path | What | Built by |
|---|---|---|
| `index.html`, `kjoreplan.html`, `slides.html`, `sider.html`, `eposter.html` | Review site: run script, slides with notes, page copy, e-mail copy | `build.py` |
| `kajabi/registrering.html`, `kajabi/takk.html`, `kajabi/video.html` | Kajabi Custom Code for /julevideo, /julevideo-takk, /julevideo-se | by hand (registrering) and `kajabi/make-takk-video.py` (takk, video) |
| `pages/` | Previews of the Kajabi pages with a state bar (`?state=`) | `build.py` |
| `emails/` | E-mail previews, `emails/kajabi/` paste snippets and paste helper, banners, .ics | `emails/build-emails.py`, `emails/make-banners.py` |

The copy source (Norwegian) is in the private repo `maren-project`, `copy/09-black-week-christmas/no/runde-2-live/`. Edit it there, then rebuild:

```
python3.12 build.py                 # needs markdown, python-pptx, Pillow; Keynote renders the slides
python3 kajabi/make-takk-video.py   # needs the round 1 repo maren-bw-2026-review next to this one
python3 emails/make-banners.py      # needs Google Chrome
python3 emails/build-emails.py
```

Links still to fill in before going live: the live session link (`CONFIG.live` in `kajabi/takk.html` and `kajabi/video.html`, `LINKS["LIVE-LENKE"]` in `emails/build-emails.py`) and the recording (`CONFIG.recording.src` in `kajabi/video.html`).

No contact data or private notes here.
