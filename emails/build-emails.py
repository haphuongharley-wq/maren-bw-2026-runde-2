"""Build the round 2 emails («Lunsjpause med Maren») as Kajabi-safe HTML.

Source of truth for the copy: ~/maren-project/copy/09-black-week-christmas/no/runde-2-live/03-eposter-no.md.
Edit the copy there, fill LINKS below, then run:  python3 build-emails.py
Outputs (next to this script):
    email-<id>.html          full preview (keeps the hidden preheader)
    index.html               review page, one section per sequence
    kajabi/email-<id>.html   paste snippets (no preheader, {{ first_name }})
    kajabi/index.html        paste helper with copy buttons (subject, preview text, HTML)

Kajabi lessons from round 1, built in here:
- Buttons broke in Kajabi. A button is now ONE <a> inside a centred <p>, every style inline on the <a>:
  full width (max 440px), warm gold fill, navy border with a thicker bottom edge, navy 20px bold text.
  If Kajabi drops the fill, it is still a readable outline button (never white text on white).
- No hidden preheader in the snippet (Kajabi shows it as a paragraph); the preview text goes in Kajabi's own field.
- Backgrounds as longhand background-color, never the background shorthand; no bgcolor without it.
Paragraph, list, quote and signature styles are shared with round 1 (emails/webinar-invite-15-11/build-emails.py).
"""
import hashlib
import html
import importlib.util
import pathlib
import re
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = pathlib.Path.home() / "maren-project"
SOURCE = PROJECT / "copy/09-black-week-christmas/no/runde-2-live/03-eposter-no.md"
IMG = "https://haphuongharley-wq.github.io/maren-bw-2026-runde-2/emails/img"

_spec = importlib.util.spec_from_file_location("inv", PROJECT / "emails/webinar-invite-15-11/build-emails.py")
inv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(inv)
NAVY, GOLD, INK, SLATE, CREAM, SAND, SANS, SERIF = inv.NAVY, inv.GOLD, inv.INK, inv.SLATE, inv.CREAM, inv.SAND, inv.SANS, inv.SERIF

# Fill before uploading to Kajabi. Empty values render a visible placeholder and are listed as missing.
LINKS = {
    "PÅMELDING": "https://www.detlillepusterommet.no/julevideo",
    "VIDEOSIDE": "https://www.detlillepusterommet.no/julevideo-se",
    "TILBUD": "https://www.detlillepusterommet.no/julevideo-se",   # «#tilbud» is added after the UTM tags
    "LIVE-LENKE": "",                                               # link to the live session, external: no UTM
    "STOPP": "https://www.detlillepusterommet.no/stopp-salg",
}
EXTERNAL = {"LIVE-LENKE"}
UTM = "utm_source=kajabi&utm_medium=email&utm_campaign=bw-jul-2026-r2&utm_content="
GCAL = ("https://calendar.google.com/calendar/render?action=TEMPLATE&text=" + urllib.parse.quote("Lunsjpause med Maren")
        + "&dates=20261208T110000Z/20261208T114500Z&details=" + urllib.parse.quote("Lenken til lunsjpausen ligger i e-posten fra Maren.")
        + "&ctz=Europe/Oslo")
ICS = "https://haphuongharley-wq.github.io/maren-bw-2026-runde-2/emails/lunsjpause-med-maren.ics"
FLOWS = {"I": ("Invitasjoner", "Ikke påmeldt (hele listen, uten påmeldte til webinaret onsdag)", "lunsjpause.png", "Lunsjpause med Maren, tirsdag 8. desember kl. 12.00"),
         "R": ("Påminnelser", "Påmeldt, også de som har kjøpt", "pameldt.png", "Du er påmeldt. Vi ses tirsdag kl. 12.00"),
         "S": ("Salg etter lunsjpausen", "Påmeldt, ikke kjøpt", "salg.png", "Julepris på Fra stress til ro, med Romjulskalenderen i gave")}
OPTOUT = {"I", "S"}  # sales and invitation emails get the «stop these emails» line, as in round 1
FILL = re.compile(r"\[(SPØRSMÅL[^\]]*|MM)\]")  # placeholders the team fills in when sending
MARK = f'<mark style="background-color:#fff176;color:{INK};">'


