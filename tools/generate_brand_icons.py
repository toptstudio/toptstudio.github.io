#!/usr/bin/env python3
"""Build Topt Studio PNG, WebP and ICO assets from the approved transparent master.

The single source is assets/branding/toptstudio-approved-master-512.webp.
It is a high-quality, alpha-preserving copy of the approved 512px PNG.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets/branding/toptstudio-approved-master-512.webp"
FAVICONS = ROOT / "favicons"
BRANDING = ROOT / "assets/branding"


def load_master() -> Image.Image:
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Approved logo master not found: {SOURCE}")
    with Image.open(SOURCE) as image:
        master = image.convert("RGBA")
    if master.size != (512, 512):
        raise ValueError(f"Expected a 512x512 source, got {master.size}")
    if master.getchannel("A").getextrema()[0] != 0:
        raise ValueError("Master PNG/WebP must retain transparent pixels")
    return master


def render(master: Image.Image, size: int) -> Image.Image:
    return master.resize((size, size), Image.Resampling.LANCZOS)


def save_png(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="PNG", optimize=True, compress_level=9)


def save_webp(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="WEBP", lossless=True, quality=100, method=6, exact=True)


def main() -> None:
    master = load_master()
    sizes = (16, 32, 48, 96, 150, 180, 192, 512, 1024)
    images = {size: render(master, size) for size in sizes}

    for size in (16, 32, 48, 96):
        save_png(images[size], FAVICONS / f"favicon-{size}x{size}.png")
        save_webp(images[size], FAVICONS / f"favicon-{size}x{size}.webp")

    save_png(images[192], FAVICONS / "icon-192x192.png")
    save_webp(images[192], FAVICONS / "icon-192x192.webp")
    save_png(images[512], FAVICONS / "icon-512x512.png")
    save_webp(images[512], FAVICONS / "icon-512x512.webp")

    # Windows tile: keep the mark transparent.
    save_png(images[150], FAVICONS / "mstile-150x150.png")
    save_png(images[150], FAVICONS / "mstile-150x150-transparent.png")

    # Provide both transparent and dark-tile Apple artwork.
    save_png(images[180], FAVICONS / "apple-touch-icon-transparent-180x180.png")
    tile = Image.new("RGBA", (180, 180), (8, 14, 27, 255))
    mark = render(master, 156)
    tile.alpha_composite(mark, ((180 - 156) // 2, (180 - 156) // 2))
    tile_rgb = tile.convert("RGB")
    tile_rgb.save(FAVICONS / "apple-touch-icon.png", format="PNG", optimize=True, compress_level=9)
    tile_rgb.save(FAVICONS / "apple-touch-icon-180x180-dark-tile.png", format="PNG", optimize=True, compress_level=9)

    # Header / social / structured-data logo and the high-resolution master export.
    save_png(images[512], BRANDING / "toptstudio-logo-transparent.png")
    save_png(images[1024], BRANDING / "toptstudio-logo-transparent-1024.png")

    # Multi-size browser ICO; alpha is preserved.
    images[48].save(ROOT / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])


if __name__ == "__main__":
    main()
