#!/usr/bin/env python3
"""Generate Topt Studio assets from the original approved logo, with no recoloring."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import base64
import math

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets/branding/toptstudio-logo-source-original-1024.png"
FAVICONS = ROOT / "favicons"
BRANDING = ROOT / "assets/branding"

# The original source artwork's visible alpha bounds are x=56..968, y=213..811.
# Cropping only removes transparent canvas pixels. A 56px transparent inset is
# then added uniformly on all four sides. No artwork pixels are recolored,
# retouched, reshaped, or stretched.
EXPECTED_BBOX = (56, 213, 968, 811)
PADDING = 56
LOGO_WIDTHS = (96, 256, 512, 1024)
FAVICON_WIDTHS = (16, 32, 48, 96, 256)
SQUARE_ICON_SIZES = (150, 180, 192, 256, 512)


def save_png(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "PNG", optimize=True, compress_level=9)


def save_webp(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "WEBP", lossless=True, quality=100, method=6, exact=True)


def resize_width(image, width):
    height = round(image.height * width / image.width)
    return image.resize((width, height), Image.Resampling.LANCZOS)


def square_icon(mark, size, background=None):
    """Square, proportion-preserving app/browser icon; never applies a circle mask."""
    # Keep the complete artwork visible with 9% horizontal safety space.
    target_w = round(size * 0.82)
    target_h = round(mark.height * target_w / mark.width)
    rendered = mark.resize((target_w, target_h), Image.Resampling.LANCZOS)
    if background is None:
        canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    else:
        canvas = Image.new("RGBA", (size, size), background)
    canvas.alpha_composite(rendered, ((size-target_w)//2, (size-target_h)//2))
    return canvas


def profile_circle_safe(mark):
    """Separate square avatar; mark's four corners stay inside an implied circle."""
    size = 512
    safe_radius = 232
    scale = (2 * safe_radius) / math.hypot(mark.width, mark.height)
    w = round(mark.width * scale)
    h = round(mark.height * scale)
    rendered = mark.resize((w, h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(rendered, ((size-w)//2, (size-h)//2))
    return canvas


def main():
    with Image.open(SOURCE) as src:
        original = src.convert("RGBA")
    if original.size != (1024, 1024):
        raise ValueError(f"Expected 1024x1024 source, got {original.size}")
    bbox = original.getchannel("A").getbbox()
    if bbox != EXPECTED_BBOX:
        raise ValueError(f"Original artwork bounds changed: expected {EXPECTED_BBOX}, got {bbox}")

    mark = original.crop(bbox)
    if mark.size != (912, 598):
        raise ValueError(f"Unexpected visible artwork size: {mark.size}")

    # Exact transparent uniform-padding master: 912x598 artwork + 56px on
    # every side = 1024x710. Artwork pixels are copied unchanged.
    master = Image.new("RGBA", (mark.width + 2*PADDING, mark.height + 2*PADDING), (0,0,0,0))
    master.alpha_composite(mark, (PADDING, PADDING))
    if master.size != (1024, 710):
        raise ValueError(f"Unexpected padded master size: {master.size}")
    master_1024 = BRANDING / "toptstudio-logo-transparent-1024.png"
    save_png(master, master_1024)
    save_webp(master, BRANDING / "toptstudio-logo-transparent-1024.webp")

    # Website/logo exports all preserve the same aspect ratio and equal inset.
    for width in LOGO_WIDTHS:
        rendered = resize_width(master, width)
        height = rendered.height
        save_png(rendered, BRANDING / f"toptstudio-logo-transparent-{width}.png")
        save_webp(rendered, BRANDING / f"toptstudio-logo-transparent-{width}.webp")
    logo_512 = resize_width(master, 512)
    save_png(logo_512, BRANDING / "toptstudio-logo-transparent.png")
    save_webp(logo_512, BRANDING / "toptstudio-logo-transparent.webp")

    # Profile-only circle-safe avatar. No circular mask is drawn.
    save_png(profile_circle_safe(mark), BRANDING / "toptstudio-profile-picture-512.png")

    # Rectangular favicon PNG/WebP variants: same four-side uniform inset.
    for width in FAVICON_WIDTHS:
        rendered = resize_width(master, width)
        height = rendered.height
        save_png(rendered, FAVICONS / f"favicon-{width}x{height}.png")
        save_webp(rendered, FAVICONS / f"favicon-{width}x{height}.webp")

    # The scalable favicon uses the rectangular viewBox so the original mark
    # and equal four-side transparent spacing remain unchanged.
    svg_data = base64.b64encode(logo_512.tobytes() if False else b"").decode("ascii")
    import io
    buffer = io.BytesIO()
    logo_512.save(buffer, format="PNG", optimize=True, compress_level=9)
    svg_data = base64.b64encode(buffer.getvalue()).decode("ascii")
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="512" height="{logo_512.height}" viewBox="0 0 512 {logo_512.height}" role="img" aria-labelledby="title">
  <title id="title">Topt Studio</title>
  <image x="0" y="0" width="512" height="{logo_512.height}" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{svg_data}"/>
</svg>
'''
    (ROOT / "favicon.svg").write_text(svg, encoding="utf-8")

    # Square-format browser/PWA/device icons stay square and proportionally
    # centered. They are not circle-cropped. These are platform-specific
    # square canvases, distinct from the rectangular website logo exports.
    for size in SQUARE_ICON_SIZES:
        icon = square_icon(mark, size)
        save_png(icon, FAVICONS / f"icon-{size}x{size}.png")
        save_webp(icon, FAVICONS / f"icon-{size}x{size}.webp")

    for size in (16, 32, 48, 96, 256):
        icon = square_icon(mark, size)
        save_png(icon, FAVICONS / f"favicon-square-{size}x{size}.png")
        save_webp(icon, FAVICONS / f"favicon-square-{size}x{size}.webp")

    # Apple touch and Windows tiles: square, non-circular platform artwork.
    apple = square_icon(mark, 180, (8, 14, 27, 255))
    save_png(apple.convert("RGB"), FAVICONS / "apple-touch-icon.png")
    save_webp(apple, FAVICONS / "apple-touch-icon.webp")
    save_png(square_icon(mark, 180), FAVICONS / "apple-touch-icon-transparent-180x180.png")
    save_webp(square_icon(mark, 180), FAVICONS / "apple-touch-icon-transparent-180x180.webp")
    save_png(apple.convert("RGB"), FAVICONS / "apple-touch-icon-180x180-dark-tile.png")

    tile = square_icon(mark, 150, (8, 14, 27, 255))
    save_png(tile.convert("RGB"), FAVICONS / "mstile-150x150.png")
    save_webp(tile, FAVICONS / "mstile-150x150.webp")
    transparent_tile = square_icon(mark, 150)
    save_png(transparent_tile, FAVICONS / "mstile-150x150-transparent.png")
    save_webp(transparent_tile, FAVICONS / "mstile-150x150-transparent.webp")

    # Multi-resolution ICO fallback; square canvas is required by ICO format.
    square_icon(mark, 48).save(ROOT / "favicon.ico", "ICO", sizes=[(16,16), (32,32), (48,48)])

    # Social preview uses the same original art, with a dark branded backdrop.
    canvas = Image.new("RGBA", (1200, 630), (8, 14, 27, 255))
    glow = Image.new("RGBA", canvas.size, (0,0,0,0))
    draw = ImageDraw.Draw(glow)
    draw.ellipse((170, -30, 850, 650), fill=(0,125,255,42))
    draw.ellipse((420, 0, 1100, 680), fill=(130,40,245,38))
    glow = glow.filter(ImageFilter.GaussianBlur(95))
    canvas = Image.alpha_composite(canvas, glow)
    social_mark = resize_width(master, 590)
    if social_mark.height > 570:
        social_mark = social_mark.resize((round(social_mark.width*570/social_mark.height),570),Image.Resampling.LANCZOS)
    canvas.alpha_composite(social_mark, ((1200-social_mark.width)//2, (630-social_mark.height)//2))
    save_png(canvas, BRANDING / "toptstudio-social-1200x630.png")
    save_webp(canvas, BRANDING / "toptstudio-social-1200x630.webp")


if __name__ == "__main__":
    main()