def url(key, eid, amp=True):
    if key == "GOOGLE KALENDER":
        u = GCAL
    elif key == "ICS":
        u = ICS
    elif key in EXTERNAL:
        u = LINKS[key] or f"https://[{key}]"
    else:
        base = LINKS[key] or f"https://www.detlillepusterommet.no/[{key}]"
        u = f"{base}{'&' if '?' in base else '?'}{UTM}{eid.lower()}{'#tilbud' if key == 'TILBUD' else ''}"
    return u.replace("&", "&amp;") if amp else u


# ---------- parsing ----------
def blocks_for(paras, eid):
    out, notes = [], []

    def links(t):  # [text]([KEY]) and bare [KEY] inside running text
        t = re.sub(r"\[([^\]]+)\]\(\[([A-ZÆØÅ -]+)\]\)", lambda m: f"[{m[1]}]({url(m[2], eid, amp=False)})", t)
        return re.sub(r"\[(TILBUD|VIDEOSIDE|PÅMELDING|LIVE-LENKE)\]", lambda m: f"[{ {'LIVE-LENKE': 'Bli med her'}.get(m[1], 'Se her') }]({url(m[1], eid, amp=False)})", t)

    for p in paras:
        lines = p.split("\n")
        if m := re.fullmatch(r"\*\*\[Knapp: (.+?)\]\*\* → \[(.+?)\]", p):
            out.append(("btn", m[1], url(m[2], eid)))
        elif re.fullmatch(r"\*Til teamet: .+\*", p):
            notes.append(p.strip("*"))
        elif len(lines) > 1 and lines[0].endswith("sier det slik:") and all(l.startswith(">") for l in lines[1:]):
            text = " ".join(l[1:].strip() for l in lines[1:]).strip()
            assert text.startswith("«") and text.endswith("»"), f"quote in {eid}"
            out.append(("quote", text[1:-1], lines[0][:-len(", sier det slik:")]))
        elif all(l.startswith(">") for l in lines):
            text = " ".join(l[1:].strip() for l in lines).strip()
            assert text.startswith("«") and text.endswith("»"), f"quote in {eid}"
            who = re.match(r"(.+?), sier det slik:$", out[-1][1]) if out and out[-1][0] == "p" else None
            if who:
                out.pop()
            out.append(("quote", text[1:-1], who[1] if who else ""))
        elif p == "Klem fra Maren":
            out.append(("sign", p))
        elif p.startswith("PS:"):
            out.append(("ps", links(p)))
        elif all(l.startswith("- ") for l in lines):
            out.append(("ul", [links(l[2:]) for l in lines]))
        elif lines[0].startswith("**«") and len(lines) == 2:  # question + answer (S3)
            out.append(("p", links(f"{lines[0]}<br>{lines[1]}")))
        elif len(lines) > 1 and all(l.startswith("- ") for l in lines[1:]):
            out.append(("p", links(lines[0])))
            out.append(("ul", [links(l[2:]) for l in lines[1:]]))
        else:
            out.append(("p", links("<br>".join(lines))))
    return out, notes


def parse():
    text = SOURCE.read_text(encoding="utf-8")
    text = text.split("\n### Kjøpere")[0]
    emails = []
    for chunk in re.split(r"\n(?=### [IRS]\d)", text)[1:]:
        head, _, body = chunk.partition("\n")
        eid, send = head[4:].split(" · ", 1)
        body = re.split(r"\n---\s*(?:\n|$)|\n## ", body)[0]
        subject = re.search(r"^\*\*Emne:\*\* (.+)$", body, re.M)[1]
        pre = re.search(r"^\*\*Forhåndstekst:\*\* (.+)$", body, re.M)[1]
        rest = body.split(pre, 1)[1]
        paras = [p.strip() for p in re.split(r"\n\s*\n", rest) if p.strip()]
        blocks, notes = blocks_for(paras, eid)
        flow = FLOWS[eid[0]]
        blocks.insert(0, ("banner", f"{IMG}/{flow[2]}", flow[3]))
        emails.append({"id": eid, "slug": eid.lower(), "send": send, "flow": eid[0], "audience": flow[1],
                       "subject": subject, "preheader": pre, "blocks": blocks, "notes": notes})
    return emails


