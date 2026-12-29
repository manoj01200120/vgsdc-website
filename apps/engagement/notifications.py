import logging

from django.conf import settings
from django.core.mail import send_mail

from apps.core.models import HospitalSettings

logger = logging.getLogger(__name__)


def notify_staff(request, item):
    """Tell staff that something arrived. Email is not private, so no patient details go in it."""
    recipient = HospitalSettings.for_request(request).notification_email
    if not recipient:
        return
    kind = item._meta.verbose_name
    try:
        send_mail(
            subject=f"New {kind}: {item.reference}",
            message=(
                f"A new {kind} was received through the website.\n\n"
                f"Reference: {item.reference}\n"
                f"Sign in to view it: {settings.WAGTAILADMIN_BASE_URL}/admin/\n"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
        )
    except OSError:
        # The request is already saved, so a mail problem must not fail the visitor's form.
        logger.exception("Could not send the staff alert for %s", item.reference)
