#!/usr/bin/env python3
"""Значки fsWDTT из логотипа FS VPN (fs/logo.png, 512×512, квадрат с красной рамкой).

    python3 fs/make_icons.py      # нужен Pillow с WebP

ic_launcher          — логотип целиком (старые лаунчеры, квадрат);
ic_launcher_round    — середина логотипа (без рамки) в круге на чёрном;
ic_launcher_foreground — середина логотипа для адаптивного значка (108dp, фон чёрный в XML),
                       лаунчер сам режет круг/сквиркл — рамка бы обрезалась, поэтому без неё.
"""
from pathlib import Path

from PIL import Image, ImageDraw

FS = Path(__file__).resolve().parent
OUT = FS / "icon"
OUT.mkdir(exist_ok=True)

logo = Image.open(FS / "logo.png").convert("RGBA")
W = logo.width
inner = logo.crop((int(W * 0.085), int(W * 0.085), int(W * 0.915), int(W * 0.915)))  # внутри красной рамки

DENS = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}


def on_black(img: Image.Image, size: int, art: float) -> Image.Image:
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 255))
    a = round(size * art)
    canvas.alpha_composite(img.resize((a, a), Image.LANCZOS), ((size - a) // 2, (size - a) // 2))
    return canvas


for d, k in DENS.items():
    s48, s108 = round(48 * k), round(108 * k)
    logo.resize((s48, s48), Image.LANCZOS).save(OUT / f"ic_launcher-{d}.webp", "WEBP", lossless=True)

    round_img = on_black(inner, s48, 1.0)
    mask = Image.new("L", (s48, s48), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, s48 - 1, s48 - 1), fill=255)
    out = Image.new("RGBA", (s48, s48), (0, 0, 0, 0))
    out.paste(round_img, (0, 0), mask)
    out.save(OUT / f"ic_launcher_round-{d}.webp", "WEBP", lossless=True)

    # видимая часть адаптивного значка ~72dp из 108 — рисунок на 74dp
    on_black(inner, s108, 74 / 108).save(OUT / f"ic_launcher_foreground-{d}.webp", "WEBP", lossless=True)

print("icons ->", OUT)