# ---------- rendering ----------
def render_block(block, n):
    kind = block[0]
    if kind == "banner":
        return (f'<p style="margin:0 0 26px;"><img src="{block[1]}" width="552" alt="{html.escape(block[2])}" '
                f'style="display:block;width:100%;max-width:552px;height:auto;border:0;border-radius:14px;"></p>')
    if kind == "btn":  # one <a>, all styles inline; if Kajabi drops the fill it is still a readable navy outline button
        return (f'<p style="margin:20px 0 32px;text-align:center;">'
                f'<a href="{block[2]}" target="_blank" style="display:block;max-width:440px;margin:0 auto;background-color:#e2c983;'
                f'border:2px solid {NAVY};border-bottom-width:5px;border-radius:14px;padding:18px 24px;font-family:{SANS};font-size:20px;'
                f'font-weight:bold;line-height:1.3;text-align:center;color:{NAVY};text-decoration:none;">{inv.inline(block[1])}&nbsp;&rarr;</a></p>')
    return _render_block(block, n)


_render_block, inv.render_block = inv.render_block, render_block
FOOTER = f'<p style="margin:18px 0 0;font-family:{SANS};font-size:13px;line-height:1.5;color:{SLATE};">Det lille pusterommet · Maren Kvalvaag-Toven</p>'
NB = lambda t: re.sub(r"(?<=\d) (?=\d{3}\b)|(?<=\d) (?=kr\b)|(?<=\d) (?=×)|(?<=×) (?=\d)", "&nbsp;", t)


def render_preview(e):
    page = inv.render_email(e, e["id"])
    page = page.replace(f'style="color:{NAVY};font-weight:bold;"', f'style="color:{NAVY};font-weight:bold;text-decoration:underline;"')
    page = FILL.sub(lambda m: f"{MARK}{m[0]}</mark>", page)
    if e["flow"] in OPTOUT:
        stop = (f'<p style="margin:18px auto 0;max-width:520px;font-family:{SANS};font-size:14px;line-height:1.6;color:{SLATE};">'
                f'Vil du ikke ha flere e-poster om dette? <a href="{url("STOPP", e["id"])}" target="_blank" style="color:{NAVY};text-decoration:underline;">Klikk her</a>, '
                f'så stopper de.</p>\n')
        assert page.count(FOOTER) == 1
        page = page.replace(FOOTER, stop + FOOTER)
    page = re.sub(r"(?<![-\w])background:", "background-color:", page)
    return re.sub(r">([^<]+)<", lambda m: ">" + NB(m[1]) + "<", page)


def snippet_of(page):
    s = page.split("<!-- START -->", 1)[1].split("<!-- END -->", 1)[0].strip()
    if s.startswith('<div style="display:none;'):
        s = s.split("</div>", 1)[1].lstrip()
    s = s.replace(MARK, "").replace("</mark>", "")
    return s.replace("[Fornavn]", "{{ first_name }}") + "\n"


def check(emails, previews, snippets):
    for e in emails:
        i, snip = e["id"], snippets[e["id"]]
        assert sum(b[0] == "btn" for b in e["blocks"]) == 1, f"{i}: exactly one button"
        assert "display:none" not in snip and "Hei {{ first_name }}," in snip, f"{i}: snippet"
        assert not re.search(r"[—–]", html.unescape(re.sub(r"<[^>]+>", "", snip))), f"{i}: long dash"
        assert "zoom" not in snip.lower(), f"{i}: platform name"
        for page in (snip, previews[i]):
            assert not re.search(r"(?<![-\w])background:", page), f"{i}: background shorthand"
            assert "bgcolor" not in page.split("<!-- START -->")[-1], f"{i}: bgcolor"
        if e["flow"] in "IR":
            assert not re.search(r"\d kr\b|\d&nbsp;kr\b", snip), f"{i}: price before the live"


