from django.urls import path
from wagtail import hooks

from .crop_views import image_crops
from .image_crops import AreaOperation


@hooks.register("register_image_operations")
def register_area_operation():
    return [("area", AreaOperation)]


@hooks.register("register_admin_urls")
def register_crop_url():
    return [path("image-crops/<int:image_id>/", image_crops, name="image_crops")]
