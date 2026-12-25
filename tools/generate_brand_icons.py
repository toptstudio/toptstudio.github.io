#!/usr/bin/env python3
"""Generate all Topt Studio favicons from one SVG master.

Install: python -m pip install pillow cairosvg
Run:     python tools/generate_brand_icons.py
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
    """Render the vector directly at each target size for crisp small icons."""
    raw = cairosvg.svg2png(url=str(MASTER), output_width=size, output_height=size)
    return Image.open(BytesIO(raw)).convert("RGBA")


def save_png(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Palette PNG keeps gradients compact while preserving transparency.
    indexed = image.convert("RGBA").quantize(
        colors=256,
        method=Image.Quantize.FASTOCTREE,
        dither=Image.Dither.NONE,
    )
    indexed.save(path, format="PNG", optimize=True)


def save_webp(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="WEBP", quality=92, method=6, exact=True)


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

    # iOS home-screen artwork uses an opaque tile for reliable display.
    apple_size = 180
    tile = Image.new("RGBA", (apple_size, apple_size), (9, 17, 32, 255))
    mark = render(apple_size - 32)
    tile.alpha_composite(mark, ((apple_size - mark.width) // 2, (apple_size - mark.height) // 2))
    tile.convert("RGB").save(FAVICONS / "apple-touch-icon.png", format="PNG", optimize=True)

    images[48].save(ROOT / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])


if __name__ == "__main__":
    main()
