#!/usr/bin/env python3
"""Generate Topt Studio PNG/WebP/ICO icons from the approved transparent master."""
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
    def webp(image, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        image.save(path, "WEBP", lossless=True, quality=100, method=6, exact=True)
    images = {n: render(n) for n in (16,32,48,96,150,180,192,512,1024)}
    for n in (16,32,48,96):
        png(images[n], FAVICONS / f"favicon-{n}x{n}.png")
        webp(images[n], FAVICONS / f"favicon-{n}x{n}.webp")
    for n in (192,512):
        png(images[n], FAVICONS / f"icon-{n}x{n}.png")
        webp(images[n], FAVICONS / f"icon-{n}x{n}.webp")
    png(images[150], FAVICONS / "mstile-150x150.png")
    png(images[150], FAVICONS / "mstile-150x150-transparent.png")
    png(images[180], FAVICONS / "apple-touch-icon-transparent-180x180.png")
    tile = Image.new("RGBA", (180,180), (8,14,27,255))
    tile.alpha_composite(render(156), (12,12))
    tile_rgb = tile.convert("RGB")
    tile_rgb.save(FAVICONS / "apple-touch-icon.png", "PNG", optimize=True)
    tile_rgb.save(FAVICONS / "apple-touch-icon-180x180-dark-tile.png", "PNG", optimize=True)
    png(images[512], BRANDING / "toptstudio-logo-transparent.png")
    png(images[1024], BRANDING / "toptstudio-logo-transparent-1024.png")
    images[48].save(ROOT / "favicon.ico", "ICO", sizes=[(16,16),(32,32),(48,48)])
if __name__ == "__main__":
    main()