def render_index(emails):
    css = re.search(r"<style>.*?</style>", inv.render_index([{"send": "", "subject": "", "preheader": "", "blocks": [("p", "x")]}],
                                                          {"send": "", "exclude": [], "on_register": ""}), re.S)[0]
    css = css.replace("</style>", ".flow{font:600 1.6rem/1.2 'Cormorant Garamond',Georgia,serif;color:#274472;margin:40px 0 6px}"
                      ".flow small{font:600 .85rem Inter,sans-serif;color:#74602f;margin-left:6px}.note{background:#fff7d1;border-radius:8px;padding:6px 10px;font-size:.9rem}"
                      "table.plan{width:100%;border-collapse:collapse;font-size:.9rem}table.plan td{border-bottom:1px solid #EDE7DB;padding:6px 8px;vertical-align:top}</style>")
    rows, body = [], []
    for e in emails:
        rows.append(f'<tr><td><a href="#{e["slug"]}">{e["id"]}</a></td><td>{html.escape(e["send"])}</td><td>{html.escape(e["subject"])}</td></tr>')
    for letter, (title, aud, _, _) in FLOWS.items():
        grp = [e for e in emails if e["flow"] == letter]
        body.append(f'<h2 class="flow">{title}<small>{len(grp)} e-poster · {html.escape(aud)}</small></h2>')
        for e in grp:
            v = hashlib.sha1(render_preview(e).encode()).hexdigest()[:8]
            notes = "".join(f'<p class="note">{html.escape(n)}</p>' for n in e["notes"])
            body.append(f"""<article class="card" id="{e['slug']}">
  <div class="meta"><span class="num">{e['id']}</span><span class="when">{html.escape(e['send'])}</span></div>
  <dl><dt>Emne</dt><dd class="subj">{html.escape(e['subject'])}</dd><dt>Forhåndstekst</dt><dd>{html.escape(e['preheader'])}</dd></dl>{notes}
  <div class="frame"><iframe src="email-{e['slug']}.html?v={v}" title="E-post {e['id']}" loading="lazy" onload="fit(this)"></iframe></div>
  <a class="open" href="email-{e['slug']}.html?v={v}" target="_blank" rel="noopener">Åpne e-posten i egen fane</a>
</article>""")
    return f"""<!doctype html><html lang="no"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>Lunsjpause med Maren · e-poster</title>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;1,500&family=Inter:wght@400;600&display=swap" rel="stylesheet">
{css}</head><body><main class="wrap">
<p class="eyebrow"><a href="../index.html">Det lille pusterommet · Runde 2</a> · til godkjenning</p>
<h1>Lunsjpause med Maren: {len(emails)} e-poster</h1>
<p class="lead">Alle tider er norsk tid. Hver e-post har én knapp. Invitasjonene og salgs-e-postene har en avmeldingslinje nederst. <mark>Gult</mark> fyller teamet inn før utsending. Kajabi-utgaven (uten skjult forhåndstekst) ligger i <a href="kajabi/index.html">kajabi/</a>.</p>
<section class="box"><h2>Utsendelsesplan</h2><table class="plan">{''.join(rows)}</table></section>
<div class="toolbar nav" role="toolbar" aria-label="Visning"><span class="sp"></span>
<button type="button" id="b-desk" aria-pressed="true" onclick="view(false)">Desktop</button><button type="button" id="b-mob" aria-pressed="false" onclick="view(true)">Mobil</button></div>
{''.join(body)}
</main>
<script>
function fit(f){{try{{f.style.height=(f.contentDocument.documentElement.scrollHeight+4)+'px'}}catch(e){{}}}}
function view(m){{document.body.classList.toggle('mobile',m);document.getElementById('b-mob').setAttribute('aria-pressed',m);document.getElementById('b-desk').setAttribute('aria-pressed',!m);setTimeout(function(){{document.querySelectorAll('iframe').forEach(fit)}},300)}}
window.addEventListener('resize',function(){{document.querySelectorAll('iframe').forEach(fit)}});
</script></body></html>
"""


