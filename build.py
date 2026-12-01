"""Build the public review site for round 2 of Maren's Christmas campaign («Lunsjpause med Maren», 9 December).

Run: python3.12 build.py   (needs markdown, python-pptx and Pillow; Keynote renders the slide images)
Reads  ~/maren-project/copy/09-black-week-christmas/no/runde-2-live/*.md
       ~/maren-project/media/live-slides/maren-lunsjpause-slides.pptx
Writes index.html, kjoreplan.html, slides.html, slides/*.jpg and the .pptx next to this file.
Same look as the round 1 review site (haphuongharley-wq/maren-bw-2026-review).
"""
import html
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import markdown
from PIL import Image
from pptx import Presentation

HERE = Path(__file__).resolve().parent
PROJECT = Path.home() / "maren-project"
SCRIPT_MD = PROJECT / "copy/09-black-week-christmas/no/runde-2-live/01-lunsjpause-kjoreplan-no.md"
DECK = PROJECT / "media/live-slides/maren-lunsjpause-slides.pptx"
MARKER = re.compile(r"\[(Maren|MAREN), (bekreft|velg|BEKREFT|VELG)[^\]]*\]")

CSS = """
:root{--navy:#274472;--gold:#AB9461;--gold-l:#d8c79c;--cream:#f4efe5;--bg:#FAF9F6;--sand:#EDE7DB;--ink:#1f2a3d;--slate:#5d6a82}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.7 Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased;font-variant-numeric:lining-nums}
a{color:var(--navy)}a:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
.bar{position:sticky;top:0;z-index:10;background:#fff;border-bottom:1px solid var(--sand);padding:8px 16px;display:flex;flex-wrap:wrap;gap:2px;align-items:center}
.bar a{display:inline-flex;align-items:center;min-height:44px;padding:0 10px;border-radius:8px;color:var(--slate);text-decoration:none;font-size:.92rem}
.bar a:hover{color:var(--navy);background:var(--cream)}
.bar a.on{color:var(--navy);font-weight:600;box-shadow:inset 0 -2px 0 var(--gold)}
.bar .home{font:600 1.2rem 'Cormorant Garamond',Georgia,serif;color:var(--navy);margin-right:8px}
.hd{padding:40px 16px 8px;color:var(--slate)}
.hd div{max-width:1120px;margin:0 auto}
.hd small{display:block;font-size:.74rem;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:#74602f;margin-bottom:10px}
.hd h1{font:600 clamp(2.2rem,6vw,3.2rem)/1.1 'Cormorant Garamond',Georgia,serif;color:var(--navy);margin:0 0 10px}
.hd p{margin:0 0 6px;max-width:680px}
mark{background:#ffe08a;color:var(--ink);padding:1px 4px;border-radius:4px}
.lay{max-width:1120px;margin:0 auto;padding:40px 16px 96px;display:grid;gap:40px}
@media(min-width:1000px){.lay{grid-template-columns:240px minmax(0,1fr)}.toc{position:sticky;top:72px;align-self:start;max-height:calc(100vh - 96px);overflow:auto}}
.toc{font-size:.88rem}.toc b{display:block;font-size:.72rem;letter-spacing:.16em;text-transform:uppercase;color:var(--slate);margin-bottom:8px}
.toc ul{list-style:none;margin:0;padding:0}.toc ul ul{display:none}
.toc a{display:block;padding:6px 10px;border-left:2px solid var(--sand);color:var(--slate);text-decoration:none}
.toc a:hover{color:var(--navy);border-color:var(--gold)}
article{max-width:720px;min-width:0}
h1,h2,h3{font-family:'Cormorant Garamond',Georgia,serif;font-weight:600;color:var(--navy);line-height:1.15}
article h1{font-size:2.2rem;margin-top:0}
article h2{font-size:1.9rem;margin:2.2em 0 .6em;padding-top:1.2em;border-top:1px solid var(--sand);scroll-margin-top:72px}
article h3{font-size:1.4rem;margin:1.8em 0 .4em}
table{border-collapse:collapse;width:100%;background:#fff;font-size:.9rem;display:block;overflow-x:auto;border-radius:12px;border:1px solid var(--sand)}
th,td{border-bottom:1px solid var(--sand);padding:10px 12px;text-align:left;vertical-align:top}
th{background:var(--cream);color:var(--navy)}
code{background:var(--cream);padding:1px 6px;border-radius:5px;font-size:.88em}
hr{border:0;border-top:1px solid var(--sand);margin:2em 0}
.wrap{max-width:1120px;margin:0 auto;padding:24px 16px 96px}
.btn{display:inline-flex;align-items:center;min-height:48px;padding:0 22px;border-radius:999px;background:var(--navy);color:#fff;text-decoration:none;font-weight:600}
.cards{display:grid;gap:20px;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));margin-top:24px}
.card{background:#fff;border:1px solid var(--sand);border-radius:16px;padding:24px;text-decoration:none;color:var(--ink)}
.card:hover{border-color:var(--gold)}
.card h2{margin:0 0 6px;font-size:1.7rem}.card p{margin:0;color:var(--slate)}
.slide{display:grid;gap:20px;margin:0 0 40px;padding-bottom:40px;border-bottom:1px solid var(--sand)}
@media(min-width:900px){.slide{grid-template-columns:minmax(0,3fr) minmax(0,2fr)}}
.slide img{width:100%;height:auto;border-radius:10px;box-shadow:0 6px 24px rgba(20,35,64,.15)}
.slide .n{font-size:.74rem;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:#74602f}
.slide .notes{font-size:.92rem;white-space:pre-line;background:#fff;border:1px solid var(--sand);border-radius:12px;padding:14px 16px}
"""
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?'
         'family=Cormorant+Garamond:wght@600&family=Inter:wght@400;600&display=swap" rel="stylesheet">')
