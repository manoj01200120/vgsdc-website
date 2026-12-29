"""Manual crops: how they are cut, looked up, and offered in the CMS.

A crop is stored separately for each image and placement, in 100,000ths of the picture's
width and height. The uploaded file is never changed: Wagtail makes a rendition from it.
"""

from django.utils.functional import cached_property
from wagtail.images.blocks import ImageChooserBlock
from wagtail.images.image_operations import TransformOperation
from wagtail.images.models import Filter
from wagtail.images.rect import Rect
from wagtail.images.shortcuts import get_renditions_or_not_found
from wagtail.images.widgets import AdminImageChooser

from .placements import PLACEMENTS

SCALE = 100_000


class AreaOperation(TransformOperation):
    """area-LEFT-TOP-WIDTH-HEIGHT-MAXWxMAXH: cut exactly this area, then fit it in the size."""

    def construct(self, left, top, width, height, size):
        self.area = [int(value) for value in (left, top, width, height)]
        self.box = [int(value) for value in size.split("x")]
        if min(self.area) < 0 or min(self.area[2:]) < 1 or len(self.box) != 2 or min(self.box) < 1:
            raise ValueError("Invalid crop area")

    def run(self, transform, image):
        full_width, full_height = transform.size
        left, top, width, height = self.area
        width = max(1, min(full_width, round(width * full_width / SCALE)))
        height = max(1, min(full_height, round(height * full_height / SCALE)))
        left = min(full_width - width, round(left * full_width / SCALE))
        top = min(full_height - height, round(top * full_height / SCALE))
        # Never enlarge: that would only add blur.
        scale = min(self.box[0] / width, self.box[1] / height, 1)
        size = max(1, round(width * scale)), max(1, round(height * scale))
        return transform.crop(Rect(left, top, left + width, top + height)).resize(size)


# --- Used by the templates ------------------------------------------------


def saved_crop(image, placement, request=None):
    """The crop for this image and placement, or None for Wagtail's automatic crop."""
    from .models import ImageCrop

    if request is None:
        crop = ImageCrop.objects.filter(image=image, placement=placement).first()
    else:
        # One small query for the whole page, however many images it has.
        if not hasattr(request, "_image_crops"):
            request._image_crops = {(c.image_id, c.placement): c for c in ImageCrop.objects.all()}
        crop = request._image_crops.get((image.pk, placement))
    return crop if crop and crop.fits(image) else None


def filter_spec(placement, crop, width=None, box=None):
    """Wagtail filter for one size of an image in a placement."""
    box = box or placement.box
    if box:
        size = box
    elif placement.shapes:
        size = placement.size(width, crop.shape if crop else "")
    else:
        size = (width, 10 * width)
    if crop:
        area = f"{crop.left}-{crop.top}-{crop.width}-{crop.height}"
        return f"area-{area}-{size[0]}x{size[1]}"
    if box:
        return f"max-{box[0]}x{box[1]}"
    return f"fill-{size[0]}x{size[1]}" if placement.shapes else f"width-{width}"


def renditions(image, key, formats, request=None, widths=None, box=None):
    """{format: [renditions, smallest first]} for an image in a placement."""
    placement = PLACEMENTS[key]
    crop = saved_crop(image, key, request)
    sizes = [None] if box or placement.box else widths or placement.widths
    specs = {
        kind: [f"{filter_spec(placement, crop, width, box)}|format-{kind}" for width in sizes]
        for kind in formats
    }
    made = get_renditions_or_not_found(image, [spec for group in specs.values() for spec in group])
    return {kind: [made[spec] for spec in group] for kind, group in specs.items()}


# --- Used by the crop editor ----------------------------------------------


def automatic_area(image, placement, upright_size, shape=""):
    """What visitors see without a manual crop, so the editor can start from it."""
    if not placement.shapes:
        return [0, 0, SCALE, SCALE]
    width, height = placement.size(max(placement.widths), shape)
    rect = Filter(spec=f"fill-{width}x{height}").get_transform(image, upright_size).get_rect()
    full_width, full_height = upright_size
    return [
        round(rect.left / full_width * SCALE),
        round(rect.top / full_height * SCALE),
        round(rect.width / full_width * SCALE),
        round(rect.height / full_height * SCALE),
    ]


class CropImageChooser(AdminImageChooser):
    """Wagtail's image chooser with a button that opens the crop editor."""

    template_name = "core/admin/crop_image_chooser.html"

    def __init__(self, *placements, **kwargs):
        super().__init__(**kwargs)
        self.placements = placements

    def get_context(self, name, value_data, attrs):
        context = super().get_context(name, value_data, attrs)
        context["placements"] = " ".join(self.placements)
        return context

    @property
    def media(self):
        return super().media + CropEditorMedia().media


class CropEditorMedia:
    @property
    def media(self):
        from django.forms import Media

        return Media(
            js=["vendor/cropper.min.js", "js/image-crop.js"],
            css={"all": ["vendor/cropper.min.css", "css/image-crop.css"]},
        )


class CropImageBlock(ImageChooserBlock):
    """An image in a StreamField that can be cropped for the given placements."""

    def __init__(self, *args, placements=(), **kwargs):
        self.placements = placements
        super().__init__(*args, **kwargs)

    @cached_property
    def widget(self):
        return CropImageChooser(*self.placements)

    def deconstruct(self):
        # The stored value is an ordinary image, so migrations need not know about cropping.
        _path, args, kwargs = super().deconstruct()
        kwargs = {key: value for key, value in kwargs.items() if key != "placements"}
        return "wagtail.images.blocks.ImageChooserBlock", args, kwargs
