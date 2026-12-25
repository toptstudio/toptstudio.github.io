#!/usr/bin/env python3
"""Generate all Topt Studio image sizes from the centered 512px master."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets/branding/toptstudio-approved-centered-master-512.webp"
FAVICONS = ROOT / "favicons"
BRANDING = ROOT / "assets/branding"
SIZES = (16, 32, 48, 96, 150, 180, 192, 256, 512, 1024)

def save_png(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "PNG", optimize=True, compress_level=9)

def save_webp(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "WEBP", lossless=True, quality=100, method=6, exact=True)

def main():
    with Image.open(SOURCE) as source:
        master = source.convert("RGBA")
    if master.size != (512, 512) or master.getchannel("A").getextrema()[0] != 0:
        raise ValueError("Centered master must be 512x512 with transparency")
    images = {size: master.resize((size, size), Image.Resampling.LANCZOS) for size in SIZES}

    # Browser favicon PNG/WebP pairs.
    for size in (16, 32, 48, 96, 256):
        save_png(images[size], FAVICONS / f"favicon-{size}x{size}.png")
        save_webp(images[size], FAVICONS / f"favicon-{size}x{size}.webp")

    # PWA / installable app icons.
    for size in (192, 256, 512):
        save_png(images[size], FAVICONS / f"icon-{size}x{size}.png")
        save_webp(images[size], FAVICONS / f"icon-{size}x{size}.webp")

    # Windows tile formats, with transparent and dark-backed options.
    save_png(images[150], FAVICONS / "mstile-150x150-transparent.png")
    save_webp(images[150], FAVICONS / "mstile-150x150-transparent.webp")
    dark_tile = Image.new("RGBA", (150, 150), (8, 14, 27, 255))
    dark_tile.alpha_composite(images[150], (0, 0))
    save_png(dark_tile.convert("RGB"), FAVICONS / "mstile-150x150.png")
    save_webp(dark_tile, FAVICONS / "mstile-150x150.webp")

    # Apple touch icon: transparent art and dark-backed installation icon.
    save_png(images[180], FAVICONS / "apple-touch-icon-transparent-180x180.png")
    save_webp(images[180], FAVICONS / "apple-touch-icon-transparent-180x180.webp")
    apple_tile = Image.new("RGBA", (180, 180), (8, 14, 27, 255))
    apple_tile.alpha_composite(images[180], (0, 0))
    save_png(apple_tile.convert("RGB"), FAVICONS / "apple-touch-icon.png")
    save_webp(apple_tile, FAVICONS / "apple-touch-icon.webp")
    save_png(apple_tile.convert("RGB"), FAVICONS / "apple-touch-icon-180x180-dark-tile.png")

    # Transparent website / social logo variants.
    for size in (96, 256, 512, 1024):
        save_png(images[size], BRANDING / f"toptstudio-logo-transparent-{size}.png")
        save_webp(images[size], BRANDING / f"toptstudio-logo-transparent-{size}.webp")
    save_png(images[512], BRANDING / "toptstudio-logo-transparent.png")
    save_webp(images[512], BRANDING / "toptstudio-logo-transparent.webp")

    # Wide 1200x630 social preview; centered emblem remains within generous safe area.
    canvas = Image.new("RGBA", (1200, 630), (8, 14, 27, 255))
    glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(glow)
    draw.ellipse((170, -30, 850, 650), fill=(0, 125, 255, 42))
    draw.ellipse((420, 0, 1100, 680), fill=(130, 40, 245, 38))
    glow = glow.filter(ImageFilter.GaussianBlur(95))
    canvas = Image.alpha_composite(canvas, glow)
    social_mark = master.resize((520, 520), Image.Resampling.LANCZOS)
    canvas.alpha_composite(social_mark, ((1200-520)//2, (630-520)//2))
    save_png(canvas, BRANDING / "toptstudio-social-1200x630.png")
    save_webp(canvas, BRANDING / "toptstudio-social-1200x630.webp")

    # Multi-resolution ICO for legacy browser compatibility.
    images[48].save(ROOT / "favicon.ico", "ICO", sizes=[(16,16), (32,32), (48,48)])

if __name__ == "__main__":
    main()