NAV = [("index", "Oversikt"), ("kjoreplan", "Kjøreplan"), ("slides", "Slides"), ("sider", "Sider"), ("emails/index", "E-poster"), ("sms", "SMS")]


def page(slug, title, head, body):
    nav = '<a class="home" href="index.html">Det lille pusterommet · Runde 2</a>' + "".join(
        f'<a href="{s}.html"{" class=on" if s == slug else ""}>{t}</a>' for s, t in NAV)
    return (f'<!doctype html><html lang="no"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="robots" content="noindex"><title>{title} · Lunsjpause med Maren</title>{FONTS}<style>{CSS}</style></head>'
            f'<body><nav class="bar" aria-label="Sider">{nav}</nav><header class="hd"><div><small>Runde 2 · til godkjenning</small>'
            f'<h1>{title}</h1>{head}</div></header>{body}</body></html>')


def mark(text):
    return MARKER.subn(lambda m: f"<mark>{m.group(0)}</mark>", text)


def render_slides(out_dir):
    """Export every slide as JPEG through Keynote, then shrink for the web."""
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob("*.jpg"):
        old.unlink()
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:  # Keynote cannot open files in the system temp folder
        deck = Path(tmp) / "deck.pptx"
        shutil.copy(DECK, deck)
        subprocess.run(["osascript", "-e", f'''tell application "Keynote"
activate
delay 3
set d to open POSIX file "{deck}"
export d to POSIX file "{tmp}/img" as slide images with properties {{image format:JPEG, skipped slides:false}}
close d saving no
end tell'''], check=True)
        files = sorted((Path(tmp) / "img").glob("*.jpeg"))
        for i, f in enumerate(files, 1):
            im = Image.open(f).convert("RGB")
            im.thumbnail((1600, 900))
            im.save(out_dir / f"slide-{i:02d}.jpg", quality=80, optimize=True)
    return len(files)


# Text documents: the run script and the SMS. Python-Markdown wants a blank line before a list and
# 4-space indents for nested items; the copy uses GitHub style.
def doc(slug, src, title, intro, toc=True):
    src = re.sub(r"(?m)^ {2,3}- ", "    - ", src)
    src = re.sub(r"(?m)^((?![ \t]*(?:[-*]|\d+\.) )[^\n|#>].*)\n([ \t]*(?:-|\d+\.) )", r"\1\n\n\2", src)
    md = markdown.Markdown(extensions=["tables", "sane_lists", "toc"], extension_configs={"toc": {"toc_depth": "2-2"}})
    body, k = mark(md.convert(src))
    lay = (f'<div class="lay"><nav class="toc" aria-label="Innhold"><b>Innhold</b>{md.toc}</nav><article>{body}</article></div>' if toc
           else f'<div class="wrap"><article>{body}</article></div>')
    (HERE / f"{slug}.html").write_text(page(slug, title, f"<p>{intro}</p>", lay), encoding="utf-8")
    return k


