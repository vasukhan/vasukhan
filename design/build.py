"""Draws the header and the section titles for the profile page.

pip install playwright pillow && playwright install chromium
python design/build.py
"""
from pathlib import Path
from io import BytesIO
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets"

NAME = "Vasu Khan"
LINE = "Physics, University of Miami"

# title, flower in design/flowers, height of the flower
TITLES = [
    ("Background", "white-rose", 54),
    ("University research", "striped-tulip", 62),
    ("Independent software", "gold", 50),
    ("Projects", "red", 56),
    ("Where this is going", "lilies", 62),
    ("Contact", "pale-bloom", 58),
]
INK = {"dark": "#fbf1e2", "light": "#23151a"}

# every title image is this wide, so they all shrink together on a phone
WIDTH, HEIGHT = 390, 64

CSS = f"""
@font-face{{font-family:Display;src:url({(HERE/'LibreCaslonDisplay.woff2').as_uri()})}}
@font-face{{font-family:Italic;src:url({(HERE/'LibreCaslonText-Italic.woff2').as_uri()})}}
*{{margin:0;box-sizing:border-box}} body{{background:transparent}}
.title{{width:{WIDTH}px;height:{HEIGHT}px;display:flex;align-items:center;gap:14px;font:38px/1.15 Display;white-space:nowrap}}
.title img{{display:block}}
.head{{position:relative;overflow:hidden;background:#0b0c16 url({(HERE/'painting.jpg').as_uri()}) no-repeat}}
.head:before{{content:"";position:absolute;inset:0}}
.name{{position:absolute;font-family:Display;line-height:1;color:#fbf1e2;letter-spacing:-.01em;text-shadow:0 1px 22px rgba(6,8,16,.75);white-space:nowrap}}
.line{{position:absolute;font-family:Italic;line-height:1.2;color:#f3dfc9;text-shadow:0 1px 12px rgba(6,8,16,.95);white-space:nowrap}}
.wide{{width:846px;height:434px;background-size:cover;background-position:center}}
.wide:before{{background:radial-gradient(ellipse 66% 62% at 17% 92%,rgba(8,9,17,.90) 0,rgba(8,9,17,.70) 45%,rgba(8,9,17,0) 100%)}}
.wide .name{{left:30px;bottom:62px;font-size:104px}} .wide .line{{left:35px;bottom:27px;font-size:21px}}
.phone{{width:360px;height:340px;background-size:auto 128%;background-position:43% 34%}}
.phone:before{{background:linear-gradient(to top,rgba(8,9,17,.93) 0,rgba(8,9,17,.74) 30%,rgba(8,9,17,0) 62%)}}
.phone .name{{left:20px;bottom:50px;font-size:76px}} .phone .line{{left:23px;bottom:22px;font-size:18px}}
"""


def main():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()

        def shot(body, selector, scale):
            page = browser.new_context(viewport={"width": 900, "height": 500}, device_scale_factor=scale).new_page()
            tmp = HERE / "_tmp.html"
            tmp.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{body}", encoding="utf-8")
            page.goto(tmp.as_uri())
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(150)
            data = page.locator(selector).screenshot(omit_background=True)
            over = page.evaluate("s=>{const e=document.querySelector(s);return e.scrollWidth-e.clientWidth}", selector)
            if over > 0:
                print("  too wide by", over, "px")
            page.close()
            tmp.unlink()
            return Image.open(BytesIO(data))

        for kind, scale in (("wide", 2), ("phone", 3)):
            body = f'<div class="head {kind}"><div class="name">{NAME}</div><div class="line">{LINE}</div></div>'
            name = "header.jpg" if kind == "wide" else "header-phone.jpg"
            shot(body, ".head", scale).convert("RGB").save(OUT / name, quality=88, progressive=True)
            print(name)

        for title, flower, h in TITLES:
            for mode, ink in INK.items():
                src = (HERE / "flowers" / f"{flower}.png").as_uri()
                body = f'<div class="title" style="color:{ink}"><span>{title}</span><img src="{src}" height="{h}"></div>'
                name = f"title-{title.lower().replace(' ', '-')}-{mode}.png"
                shot(body, ".title", 3).save(OUT / name)
                print(name)
        browser.close()


if __name__ == "__main__":
    main()
