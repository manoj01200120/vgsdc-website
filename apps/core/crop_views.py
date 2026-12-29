"""The address behind the crop editor. Wagtail's admin URLs already require a staff sign-in."""

import json

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods
from wagtail.images import get_image_model
from wagtail.images.permissions import permission_policy
from wagtail.log_actions import log

from .image_crops import SCALE, automatic_area
from .models import ImageCrop
from .placements import PLACEMENTS

SMALLEST = 0.02  # Of the picture's width or height.


@never_cache
@require_http_methods(["GET", "POST"])
def image_crops(request, image_id):
    image = get_object_or_404(get_image_model(), pk=image_id)
    # The same rule as Wagtail's own "Edit image" screen.
    if not permission_policy.user_has_permission_for_instance(request.user, "change", image):
        raise PermissionDenied
    try:
        picture = image.get_rendition("max-1600x1600")
    except OSError:
        return JsonResponse({"error": "The image file is missing."}, status=404)
    if request.method == "POST":
        return save_crop(request, image, picture)

    # Phone photographs may be stored sideways. The rendition is upright, so use its direction.
    size = image.width, image.height
    if (size[0] > size[1]) != (picture.width > picture.height):
        size = size[::-1]
    saved = {c.placement: c for c in image.crops.all() if c.fits(image)}
    return JsonResponse(
        {
            "title": image.title,
            "url": picture.url,
            "width": size[0],
            "height": size[1],
            "scale": SCALE,
            "placements": [
                {
                    "key": key,
                    "label": str(placement.label),
                    "shapes": placement.shapes,
                    "circle": placement.circle,
                    "recommended": (placement.box or placement.widths[-1:])[0],
                    "automatic": {
                        shape: automatic_area(image, placement, size, shape)
                        for shape in placement.shapes or [""]
                    },
                    "saved": saved[key].as_dict() if key in saved else None,
                }
                for key, placement in PLACEMENTS.items()
            ],
        }
    )


def save_crop(request, image, picture):
    """Store one crop, or remove it when "area" is null."""
    try:
        data = json.loads(request.body)
        placement = PLACEMENTS[data["placement"]]
        area = data["area"]
        if area is None:
            with transaction.atomic():
                image.crops.filter(placement=placement.key).delete()
                log(instance=image, action="wagtail.edit")
            return JsonResponse({"saved": None})
        shape = data.get("shape", "")
        if shape not in (placement.shapes or ("",)):
            raise ValueError
        left, top, width, height = (int(value) for value in area)
        if left < 0 or top < 0 or min(width, height) < SCALE * SMALLEST:
            raise ValueError
        # Rounding in the browser may overshoot an edge by a hair, but no more than that.
        if left + width > SCALE + 50 or top + height > SCALE + 50:
            raise ValueError
        width, height = min(width, SCALE - left), min(height, SCALE - top)
        if placement.shapes:
            ratio = (width * picture.width) / (height * picture.height)
            if abs(ratio / placement.ratio(shape) - 1) > 0.02:
                raise ValueError
    except (ValueError, KeyError, TypeError, OverflowError):
        return JsonResponse({"error": "This crop is not valid. Please try again."}, status=400)

    with transaction.atomic():
        crop, _created = ImageCrop.objects.update_or_create(
            image=image,
            placement=placement.key,
            defaults={
                "shape": shape,
                "left": left,
                "top": top,
                "width": width,
                "height": height,
                "file_hash": image.get_file_hash(),
            },
        )
        log(instance=image, action="wagtail.edit")
    return JsonResponse({"saved": crop.as_dict()})
