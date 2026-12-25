#!/usr/bin/env python3
"""Build the complete Topt Studio responsive image and icon package."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets/branding/toptstudio-approved-master-256.webp"
FAVICONS = ROOT / "favicons"
BRANDING = ROOT / "assets/branding"
VERSIONED = (16, 32, 48, 96, 150, 180, 192, 256, 512, 1024)


def save_png(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "PNG", optimize=True, compress_level=9)


def save_webp(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "WEBP", lossless=True, quality=100, method=6, exact=True)


def render(master, size):
    return master.resize((size, size), Image.Resampling.LANCZOS)


def main():
    with Image.open(SOURCE) as source:
        master = source.convert("RGBA")
    if master.size != (256, 256) or master.getchannel("A").getextrema()[0] != 0:
        raise ValueError("Approved source must be 256x256 with a transparent background")

    images = {size: render(master, size) for size in VERSIONED}

    # Browser favicons: keep PNG fallbacks and lossless WebP copies.
    for size in (16, 32, 48, 96, 256):
        save_png(images[size], FAVICONS / f"favicon-{size}x{size}.png")
        save_webp(images[size], FAVICONS / f"favicon-{size}x{size}.webp")

    # Installable web-app icons in common square sizes.
    for size in (192, 256, 512):
        save_png(images[size], FAVICONS / f"icon-{size}x{size}.png")
        save_webp(images[size], FAVICONS / f"icon-{size}x{size}.webp")

    # Keep the transparent tile art and a dark-background tile alternative.
    save_png(images[150], FAVICONS / "mstile-150x150-transparent.png")
    save_webp(images[150], FAVICONS / "mstile-150x150-transparent.webp")
    dark_tile = Image.new("RGBA", (150, 150), (8, 14, 27, 255))
    dark_tile.alpha_composite(render(master, 126), (12, 12))
    save_png(dark_tile.convert("RGB"), FAVICONS / "mstile-150x150.png")
    save_webp(dark_tile, FAVICONS / "mstile-150x150.webp")

    # Apple touch icon: dark opaque version plus transparent artwork.
    save_png(images[180], FAVICONS / "apple-touch-icon-transparent-180x180.png")
    save_webp(images[180], FAVICONS / "apple-touch-icon-transparent-180x180.webp")
    apple_tile = Image.new("RGBA", (180, 180), (8, 14, 27, 255))
    apple_tile.alpha_composite(render(master, 156), (12, 12))
    save_png(apple_tile.convert("RGB"), FAVICONS / "apple-touch-icon.png")
    save_webp(apple_tile, FAVICONS / "apple-touch-icon.webp")
    save_png(apple_tile.convert("RGB"), FAVICONS / "apple-touch-icon-180x180-dark-tile.png")

    # Multi-resolution legacy fallback.
    images[48].save(ROOT / "favicon.ico", "ICO", sizes=[(16, 16), (32, 32), (48, 48)])

    # Transparent brand masters for web, high-density screens and social assets.
    for size in (96, 256, 512, 1024):
        save_png(images[size], BRANDING / f"toptstudio-logo-transparent-{size}.png")
        save_webp(images[size], BRANDING / f"toptstudio-logo-transparent-{size}.webp")
    save_png(images[512], BRANDING / "toptstudio-logo-transparent.png")
    save_webp(images[512], BRANDING / "toptstudio-logo-transparent.webp")

    # 1200x630 Open Graph/Twitter preview with a dark studio-color backdrop.
    canvas = Image.new("RGB", (1200, 630), (8, 14, 27))
    glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(glow)
    draw.ellipse((180, 20, 900, 740), fill=(0, 125, 255, 42))
    draw.ellipse((490, 60, 1190, 760), fill=(130, 40, 245, 38))
    glow = glow.filter(ImageFilter.GaussianBlur(95))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), glow)
    social_mark = render(master, 440)
    canvas.alpha_composite(social_mark, ((1200 - 440) // 2, (630 - 440) // 2))
    social_rgba = canvas.convert("RGBA")
    save_png(social_rgba, BRANDING / "toptstudio-social-1200x630.png")
    save_webp(social_rgba, BRANDING / "toptstudio-social-1200x630.webp")


if __name__ == "__main__":
    main()