n = doc("kjoreplan", SCRIPT_MD.read_text(encoding="utf-8"), "Kjøreplan · Lunsjpause med Maren",
        "Onsdag 9. desember kl. 12.00 til 12.45. <mark>Gult</mark> betyr at Maren må bekrefte eller velge noe.")
emails_md = (SCRIPT_MD.parent / "03-eposter-no.md").read_text(encoding="utf-8")
n += doc("sms", emails_md[emails_md.index("## 4. SMS"):].replace("## 4. SMS", "", 1), "SMS · Lunsjpause med Maren",
         "Fire SMS, bare til påmeldte som har krysset av for SMS: tre før lunsjpausen og én etter.", toc=False)

# Slides with speaker notes
shutil.copy(DECK, HERE / DECK.name)
count = render_slides(HERE / "slides")
items, marks = [], 0
for i, s in enumerate(Presentation(DECK).slides, 1):
    notes = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
    notes, k = mark(html.escape(notes))
    marks += k
    items.append(f'<section class="slide" id="s{i}"><img src="slides/slide-{i:02d}.jpg" alt="Slide {i}" loading="lazy" width="1600" height="900">'
                 f'<div><div class="n">Slide {i} av {count}</div><div class="notes">{notes}</div></div></section>')
(HERE / "slides.html").write_text(page("slides", "Slides · Lunsjpause med Maren",
    f'<p>{count} slides med talenotater. <mark>Gult</mark> i notatene betyr at Maren må bekrefte noe ({marks} steder).</p>'
    f'<p><a class="btn" href="{DECK.name}" download>Last ned PowerPoint</a></p>',
    f'<div class="wrap">{"".join(items)}</div>'), encoding="utf-8")

# Kajabi page previews: kajabi/<name>.html is copied unchanged into pages/<name>.html, plus a mock form
# (the snippet's <template data-preview-form>) and the state bar (pages/review-bar.js).
PAGES = {
    "registrering": ("Påmelding · Lunsjpause med Maren",
                     "pameldning:Før live (til 9. des 11.59)|live:Under live (12.00 til 12.45)|etter:Etter live (til 10. des)|closed:Stengt (fra 11. des)"),
    "takk": ("Takk for påmeldingen · Lunsjpause med Maren",
             "prelive:Før live|live:Under live|etter:Etter live (til 10. des)|closed:Stengt (fra 11. des)"),
    "video": ("Video og tilbud · Lunsjpause med Maren",
              "prelive:Før live|live:Under live (tilbud dag 1)|d1:9. des etter live (venter på opptak)|d1opptak:9. des med opptak|d2:10. des (dag 2)|closed:Stengt (fra 11. des)"),
}
MOCK_FORMS = """<script>/* preview only: render each empty form placeholder's field spec and route submits to the next preview */
document.querySelectorAll('.bw [data-kajabi-form]').forEach(function(ph){
  var t=ph.querySelector('template[data-preview-form]');if(!t||ph.querySelector('form'))return;
  ph.appendChild(t.content.cloneNode(true));
  var next=JSON.parse(t.getAttribute('data-next')||'{}');
  ph.querySelector('form').addEventListener('submit',function(e){e.preventDefault();var s=ph.closest('.bw').getAttribute('data-state');if(next[s])location.href=next[s];});
});
</script>
"""
bar_css = (HERE / "pages/_bar.css").read_text(encoding="utf-8")
for name, (title, states) in PAGES.items():
    snippet = (HERE / "kajabi" / f"{name}.html").read_text(encoding="utf-8").strip()
    i = snippet.rfind("<script>")
    (HERE / "pages" / f"{name}.html").write_text(
        f'<!doctype html><html lang="no"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<meta name="robots" content="noindex"><title>{title} · til godkjenning</title><style>body{{margin:0}}{bar_css}</style></head>'
        f'<body data-states="{states}">{snippet[:i]}{MOCK_FORMS}{snippet[i:]}'
        "<script>document.documentElement.setAttribute('data-state',document.querySelector('.bw').getAttribute('data-state'));</script>"
        '<script src="review-bar.js"></script></body></html>', encoding="utf-8")

