#!/usr/bin/env python3
"""Generate only the Topt Studio icon assets referenced by the site."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets/branding/toptstudio-approved-master-256.webp"
FAVICONS = ROOT / "favicons"
BRANDING = ROOT / "assets/branding"


def main():
    with Image.open(SOURCE) as source:
        master = source.convert("RGBA")

    if master.size != (256, 256) or master.getchannel("A").getextrema()[0] != 0:
        raise ValueError("Approved master must be 256x256 with transparency")

    def render(size):
        return master.resize((size, size), Image.Resampling.LANCZOS)

    def png(image, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        image.save(path, "PNG", optimize=True, compress_level=9)

    images = {size: render(size) for size in (16, 32, 48, 180, 192, 512)}

    # Browser favicons explicitly referenced by index.html.
    for size in (16, 32, 48):
        png(images[size], FAVICONS / f"favicon-{size}x{size}.png")

    # App icons referenced by site.webmanifest.
    for size in (192, 512):
        png(images[size], FAVICONS / f"icon-{size}x{size}.png")

    # Apple touch icon: opaque background improves home-screen compatibility.
    tile = Image.new("RGBA", (180, 180), (8, 14, 27, 255))
    tile.alpha_composite(render(156), (12, 12))
    tile.convert("RGB").save(FAVICONS / "apple-touch-icon.png", "PNG", optimize=True)

    # Main site/social logo.
    png(images[512], BRANDING / "toptstudio-logo-transparent.png")

    # Multi-resolution Windows/legacy browser fallback.
    images[48].save(ROOT / "favicon.ico", "ICO", sizes=[(16, 16), (32, 32), (48, 48)])


if __name__ == "__main__":
    main()
