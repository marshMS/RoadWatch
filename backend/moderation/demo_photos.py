"""Simple illustrated road scenes used as placeholder report photos."""

from io import BytesIO

from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageEnhance

WIDTH, HEIGHT = 640, 480
HORIZON = 190
SKY = (196, 210, 222)
VERGE = (150, 158, 140)
ROAD = (92, 96, 102)
LANE = (226, 226, 210)


def _road(draw):
    draw.rectangle([0, HORIZON, WIDTH, HEIGHT], fill=VERGE)
    draw.polygon([(260, HORIZON), (380, HORIZON), (WIDTH, HEIGHT), (0, HEIGHT)], fill=ROAD)
    for y in range(HORIZON + 20, HEIGHT, 56):
        width = 2 + (y - HORIZON) // 40
        draw.rectangle([320 - width, y, 320 + width, y + 24], fill=LANE)


def _vehicle(draw, x, y, colour, scale=1.0):
    w, h = int(150 * scale), int(70 * scale)
    draw.rounded_rectangle([x, y, x + w, y + h], radius=int(10 * scale), fill=colour)
    for wheel_x in (x + w // 5, x + 4 * w // 5):
        r = int(16 * scale)
        draw.ellipse([wheel_x - r, y + h - r, wheel_x + r, y + h + r], fill=(30, 30, 30))


def _waterlogging(draw, rng):
    level = rng.randint(330, 380)
    # Water drawn over the vehicle so it looks half submerged
    _vehicle(draw, rng.randint(180, 300), level - 50, (196, 72, 32))
    draw.rectangle([0, level, WIDTH, HEIGHT], fill=(88, 130, 160))
    for _ in range(6):
        x, y = rng.randint(20, 580), rng.randint(level + 20, 460)
        draw.arc([x, y, x + 50, y + 12], 200, 340, fill=(210, 228, 238), width=3)


def _road_digging(draw, rng):
    x = rng.randint(140, 260)
    draw.polygon([(x, 330), (x + 220, 330), (x + 250, 420), (x - 30, 420)], fill=(110, 78, 50))
    for i in range(6):
        colour = (230, 120, 30) if i % 2 == 0 else (245, 245, 245)
        draw.rectangle([x - 40 + i * 50, 300, x + 10 + i * 50, 316], fill=colour)


def _pothole(draw, rng):
    for _ in range(rng.randint(1, 2)):
        x, y = rng.randint(180, 380), rng.randint(330, 400)
        draw.ellipse([x - 8, y - 6, x + 128, y + 54], fill=(120, 124, 128))
        draw.ellipse([x, y, x + 120, y + 48], fill=(48, 52, 56))


def _blocked_road(draw, rng):
    _vehicle(draw, rng.randint(170, 280), rng.randint(270, 300), (214, 120, 40), scale=1.4)


def _broken_drainage(draw, rng):
    x = rng.randint(40, 120)
    draw.rectangle([x, 360, x + 110, 430], fill=(36, 38, 40))
    draw.polygon([(x + 110, 400), (WIDTH, 380), (WIDTH, HEIGHT), (x, HEIGHT)], fill=(104, 118, 96))


def _construction_debris(draw, rng):
    for _ in range(3):
        x = rng.randint(80, 420)
        colour = rng.choice([(196, 160, 110), (170, 82, 60), (150, 150, 150)])
        draw.polygon([(x, 420), (x + 80, 330), (x + 160, 420)], fill=colour)


def _damaged_surface(draw, rng):
    for _ in range(5):
        x, y = rng.randint(120, 480), rng.randint(300, 440)
        draw.line([(x, y), (x + rng.randint(-60, 60), y + rng.randint(10, 40))], fill=(40, 40, 40), width=4)
        draw.rectangle([x, y, x + 50, y + 18], fill=(126, 128, 124))


def _accident_obstruction(draw, rng):
    _vehicle(draw, rng.randint(140, 200), 300, (40, 110, 70), scale=1.2)
    _vehicle(draw, rng.randint(300, 360), 330, (200, 190, 60), scale=0.8)


SCENES = {
    "waterlogging": _waterlogging,
    "road_digging": _road_digging,
    "pothole": _pothole,
    "blocked_road": _blocked_road,
    "broken_drainage": _broken_drainage,
    "construction_debris": _construction_debris,
    "damaged_surface": _damaged_surface,
    "accident_obstruction": _accident_obstruction,
}


def make_photo(category_slug, rng):
    """Return a JPEG ContentFile showing a road scene for the category."""
    image = Image.new("RGB", (WIDTH, HEIGHT), SKY)
    draw = ImageDraw.Draw(image)
    _road(draw)
    SCENES[category_slug](draw, rng)
    # Vary the light so photos from the same spot don't look identical
    image = ImageEnhance.Brightness(image).enhance(rng.uniform(0.75, 1.1))

    buffer = BytesIO()
    image.save(buffer, format="JPEG", quality=82)
    return ContentFile(buffer.getvalue(), name=f"{category_slug}.jpg")
