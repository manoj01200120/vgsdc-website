import io

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image as Pillow
from wagtail.documents import get_document_model
from wagtail.images import get_image_model
from wagtail.models import Locale, Page
from wagtail.test.utils.form_data import nested_form_data, rich_text, streamfield

from apps.accounts.roles import ADMINISTRATORS, EDITORS, FRONT_DESK
from apps.care.models import DoctorIndexPage, DoctorPage, SpecialityPage
from apps.cases.models import CaseCategory, CaseIndexPage, ClinicalCasePage
from apps.core.models import BrandingSettings, HospitalSettings
from apps.media_library.models import GalleryItem, Testimonial, Video, video_embed_url
from apps.pages.models import HomePage

from .base import PASSWORD, SiteTestCase


def inline(prefix, *rows):
    data = {
        f"{prefix}-TOTAL_FORMS": len(rows),
        f"{prefix}-INITIAL_FORMS": 0,
        f"{prefix}-MIN_NUM_FORMS": 0,
        f"{prefix}-MAX_NUM_FORMS": 1000,
    }
    for number, row in enumerate(rows):
        data |= {f"{prefix}-{number}-{key}": value for key, value in row.items()}
        data |= {f"{prefix}-{number}-ORDER": number + 1, f"{prefix}-{number}-DELETE": ""}
    return data


def doctor_data(**changes):
    speciality = SpecialityPage.objects.get(slug="fertility", locale__language_code="en")
    return {
        "title": "Dr Test Person",
        "slug": "dr-test-person",
        "specialisation": "Obstetrician",
        "qualifications": "MBBS",
        "years_of_experience": "8",
        "summary": "",
        "biography": rich_text("<p>Biography text</p>"),
        "languages": "",
        "specialities": [speciality.pk],
        "services": [],
        "accepts_appointments": "on",
        "menu_group": "top",
        "action-publish": "1",
        **inline("timings", {"day": 1, "opens": "10:00", "closes": "12:00", "note": ""}),
        **inline("comments"),
    } | changes


class DoctorCrudTests(SiteTestCase):
    def setUp(self):
        super().setUp()
        self.sign_in(ADMINISTRATORS)
        self.index = DoctorIndexPage.objects.get(locale__language_code="en")
        self.add_url = reverse("wagtailadmin_pages:add", args=["care", "doctorpage", self.index.pk])

    def test_create_read_update_unpublish_delete(self):
        self.assertEqual(self.client.get(self.add_url).status_code, 200)
        response = self.client.post(self.add_url, doctor_data())
        self.assertEqual(response.status_code, 302)
        doctor = DoctorPage.objects.get(slug="dr-test-person", locale__language_code="en")

        page = self.client.get("/doctors/dr-test-person/")
        for text in ("Dr Test Person", "MBBS", "8 years", "Tuesday", "10:00 AM", "Biography text"):
            self.assertContains(page, text)
        # A Kannada entry is created automatically, showing English until translated.
        self.assertContains(self.client.get("/kn/doctors/dr-test-person/"), "Dr Test Person")

        edit = reverse("wagtailadmin_pages:edit", args=[doctor.pk])
        self.client.post(edit, doctor_data(title="Dr Renamed"))
        self.assertContains(self.client.get("/doctors/dr-test-person/"), "Dr Renamed")

        draft = doctor_data(title="Draft only")
        del draft["action-publish"]
        self.client.post(edit, draft)
        self.assertNotContains(self.client.get("/doctors/dr-test-person/"), "Draft only")

        self.client.post(reverse("wagtailadmin_pages:unpublish", args=[doctor.pk]))
        self.assertEqual(self.client.get("/doctors/dr-test-person/").status_code, 404)

        self.client.post(reverse("wagtailadmin_pages:delete", args=[doctor.pk]))
        self.assertFalse(DoctorPage.objects.filter(pk=doctor.pk).exists())

    def test_end_time_must_follow_start_time(self):
        times = inline("timings", {"day": 1, "opens": "12:00", "closes": "10:00", "note": ""})
        response = self.client.post(self.add_url, doctor_data(**times))
        self.assertContains(response, "The end time must be after the start time.")

    def test_preview(self):
        doctor = DoctorPage.objects.get(slug="sample-doctor-one", locale__language_code="en")
        url = reverse("wagtailadmin_pages:preview_on_edit", args=[doctor.pk])
        self.assertTrue(self.client.post(url, doctor_data(title="Preview name")).json()["is_valid"])
        self.assertContains(self.client.get(url), "Preview name")
        self.assertNotContains(self.client.get("/doctors/sample-doctor-one/"), "Preview name")

    def test_every_page_type_opens_in_the_editor(self):
        for page in Page.objects.filter(depth__gt=1, locale__language_code="en"):
            with self.subTest(page.title):
                url = reverse("wagtailadmin_pages:edit", args=[page.pk])
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_form_pages_can_be_previewed(self):
        for slug in ("book-appointment", "contact"):
            page = Page.objects.get(slug=slug, locale__language_code="en").specific
            response = page.make_preview_request()
            self.assertEqual(response.status_code, 200)


