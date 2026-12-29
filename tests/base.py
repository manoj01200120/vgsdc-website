import datetime
from io import StringIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from django_otp import DEVICE_ID_SESSION_KEY
from django_otp.plugins.otp_totp.models import TOTPDevice
from PIL import Image

PASSWORD = "a-long-test-passphrase-42"


def seed():
    """Load the sample site with plain images, which are much faster to draw."""
    plain = lambda size, *args: Image.new("RGB", (300, 200), "#8DBBF2")  # noqa: E731
    with (
        mock.patch("apps.core.demo.images._rings", plain),
        mock.patch("apps.core.demo.images._label"),
    ):
        call_command("seed_demo", verbosity=0, stdout=StringIO())


class SiteTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()

    def setUp(self):
        cache.clear()

    def sign_in(self, role=None, username="staff"):
        """Sign in with the second factor already verified. No role means superuser."""
        users = get_user_model().objects
        if role:
            user = users.create_user(username, f"{username}@example.in", PASSWORD)
            user.groups.add(Group.objects.get(name=role))
        else:
            user = users.create_superuser(username, f"{username}@example.in", PASSWORD)
        device = TOTPDevice.objects.create(user=user, name="Phone", confirmed=True)
        self.client.force_login(user, backend="django.contrib.auth.backends.ModelBackend")
        session = self.client.session
        session[DEVICE_ID_SESSION_KEY] = device.persistent_id
        session.save()
        return user


def in_days(days):
    return (timezone.localdate() + datetime.timedelta(days=days)).isoformat()