# Page previews in one place: a tab per page, the page itself in a frame (its own bar switches the state)
tabs = "".join(f'<button type="button" class="pv-t" data-src="pages/{name}.html" aria-pressed="{str(i == 0).lower()}">{title.split(" · ")[0]}</button>'
               for i, (name, (title, _)) in enumerate(PAGES.items()))
(HERE / "sider.html").write_text(page("sider", "Sider · Lunsjpause med Maren",
    "<p>Hele sidene slik de blir på Kajabi. Velg side under, og bytt tilstand (før live, under live, etter live, stengt) i den mørke linja øverst i rammen.</p>",
    f'''<div class="wrap"><div class="pv-bar">{tabs}<span class="pv-sp"></span>
<button type="button" class="pv-v" data-w="" aria-pressed="true">Desktop</button><button type="button" class="pv-v" data-w="390px" aria-pressed="false">Mobil</button>
<a class="pv-open" id="pv-open" href="pages/registrering.html" target="_blank" rel="noopener">Åpne i egen fane</a></div>
<iframe id="pv" src="pages/registrering.html" title="Forhåndsvisning av siden" onload="fit()"></iframe></div>
<style>.pv-bar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 16px}}.pv-sp{{flex:1}}
.pv-t,.pv-v{{min-height:44px;padding:0 18px;border:1px solid var(--sand);border-radius:999px;background:#fff;color:var(--navy);font:600 .95rem Inter,sans-serif;cursor:pointer}}
.pv-t[aria-pressed=true],.pv-v[aria-pressed=true]{{background:var(--navy);border-color:var(--navy);color:#fff}}.pv-open{{display:inline-flex;align-items:center;min-height:44px;padding:0 8px}}
#pv{{display:block;width:100%;margin:0 auto;border:1px solid var(--sand);border-radius:12px;background:#fff;min-height:900px}}</style>
<script>
var f=document.getElementById('pv');
function fit(){{try{{f.style.height=(f.contentDocument.documentElement.scrollHeight+4)+'px'}}catch(e){{}}}}
document.querySelectorAll('.pv-t').forEach(function(b){{b.onclick=function(){{document.querySelectorAll('.pv-t').forEach(function(x){{x.setAttribute('aria-pressed',x===b)}});f.src=b.dataset.src;document.getElementById('pv-open').href=b.dataset.src;}};}});
document.querySelectorAll('.pv-v').forEach(function(b){{b.onclick=function(){{document.querySelectorAll('.pv-v').forEach(function(x){{x.setAttribute('aria-pressed',x===b)}});f.style.width=b.dataset.w||'100%';f.style.maxWidth=b.dataset.w||'';setTimeout(fit,300);}};}});
window.addEventListener('resize',fit);
</script>'''), encoding="utf-8")

# Overview
(HERE / "index.html").write_text(page("index", "Lunsjpause med Maren",
    "<p>Direktesending onsdag 9. desember kl. 12.00 til 12.45. Her ligger kjøreplanen, slidene, sidene og e-postene til godkjenning.</p>",
    '<div class="wrap"><div class="cards">'
    '<a class="card" href="kjoreplan.html"><h2>Kjøreplan</h2><p>Stikkord minutt for minutt, frø om kurset, forberedte svar og teamets oppgaver.</p></a>'
    f'<a class="card" href="slides.html"><h2>Slides</h2><p>{count} slides med talenotater, og PowerPoint-filen til nedlasting.</p></a>'
    '<a class="card" href="sider.html"><h2>Sider</h2><p>Påmelding, takk-side og video- og tilbudsside, hele sidene i alle tilstander.</p></a>'
    '<a class="card" href="emails/index.html"><h2>E-poster</h2><p>8 invitasjoner, 6 påminnelser og 6 salgs-e-poster slik de ser ut, og Kajabi-utgaven til å lime inn.</p></a>'
    '<a class="card" href="sms.html"><h2>SMS</h2><p>Fire SMS til påmeldte: tre før lunsjpausen og én etter.</p></a>'
    '</div></div>'), encoding="utf-8")
print("ok", n, "markers in docs,", count, "slides,", marks, "markers in notes")