class HomepageEditTests(SiteTestCase):
    def test_sections_can_be_changed(self):
        self.sign_in(ADMINISTRATORS)
        home = HomePage.objects.get(locale__language_code="en")
        data = nested_form_data(
            {
                "title": "Home",
                "slug": "home",
                "announcement": "Closed on Friday",
                "hero_title": "New heading",
                "hero_text": "",
                "hero_button_text": "",
                "menu_group": "top",
                "action-publish": "1",
                "sections": streamfield(
                    [("contact", {"heading": "Only this section", "intro": ""})]
                ),
            }
        ) | inline("comments")
        response = self.client.post(reverse("wagtailadmin_pages:edit", args=[home.pk]), data)
        self.assertEqual(response.status_code, 302)
        page = self.client.get("/")
        for text in ("New heading", "Closed on Friday", "Only this section"):
            self.assertContains(page, text)
        self.assertNotContains(page, "Welcome to VGSDC")


class ConsentTests(SiteTestCase):
    """Nothing about a patient may be published without recorded consent."""

    def setUp(self):
        super().setUp()
        self.sign_in(ADMINISTRATORS)

    def case_data(self, **changes):
        return {
            "title": "A new case",
            "slug": "a-new-case",
            "category": CaseCategory.objects.first().pk,
            "summary": "Summary",
            "description": rich_text("<p>Fibroids explained</p>"),
            "publication_date": "2026-01-15",
            "is_anonymised": "on",
            "consent_confirmed": "on",
            "approved_by": "Clinical lead",
            "menu_group": "top",
            "action-publish": "1",
            **inline("images"),
            **inline("comments"),
        } | changes

    def test_case_needs_all_approvals(self):
        index = CaseIndexPage.objects.get(locale__language_code="en")
        url = reverse("wagtailadmin_pages:add", args=["cases", "clinicalcasepage", index.pk])
        for field in ClinicalCasePage.APPROVAL_FIELDS:
            data = self.case_data()
            data[field] = ""
            if field != "approved_by":
                del data[field]
            self.assertContains(self.client.post(url, data), "Required before publishing.")
        self.assertFalse(ClinicalCasePage.objects.filter(slug="a-new-case").exists())
        self.assertEqual(self.client.post(url, self.case_data()).status_code, 302)
        self.assertContains(self.client.get("/case-library/a-new-case/"), "Fibroids explained")

    def test_case_cannot_be_published_by_other_routes(self):
        index = CaseIndexPage.objects.get(locale__language_code="en")
        case = ClinicalCasePage(
            title="Unapproved", summary="x", description="x", live=False,
            category=CaseCategory.objects.first(),
        )  # fmt: skip
        index.add_child(instance=case)
        with self.assertRaises(ValidationError):
            case.save_revision().publish()
        # Even a direct database change does not expose it in the library.
        ClinicalCasePage.objects.filter(pk=case.pk).update(live=True)
        self.assertNotContains(self.client.get("/case-library/"), "Unapproved")

    def test_testimonial_needs_consent(self):
        url = reverse("wagtailsnippets_media_library_testimonial:add")
        data = {
            "display_name": "Patient X", "quote": "Quote text", "language": "en",
            "sort_order": "1", "is_featured": "on", "action-publish": "1",
        }  # fmt: skip
        self.assertContains(self.client.post(url, data), "Confirm approval and consent")
        response = self.client.post(url, data | {"consent_confirmed": "on"})
        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get("/testimonials/"), "Quote text")
        item = Testimonial.objects.get(display_name="Patient X")
        with self.assertRaises(ValidationError):
            item.consent_confirmed = False
            item.save()

    def test_draft_testimonial_is_private(self):
        Testimonial.objects.create(display_name="Hidden", quote="Secret words", live=False)
        self.assertNotContains(self.client.get("/testimonials/"), "Secret words")

    def test_video_without_consent_is_hidden(self):
        self.assertContains(self.client.get("/case-library/sample-case-with-video/"), "<video")
        Video.objects.update(consent_confirmed=False)
        for url in ("/case-library/sample-case-with-video/", "/gallery/", "/testimonials/"):
            self.assertNotContains(self.client.get(url), "<video")

    def test_procedure_testimonial_and_languages(self):
        self.assertContains(self.client.get("/procedures/hysteroscopy/"), "Sample patient C")
        self.assertNotContains(self.client.get("/procedures/caesarean-section/"), "Sample patient")
        kannada = self.client.get("/testimonials/?language=kn")
        self.assertContains(kannada, "Sample patient B")
        self.assertNotContains(kannada, "Sample patient A")

    def test_snippet_screens_open(self):
        for model, name in [
            (Testimonial, "media_library_testimonial"), (GalleryItem, "media_library_galleryitem"),
            (Video, "media_library_video"), (CaseCategory, "cases_casecategory"),
        ]:  # fmt: skip
            item = model.objects.first()
            for url in [
                reverse(f"wagtailsnippets_{name}:list"),
                reverse(f"wagtailsnippets_{name}:edit", args=[item.pk]),
            ]:
                self.assertEqual(self.client.get(url).status_code, 200, url)


