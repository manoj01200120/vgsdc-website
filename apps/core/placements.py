"""Every place on the website that shows an uploaded image, with the shape it has there.

The crop editor offers these shapes and the templates ask for them by name, so what an
editor sees and what a visitor gets come from the same definition. When a template gives
an image a new shape, change it here as well.
"""

from dataclasses import dataclass

from django.utils.translation import gettext_lazy as _


@dataclass(frozen=True)
class Placement:
    key: str
    label: str
    shapes: tuple = ()  # Allowed "width:height" shapes, the first being the default. Empty: any.
    widths: tuple = (640, 1280)  # Sizes offered to browsers.
    circle: bool = False
    box: tuple = ()  # Largest size, for images that are fitted rather than filled.

    def ratio(self, shape=""):
        if not self.shapes:
            return None
        width, height = (shape or self.shapes[0]).split(":")
        return int(width) / int(height)

    def size(self, width, shape=""):
        return width, round(width / self.ratio(shape))


def _directory(key, card, detail):
    return [
        Placement(f"{key}-card", card, ("3:2",), (420, 840)),
        Placement(f"{key}-detail", detail, ("16:9",), (640, 1280)),
    ]


PLACEMENTS = {
    placement.key: placement
    for placement in [
        Placement("doctor", _("Doctor profile"), ("1:1",), (420, 720), circle=True),
        Placement("hero", _("Homepage, top of the page"), ("16:9",), (800, 1600)),
        Placement("welcome", _("Homepage, welcome section"), ("1:1",), (440, 880), circle=True),
        Placement("facility", _("Hospital facilities"), ("4:3",), (480, 960)),
        Placement("banner", _("Homepage banner"), ("4:3",), (440, 880)),
        Placement("gallery", _("Gallery"), ("4:3", "1:1"), (440, 880)),
        *_directory("speciality", _("Speciality card"), _("Speciality page")),
        *_directory("service", _("Service card"), _("Service page")),
        *_directory("procedure", _("Procedure card"), _("Procedure page")),
        *_directory("equipment", _("Equipment card"), _("Equipment page")),
        Placement("case-card", _("Clinical case in the list"), ("3:2",), (520,)),
        Placement("case-cover", _("Clinical case cover"), ("21:9",), (640, 1280)),
        Placement("case-image", _("Clinical case image"), (), (900,)),
        Placement("text-image", _("Image in a text page"), (), (640, 1280)),
        Placement("video-cover", _("Video cover"), ("16:9",), (600, 1200)),
        Placement("share", _("Social media preview"), ("1200:630",), (1200,)),
        Placement("logo", _("Logo"), box=(440, 112)),
        Placement("logo-dark", _("Logo on dark"), box=(440, 112)),
        Placement("favicon", _("Browser icon"), ("1:1",), (192,)),
    ]
}
