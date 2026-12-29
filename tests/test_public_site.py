import re
from io import StringIO

from django.test import override_settings
from wagtail.models import Locale, Page

from apps.care.models import DoctorPage, ServicePage, SpecialityPage
from apps.core.models import (
    BrandingSettings,
    HeroAnimationSettings,
    HospitalSettings,
    SocialSettings,
)
from apps.pages.models import HomePage

from .base import SiteTestCase

REQUIRED_PAGES = [
    "/", "/about/", "/about/vision-and-mission/", "/specialities/", "/services/", "/procedures/",
    "/doctors/", "/doctors/sample-doctor-one/", "/equipment/", "/testimonials/", "/gallery/",
    "/case-library/", "/book-appointment/", "/contact/", "/privacy-policy/",
]  # fmt: skip


class PageTests(SiteTestCase):
    def test_every_required_page_exists(self):
        for url in REQUIRED_PAGES:
            for address in (url, "/kn" + url):
                with self.subTest(address):
                    self.assertEqual(self.client.get(address).status_code, 200)

    def test_every_published_page_and_internal_link_works(self):
        seen, queue = set(), ["/", "/kn/"]
        while queue:
            url = queue.pop()
            if url in seen:
                continue
            seen.add(url)
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, url)
            if "text/html" in response["Content-Type"]:
                html = response.content.decode()
                self.assertEqual(len(re.findall(r"<h1[ >]", html)), 1, url)
                self.assertNotIn('href="#"', html, url)
                links = re.findall(r'href="((?:/|\?)[^"#]*)"', html)
                links = [url.split("?")[0] + link if link[0] == "?" else link for link in links]
                queue += [
                    link.replace("&amp;", "&")
                    for link in links
                    if not link.startswith(("/static/", "/media/"))
                ]
        live = Page.objects.live().filter(depth__gt=1).count()
        self.assertGreaterEqual(len(seen), live)

    def test_homepage_sections(self):
        response = self.client.get("/")
        for text in [
            "data-waves", "Welcome to VGSDC", "Pregnancy and Childbirth", "Antenatal Care",
            "Sample Doctor One", "Consultation rooms", "Sample patient A", "Book appointment",
            "tel:+910000000000", "https://wa.me/910000000000", "https://www.instagram.com/",
            "Pause animation",
        ]:  # fmt: skip
            with self.subTest(text):
                self.assertContains(response, text)

    def test_public_pages_do_not_reveal_the_admin(self):
        for url in REQUIRED_PAGES:
            self.assertNotContains(self.client.get(url), "/admin")

    def test_missing_page(self):
        self.assertContains(self.client.get("/nowhere/"), "could not find", status_code=404)

    def test_unpublished_page_disappears_everywhere(self):
        doctor = DoctorPage.objects.get(slug="sample-doctor-one", locale__language_code="en")
        doctor.unpublish()
        self.assertEqual(self.client.get("/doctors/sample-doctor-one/").status_code, 404)
        for url in ("/", "/doctors/", "/specialities/obstetrics/", "/book-appointment/"):
            self.assertNotContains(self.client.get(url), "Sample Doctor One")

    def test_doctor_filter(self):
        response = self.client.get("/doctors/?speciality=fertility")
        self.assertContains(response, "Sample Doctor Two")
        self.assertNotContains(response, "Sample Doctor One")

    def test_new_menu_page_appears_at_once(self):
        self.client.get("/")  # Fills the menu cache.
        about = Page.objects.get(slug="about", locale__language_code="en").specific
        page = type(about)(title="Visitor guide", menu_group="about", show_in_menus=True)
        about.add_child(instance=page)
        page.save_revision().publish()
        self.assertContains(self.client.get("/doctors/"), "Visitor guide")


class KannadaTests(SiteTestCase):
    def test_translated_page(self):
        response = self.client.get("/kn/doctors/")
        self.assertContains(response, '<html lang="kn">')
        self.assertContains(response, "ಮಾದರಿ ವೈದ್ಯರು")
        self.assertContains(response, "ಭೇಟಿ ಕಾಯ್ದಿರಿಸಿ")
        self.assertNotContains(response, "Sample Doctor One")

    def test_related_pages_stay_in_the_same_language(self):
        response = self.client.get("/kn/specialities/obstetrics/")
        self.assertContains(response, "/kn/services/antenatal-care/")
        self.assertNotContains(response, 'href="/services/antenatal-care/"')

    def test_untranslated_page_falls_back_to_english(self):
        response = self.client.get("/kn/privacy-policy/")
        self.assertContains(response, 'lang="en"')
        self.assertContains(response, "ಇನ್ನೂ ಕನ್ನಡದಲ್ಲಿ ಲಭ್ಯವಿಲ್ಲ")
        self.assertContains(
            response, '<link rel="canonical" href="http://localhost:8000/privacy-policy/">'
        )

    def test_bilingual_settings(self):
        self.assertContains(self.client.get("/kn/contact/"), "ಮಾದರಿ ವಿಳಾಸ")
        self.assertContains(self.client.get("/contact/"), "Sample address")

    def test_language_switch_points_to_the_same_page(self):
        self.assertContains(self.client.get("/doctors/"), 'href="/kn/doctors/"')
        self.assertContains(self.client.get("/kn/doctors/"), 'href="/doctors/"')


