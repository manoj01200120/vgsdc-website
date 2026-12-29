"""Draws labelled placeholder pictures, so no stock photographs are needed."""

import io

from django.core.files.images import ImageFile
from PIL import Image as Pillow
from PIL import ImageDraw, ImageFilter, ImageFont
from wagtail.images import get_image_model

PREFIX = "Sample: "
OUTER, INNER, INK = (244, 249, 255), (63, 134, 222), (11, 37, 80)


def _mix(first, second, amount):
    return tuple(round(a + (b - a) * amount) for a, b in zip(first, second, strict=True))


def _rings(size, centre, radius, count, tone):
    canvas = Pillow.new("RGB", size, _mix(OUTER, INNER, 0.12 + tone * 0.2))
    for index in range(count):
        share = index / max(count - 1, 1)
        r = radius * (1 - index / count)
        box = [centre[0] - r, centre[1] - r, centre[0] + r, centre[1] + r]
        # The shadow is soft, so it can be drawn at a quarter of the size.
        shadow = Pillow.new("L", (size[0] // 4, size[1] // 4), 0)
        offset = radius * 0.035
        ImageDraw.Draw(shadow).ellipse([(v + offset) / 4 for v in box], fill=95)
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius * 0.035 / 4)).resize(size)
        canvas.paste(INK, mask=shadow)
        disc = Pillow.new("L", size, 0)
        ImageDraw.Draw(disc).ellipse(box, fill=255)
        canvas.paste(_mix(OUTER, INNER, min(1, tone * 0.3 + share * 0.85)), mask=disc)
    return canvas


def _label(canvas, text, centred=False):
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=canvas.width // 42)
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    pad = canvas.width // 70
    # High enough to survive cropping to wide and round frames.
    x, y = pad * 2, round(canvas.height * 0.85)
    if centred:
        x, y = (canvas.width - right) // 2, round(canvas.height * 0.8)
    draw.rounded_rectangle(
        [x - pad, y - pad, x + right - left + pad, y + bottom - top + pad * 1.6],
        radius=pad,
        fill="white",
    )
    draw.text((x, y - top), text, font=font, fill=INK)


def placeholder(title, position=(0.7, 0.45), rings=7, tone=0.2, centred=False):
    size = (1500, 1000)
    centre = (size[0] * position[0], size[1] * position[1])
    canvas = _rings(size, centre, 900, rings, tone)
    _label(canvas, f"Sample image: {title}", centred)
    return _save(title, canvas)


def portrait(title, tone=0.2):
    size = (1000, 1000)
    canvas = _rings(size, (500, 440), 720, 5, tone)
    draw = ImageDraw.Draw(canvas)
    figure = _mix(INNER, INK, 0.45 + tone * 0.3)
    draw.ellipse([210, 640, 790, 1300], fill=figure)
    draw.ellipse([365, 270, 635, 580], fill=_mix(OUTER, INNER, 0.3), outline="white", width=8)
    return _save(title, canvas)


def _save(title, canvas):
    model = get_image_model()
    name = PREFIX + title
    existing = model.objects.filter(title=name).first()
    if existing:
        return existing
    output = io.BytesIO()
    canvas.save(output, "JPEG", quality=88)
    output.seek(0)
    slug = "".join(char if char.isalnum() else "-" for char in title.lower())
    return model.objects.create(
        title=name,
        description=f"Sample placeholder: {title}",
        file=ImageFile(output, name=f"sample-{slug}.jpg"),
    )
