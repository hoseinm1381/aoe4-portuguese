"""Build Portuguese UI icons from the original infographic PNGs with Pillow."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets/infographic/icons"
DEST = ROOT / "mod/Portuguese/assets/ui/icons"
UNIT_AGES = {
    "ordenanca": (1, 2, 3, 4),
    "frontier-rider": (2, 3, 4),
    "monteiro": (2, 3, 4),
    "knight-of-christ": (3, 4),
    "espingardeiro": (3, 4),
    "organ-gun": (3, 4),
    "war-nau": (3,),
}
OTHER = {
    "building": (
        "feitoria", "alcobaca-monastery", "aveiro-saltworks", "batalha-monastery",
        "guimaraes-armory", "palmela-castle", "portas-da-cruz-foundry", "sintra-palace",
    ),
    "technology": (
        "aljubarrota-marksmen", "feitoria-trade-routes", "light-cavalry-charter",
        "montante", "nau-broadsides", "ordenanca-drill", "royal-charters",
    ),
    "ability": ("anchored-broadside", "bell-of-the-feitoria", "vow-of-the-order"),
}


def draw_age(canvas, age):
    # Each of the four rounded bars is 10 x 6 pixels at game resolution.
    mask = Image.new("L", (80, 48))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 79, 47), radius=24, fill=255)
    mask = mask.resize((10, 6), Image.Resampling.LANCZOS)
    gold = Image.new("RGBA", (10, 6))
    for y, color in enumerate(("#ffefd7", "#fce7c7", "#f7d7a6", "#e2b991", "#d7ae86", "#d7ae86")):
        gold.paste(color, (0, y, 10, y + 1))
    bars = Image.new("RGBA", canvas.size)
    for i in range(4):
        bar = gold if i < age else Image.new("RGBA", mask.size, (35, 35, 35, 101))
        bars.paste(bar, (45 + i * 12, 5), mask)
    shadow = Image.new("L", canvas.size)
    ImageDraw.Draw(shadow).rounded_rectangle((45, 7, 90, 12), 3, fill=245)
    canvas.paste((0, 0, 0, 255), (0, 0, *canvas.size), shadow.filter(ImageFilter.GaussianBlur(1.5)))
    canvas.alpha_composite(bars)


def draw_frame(canvas):
    """Age-up buildings and the Wonder share a gold inset frame in UIArt."""
    shadow = Image.new("L", canvas.size)
    ImageDraw.Draw(shadow).rectangle((4, 4, 95, 95), outline=210, width=5)
    canvas.paste((0, 0, 0, 255), (0, 0, *canvas.size), shadow.filter(ImageFilter.GaussianBlur(1.7)))
    draw = ImageDraw.Draw(canvas)
    for y in range(3, 93):
        t = (y - 3) / 89
        color = (round(255 - 40 * t), round(241 - 75 * t), round(210 - 117 * t))
        draw.line((3, y, 4, y), fill=color)
        draw.line((91, y, 92, y), fill=color)
    for y, color in ((3, "#f3dbb2"), (4, "#e3bd97"), (91, "#ebc371"), (92, "#d7a65d")):
        draw.line((3, y, 92, y), fill=color)


def build(category, slug, ages=(None,)):
    with Image.open(SOURCE / f"{slug}.png") as src:
        image = src.convert("RGBA")
    # Ignore negligible alpha noise in the margins when fitting the artwork.
    bounds = image.getchannel("A").point(lambda a: 255 if a >= 16 else 0).getbbox()
    if bounds is None:
        raise ValueError(f"Empty artwork for {slug}")
    unit = category == "unit"
    # Match the visible artwork inside native 96px textures, excluding the shadow.
    box = {"unit": (76, 70), "technology": (78, 78)}.get(category, (74, 74))
    icon = ImageOps.contain(image.crop(bounds), box, Image.Resampling.LANCZOS)
    x = (96 - icon.width) // 2
    y = (96 - icon.height) // 2 + (2 if unit else 0)
    artwork = Image.new("RGBA", (96, 96))
    if category == "building" and slug != "feitoria":
        draw_frame(artwork)
    shadow = Image.new("RGBA", artwork.size)
    mask = Image.new("L", artwork.size)
    mask.paste(icon.getchannel("A"), (x + 1, y + 2))
    shadow.putalpha(mask.filter(ImageFilter.GaussianBlur(1.5)))
    artwork.alpha_composite(shadow)
    artwork.alpha_composite(icon, (x, y))
    folder = DEST / category
    folder.mkdir(parents=True, exist_ok=True)
    for age in ages:
        canvas = artwork.copy()
        suffix = ""
        if age is not None:
            draw_age(canvas, age)
            suffix = f"_{age}"
        path = folder / f"pt_{slug.replace('-', '_')}{suffix}.png"
        canvas.save(path)
        with Image.open(path) as check:
            if check.mode != "RGBA" or check.size != canvas.size or check.tobytes() != canvas.tobytes():
                raise ValueError(f"Failed PNG round trip for {path}")
        yield path


def main():
    paths = [path for slug, ages in UNIT_AGES.items() for path in build("unit", slug, ages)]
    for category, slugs in OTHER.items():
        for slug in slugs:
            paths.extend(build(category, slug))
    if len(set(paths)) != 35:
        raise ValueError("Expected 35 distinct icon paths")
    print(f"Verified {len(paths)} Portuguese icons under {DEST}")


if __name__ == "__main__":
    main()