class SettingsTests(SiteTestCase):
    def test_site_uses_values_from_the_cms(self):
        hospital = HospitalSettings.objects.get()
        hospital.name, hospital.phone = "New Name Hospital", "+91 80 1234 5678"
        hospital.show_sample_notice = False
        hospital.save()
        response = self.client.get("/")
        self.assertContains(response, "New Name Hospital")
        self.assertContains(response, "tel:+918012345678")
        self.assertNotContains(response, "Demonstration website")

    def test_brand_colours_and_animation_reach_the_stylesheet(self):
        BrandingSettings.objects.update(colour_primary="#104E8B")
        HeroAnimationSettings.objects.update(ring_count=6, cycle_seconds=20)
        css = self.client.get("/theme.css")
        self.assertEqual(css["Content-Type"], "text/css")
        self.assertContains(css, "--brand-primary: #104E8B;")
        self.assertContains(css, "--ring-count: 6;")
        page = self.client.get("/")
        self.assertContains(page, 'data-rings="6"')
        self.assertContains(page, 'data-seconds="20"')

    def test_waves_and_pause_button_are_on_every_page(self):
        for url in ("/", "/about/", "/doctors/", "/contact/", "/kn/", "/kn/book-appointment/"):
            response = self.client.get(url)
            self.assertContains(response, "data-waves ", count=1)
            self.assertContains(response, "data-waves-toggle", count=1)
            self.assertContains(response, "js/hero.js", count=1)

    def test_content_is_not_hidden_without_the_script(self):
        page = self.client.get("/")
        self.assertContains(page, "js/motion.js", count=1)
        self.assertContains(page, "data-reveal-each")
        self.assertNotContains(page, "reveal-wait")  # Only the script may add this.

    def test_animation_can_be_switched_off(self):
        HeroAnimationSettings.objects.update(enabled=False)
        response = self.client.get("/")
        self.assertContains(response, "data-waves ")  # Still shown, as a still picture.
        self.assertNotContains(response, "data-waves-toggle")

    def test_only_configured_networks_are_shown(self):
        SocialSettings.objects.update(facebook="", whatsapp_number="")
        response = self.client.get("/contact/")
        self.assertNotContains(response, "facebook.com")
        self.assertNotContains(response, "wa.me")
        self.assertEqual(self.client.get("/qr/facebook.svg").status_code, 404)

    def test_qr_codes(self):
        self.assertEqual(self.client.get("/qr/instagram.svg")["Content-Type"], "image/svg+xml")
        self.assertTrue(self.client.get("/qr/whatsapp.png").content.startswith(b"\x89PNG"))
        self.assertEqual(self.client.get("/qr/instagram.exe").status_code, 404)


class SeoTests(SiteTestCase):
    def test_page_metadata(self):
        page = ServicePage.objects.get(slug="ultrasound", locale__language_code="en")
        page.seo_title, page.search_description = "Scans in town", "A custom description."
        page.save_revision().publish()
        html = self.client.get("/services/ultrasound/").content.decode()
        self.assertIn("<title>Scans in town | VGSDC</title>", html)
        self.assertIn('<meta name="description" content="A custom description.">', html)
        self.assertRegex(html, r'<meta property="og:image" content="http://[^"]+\.jpg">')
        self.assertIn('hreflang="kn"', html)
        self.assertIn('"@type": "Hospital"', html)

    def test_sitemap_lists_originals_only(self):
        body = self.client.get("/sitemap.xml").content.decode()
        self.assertIn("/doctors/sample-doctor-one/</loc>", body)
        self.assertIn("/kn/doctors/</loc>", body)
        self.assertNotIn("/kn/privacy-policy/", body)

    def test_search_engines_are_blocked_until_launch(self):
        self.assertContains(self.client.get("/robots.txt"), "Disallow: /")
        self.assertContains(self.client.get("/"), 'content="noindex"')
        with override_settings(ALLOW_INDEXING=True):
            self.assertContains(self.client.get("/robots.txt"), "Sitemap: ")
            self.assertNotContains(self.client.get("/"), "noindex")


class SetupTests(SiteTestCase):
    def test_running_setup_again_keeps_edits(self):
        from .base import seed

        home = HomePage.objects.get(locale__language_code="en")
        home.hero_title = "Edited heading"
        home.save_revision().publish()
        total = Page.objects.count()
        seed()
        self.assertEqual(Page.objects.count(), total)
        self.assertContains(self.client.get("/"), "Edited heading")

    def test_remove_demo_keeps_real_content(self):
        from django.core.management import call_command

        real = SpecialityPage.objects.get(slug="fertility", locale__language_code="en")
        real.is_sample = False
        real.save()
        call_command("remove_demo", "--yes", stdout=StringIO())
        self.assertTrue(SpecialityPage.objects.filter(slug="fertility").exists())
        self.assertFalse(DoctorPage.objects.exists())
        for url in REQUIRED_PAGES:
            if "sample-doctor" not in url:
                self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertEqual(Locale.objects.count(), 2)