def paste_page(emails):
    esc = lambda s: html.escape(s, quote=True)
    cards = []
    for k, e in enumerate(emails, 1):
        snip = (HERE / "kajabi" / f"email-{e['slug']}.html").read_text(encoding="utf-8")
        cards.append(f'''<section><h2>{k}. {e["id"]} <span>{esc(e["send"])} · {esc(e["audience"])}</span></h2>
<label>Emne (subject)</label><div class="row"><input readonly value="{esc(e["subject"])}"><button data-c>Kopier</button></div>
<label>Forhåndstekst (preview text)</label><div class="row"><input readonly value="{esc(e["preheader"])}"><button data-c>Kopier</button></div>
<label>HTML (lim inn i en Custom code / HTML-blokk)</label><div class="row"><textarea readonly>{esc(snip)}</textarea><button data-c>Kopier</button></div>
<details><summary>Forhåndsvis</summary><iframe src="../email-{e["slug"]}.html" loading="lazy"></iframe></details></section>''')
    return '''<!doctype html><html lang="no"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Lim inn i Kajabi · Lunsjpause med Maren</title><style>
body{margin:0;background:#FAF9F6;color:#1f2a3d;font:15px/1.5 Inter,system-ui,sans-serif}main{max-width:860px;margin:0 auto;padding:32px 16px 80px}
h1{font-size:1.5rem;margin:0 0 8px}.note{background:#fff;border-left:3px solid #AB9461;padding:10px 14px;margin:0 0 24px}
section{background:#fff;border:1px solid #EDE7DB;border-radius:16px;padding:18px;margin:0 0 16px}h2{font-size:1.1rem;margin:0 0 10px}h2 span{font-weight:400;color:#5d6a82;font-size:.9rem}
label{display:block;font-size:.8rem;font-weight:600;color:#5d6a82;margin:10px 0 4px}.row{display:flex;gap:8px}input,textarea{flex:1;font:13px/1.4 ui-monospace,Menlo,monospace;padding:8px;border:1px solid #d6cfc2;border-radius:8px}
textarea{height:90px}button{min-height:44px;padding:0 16px;border:0;border-radius:999px;background:#274472;color:#fff;font-weight:600;cursor:pointer}iframe{width:100%;height:900px;border:1px solid #EDE7DB;border-radius:12px;margin-top:8px}
</style></head><body><main><h1>Lim inn i Kajabi · Lunsjpause med Maren</h1>
<p class="note">Rekkefølge = utsendelsesrekkefølge. Lim emne og forhåndstekst inn i Kajabis egne felt, og HTML-en i én Custom code-blokk. Sjekk knappen i Kajabis forhåndsvisning før du planlegger.</p>
''' + "\n".join(cards) + '''
<script>document.querySelectorAll('[data-c]').forEach(function(b){b.onclick=function(){var f=b.previousElementSibling;f.select();navigator.clipboard.writeText(f.value);b.textContent='Kopiert';setTimeout(function(){b.textContent='Kopier'},1500)}})</script>
</main></body></html>
'''


ICS_TEXT = "\r\n".join(["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Det lille pusterommet//Lunsjpause//NO", "BEGIN:VEVENT",
                        "UID:lunsjpause-2026-12-08@detlillepusterommet.no", "DTSTAMP:20261202T000000Z", "DTSTART:20261208T110000Z",
                        "DTEND:20261208T114500Z", "SUMMARY:Lunsjpause med Maren",
                        "DESCRIPTION:Lenken til lunsjpausen ligger i e-posten fra Maren.", "END:VEVENT", "END:VCALENDAR", ""])


def main():
    emails = parse()
    previews = {e["id"]: render_preview(e) for e in emails}
    snippets = {e["id"]: snippet_of(previews[e["id"]]) for e in emails}
    check(emails, previews, snippets)
    (HERE / "kajabi").mkdir(exist_ok=True)
    for e in emails:
        (HERE / f"email-{e['slug']}.html").write_text(previews[e["id"]], encoding="utf-8")
        (HERE / "kajabi" / f"email-{e['slug']}.html").write_text(snippets[e["id"]], encoding="utf-8")
    (HERE / "index.html").write_text(render_index(emails), encoding="utf-8")
    (HERE / "kajabi" / "index.html").write_text(paste_page(emails), encoding="utf-8")
    (HERE / "lunsjpause-med-maren.ics").write_text(ICS_TEXT, encoding="utf-8")
    print(f"built {len(emails)} emails: " + ", ".join(f"{l}={sum(e['flow'] == l for e in emails)}" for l in FLOWS) + "; self-checks passed")
    for k, v in LINKS.items():
        if not v:
            used = [e["id"] for e in emails if f"[{k}]" in html.unescape(snippets[e["id"]])]
            print(f"MISSING link {k}: used in {', '.join(used)}")
    for e in emails:
        for m in FILL.findall(html.unescape(snippets[e["id"]])):
            print(f"  team fills in {e['id']}: [{m}]")


if __name__ == "__main__":
    main()
