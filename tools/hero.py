"""Rebuild docs/hero.gif, the animated tour at the top of the README, from the built demo.

  python build.py && python tools/hero.py      # needs playwright with chromium, and Pillow
"""
import asyncio
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOTS = [("caso", "formacion", "1 · El caso: el plan, los datos del mercado y dónde se compite"),
         ("vigilar", "formacion", "2 · Vigilar: licitaciones abiertas, por CPV y por afinidad"),
         ("leer", "limpieza", "3 · Leer el pliego: cada requisito con su frase y su página"),
         ("socios", "formacion", "★ Socios: quién tiene la solvencia que te falta, y con qué contratos"),
         ("oferta", "limpieza", "★ Precio: con 14 subrogados, el coste supera el presupuesto en 170.000 €"),
         ("obligaciones", "formacion", "★ Ejecución: obligaciones, evidencias y penalidades en riesgo"),
         ("gasto", "formacion", "★ Gasto: cada euro contra su partida antes de justificarlo"),
         ("cruzada", "formacion", "★ Idea extra: la formación que piden las licitaciones de otros sectores")]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


async def capture() -> list[Path]:
    out = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1280, "height": 860})
        await pg.goto((ROOT / "docs/index.html").as_uri())
        for i, (tab, seg, _) in enumerate(SHOTS):
            await pg.select_option("#segSel", seg)
            await pg.click(f'#nav button[data-t="{tab}"]')
            await pg.evaluate("window.scrollTo(0,0)")
            await pg.wait_for_timeout(200)
            path = Path(f"/tmp/hero-{i}.png")
            await pg.screenshot(path=str(path))
            out.append(path)
        await b.close()
    return out


def main() -> None:
    font = ImageFont.truetype(FONT, 24)
    frames = []
    for path, (_, _, cap) in zip(asyncio.run(capture()), SHOTS, strict=True):
        im = Image.open(path).convert("RGB")
        w, h = im.size
        star = cap.startswith("★")
        canvas = Image.new("RGB", (w, h + 60), (24, 34, 58))
        canvas.paste(im, (0, 0))
        d = ImageDraw.Draw(canvas)
        d.rectangle([0, h, w, h + 60], fill=(242, 193, 78) if star else (24, 34, 58))
        d.text((28, h + 16), cap, font=font, fill=(24, 34, 58) if star else (255, 255, 255))
        frames.append(canvas.resize((960, int((h + 60) * 960 / w)), Image.LANCZOS).convert("P", palette=Image.ADAPTIVE, colors=128))
    frames[0].save(ROOT / "docs/hero.gif", save_all=True, append_images=frames[1:],
                   duration=[4000] + [2800] * (len(frames) - 1), loop=0, optimize=True)
    frames[0].convert("RGB").save(ROOT / "docs/hero.png")


if __name__ == "__main__":
    main()
