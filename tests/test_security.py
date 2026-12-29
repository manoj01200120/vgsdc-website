import os
import subprocess
import sys

from axes.models import AccessAttempt
from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, override_settings
from django_otp.oath import totp
from django_otp.plugins.otp_totp.models import TOTPDevice

from .base import PASSWORD, SiteTestCase

LOGIN = "/admin/login/"


class LoginTests(SiteTestCase):
    def setUp(self):
        super().setUp()
        self.user = get_user_model().objects.create_superuser("owner", "o@example.in", PASSWORD)

    def login(self, password=PASSWORD):
        return self.client.post(LOGIN, {"username": "owner", "password": password})

    def test_admin_needs_sign_in(self):
        for url in ("/admin/", "/admin/pages/", "/admin/appointments/", "/admin/users/"):
            self.assertRedirects(self.client.get(url), f"{LOGIN}?next={url}")

    def test_password_alone_is_not_enough(self):
        self.login()
        # Without a device, every admin page leads to the two-factor setup.
        for url in ("/admin/", "/admin/appointments/", "/admin/users/"):
            self.assertIn("/admin/2fa/devices/new", self.client.get(url)["Location"])

    def test_second_factor(self):
        device = TOTPDevice.objects.create(user=self.user, name="Phone", confirmed=True)
        self.login()
        self.assertIn("/admin/2fa/auth", self.client.get("/admin/")["Location"])
        self.client.post("/admin/2fa/auth", {"otp_token": "000000"})
        self.assertEqual(self.client.get("/admin/").status_code, 302)
        device.refresh_from_db()
        device.throttle_reset()
        code = str(totp(device.bin_key)).zfill(6)
        self.client.post("/admin/2fa/auth", {"otp_token": code, "next": "/admin/"})
        self.assertEqual(self.client.get("/admin/").status_code, 200)

    def test_repeated_failures_lock_the_account_for_that_address(self):
        for _attempt in range(5):
            response = self.login("wrong password")
        self.assertEqual(response.status_code, 429)
        self.assertEqual(self.login().status_code, 429)  # Even the right password is refused.
        self.assertEqual(AccessAttempt.objects.count(), 1)


class HeaderTests(SiteTestCase):
    def test_public_headers(self):
        response = self.client.get("/")
        policy = response["Content-Security-Policy"]
        self.assertIn("script-src 'self';", policy)
        self.assertNotIn("unsafe", policy)
        self.assertEqual(response["X-Content-Type-Options"], "nosniff")
        self.assertEqual(response["X-Frame-Options"], "SAMEORIGIN")
        self.assertIn("camera=()", response["Permissions-Policy"])
        self.assertEqual(response["Referrer-Policy"], "strict-origin-when-cross-origin")

    def test_public_pages_have_no_inline_code(self):
        for url in ("/", "/contact/", "/gallery/", "/kn/book-appointment/"):
            html = self.client.get(url).content.decode()
            for forbidden in ("<style", " style=", " onclick=", "javascript:"):
                self.assertNotIn(forbidden, html, url)

    def test_admin_is_hidden_from_search_engines(self):
        self.assertIn("noindex", self.client.get(LOGIN)["X-Robots-Tag"])

    @override_settings(BEHIND_PROXY=True)
    def test_health_check(self):
        self.assertEqual(self.client.get("/healthz").content, b"ok")


class ProductionSettingsTests(SimpleTestCase):
    def run_check(self, **changes):
        environment = os.environ | {
            "DJANGO_SETTINGS_MODULE": "config.settings.production",
            "SECRET_KEY": "k7#" + "Zq9vRt2mLx8" * 6,
            "ALLOWED_HOSTS": "example.in",
        }
        return subprocess.run(
            [sys.executable, "-m", "django", "check", "--deploy", "--fail-level", "WARNING"],
            cwd=settings.BASE_DIR,
            env=environment | changes,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_deployment_check_passes(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unsafe_configuration_does_not_start(self):
        self.assertIn("SECRET_KEY", self.run_check(SECRET_KEY="change-me").stderr)
        self.assertIn("ALLOWED_HOSTS", self.run_check(ALLOWED_HOSTS="*").stderr)
        self.assertIn("PostgreSQL", self.run_check(DATABASE_URL="sqlite:///db.sqlite3").stderr)

    def test_secrets_are_ignored_by_git(self):
        rules = (settings.BASE_DIR / ".gitignore").read_text().splitlines()
        self.assertIn(".env", rules)
        self.assertNotIn(".env", settings.SECRET_KEY)
