"""Build Portuguese UI icons from the original infographic PNGs with Pillow."""

from math import cos, sin, tau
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


def landmark_lod(icon):
    """Build the small command-card version from broad light and shadow bands.

    Keep the source silhouette at full resolution. At the 48px HUD size,
    individual bricks, fine roof lines and stippling compete with the doors.
    Use a lower-frequency lighting map with five warm tones inside that mask.
    """
    w, h = icon.size
    block = (max(1, w // 2), max(1, h // 2))
    light = icon.convert("RGBa").resize(block, Image.Resampling.BOX)
    light = light.convert("RGBA").convert("L").filter(ImageFilter.GaussianBlur(0.59))
    light = light.resize(icon.size, Image.Resampling.BILINEAR).filter(ImageFilter.MedianFilter(3))
    shades = ("#54321e", "#936138", "#c38b4e", "#e7b874", "#ffe4a6")
    ramp = Image.new("RGB", (256, 1))
    for i, tone in enumerate(shades):
        left, right = (0, 91, 128, 155, 181, 256)[i:i+2]
        ramp.paste(tone, (left, 0, right, 1))
    result = Image.merge("RGB", tuple(light.point(list(channel.tobytes()))
                                      for channel in ramp.split()))
    result.putalpha(icon.getchannel("A"))
    return result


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
    if category == "building" and slug not in ("feitoria", "batalha-monastery"):
        icon = landmark_lod(icon)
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
            if slug != "war-nau":
                draw_age(canvas, age)
            suffix = f"_{age}"
        path = folder / f"pt_{slug.replace('-', '_')}{suffix}.png"
        canvas.save(path)
        with Image.open(path) as check:
            if check.mode != "RGBA" or check.size != canvas.size or check.tobytes() != canvas.tobytes():
                raise ValueError(f"Failed PNG round trip for {path}")
        yield path


AURAS = ("guard", "marks")


def emblem_icon(unit, age=None):
    """Draw original gold emblems. Only equipment upgrades carry tier marks."""
    scale = 5
    layer = Image.new("RGBA", (96 * scale, 96 * scale))
    draw = ImageDraw.Draw(layer)
    ink, bronze, amber, gold, light, gleam = (
        "#382014", "#90532c", "#c5894a", "#eab971", "#ffdda0", "#fff3cf")

    def coords(points):
        return [(round(x * scale), round(y * scale)) for x, y in points]

    def line(color, width, *points):
        draw.line(coords(points), color, round(width * scale), joint="curve")

    def shape(color, *points, edge=True):
        draw.polygon(coords(points), color)
        if edge:
            line(ink, 1.6, *points, points[0])

    def oval(color, x, y, w, h, border=ink, width=1.6):
        draw.ellipse(coords([(x-w, y-h), (x+w, y+h)]), color, border, round(width*scale))

    def stud(x, y, r=3):
        oval(gold, x, y, r, r, ink, 1.1)
        oval(gleam, x-.25*r, y-.3*r, r*.4, r*.35, None)

    def cross(x, y):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            shape(ink, (x, y), (x+dx*8-dy*4, y+dy*8+dx*4),
                  (x+dx*8+dy*4, y+dy*8-dx*4), edge=False)
            line(light, 1.3, (x, y), (x+dx*6, y+dy*6))

    # Tier indicator is independent of the emblem, just like the age bars.
    if age is not None:
        shape(gold, (3, 17), (13, 4), (23, 17))
        shape(gleam, (5, 16), (13, 6), (19, 13), (13, 10), edge=False)
    if unit == "guard":
        # A heater shield with the five Portuguese quinas.
        shape(bronze, (9, 15), (48, 6), (87, 15), (84, 49), (77, 65),
              (66, 78), (48, 90), (30, 78), (19, 65), (12, 49))
        shape(gold, (10, 14), (48, 6), (86, 14), (82, 48), (75, 64),
              (64, 76), (48, 86), (32, 76), (21, 64), (14, 48))
        line(gleam, 3, (15, 16), (48, 9), (81, 16))
        shape(ink, (18, 21), (48, 14), (78, 21), (75, 46), (68, 60),
              (59, 70), (48, 77), (37, 70), (28, 60), (21, 46))
        shape(light, (21, 23), (48, 17), (75, 23), (72, 46), (63, 62),
              (48, 74), (33, 62), (24, 46), edge=False)
        shape(amber, (48, 17), (75, 23), (72, 46), (63, 62), (48, 74), edge=False)
        for x, y in ((48, 27), (32, 42), (48, 42), (64, 42), (48, 57)):
            shape(ink, (x-6, y-6), (x+6, y-6), (x+5, y+3), (x, y+8), (x-5, y+3), edge=False)
    elif unit == "marks":
        # Two parallel arrows. Wide fletching stays visible at card size.
        for dx, dy in ((-11, -11), (11, 11)):
            def arrow(color, *points):
                shape(color, *((x+dx, y+dy) for x, y in points))
            arrow(gold, (18, 63), (40, 41), (55, 56), (33, 78), (18, 78))
            arrow(bronze, (18, 78), (47, 49), (55, 56), (33, 78))
            line(ink, 11, (20+dx, 76+dy), (62+dx, 34+dy))
            line(gold, 7, (20+dx, 76+dy), (62+dx, 34+dy))
            line(gleam, 2, (19+dx, 75+dy), (61+dx, 33+dy))
            arrow(amber, (42, 33), (78, 18), (63, 54), (59, 37))
            arrow(gleam, (42, 33), (78, 18), (59, 37))
    elif unit == "frontier-rider":
        # Leather strap, fluted stirrup and a broad footplate.
        shape(bronze, (36, 18), (60, 18), (59, 38), (37, 38))
        line(gold, 3, (40, 19), (41, 36))
        line(amber, 2, (56, 19), (55, 36))
        oval(gold, 48, 36, 16, 8)
        oval(ink, 48, 36, 11, 3)
        for side in (-1, 1):
            curve = [(48 + side*x, y) for x, y in ((9, 39), (21, 47), (28, 59), (30, 78))]
            line(ink, 13, *curve)
            line(amber, 9.5, *curve)
            line(light, 4, *((x-2, y) for x, y in curve))
            stud(48+side*24, 53)
        shape(gold, (12, 73), (84, 73), (78, 84), (18, 84))
        line(gleam, 2, (15, 75), (81, 75))
        for x in range(24, 75, 8):
            line(bronze, 2.6, (x, 78), (x-2, 82))
        if age == 4:
            shape(light, (34, 36), (48, 29), (62, 36), (59, 52), (48, 61), (37, 52))
            cross(48, 44)
        else:
            stud(48, 25, 4)
    elif unit == "monteiro":
        # The hunter's curved horn, suspended from a braided cord.
        cord = [(20, 54), (20, 36), (29, 24), (43, 21), (58, 27), (70, 46)]
        for color, width in ((ink, 7), (gold, 4), (light, 1)):
            line(color, width, *cord)
        shape(amber, (11, 43), (18, 41), (28, 59), (40, 63), (50, 57),
              (59, 37), (84, 62), (68, 75), (53, 82), (34, 80), (21, 70), (14, 54))
        shape(light, (17, 44), (27, 60), (40, 65), (52, 59), (60, 41),
              (69, 51), (55, 67), (39, 70), (25, 64), edge=False)
        line(bronze, 3, (25, 70), (37, 77), (53, 78), (68, 70))
        shape(gold, (53, 32), (61, 26), (89, 57), (84, 65))
        line(gleam, 3, (58, 31), (85, 60))
        shape(light, (8, 41), (19, 36), (22, 43), (11, 48))
        for x, y in ((24, 57), (51, 61)):
            line(ink, 7, (x, y), (x-5 if x==24 else x+10, y+11))
            line(gold, 4, (x, y), (x-5 if x==24 else x+10, y+11))
        if age == 4:
            oval(gold, 39, 46, 12, 12)
            cross(39, 46)
            stud(39, 69, 5)
    elif unit == "knight-of-christ":
        # Visored helm with an Order cross and layered neck plates.
        shape(amber, (26, 52), (21, 39), (27, 27), (41, 19), (57, 19),
              (71, 27), (74, 40), (68, 65), (73, 78), (43, 85), (14, 74), (26, 64))
        shape(light, (24, 39), (29, 28), (43, 21), (57, 21), (64, 25),
              (48, 27), (39, 42), edge=False)
        shape(gold, (21, 36), (54, 41), (79, 35), (77, 42), (55, 49), (22, 43))
        shape(ink, (36, 44), (55, 48), (77, 42), (75, 49), (54, 56), (39, 52))
        shape(gold, (32, 45), (54, 54), (79, 48), (69, 69), (52, 76), (33, 65))
        shape(light, (34, 47), (53, 55), (51, 73), (35, 64), edge=False)
        cross(43, 60)
        for x in (58, 63, 68):
            line(ink, 2, (x, 57), (x-2, 66))
        stud(29, 43, 5)
        line(light, 2, (20, 74), (42, 81), (70, 74))
    elif unit == "espingardeiro":
        # Slashed beret with a sweeping feather and a jeweled clasp.
        shape(gold, (13, 62), (11, 51), (23, 43), (42, 41), (64, 46), (82, 57),
              (84, 68), (73, 77), (49, 72), (24, 72))
        for x in (18, 33, 48, 63):
            shape(bronze, (x, 61), (x+1, 51), (x+8, 47 if x<48 else 54),
                  (x+5, 56), (x+8, 66), edge=False)
            line(gleam, 2, (x+8, 52), (x+7, 57), (x+11, 65))
        shape(amber, (21, 63), (53, 65), (77, 72), (71, 83), (45, 77), (20, 75))
        line(light, 2, (23, 66), (52, 68), (73, 74))
        shape(light, (39, 62), (41, 42), (49, 30), (51, 37), (55, 25),
              (70, 18), (87, 19), (77, 27), (73, 36), (62, 40), (69, 41), (58, 49))
        line(bronze, 2, (38, 63), (58, 36), (79, 22))
        oval(gold, 37, 63, 10, 10)
        cross(37, 63)
    elif unit == "organ-gun":
        # Brass-bound spoke wheel.
        oval(None, 51, 54, 34, 34, ink, 11)
        oval(None, 51, 54, 32, 32, bronze, 7)
        for i in range(10):
            dx, dy = cos(i*tau/10), sin(i*tau/10)
            end = (47+27*dx, 50+27*dy)
            line(ink, 8, (47, 50), end)
            line(gold, 5, (47, 50), end)
            line(gleam, 1.3, (46, 49), (end[0]-1, end[1]-1))
        oval(None, 47, 50, 34, 34, ink, 11)
        oval(None, 47, 50, 32, 32, gold, 7)
        oval(None, 47, 50, 31, 31, gleam, 1.4)
        for i in range(10):
            stud(47+28*cos(i*tau/10), 50+28*sin(i*tau/10), 2.4)
        oval(amber, 47, 50, 12, 12)
        stud(45, 48, 8)
    else:
        raise ValueError(unit)
    emblem = layer.resize((96, 96), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", emblem.size)
    shadow = Image.new("L", emblem.size)
    shadow.paste(emblem.getchannel("A"), (1, 2))
    canvas.putalpha(shadow.filter(ImageFilter.GaussianBlur(1.5)))
    canvas.alpha_composite(emblem)
    if age is not None:
        draw_age(canvas, age)
    return canvas


def banner():
    # The historic five-shield artwork supplied for the original poster.
    # Preserve its aspect ratio in the native secondary-flag texture size.
    source = SOURCE.parent / 'review' / 'portuguese-mod-banner.png'
    target = DEST / 'pt_five_shields.png'
    target.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        fitted = ImageOps.fit(image.convert('RGBA'), (220,124), Image.Resampling.LANCZOS)
        fitted.save(target)


def main():
    banner()
    paths = [path for slug, ages in UNIT_AGES.items() for path in build("unit", slug, ages)]
    for category, slugs in OTHER.items():
        for slug in slugs:
            paths.extend(build(category, slug))
    for slug, ages in UNIT_AGES.items():
        if slug == "ordenanca":
            continue
        for age in ages[1:]:
            path = DEST / "technology" / f"pt_upgrade_{slug.replace('-', '_')}_{age}.png"
            emblem_icon(slug, age).save(path)
            paths.append(path)
    for aura in AURAS:
        path = DEST / "ability" / f"pt_aura_{aura}.png"
        emblem_icon(aura).save(path)
        paths.append(path)
    if len(set(paths)) != 44:
        raise ValueError("Expected 44 distinct icon paths")
    print(f"Verified {len(paths)} Portuguese icons under {DEST}")


if __name__ == "__main__":
    main()
