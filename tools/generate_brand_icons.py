#!/usr/bin/env python3
"""Generate every Topt Studio icon from one SVG master.

Install: python -m pip install pillow cairosvg
Run:     python tools/generate_brand_icons.py

All standard PNG outputs keep full RGBA colour and alpha transparency.
The SVG is rasterised with 4x supersampling to preserve smooth gradients
and clean contours at small favicon sizes.
"""
from pathlib import Path
from io import BytesIO

import cairosvg
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "assets/branding/toptstudio-mark.svg"
FAVICONS = ROOT / "favicons"
BRANDING = ROOT / "assets/branding"


def render(size: int) -> Image.Image:
    """Render from the vector master with supersampling, then downsample."""
    scale = 4
    raw = cairosvg.svg2png(
        url=str(MASTER),
        output_width=size * scale,
        output_height=size * scale,
    )
    with Image.open(BytesIO(raw)) as source:
        return source.convert("RGBA").resize(
            (size, size),
            Image.Resampling.LANCZOS,
        )


def save_png(image: Image.Image, path: Path) -> None:
    """Save a full-colour RGBA PNG; do not quantise away gradient detail."""
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="PNG", optimize=True, compress_level=9)


def save_webp(image: Image.Image, path: Path) -> None:
    """Save lossless WebP, preserving the gradient and transparent pixels."""
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="WEBP", lossless=True, quality=100, method=6, exact=True)


def main() -> None:
    sizes = (16, 32, 48, 96, 150, 180, 192, 512)
    images = {size: render(size) for size in sizes}

    for size in (16, 32, 48, 96):
        save_png(images[size], FAVICONS / f"favicon-{size}x{size}.png")
        save_webp(images[size], FAVICONS / f"favicon-{size}x{size}.webp")

    save_png(images[192], FAVICONS / "icon-192x192.png")
    save_webp(images[192], FAVICONS / "icon-192x192.webp")
    save_png(images[512], FAVICONS / "icon-512x512.png")
    save_webp(images[512], FAVICONS / "icon-512x512.webp")
    save_png(images[150], FAVICONS / "mstile-150x150.png")
    save_png(images[512], BRANDING / "toptstudio-logo-transparent.png")

    # iOS home-screen icons are delivered on a solid studio-dark tile.
    apple_size = 180
    tile = Image.new("RGBA", (apple_size, apple_size), (8, 14, 27, 255))
    mark = render(apple_size - 24)
    tile.alpha_composite(mark, ((apple_size - mark.width) // 2, (apple_size - mark.height) // 2))
    tile.convert("RGB").save(
        FAVICONS / "apple-touch-icon.png",
        format="PNG",
        optimize=True,
        compress_level=9,
    )

    # Root ICO contains native 16px, 32px and 48px sub-images.
    images[48].save(
        ROOT / "favicon.ico",
        format="ICO",
        sizes=[(16, 16), (32, 32), (48, 48)],
    )


if __name__ == "__main__":
    main()