class CaseLibraryTests(SiteTestCase):
    def test_search_and_category(self):
        found = self.client.get("/case-library/?q=videos")  # Stored text says "video".
        self.assertContains(found, "page with an educational video")
        self.assertNotContains(found, "how a case is laid out")
        self.assertContains(self.client.get("/case-library/?q=zebra"), "0 cases found")
        category = self.client.get("/case-library/?category=obstetrics")
        self.assertContains(category, "how a case is laid out")
        self.assertNotContains(category, "page with an educational video")

    def test_hostile_search_text(self):
        for query in ("' OR 1=1 --", "<script>alert(1)</script>", "%", "x" * 5000, "a & | !"):
            response = self.client.get("/case-library/", {"q": query, "page": "-1"})
            self.assertEqual(response.status_code, 200)
            self.assertNotContains(response, "<script>alert(1)")


class SettingsEditTests(SiteTestCase):
    def setUp(self):
        super().setUp()
        self.sign_in(ADMINISTRATORS)

    def save_branding(self, **changes):
        site_settings = BrandingSettings.objects.get()
        url = reverse(
            "wagtailsettings:edit", args=["core", "brandingsettings", site_settings.site_id]
        )
        data = {
            "colour_primary": "#104E8B", "colour_ink": "#0B2550", "colour_tint": "#EAF2FC",
            "colour_glow": "#8DBBF2", "heading_font": "serif", "body_font": "anek",
        }  # fmt: skip
        return self.client.post(url, data | changes, follow=True)

    def test_colours_and_fonts(self):
        self.save_branding()
        self.assertContains(self.client.get("/theme.css"), "Source Serif 4")

    def test_unreadable_or_invalid_colour_is_refused(self):
        self.assertContains(self.save_branding(colour_primary="#FFFF00"), "hard to read")
        self.assertContains(self.save_branding(colour_primary="red;}"), "Enter a colour as #")
        self.assertEqual(BrandingSettings.objects.get().colour_primary, "#1D5FBF")

    def test_all_settings_screens_open(self):
        for name in ("hospitalsettings", "brandingsettings", "heroanimationsettings",
                     "socialsettings"):  # fmt: skip
            url = reverse("wagtailsettings:edit", args=["core", name])
            self.assertEqual(self.client.get(url, follow=True).status_code, 200, name)

    def test_unsafe_links_are_refused(self):
        hospital = HospitalSettings.objects.get()
        for bad in ("https://evil.example/maps", "http://www.google.com/maps", "javascript:x"):
            hospital.map_embed_url = bad
            with self.assertRaises(ValidationError):
                hospital.full_clean()


def png(name="photo.png"):
    output = io.BytesIO()
    Pillow.new("RGB", (400, 300), "navy").save(output, "PNG")
    return SimpleUploadedFile(name, output.getvalue(), "image/png")


