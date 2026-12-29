import datetime

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.engagement.models import AppointmentRequest, ContactEnquiry

FINISHED = {
    AppointmentRequest: ["completed", "cancelled"],
    ContactEnquiry: ["answered", "closed"],
}


class Command(BaseCommand):
    help = "Delete finished appointment requests and enquiries older than --days (data retention)."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, required=True)

    def handle(self, days, **options):
        if days < 1:
            self.stderr.write("--days must be at least 1.")
            return
        cutoff = timezone.now() - datetime.timedelta(days=days)
        for model, statuses in FINISHED.items():
            total, _details = model.objects.filter(
                status__in=statuses, updated_at__lt=cutoff
            ).delete()
            self.stdout.write(f"{total} {model._meta.verbose_name_plural} deleted")
