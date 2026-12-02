"""Header images (600 × 280, saved at 2x) for the round 2 emails, same look as round 1 plus a string of lights.

Run: python3 make-banners.py   (needs Google Chrome)
Writes PNGs to ./img/ next to this script.
The sale emails use round 1's «salg» banner, copied to ./img/salg.png.
"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mb", Path.home() / "maren-project/emails/black-week-2026/make_banners.py")
mb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mb)
mb.OUT = HERE / "img"

LIGHTS = ("<svg xmlns='http://www.w3.org/2000/svg' width='240' height='34' viewBox='0 0 240 34'>"
          "<path d='M0 6 Q60 30 120 6 T240 6' fill='none' stroke='#d8c79c' stroke-opacity='.55' stroke-width='1'/>"
          + "".join(f"<circle cx='{x}' cy='{y}' r='3.2' fill='{c}'/>" for x, y, c in
                    [(30, 15, '#f3d98b'), (60, 18, '#c9575f'), (90, 15, '#f3d98b'), (150, 15, '#f3d98b'), (180, 18, '#c9575f'), (210, 15, '#f3d98b')])
          + "</svg>")
# The SVG data URL contains single quotes, so the lights go in the stylesheet, not in a style attribute.
mb.CSS += f".lights{{position:absolute;left:0;right:0;top:0;height:34px;background:{mb.svg_url(LIGHTS)} repeat-x 0 0/240px 34px}}"
lights = "<div class='lights'></div>"

BANNERS = {
    "lunsjpause": ("Gratis · tirsdag 8. desember kl. 12.00", "Lunsjpause <em>med Maren</em>", "maren-portrett.jpg"),
    "pameldt": ("Du er påmeldt", "Vi ses tirsdag <em>kl. 12.00</em>", "maren-stol.jpg"),
}

if __name__ == "__main__":
    mb.OUT.mkdir(parents=True, exist_ok=True)
    for name, (eb, h1, img) in BANNERS.items():
        mb.shoot(name, f"{lights}<div class='sprig' style='left:330px;top:-10px;transform:rotate(-4deg)'></div>"
                       f"<div class='txt'><p class='eb'>{eb}</p><h1>{h1}</h1></div><div class='ph'><img src='{mb.photo(img)}' alt=''></div>")
