import io
import json

from django.core.files.base import ContentFile
from django.test import RequestFactory
from django.urls import reverse
from PIL import Image as Picture
from wagtail.images import get_image_model

from apps.accounts.roles import ADMINISTRATORS, EDITORS, FRONT_DESK
from apps.care.models import DoctorPage, ServicePage
from apps.core.image_crops import SCALE, renditions, saved_crop
from apps.core.models import ImageCrop
from apps.core.placements import PLACEMENTS
from apps.media_library.models import GalleryItem
from apps.pages.models import HomePage

from .base import SiteTestCase

RED, BLUE = (220, 30, 30), (30, 30, 220)


def picture_file(size=(1600, 1200), exif=None):
    """Blue, with the top left quarter red."""
    picture = Picture.new("RGB", size, BLUE)
    picture.paste(RED, (0, 0, size[0] // 2, size[1] // 2))
    output = io.BytesIO()
    picture.save(output, "JPEG", quality=95, **({"exif": exif} if exif else {}))
    return ContentFile(output.getvalue(), name="quarter.jpg")


def make_image(**kwargs):
    return get_image_model().objects.create(title="Quarter", file=picture_file(**kwargs))


class CropTestCase(SiteTestCase):
    def setUp(self):
        super().setUp()
        self.image = make_image()
        self.url = reverse("image_crops", args=[self.image.pk])

    def save(self, placement, area, shape=None, url=None):
        if shape is None:
            shape = (PLACEMENTS[placement].shapes or ("",))[0]
        body = json.dumps({"placement": placement, "area": area, "shape": shape})
        response = self.client.post(url or self.url, body, content_type="application/json")
        self.image.refresh_from_db()
        return response

    def colours(self, rendition):
        with rendition.file.open("rb") as source:
            picture = Picture.open(source).convert("RGB")
            width, height = picture.size
            points = [(0.03, 0.03), (0.97, 0.03), (0.03, 0.97), (0.97, 0.97)]
            found = [picture.getpixel((int(x * width), int(y * height))) for x, y in points]
        return ["red" if r > b else "blue" for r, _g, b in found]


class CropSavingTests(CropTestCase):
    # A square of 600 pixels in the top left corner, which is entirely red.
    CORNER = [0, 0, 37500, 50000]

    def test_saved_area_is_cut_exactly_and_the_original_is_kept(self):
        self.sign_in(ADMINISTRATORS)
        before = self.image.file.read()
        self.assertEqual(self.save("doctor", self.CORNER).status_code, 200)
        made = renditions(self.image, "doctor", ["jpeg"])["jpeg"]
        self.assertEqual([(item.width, item.height) for item in made], [(420, 420), (600, 600)])
        self.assertEqual(self.colours(made[0]), ["red"] * 4)
        # Move it so that the four quarters meet in the middle.
        self.save("doctor", [31250, 25000, 37500, 50000])
        moved = renditions(self.image, "doctor", ["jpeg"])["jpeg"][0]
        self.assertEqual(self.colours(moved), ["red", "blue", "blue", "blue"])
        self.image.refresh_from_db()
        with self.image.file.open("rb") as source:
            self.assertEqual(source.read(), before)

    def test_editor_reads_saves_changes_and_resets(self):
        self.sign_in(ADMINISTRATORS)
        self.save("doctor", self.CORNER)
        self.save("doctor", [10000, 0, 37500, 50000])
        self.assertEqual(ImageCrop.objects.count(), 1)
        doctor = next(p for p in self.client.get(self.url).json()["placements"] if p["key"] == "doctor")
        self.assertEqual(doctor["saved"]["area"], [10000, 0, 37500, 50000])
        self.assertTrue(doctor["circle"])
        self.assertEqual(self.save("doctor", None).json(), {"saved": None})
        self.assertFalse(ImageCrop.objects.exists())

    def test_automatic_area_matches_what_visitors_see(self):
        self.sign_in(ADMINISTRATORS)
        data = self.client.get(self.url).json()
        for placement in data["placements"]:
            for shape, area in placement["automatic"].items():
                self.assertEqual(self.save(placement["key"], area, shape).status_code, 200, placement)

    def test_one_image_has_separate_crops_for_each_place(self):
        self.sign_in(ADMINISTRATORS)
        self.save("doctor", self.CORNER)
        self.save("gallery", [50000, 50000, 50000, 50000], "4:3")
        self.assertEqual(self.colours(renditions(self.image, "doctor", ["jpeg"])["jpeg"][0]), ["red"] * 4)
        self.assertEqual(self.colours(renditions(self.image, "gallery", ["jpeg"])["jpeg"][0]), ["blue"] * 4)
        self.assertIn("fill-420x280", renditions(self.image, "service-card", ["webp"])["webp"][0].filter_spec)

    def test_invalid_crops_are_refused(self):
        self.sign_in(ADMINISTRATORS)
        for placement, area, shape in [
            ("doctor", [0, 0, SCALE, SCALE], "1:1"),  # Not a circle.
            ("doctor", [80000, 0, 37500, 50000], "1:1"),  # Outside the picture.
            ("doctor", [-1, 0, 37500, 50000], "1:1"),
            ("doctor", [0, 0, 375, 500], "1:1"),  # Too small.
            ("doctor", [0, 0], "1:1"),
            ("doctor", "abc", "1:1"),
            ("doctor", self.CORNER, "16:9"),
        ]:
            self.assertEqual(self.save(placement, area, shape).status_code, 400, (area, shape))
        for body in ("", "[]", "null", '{"placement": "nowhere", "area": null}', '{"placement": []}'):
            response = self.client.post(self.url, body, content_type="application/json")
            self.assertEqual(response.status_code, 400, body)
        self.assertFalse(ImageCrop.objects.exists())

    def test_replacing_the_file_ends_the_old_crop(self):
        self.sign_in(ADMINISTRATORS)
        self.save("doctor", self.CORNER)
        self.image.file = picture_file(size=(900, 1400))
        self.image._set_image_file_metadata()
        self.image.save()
        self.assertIn("fill-", renditions(self.image, "doctor", ["webp"])["webp"][0].filter_spec)

    def test_sideways_phone_photograph(self):
        exif = Picture.Exif()
        exif[0x0112] = 6  # Turn a quarter clockwise to view: the red part is then top right.
        image = make_image(exif=exif)
        self.sign_in(ADMINISTRATORS)
        url = reverse("image_crops", args=[image.pk])
        data = self.client.get(url).json()
        self.assertLess(data["width"], data["height"])
        self.assertEqual(self.save("doctor", [50000, 0, 50000, 37500], url=url).status_code, 200)
        image.refresh_from_db()
        self.assertEqual(self.colours(renditions(image, "doctor", ["jpeg"])["jpeg"][0]), ["red"] * 4)


class CropPermissionTests(CropTestCase):
    def test_visitors_and_front_desk_cannot_crop(self):
        self.assertEqual(self.client.get(self.url).status_code, 302)
        self.assertEqual(self.save("doctor", None).status_code, 302)
        self.sign_in(FRONT_DESK)
        self.assertNotEqual(self.client.get(self.url).status_code, 200)
        self.save("doctor", CropSavingTests.CORNER)
        self.assertFalse(ImageCrop.objects.exists())

    def test_whoever_may_edit_the_image_may_crop_it(self):
        self.sign_in(EDITORS)
        self.assertEqual(self.save("doctor", CropSavingTests.CORNER).status_code, 200)

    def test_cropping_does_not_count_as_using_the_image(self):
        self.sign_in(ADMINISTRATORS)
        self.save("doctor", CropSavingTests.CORNER)
        self.assertEqual(self.image.get_usage().count(), 0)


class CropDisplayTests(CropTestCase):
    def test_buttons_are_offered_beside_images(self):
        self.sign_in(ADMINISTRATORS)
        for page, expected in [
            (DoctorPage.objects.first(), 'data-crop-placements="doctor share"'),
            (ServicePage.objects.first(), 'data-crop-placements="service-card service-detail share"'),
            (HomePage.objects.first(), 'data-crop-placements=\\"facility\\"'),
        ]:
            response = self.client.get(reverse("wagtailadmin_pages:edit", args=[page.pk]))
            self.assertContains(response, "js/image-crop.js")
            html = response.content.decode().replace("\\u0022", '\\"').replace("&quot;", '"')
            self.assertIn(expected, html)
        response = self.client.get(reverse("wagtailimages:edit", args=[self.image.pk]))
        self.assertContains(response, "Open the crop editor")
        self.assertContains(response, "focal-point-chooser")

    def test_public_pages_use_the_saved_crop(self):
        doctor = DoctorPage.objects.live().filter(locale__language_code="en").first()
        doctor.image = self.image
        doctor.save_revision().publish()
        self.assertContains(self.client.get("/doctors/"), "fill-420x420")
        self.sign_in(ADMINISTRATORS)
        self.save("doctor", CropSavingTests.CORNER)
        for url in ("/", "/doctors/", doctor.url):
            self.assertContains(self.client.get(url), "area-0-0-37500-50000-420x420")

    def test_gallery_shape(self):
        item = GalleryItem.objects.public().filter(image__isnull=False).first()
        item.image = self.image
        item.save()
        self.sign_in(ADMINISTRATORS)
        self.assertNotContains(self.client.get("/gallery/"), "aspect-square")
        self.save("gallery", CropSavingTests.CORNER, "1:1")
        self.assertContains(self.client.get("/gallery/"), "photo block aspect-square", count=1)
        self.assertContains(self.client.get("/gallery/"), "area-0-0-37500-50000-1800x1400")

    def test_homepage_photograph_is_optional(self):
        self.assertNotContains(self.client.get("/"), "aspect-video")
        home = HomePage.objects.get(locale__language_code="en")
        home.hero_image = self.image
        home.save_revision().publish()
        self.assertContains(self.client.get("/"), "fill-1600x900")

    def test_crops_need_one_query_per_page(self):
        request = RequestFactory().get("/")
        with self.assertNumQueries(1):
            for key in PLACEMENTS:
                saved_crop(self.image, key, request)