class UploadTests(SiteTestCase):
    def setUp(self):
        super().setUp()
        self.sign_in(ADMINISTRATORS)

    def upload_image(self, file):
        self.client.post(reverse("wagtailimages:add"), {"title": "Test upload", "file": file})
        return get_image_model().objects.filter(title="Test upload").exists()

    def test_real_image_is_accepted(self):
        self.assertTrue(self.upload_image(png()))

    def test_dangerous_images_are_refused(self):
        svg = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'
        self.assertFalse(self.upload_image(SimpleUploadedFile("x.svg", svg, "image/svg+xml")))
        self.assertFalse(self.upload_image(SimpleUploadedFile("x.png", svg, "image/png")))
        self.assertFalse(self.upload_image(SimpleUploadedFile("x.png", b"<?php", "image/png")))

    def test_documents_must_be_pdf(self):
        url = reverse("wagtaildocs:add")
        for name, body, accepted in [
            ("real.pdf", b"%PDF-1.7 test", True),
            ("fake.pdf", b"<html><script>", False),
            ("page.html", b"%PDF-1.7", False),
        ]:
            self.client.post(url, {"title": name, "file": SimpleUploadedFile(name, body)})
            self.assertEqual(
                get_document_model().objects.filter(title=name).exists(), accepted, name
            )

    def test_videos_are_checked(self):
        url = reverse("wagtailsnippets_media_library_video:add")
        good = b"\x00\x00\x00\x18ftypmp42" + b"\0" * 64
        for name, body, accepted in [
            ("good.mp4", good, True), ("fake.mp4", b"MZ\x90 not a video", False),
            ("bad.exe", good, False),
        ]:  # fmt: skip
            self.client.post(
                url,
                {"title": name, "language": "en", "url": "", "consent_confirmed": "on",
                 "file": SimpleUploadedFile(name, body)},
            )  # fmt: skip
            self.assertEqual(Video.objects.filter(title=name).exists(), accepted, name)

    def test_video_links(self):
        expected = "https://www.youtube-nocookie.com/embed/abcdefghijk?autoplay=1&rel=0"
        for url in ("https://youtu.be/abcdefghijk", "https://www.youtube.com/watch?v=abcdefghijk",
                    "https://www.youtube.com/shorts/abcdefghijk"):  # fmt: skip
            self.assertEqual(video_embed_url(url), expected)
        self.assertIn("player.vimeo.com/video/123456", video_embed_url("https://vimeo.com/123456"))
        for url in ("https://youtube.com/@channel", "https://youtu.be/short", "https://e.com/x"):
            self.assertEqual(video_embed_url(url), "")


class RoleTests(SiteTestCase):
    def test_editor_can_draft_but_not_publish(self):
        self.sign_in(EDITORS)
        doctor = DoctorPage.objects.get(slug="sample-doctor-one", locale__language_code="en")
        url = reverse("wagtailadmin_pages:edit", args=[doctor.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.post(url, doctor_data(title="Editor change", slug=doctor.slug))
        doctor.refresh_from_db()
        self.assertEqual(doctor.title, "Sample Doctor One")
        self.assertEqual(doctor.get_latest_revision_as_object().title, "Editor change")
        for url in ("/admin/users/", "/admin/settings/core/hospitalsettings/"):
            self.assertEqual(self.client.get(url).status_code, 302, url)

    def test_front_desk_cannot_edit_pages(self):
        self.sign_in(FRONT_DESK)
        doctor = DoctorPage.objects.first()
        url = reverse("wagtailadmin_pages:edit", args=[doctor.pk])
        self.assertEqual(self.client.get(url).status_code, 302)

    def user_data(self, **changes):
        return {
            "username": "newstaff", "email": "new@example.in", "first_name": "New",
            "last_name": "Staff", "password1": PASSWORD, "password2": PASSWORD,
            "is_active": "on",
            "groups": [Group.objects.get(name=EDITORS).pk],
        } | changes  # fmt: skip

    def test_administrator_manages_staff_but_cannot_create_superusers(self):
        self.sign_in(ADMINISTRATORS)
        users = get_user_model().objects
        self.assertNotContains(self.client.get("/admin/users/new/"), 'name="is_superuser"')
        self.client.post("/admin/users/new/", self.user_data(is_superuser="on"))
        staff = users.get(username="newstaff")
        self.assertFalse(staff.is_superuser)
        self.client.post(f"/admin/users/edit/{staff.pk}/", self.user_data(is_superuser="on"))
        staff.refresh_from_db()
        self.assertFalse(staff.is_superuser)

    def test_administrator_cannot_touch_a_superuser(self):
        self.sign_in(ADMINISTRATORS)
        owner = get_user_model().objects.create_superuser("owner", "o@example.in", PASSWORD)
        for action in ("edit", "delete"):
            self.client.post(f"/admin/users/{action}/{owner.pk}/", self.user_data())
        owner.refresh_from_db()
        self.assertEqual(owner.username, "owner")

    def test_translation_can_be_edited(self):
        self.sign_in(ADMINISTRATORS)
        page = DoctorPage.objects.get(
            slug="sample-doctor-one", locale=Locale.objects.get(language_code="kn")
        )
        url = reverse("wagtailadmin_pages:edit", args=[page.pk])
        self.client.post(url, doctor_data(title="ಹೊಸ ಹೆಸರು", slug=page.slug))
        self.assertContains(self.client.get("/kn/doctors/sample-doctor-one/"), "ಹೊಸ ಹೆಸರು")
        self.assertContains(self.client.get("/doctors/sample-doctor-one/"), "Sample Doctor One")
